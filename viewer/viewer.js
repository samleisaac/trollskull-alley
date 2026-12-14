/* 北区外景，模型与材质均嵌入页面。 */
(async () => {
  'use strict';
  const canvas = document.querySelector('#scene');
  const notice = document.querySelector('#notice');
  const labelLayer = document.querySelector('#labels');
  const selection = document.querySelector('#selection');
  const buttons = {
    labels: document.querySelector('#toggle-labels'),
    top: document.querySelector('#top-view'),
    reset: document.querySelector('#reset-view'),
    plus: document.querySelector('#zoom-in'),
    minus: document.querySelector('#zoom-out')
  };
  const fail = message => {
    notice.classList.remove('done');
    notice.classList.add('error');
    notice.querySelector('p').textContent = message;
  };
  const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi, n));
  const add = (a,b) => a.map((v,i) => v+b[i]);
  const sub = (a,b) => a.map((v,i) => v-b[i]);
  const dot = (a,b) => a.reduce((s,v,i) => s+v*b[i],0);
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const norm = a => { const n = Math.hypot(...a)||1; return a.map(v=>v/n); };
  const scale = (a,s) => a.map(v=>v*s);
  const matmul = (a,b) => {
    const c = new Float32Array(16);
    for(let j=0;j<4;j++) for(let i=0;i<4;i++)
      for(let k=0;k<4;k++) c[j*4+i] += a[k*4+i]*b[j*4+k];
    return c;
  };
  const lookAt = (eye, center, up) => {
    const z = norm(sub(eye,center)), x = norm(cross(up,z)), y = cross(z,x);
    return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1]);
  };
  const perspective = (fov,aspect,near,far) => {
    const f=1/Math.tan(fov/2),r=1/(near-far);
    return new Float32Array([f/aspect,0,0,0,0,f,0,0,0,0,(far+near)*r,-1,0,0,2*far*near*r,0]);
  };
  const ortho = (r,near,far) => new Float32Array([1/r,0,0,0,0,1/r,0,0,0,0,-2/(far-near),0,0,0,-(far+near)/(far-near),1]);
  const project = (m,p) => {
    const v=[...p,1],o=[0,0,0,0];
    for(let i=0;i<4;i++) for(let j=0;j<4;j++) o[i]+=m[j*4+i]*v[j];
    return o;
  };
  let gl;
  try { gl = canvas.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'high-performance'}); }
  catch (_) { /* 统一使用下方错误界面。 */ }
  if(!gl) { fail('此设备未提供 WebGL2，请使用支持 WebGL2 的浏览器打开。'); return; }
  if(!window.ALLEY || typeof window.ALLEY.data !== 'string') {
    fail('未找到街区模型。请将 model.js 与本页面放在同一目录。'); return;
  }
  const shader = (type,source) => {
    const sh=gl.createShader(type);gl.shaderSource(sh,source);gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
    return sh;
  };
  const program = (vs,fs) => {
    const p=gl.createProgram(),a=shader(gl.VERTEX_SHADER,vs),b=shader(gl.FRAGMENT_SHADER,fs);
    gl.attachShader(p,a);gl.attachShader(p,b);gl.linkProgram(p);gl.deleteShader(a);gl.deleteShader(b);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
    return p;
  };
  const vert = `#version 300 es
    precision highp float;
    layout(location=0) in vec3 position;
    layout(location=1) in vec2 uv;
    layout(location=2) in vec4 paint;
    layout(location=3) in vec2 tag;
    uniform mat4 viewProjection;
    uniform mat4 lightProjection;
    out vec3 worldPosition;
    out vec2 st;
    flat out vec4 pig;
    flat out vec2 code;
    out vec4 lightPosition;
    void main(){worldPosition=position/(tag.y>=128.?3000.:tag.y>=64.?64.:250.);st=uv/256.;pig=paint;code=vec2(tag.x,mod(tag.y,64.));
      lightPosition=lightProjection*vec4(worldPosition,1.);gl_Position=viewProjection*vec4(worldPosition,1.);}`;
  const frag = `#version 300 es
    precision highp float;
    in vec3 worldPosition;
    in vec2 st;
    flat in vec4 pig;
    flat in vec2 code;
    uniform highp sampler2DArray textures;
    uniform sampler2D stains;
    uniform vec3 lamps[30];
    uniform float street;
    uniform int weather;
    uniform bool mirror;
    uniform vec2 viewport;
    uniform sampler2D pool;
    uniform sampler2D patina;
    uniform float interior;
    uniform vec2 extents;
    uniform vec3 points[16];
    uniform vec3 keyPosition,keyTint;
    uniform sampler2D ground;
    in vec4 lightPosition;
    uniform sampler2D shadowMap;
    uniform vec3 eye;
    uniform vec3 lightDirection;
    uniform float shadowEnabled;
    out vec4 outputColor;
    void main(){
      if(mirror&&worldPosition.z<.071)discard;
      vec3 n=normalize(cross(dFdx(worldPosition),dFdy(worldPosition)));
      if(dot(n,eye-worldPosition)<0.)n=-n;
      float ndl=max(dot(n,lightDirection),0.);
      vec3 sp=lightPosition.xyz/lightPosition.w*.5+.5;
      float visibility=1.;
      if(shadowEnabled>.5&&sp.x>0.&&sp.x<1.&&sp.y>0.&&sp.y<1.&&sp.z<1.){
        float bias=max(.00045,.0017*(1.-ndl));
        float hits=0.;vec2 texel=1./vec2(textureSize(shadowMap,0));
        for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
          float d=texture(shadowMap,sp.xy+vec2(x,y)*texel*1.15).r;
          hits+=sp.z-bias<=d?1.:0.;
        }
        visibility=hits/9.;
      }
      vec2 surf=texture(textures,vec3(st,max(0.,pig.a-1.))).rg;
      vec3 base=pow(pig.rgb/255.,vec3(2.2))*(pig.a>.5?surf.r*1.46:1.);
      vec2 groundUV=worldPosition.xy/vec2(180,120)+.5;
      vec3 age=texture(patina,groundUV).rgb;
      bool morning=weather==0,sunset=weather==1,rainy=weather==3;
      if(code.y==1.){
        base*=texture(stains,groundUV).rgb;
        base*=mix(vec3(1.),vec3(.279,.572,.269),age.g);
        base*=1.-age.b*.165-age.r*(rainy?.41:morning?.129:.055);
      }
      vec3 ambient=vec3(.089,.117,.176)+max(n.z,0.)*vec3(.076,.085,.122);
      float slope=clamp(dFdx(surf.g)*.32+dFdy(surf.g)*.53,-.22,.22);
      vec3 light=ambient+vec3(.252,.328,.456)*max(0.,ndl+slope)*(.14+.86*visibility);
      float bounce=clamp(.5+.48*n.z,.07,1.);
      if(morning)light=vec3(.208,.269,.342)*(.77+.68*bounce)+vec3(1.069,.889,.594)*max(0.,ndl+slope)*(.058+.942*visibility);
      if(sunset)light=vec3(.146,.144,.232)*(.59+.71*bounce)+vec3(1.18,.468,.143)*max(0.,ndl+slope)*(.058+.942*visibility);
      if(rainy)light=vec3(.069,.10,.163)*(.55+.79*bounce)+vec3(.11,.18,.324)*max(0.,ndl+slope)*(.231+.769*visibility);
      if(morning&&code.y==4.&&code.x>0.&&code.x<100.&&pig.g>167.)base=mix(base,vec3(.104,.162,.225),.84);
      if(rainy&&code.y==3.)light*=.76;
      if(code.y==2.)light*=.63+.37*smoothstep(.04,1.45,worldPosition.z);
      if(interior<.5&&worldPosition.z<7.&&code.x==0.){
        for(int i=0;i<30;i++){
          vec3 d=lamps[i]-worldPosition;
          float l=dot(d,d);
          if(l<31.){
            float gain=.84+.32*sin(lamps[i].x*.34+lamps[i].y*.56);
            vec3 tint=i==29?vec3(.52,2.65,2.42):i==28?vec3(5.02,.97,.163):vec3(3.93,1.41,.401)*gain;
            float power=morning?(i<20?.008:.27):sunset?(i<20&&sin(lamps[i].x+lamps[i].y)>.72?.12:1.18):rainy?1.73:1.;
            light+=tint*power*(.17+.83*max(0.,dot(normalize(d),n)))*(1.-smoothstep(6.,31.,l))/(.81+l);
          }
        }
      }
      if(interior>.5){
        vec3 delta=keyPosition-worldPosition;
        vec3 key=normalize(delta);
        light=vec3(.074,.082,.112)+vec3(.025)*max(n.z,0.);
        light+=keyTint*max(dot(n,key),0.)*min(1.1,24./(1.+dot(delta,delta)))*(.24+.76*visibility);
        for(int j=0;j<8;j++){
          vec3 offset=points[j*2]-worldPosition;
          light+=points[j*2+1]*(.17+.83*max(dot(n,normalize(offset)),0.))*1.83/(.82+dot(offset,offset));
        }
        if(abs(worldPosition.z)<.048&&n.z>.7){
          vec2 position=clamp(worldPosition.xy/extents+.5,vec2(.002),vec2(.998));
          vec3 baked=texture(ground,position).rgb/.69;
          light=baked*baked*(.76+.24*visibility);
        }
        float through=smoothstep(.03,.47,worldPosition.y/extents.y);
        if(morning)light+=vec3(.158,.185,.205)*(.23+through)*(.53+.54*bounce);
        else if(sunset)light+=vec3(.199,.081,.027)*through;
        else if(rainy)light*=vec3(.88,.93,1.07);
      }
      float glow=interior>.5?1./54.:(.84+.13*sin(floor(worldPosition.x*.41)*7.+floor(worldPosition.z*.28)*3.))/62.;
      if(interior<.5){
        if(morning)glow*=code.x>100.?.024:pig.g>167.?.041:.286;
        if(sunset)glow*=code.x<100.&&pig.g<178.?.48:.91;
        if(rainy)glow*=1.11;
      }
      vec3 lit=base*(light+code.x*glow);
      vec3 result=pow(lit*1.46/(vec3(1.)+lit*.89),vec3(1./2.2));
      if(street>.5){
        if(!mirror&&rainy&&code.y==1.&&n.z>.82){
          vec2 pix=gl_FragCoord.xy/viewport;
          vec2 noiseP=texture(textures,vec3(st*.287,0.)).rg-.55;
          vec2 dither=(noiseP+vec2(.57-surf.g,.54-surf.r))*vec2(.012,.036);
          vec3 image=textureLod(pool,clamp(pix+dither,.002,.998),1.25).rgb;
          float grazing=pow(1.-clamp(dot(n,normalize(eye-worldPosition)),0.,1.),2.);
          float puddle=smoothstep(.11,.88,age.r);
          result=mix(result,image,(.06+.50*puddle)*(.35+.65*grazing)*(.52+.46*surf.g));
          for(int i=0;i<30;i++){
            vec3 bulb=lamps[i]-worldPosition;
            float spot=clamp(dot(normalize(bulb),reflect(normalize(worldPosition-eye),n)),0.,1.);
            result+=vec3(.79,.392,.12)*pow(spot,34.)*(.1+puddle)*min(.67,21./(1.+dot(bulb,bulb)));
          }
        }
        vec3 mist=morning?vec3(.827,.821,.731):sunset?vec3(.58,.348,.352):rainy?vec3(.124,.207,.302):vec3(.1,.17,.24);
        float haze=morning?.79:sunset?.58:rainy?.82:.65;
        result=mix(result,mist,smoothstep(morning?14.:24.,rainy?105.:152.,distance(eye,worldPosition))*haze);
      }
      outputColor=vec4(result,1.);
    }`;
  const shadowVert = `#version 300 es
    precision highp float;layout(location=0)in vec3 position;layout(location=3)in vec2 tag;uniform mat4 lightProjection;
    void main(){gl_Position=lightProjection*vec4(position/(tag.y>=128.?3000.:250.),1.);}`;
  const shadowFrag = `#version 300 es
    precision highp float;void main(){}`;
  let sceneProgram, shadowProgram, triangleCount, bounds, vao, shadowTexture, shadowFramebuffer,materials,wear,allTriangles;
  async function decompress(encoded){
    const stream=new Blob([Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))]).stream();
    return new Uint8Array(await new Response(stream.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  }
  const shadowSize=Math.min(2048,gl.getParameter(gl.MAX_TEXTURE_SIZE));
  let shadowReady=false;
  try {
    sceneProgram=program(vert,frag);shadowProgram=program(shadowVert,shadowFrag);
    const [bytes,tiles,weathering]=await Promise.all([decompress(window.ALLEY.data),decompress(window.ALLEY.surface),decompress(window.ALLEY.wet)]);
    const atlas=gl.createTexture();gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,atlas);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,768,512,0,gl.RGB,gl.UNSIGNED_BYTE,weathering);gl.generateMipmap(gl.TEXTURE_2D);
    const mark=11*512*512*2;
    if(bytes.length%48||!bytes.length||tiles.length!==mark+768*512*3)throw Error('几何或纹理数据不完整');
    bounds={lo:[-90,-60,-2.63],hi:[90,60,23.47]};triangleCount=window.ALLEY.count;allTriangles=bytes.length/48;
    materials=gl.createTexture();gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D_ARRAY,materials);
    gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,gl.RG8,512,512,11,0,gl.RG,gl.UNSIGNED_BYTE,tiles.subarray(0,mark));
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    wear=gl.createTexture();gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,wear);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,768,512,0,gl.RGB,gl.UNSIGNED_BYTE,tiles.subarray(mark));gl.generateMipmap(gl.TEXTURE_2D);
    gl.activeTexture(gl.TEXTURE0);
    vao=gl.createVertexArray();gl.bindVertexArray(vao);
    const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,bytes,gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.SHORT,false,16,0);
    gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.SHORT,false,16,6);
    gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,4,gl.UNSIGNED_BYTE,false,16,10);
    gl.enableVertexAttribArray(3);gl.vertexAttribPointer(3,2,gl.UNSIGNED_BYTE,false,16,14);
    shadowTexture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,shadowTexture);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,shadowSize,shadowSize,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    shadowFramebuffer=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,shadowFramebuffer);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shadowTexture,0);gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
    shadowReady=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  } catch(error) { fail('模型无法打开：'+error.message); return; }
  const center=bounds.lo.map((v,i)=>(v+bounds.hi[i])/2);
  center[2]=Math.min(center[2],5);
  const radius=Math.max(20,Math.hypot(...sub(bounds.hi,bounds.lo))/2);
  let defaultYaw=1.935,defaultPitch=.807;
  const fov=42*Math.PI/180;
  let yaw=defaultYaw,pitch=defaultPitch,target=[...center],distance=1,topMode=false,dirty=true,animation=null;
  let width=1,height=1,aspect=1,fitDistance=1,pv,eye;
  const maxDistance=Math.max(radius*9,500),minDistance=12;
  let lightDirection=norm([-.87,.245,.404]);
  const lightEye=add(center,scale(lightDirection,radius*2.7));
  let lightProjection=matmul(ortho(radius*1.16,radius*.3,radius*5.5),lookAt(lightEye,center,[0,0,1]));
  gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
  if(shadowReady){
    gl.bindFramebuffer(gl.FRAMEBUFFER,shadowFramebuffer);gl.viewport(0,0,shadowSize,shadowSize);gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.3,2.3);
    gl.useProgram(shadowProgram);gl.uniformMatrix4fv(gl.getUniformLocation(shadowProgram,'lightProjection'),false,lightProjection);
    gl.bindVertexArray(vao);gl.drawArrays(gl.TRIANGLES,0,triangleCount*3);
    gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  const u={};for(const name of ['viewProjection','lightProjection','eye','lightDirection','shadowMap','shadowEnabled'])u[name]=gl.getUniformLocation(sceneProgram,name);
  gl.useProgram(sceneProgram);
  gl.uniform1i(gl.getUniformLocation(sceneProgram,'textures'),1);gl.uniform1i(gl.getUniformLocation(sceneProgram,'stains'),2);
  gl.uniform3fv(gl.getUniformLocation(sceneProgram,'lamps[0]'),window.ALLEY.lamps.slice(0,90));
  u.street=gl.getUniformLocation(sceneProgram,'street');
  gl.uniform1i(gl.getUniformLocation(sceneProgram,'pool'),7);
  gl.uniform1i(gl.getUniformLocation(sceneProgram,'patina'),4);
  for(const n of ['weather','mirror','viewport'])u[n]=gl.getUniformLocation(sceneProgram,n);
  for(const name of ['interior','extents','keyPosition','keyTint','points[0]'])u[name]=gl.getUniformLocation(sceneProgram,name);
  gl.uniform1i(gl.getUniformLocation(sceneProgram,'ground'),3);
  const floorTex=gl.createTexture();gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,floorTex);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,1,1,0,gl.RGB,gl.UNSIGNED_BYTE,new Uint8Array([90,90,90]));
  for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.activeTexture(gl.TEXTURE0);
  const pinData=(Array.isArray(window.ALLEY.pins)?window.ALLEY.pins:[])
    .filter(p=>p&&typeof p.name==='string'&&[p.x,p.y,p.z??0].every(Number.isFinite));
  const sky=program(`#version 300 es
    out vec2 coord;
    void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));coord=p;gl_Position=vec4(2.*p-1.,0.,1.);}`,
    `#version 300 es
    precision highp float;
    in vec2 coord;uniform vec2 origin;uniform float ratio;uniform float indoors;
    out vec4 outputColor;
    float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    float stars(vec2 p,float chance,float r){
      vec2 i=floor(p);float h=hash(i);
      float d=length(fract(p)-.25-.5*vec2(hash(i+1.),hash(i+2.)));
      float core=1.-smoothstep(.006,r,d);
      return step(chance,h)*(core+exp(-d*22.)*.33);
    }
    void main(){
      vec2 p=coord*vec2(ratio,1.)+origin;
      float band=exp(-abs(p.y-.25*p.x-.27+.063*sin(p.x*3.8))*8.);
      vec3 tint=mix(vec3(.102,.179,.244),vec3(.019,.048,.113),smoothstep(.04,1.1,coord.y));
      tint+=vec3(.028,.066,.073)*band;
      float dust=stars(p*57.,.914,.093)*.61+stars(p*24.,.972,.067)*.84+band*stars(p*102.,.944,.108)*.51;
      outputColor=vec4(tint+vec3(.82,.93,1.)*dust,1.);
      if(indoors>.5)outputColor=vec4(mix(vec3(.019,.04,.06),vec3(.074,.12,.147),1.-smoothstep(.03,.67,length((coord-.5)*vec2(ratio,1.))))+vec3(.006*hash(gl_FragCoord.xy)),1.);
    }`);
  const skyOrigin=gl.getUniformLocation(sky,'origin'),skyRatio=gl.getUniformLocation(sky,'ratio');
  const streetBtn=document.querySelector('#street-view'),stops=document.querySelector('#stops');
  const views=[['北街望塔楼',76.6,24.45,1.69,105,35.3,.33],['庄园门前',103.41,24.6,2.57,111.81,33.99,.26],
    ['书店外廊',95.54,72,1.87,80.67,59.08,.24],['木匠铺与工坊',64.61,61.65,1.82,43.8,60.19,.21],
    ['花冠温室',96,65.3,1.8,94.6,79,.35],['街角热食摊',23.6,64.1,1.78,12.47,59.93,.19],
    ['虎眼侦探社',144.88,52.6,1.73,154.1,57.52,.26],['银梭裁缝铺',141.1,22.8,1.71,137,33.5,.35],
    ['北街车道',55.8,28.22,1.64,61.74,22.55,.083],['木匠店前',46.8,63.98,1.67,40.55,58.3,.138]];
  let selected=-1,street=false,loc=0,turn=0,tilt=0,lens=1;
  function enter(index){
    animation=null;loc=(index+views.length)%views.length;
    const v=views[loc];turn=Math.atan2(v[2]-v[5],v[4]-v[1]);tilt=v[6];lens=1;
    street=true;topMode=false;dirty=true;stops.hidden=false;
    buttons.top.setAttribute('aria-pressed','false');
    document.querySelector('#stop-title').textContent=v[0];streetBtn.setAttribute('aria-pressed','true');
    document.querySelector('#door').textContent=loc===8?'去弯钉':loc<2?'进庄园':'进店';
    buttons.labels.disabled=true;labelLayer.hidden=true;document.body.classList.add('street');
  }
  function leave(){
    street=false;stops.hidden=true;streetBtn.setAttribute('aria-pressed','false');
    buttons.labels.disabled=false;labelLayer.hidden=false;document.body.classList.remove('street');
  }
  streetBtn.onclick=()=>street?reset():enter(selected>=0?[1,5,3,2,7,6,3,4][selected]:0);
  document.querySelector('#prev').onclick=()=>enter(loc-1);document.querySelector('#next').onclick=()=>enter(loc+1);
  const $=id=>document.querySelector(id);
  const homeTitle=$('h1').textContent,homeNote=$('.subtitle').innerHTML;
  const places=['T1','A1','T2','T6','A2','T5','T3','T4'];
  const doors=['T1','T1','T6','T2','T4','A1','T5','A2','T2','T2'];
  const listings=window.SHOPS;
  let room=null,session=0,prior=null;
  const climates=['dawn','dusk','night','rain'];
  let cycle;
  try{cycle=makeClimate(gl,program)}catch(e){fail('无法加载天候效果：'+e.message);return}
  let weather=1,held=false;
  const cover=gl.createFramebuffer(),mirrorTex=gl.createTexture(),depthBuffer=gl.createRenderbuffer();
  let mw=0,mh=0;
  function drawTown(distant=false){
    gl.bindVertexArray(vao);
    const ranges=window.ALLEY.ranges;
    function emit(name){const [first,total]=ranges[name];gl.drawArrays(gl.TRIANGLES,first*3,total*3)}
    emit('common');
    if(distant)emit('far');
    if(weather===1||weather===2)emit('market');
    if(weather!==2)emit(climates[weather]);
  }
  function reflection(){
    const w=Math.max(192,Math.floor(canvas.width*.5)),h=Math.max(192,Math.floor(canvas.height*.5));
    gl.bindFramebuffer(gl.FRAMEBUFFER,cover);
    gl.activeTexture(gl.TEXTURE7);
    if(w!==mw||h!==mh){
      mw=w;mh=h;gl.bindTexture(gl.TEXTURE_2D,mirrorTex);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,mirrorTex,0);
      gl.bindRenderbuffer(gl.RENDERBUFFER,depthBuffer);
      gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,w,h);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depthBuffer);
    }
    gl.bindTexture(gl.TEXTURE_2D,wear);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,shadowTexture);
    gl.viewport(0,0,w,h);gl.clearColor(.078,.141,.207,1.);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    const flip=new Float32Array([1,0,0,0,0,1,0,0,0,0,-1,0,0,0,-.28,1]);
    gl.useProgram(sceneProgram);gl.uniformMatrix4fv(u.viewProjection,false,matmul(pv,flip));
    gl.uniformMatrix4fv(u.lightProjection,false,lightProjection);
    gl.uniform1i(u.mirror,1);gl.uniform1i(u.weather,3);gl.uniform1f(u.interior,0);gl.uniform1f(u.street,1);
    gl.uniform3fv(u.eye,[eye[0],eye[1],-.28-eye[2]]);gl.uniform3fv(u.lightDirection,lightDirection);
    gl.uniform1f(u.shadowEnabled,shadowReady?1:0);drawTown(true);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,mirrorTex);gl.generateMipmap(gl.TEXTURE_2D);
    gl.activeTexture(gl.TEXTURE0);gl.uniform1i(u.mirror,0);
  }
  function changeClimate(i){
    weather=i;
    document.body.dataset.weather=climates[i];
    document.querySelectorAll('[data-weather-id]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.weatherId===i)));
    lightDirection=norm([[.79,.68,.62],[-.87,.245,.404],[-.65,.46,.91],[-.35,.44,.77]][i]);
    const direction=add(center,scale(lightDirection,radius*2.7));
    lightProjection=matmul(ortho(radius*1.16,radius*.3,radius*5.5),lookAt(direction,center,[0,0,1]));
    if(!room)shadowPass(lightProjection,vao,triangleCount);
    dirty=true;
  }
  document.querySelectorAll('[data-weather-id]').forEach(btn=>btn.onclick=()=>changeClimate(Number(btn.dataset.weatherId)));
  const rainbtn=$('#motion');
  function motion(){
    rainbtn.textContent=held?'播放雨景':'暂停雨景';
    rainbtn.setAttribute('aria-pressed',String(held));dirty=true;
  }
  rainbtn.onclick=()=>{held=!held;motion()};
  const threshold=$('#threshold');
  let atDoor=false,look=0,rise=0,focusLens=1;
  function aisle(on){
    atDoor=on;look=0;
    rise=({T6:.142,T2:-.053,T3:-.057,T5:-.103,T4:.104,A2:-.042,A1:.02}[room?.code]??0);
    focusLens=room?.code==='T6'?1.18:1;
    document.body.classList.toggle('inside',on);
    threshold.setAttribute('aria-pressed',String(on));
    threshold.textContent=on?'看全店':'门口看';
    if(on){topMode=false;buttons.top.setAttribute('aria-pressed','false')}
    dirty=true;
  }
  threshold.onclick=()=>aisle(!atDoor);
  const house=$('#oldhouse'),inside=house.querySelector('iframe'),shelf=$('#shops-menu'),levels=$('#levels');
  const roomVAO=gl.createVertexArray(),roomBuf=gl.createBuffer();
  gl.bindVertexArray(roomVAO);gl.bindBuffer(gl.ARRAY_BUFFER,roomBuf);
  [[3,gl.SHORT,0],[2,gl.SHORT,6],[4,gl.UNSIGNED_BYTE,10],[2,gl.UNSIGNED_BYTE,14]].forEach(([size,type,offset],i)=>{
    gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,size,type,false,16,offset);
  });
  gl.bindVertexArray(null);
  const displayName=k=>k==='T1'?'巨魔颅骨庄园':listings[k].name;
  function menu(show){
    shelf.hidden=!show;$('#shops-open').setAttribute('aria-expanded',String(show));
    shelf.querySelectorAll('button').forEach(b=>b.setAttribute('aria-current',String(room?.code===b.dataset.code)));
  }
  for(const code of ['T1','T2','T3','T4','T5','T6','A1','A2']){
    const el=document.createElement('button');el.type='button';el.dataset.code=code;
    el.textContent=displayName(code);
    const sub=document.createElement('small');sub.textContent=code==='T1'?'五层庄园  ›':listings[code].levels.length+' 层  ›';
    el.append(sub);el.onclick=()=>openShop(code);
    $('#directory').append(el);
  }
  $('#shops-open').onclick=()=>menu(shelf.hidden);
  document.addEventListener('pointerdown',e=>{if(!e.target.closest('#shops-menu,#shops-open'))menu(false)});
  function shadowPass(matrix,mesh,count){
    if(!shadowReady)return;
    gl.bindFramebuffer(gl.FRAMEBUFFER,shadowFramebuffer);gl.viewport(0,0,shadowSize,shadowSize);
    gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.3,2.3);
    gl.useProgram(shadowProgram);gl.uniformMatrix4fv(gl.getUniformLocation(shadowProgram,'lightProjection'),false,matrix);
    if(mesh===vao)drawTown();else{gl.bindVertexArray(mesh);gl.drawArrays(gl.TRIANGLES,0,count*3)}
    gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindVertexArray(null);
  }
  function roomFit(){
    const r=room.shop,c=Math.abs(Math.cos(yaw)),s=Math.abs(Math.sin(yaw));
    const wd=topMode?r.w+1.3:(r.w+.92)*s+(r.d+1.44)*c;
    const ht=topMode?r.d+1.4:((r.w+.95)*c+(r.d+1.41)*s)*Math.sin(pitch)+(room.id==='T4-3'?5.7:4.7)*Math.cos(pitch);
    return Math.max(wd/(aspect*.906),ht/(height<515?.68:aspect<.8?.64:.784))/(2*Math.tan(fov/2));
  }
  function frameRoom(){
    animation=null;yaw=aspect<.81?-1.685:-1.842;pitch=.864;target=[0,0,room.id==='T4-3'?1.407:.893];
    distance=roomFit();buttons.top.setAttribute('aria-pressed',String(topMode));dirty=true;
  }
  async function openShop(code,index=0){
    menu(false);
    const tick=++session;
    if(code==='T1'){
      house.hidden=false;$('#house-back').focus();
      inside.srcdoc=window.MANOR_DOCUMENT;return;
    }
    const shop=listings[code],level=shop.levels[index];
    try{
      const [bin,foot]=await Promise.all([decompress(level.data),decompress(level.floor)]);
      if(tick!==session)return;
      if(bin.length%48||foot.length!==160*160*3)throw Error('店铺数据不完整');
      if(!room)prior={target:[...target],distance,yaw,pitch,topMode,street,loc,turn,tilt,lens,selected};
      const keepTop=room&&room.code===code&&topMode;
      leave();topMode=Boolean(keepTop);
      room={code,index,shop,id:level.id,count:level.cut,complete:bin.length/48};
      threshold.hidden=index!==0;aisle(false);
      gl.bindBuffer(gl.ARRAY_BUFFER,roomBuf);gl.bufferData(gl.ARRAY_BUFFER,bin,gl.STATIC_DRAW);
      gl.activeTexture(gl.TEXTURE3);gl.bindTexture(gl.TEXTURE_2D,floorTex);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,160,160,0,gl.RGB,gl.UNSIGNED_BYTE,foot);
      const light=level.light.key,power=light.slice(3),pos=light.slice(0,3);
      room.light=matmul(ortho(Math.hypot(shop.w,shop.d)*.59,.1,125),lookAt(scale(norm(pos),46),[0,0,.62],[0,0,1]));
      shadowPass(room.light,roomVAO,room.count);gl.useProgram(sceneProgram);
      gl.uniform2f(u.extents,shop.w,shop.d);gl.uniform3fv(u.keyTint,power);gl.uniform3fv(u.keyPosition,pos);
      const values=new Float32Array(48);values.set(level.light.points.flat());
      gl.uniform3fv(u['points[0]'],values);
      document.body.classList.add('indoor');labelLayer.hidden=true;
      $('h1').textContent=shop.name;$('.subtitle').textContent=(index+1)+'F　'+level.title;
      $('#return').hidden=false;$('#near-door').hidden=true;
      levels.replaceChildren();levels.hidden=shop.levels.length===1;
      shop.levels.forEach((f,i)=>{
        const btn=document.createElement('button');btn.type='button';btn.dataset.level=i+1;
        btn.textContent=(i+1)+'F  '+(f.title.split('与')[0]);btn.setAttribute('aria-pressed',String(i===index));
        btn.onclick=()=>openShop(code,i);levels.append(btn);
      });
      frameRoom();
    }catch(e){fail('店内场景打开失败 '+e.message);console.error(e)}
  }
  function closeShop(){
    ++session;
    if(!house.hidden){inside.removeAttribute('srcdoc');house.hidden=true;dirty=true;return}
    if(!room)return;
    room=null;animation=null;document.body.classList.remove('indoor');
    aisle(false);threshold.hidden=true;
    $('#return').hidden=true;labelLayer.hidden=false;levels.hidden=true;
    $('h1').textContent=homeTitle;$('.subtitle').innerHTML=homeNote;
    shadowPass(lightProjection,vao,triangleCount);
    if(prior.street)enter(prior.loc);
    ({target,distance,yaw,pitch,topMode,turn,tilt,lens,selected}=prior);
    buttons.top.setAttribute('aria-pressed',String(topMode));
    dirty=true;prior=null;
  }
  $('#return').onclick=$('#house-back').onclick=closeShop;
  $('#door').onclick=()=>openShop(doors[loc]);$('#near-door').onclick=()=>openShop(places[selected]);
  window.addEventListener('keydown',e=>{if(e.key==='Escape'){if(!shelf.hidden)menu(false);else closeShop()}});
  const pins=pinData.map((pin,index)=>{
    const node=document.createElement('button');node.className='pin';node.type='button';node.textContent=pin.name;
    node.dataset.pinIndex=String(index);node.setAttribute('aria-label','聚焦'+pin.name);labelLayer.append(node);
    node.addEventListener('click',()=>focusPin(index));return {pin,node};
  });
  function transition(nextTarget,nextDistance){
    animation={start:performance.now(),from:[...target],to:[...nextTarget],distanceFrom:distance,distanceTo:nextDistance};dirty=true;
  }
  function focusPin(index){
    selected=index;const p=pins[index].pin;
    selection.textContent=p.name;pins.forEach((p,i)=>p.node.classList.toggle('selected',i===index));
    transition([p.x,p.y,Math.max(0,(p.z??0)*.46)],clamp((index===0?77:61)/Math.min(1,aspect*1.53),53,157));
  }
  function framing(heading,elevation){
    const c=Math.abs(Math.cos(heading)),s=Math.abs(Math.sin(heading));
    const w=s*180+c*120,h=(c*180+s*120)*Math.sin(elevation)+29*Math.cos(elevation);
    const freeHeight=aspect<.8?.74:height<500?.73:.89;
    return Math.max(w/(aspect*.931),h/freeHeight)/(2*Math.tan(fov/2));
  }
  function resize(){
    const rect=canvas.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2);
    width=rect.width;height=rect.height;aspect=width/Math.max(height,1);
    canvas.width=Math.max(1,Math.round(width*dpr));canvas.height=Math.max(1,Math.round(height*dpr));
    defaultYaw=aspect<.91?2.987:1.929;defaultPitch=aspect<.91?.88:.808;
    const overview=distance===1||Math.abs(distance-fitDistance)<.5;
    fitDistance=framing(defaultYaw,defaultPitch);
    if(room){frameRoom();return}
    if(overview&&!topMode){yaw=defaultYaw;pitch=defaultPitch;distance=fitDistance}
    if(topMode&&selected<0)distance=framing(-Math.PI/2,Math.PI/2);
    dirty=true;
  }
  function reset(){
    if(room){aisle(false);topMode=false;frameRoom();return}
    leave();
    yaw=defaultYaw;pitch=defaultPitch;topMode=false;selected=-1;
    buttons.top.setAttribute('aria-pressed','false');selection.textContent='整巷总览';
    pins.forEach(p=>p.node.classList.remove('selected'));transition(center,fitDistance);
  }
  function zoom(factor){animation=null;if(atDoor)focusLens=clamp(focusLens*factor,.36,1.25);else if(street)lens=clamp(lens*factor,.42,1.35);else if(room)distance=clamp(distance*factor,3.5,roomFit()*1.82);else distance=clamp(distance*factor,minDistance,maxDistance);dirty=true;}
  function pan(dx,dy){
    if(street||atDoor){orbit(dx,dy);return}
    const k=2*distance*Math.tan(fov/2)/Math.max(height,1);
    const right=topMode?[1,0,0]:[-Math.sin(yaw),Math.cos(yaw),0];
    const up=topMode?[0,1,0]:[-Math.cos(yaw)*Math.sin(pitch),-Math.sin(yaw)*Math.sin(pitch),Math.cos(pitch)];
    target=add(target,add(scale(right,-dx*k),scale(up,dy*k)));
    target[0]=clamp(target[0],bounds.lo[0]-radius*.4,bounds.hi[0]+radius*.4);
    target[1]=clamp(target[1],bounds.lo[1]-radius*.4,bounds.hi[1]+radius*.4);
    target[2]=clamp(target[2],-5,24);
    if(room){target[0]=clamp(target[0],-room.shop.w*.56,room.shop.w*.56);target[1]=clamp(target[1],-room.shop.d*.56,room.shop.d*.56);target[2]=clamp(target[2],-.75,3.5)}
    dirty=true;
  }
  function orbit(dx,dy){
    if(atDoor){look=clamp(look+dx*.0027*focusLens,-1.36,1.36);rise=clamp(rise+dy*.00235*focusLens,-1.11,1.14);dirty=true;return}
    if(street){turn+=dx*.0025*lens;tilt=clamp(tilt+dy*.00245*lens,-1.15,1.42);dirty=true;return}
    if(topMode){yaw=-Math.PI/2;pitch=Math.PI/2}
    topMode=false;buttons.top.setAttribute('aria-pressed','false');
    yaw-=dx*.0028;pitch=clamp(pitch+dy*.0024,.12,1.51);dirty=true;
  }
  const pointers=new Map();let gesture=null;
  const captureGesture=()=>{
    const a=[...pointers.values()];
    if(a.length>=2)return {x:(a[0].x+a[1].x)/2,y:(a[0].y+a[1].y)/2,d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)};
    return null;
  };
  canvas.addEventListener('pointerdown',event=>{
    animation=null;canvas.setPointerCapture(event.pointerId);canvas.focus({preventScroll:true});
    pointers.set(event.pointerId,{x:event.clientX,y:event.clientY,pan:event.button===2||event.button===1||event.shiftKey});gesture=captureGesture();
  });
  canvas.addEventListener('pointermove',event=>{
    const old=pointers.get(event.pointerId);if(!old)return;
    pointers.set(event.pointerId,{...old,x:event.clientX,y:event.clientY});
    if(pointers.size>=2){
      const next=captureGesture();if(gesture){pan(next.x-gesture.x,next.y-gesture.y);if(next.d>2&&gesture.d>2)zoom(gesture.d/next.d);}gesture=next;
    }else if(old.pan||event.shiftKey)pan(event.clientX-old.x,event.clientY-old.y);
    else orbit(event.clientX-old.x,event.clientY-old.y);
  });
  const release=event=>{pointers.delete(event.pointerId);gesture=captureGesture();};
  canvas.addEventListener('pointerup',release);canvas.addEventListener('pointercancel',release);canvas.addEventListener('lostpointercapture',release);
  canvas.addEventListener('contextmenu',e=>e.preventDefault());
  canvas.addEventListener('wheel',event=>{event.preventDefault();zoom(Math.exp(clamp(event.deltaY,-300,300)*.001));},{passive:false});
  canvas.addEventListener('keydown',event=>{
    if(event.key==='+'||event.key==='=')zoom(.86);else if(event.key==='-')zoom(1.16);
    else if(event.key.toLowerCase()==='r')reset();else if(event.key==='ArrowLeft')pan(30,0);
    else if(event.key==='ArrowRight')pan(-30,0);else if(event.key==='ArrowUp')pan(0,30);
    else if(event.key==='ArrowDown')pan(0,-30);else return;event.preventDefault();
  });
  buttons.labels.addEventListener('click',()=>{
    const enabled=buttons.labels.getAttribute('aria-pressed')!=='true';
    buttons.labels.setAttribute('aria-pressed',String(enabled));labelLayer.classList.toggle('off',!enabled);dirty=true;
  });
  buttons.top.addEventListener('click',()=>{
    if(room){aisle(false);topMode=!topMode;frameRoom();return}
    if(street)leave();
    animation=null;topMode=!topMode;buttons.top.setAttribute('aria-pressed',String(topMode));dirty=true;
    if(selected===-1)transition(center,topMode?framing(-Math.PI/2,Math.PI/2):fitDistance);
  });
  buttons.reset.addEventListener('click',reset);buttons.plus.addEventListener('click',()=>zoom(.82));buttons.minus.addEventListener('click',()=>zoom(1.22));
  new ResizeObserver(resize).observe(canvas);resize();
  canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();fail('图形上下文已中断，请重新打开页面。');});
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  held=reduced;motion();changeClimate(1);
  function render(now){
    if(animation){
      const t=reduced?1:clamp((now-animation.start)/460,0,1),e=1-Math.pow(1-t,3);
      target=animation.from.map((v,i)=>v+(animation.to[i]-v)*e);
      distance=animation.distanceFrom+(animation.distanceTo-animation.distanceFrom)*e;
      if(t===1)animation=null;dirty=true;
    }
    const raining=weather===3&&!room&&house.hidden&&!gl.isContextLost();
    const changed=dirty;
    if(dirty&&!gl.isContextLost()){
      dirty=false;
      document.body.classList.toggle('near',!room&&(street||distance<fitDistance*.8||Math.hypot(target[0],target[1])>20));
      $('#near-door').hidden=!!room||street||selected<0;
      if(!$('#near-door').hidden)$('#near-door').textContent='进入'+displayName(places[selected])+'  ›';
      const arm=room?32:365;
      eye=topMode?add(target,[0,0,arm]):add(target,[Math.cos(yaw)*Math.cos(pitch)*arm,Math.sin(yaw)*Math.cos(pitch)*arm,Math.sin(pitch)*arm]);
      const view=lookAt(eye,target,topMode?[0,1,0]:[0,0,1]);
      const proj=ortho(distance*Math.tan(fov*.5),.05,room?68:850);proj[0]/=aspect;
      pv=matmul(proj,view);
      if(street){
        const v=views[loc];eye=[v[1]-90,60-v[2],v[3]];
        const aim=add(eye,[Math.cos(tilt)*Math.cos(turn),Math.cos(tilt)*Math.sin(turn),Math.sin(tilt)]);
        pv=matmul(perspective(2*Math.atan(lens*(aspect<1?.84:.585)),aspect,.12,460),lookAt(eye,aim,[0,0,1]));
      }
      if(atDoor){
        const aim={T6:.425,T2:.30,T4:.304,A2:.576,T3:-.336,A1:.23,T5:.39};
        const panAngle=look+(aim[room.code]||0);
        eye=[0,-room.shop.d*.5+.09,room.code==='T6'?1.72:1.56];
        const sight=add(eye,[-Math.sin(panAngle)*Math.cos(rise),Math.cos(panAngle)*Math.cos(rise),Math.sin(rise)]);
        pv=matmul(perspective(2*Math.atan(focusLens*(aspect<.82?1.15:.58)),aspect,.044,90),lookAt(eye,sight,[0,0,1]));
      }
      if(raining&&street)reflection();
      if(raining)cycle.store(canvas.width,canvas.height);else gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(.0667,.1176,.1255,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      gl.disable(gl.DEPTH_TEST);gl.useProgram(sky);gl.bindVertexArray(null);
      gl.uniform1f(gl.getUniformLocation(sky,'indoors'),room?1:0);
      gl.uniform2f(skyOrigin,street?-turn*.76:0,street?tilt*.86:0);gl.uniform1f(skyRatio,aspect);
      if(room)gl.drawArrays(gl.TRIANGLES,0,3);
      else cycle.backdrop(weather,street,turn,tilt,aspect,lens*(aspect<1?.84:.585));
      gl.enable(gl.DEPTH_TEST);
      gl.useProgram(sceneProgram);gl.uniformMatrix4fv(u.viewProjection,false,pv);gl.uniformMatrix4fv(u.lightProjection,false,room?room.light:lightProjection);
      gl.uniform1f(u.interior,room?1:0);
      gl.uniform1i(u.weather,weather);gl.uniform2f(u.viewport,canvas.width,canvas.height);
      gl.uniform1f(u.street,street?1:0);
      gl.uniform3fv(u.eye,eye);gl.uniform3fv(u.lightDirection,lightDirection);gl.uniform1f(u.shadowEnabled,shadowReady?1:0);
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,shadowTexture);gl.uniform1i(u.shadowMap,0);gl.bindVertexArray(room?roomVAO:vao);
      if(room)gl.drawArrays(gl.TRIANGLES,0,(atDoor?room.complete:room.count)*3);
      else {
        drawTown(street);
        if(!topMode)cycle.smoke(weather,pv,street?[Math.sin(turn),-Math.cos(turn),0]:[-Math.sin(yaw),Math.cos(yaw),0]);
      }
      const taken=['.toolbar','.masthead','.legend','.compass','#weather','#motion'].map(q=>document.querySelector(q).getBoundingClientRect());
      const sequence=selected<0?pins:[pins[selected],...pins.filter((p,i)=>i!==selected)];
      if(!labelLayer.classList.contains('off'))sequence.forEach(({pin,node})=>{
        const p=project(pv,[pin.x,pin.y,(pin.z??0)+2]);
        const x=(p[0]/p[3]*.5+.5)*width,y=(-p[1]/p[3]*.5+.5)*height-15;
        node.hidden=p[3]<=0||p[2]/p[3]>1||x<25||x>width-25||y<15||y>height-35;
        node.style.left=x+'px';node.style.top=y+'px';
        if(node.hidden)return;
        const box=node.getBoundingClientRect();
        node.hidden=box.left<5||box.right>width-5||box.top<5||taken.some(b=>
          box.right>b.left-4&&box.left<b.right+4&&box.bottom+13>b.top&&box.top<b.bottom+13);
        if(!node.hidden)taken.push(box);
      });
      const north=project(pv,add(target,[0,8,0]));
      const compassAngle=street?(turn-Math.PI/2)*180/Math.PI:topMode?0:Math.atan2(north[0]/north[3],north[1]/north[3])*180/Math.PI;
      document.querySelector('#north-arrow').style.transform='rotate('+compassAngle+'deg)';
      notice.classList.add('done');
    }
    if(raining&&(!document.hidden||changed))cycle.draw(now,changed,pv,eye,street,held);
    requestAnimationFrame(render);
  }
  requestAnimationFrame(render);
})();
