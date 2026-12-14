// Mesh records contain only positions, local triangles, rotations and baked material values.
function unpack(raw,shell) {
  const dv=new DataView(raw), u=new Uint8Array(raw);
  let k=4;
  const read=()=>{const r=dv.getUint16(k,true); k+=2; return r};
  const signed=()=>{const r=dv.getInt16(k,true); k+=2; return r};
  if(dv.getUint32(0,false)!==0x54534d32) throw Error('模型版本不匹配');
  const shared=read(), counts=[read(),read(),read()], shapes=[];
  for(let i=0;i<shared;i++){
    const n=read(), t=read();
    const p=new Float32Array(n*3), indices=new Uint16Array(t);
    for(let j=0;j<p.length;j++) p[j]=u[k++]/255-.5;
    for(let j=0;j<t;j++) indices[j]=n<256?u[k++]:read();
    shapes.push({n,p,indices});
  }
  const parts=[],bounds=[];
  for(const count of counts){
    let nx=0,ni=0;
    for(let i=0;i<count;i++){
      const m=shapes[dv.getUint16(k+26*i,true)];
      nx+=m.n;ni+=m.indices.length;
    }
    const vertex=new Float32Array(nx*4), colors=new Uint8Array(vertex.buffer);
    const order=new Uint32Array(ni);
    let v=0,t=0;
    for(let i=0;i<count;i++){
      const {n,p,indices}=shapes[read()];
      const tx=signed()/2000,ty=signed()/2000,tz=signed()/2000;
      const sx=read()/2000,sy=read()/2000,sz=read()/2000;
      const w=signed()/32767,x=signed()/32767,y=signed()/32767,z=signed()/32767;
      const a=(1-2*y*y-2*z*z)*sx,b=2*(x*y-w*z)*sy,c=2*(x*z+w*y)*sz;
      const d=2*(x*y+w*z)*sx,e=(1-2*x*x-2*z*z)*sy,f=2*(y*z-w*x)*sz;
      const h=2*(x*z-w*y)*sx,l=2*(y*z+w*x)*sy,m=(1-2*x*x-2*y*y)*sz;
      for(let j=0;j<indices.length;j++) order[t++]=v+indices[j];
      for(let j=0;j<n;j++){
        const px=p[j*3],py=p[j*3+1],pz=p[j*3+2];
        const id=v*4;
        vertex[id]=a*px+b*py+c*pz+tx;vertex[id+1]=d*px+e*py+f*pz+ty;vertex[id+2]=h*px+l*py+m*pz+tz;
        colors[id*4+12]=u[k]; colors[id*4+13]=u[k+1];colors[id*4+14]=u[k+2];colors[id*4+15]=u[k+3];
        if((j===0||j===n-1||j%8===3)&&(shell||parts.length===0)) bounds.push(vertex[id],vertex[id+1],vertex[id+2]);
        v++;
      }
      k+=4;
    }
    parts.push({vertex,order});
  }
  if(k!==u.length) throw Error('模型数据不完整');
  return {parts,bounds:new Float32Array(bounds)};
}
const vertexSource=`#version 300 es
precision highp float;
layout(location=0) in vec3 position;
layout(location=1) in vec4 paint;
uniform vec3 rightAxis,upAxis,eye;
uniform vec2 scale,offset;
uniform float zAdd,assembled;
out vec3 P;
flat out vec4 C;
void main(){
  P=position; C=paint;
  if(C.a>=8.){
    if(assembled>.5){gl_Position=vec4(2.,2.,2.,1.);return;}
    C.a-=8.;
  }
  vec3 p=P+vec3(0,0,zAdd);
  gl_Position=vec4(vec2(dot(p,rightAxis),dot(p,upAxis))*scale+offset,-dot(p,eye)/105.,1.);
}`;
// 整栋的月光投影只随屋顶开合而变，绕建筑旋转时复用深度图。
const moonProjection=`
const vec3 moon=normalize(vec3(-.72,.54,1.22));
const vec3 across=vec3(.6,.8,0.);
vec3 projectMoon(vec3 p){
  p.z-=3.;
  return vec3(dot(p,across),dot(p,cross(moon,across)),-dot(p,moon))/22.;
}`;
const fragmentSource=`#version 300 es
precision highp float;
${moonProjection}
in vec3 P;
flat in vec4 C;
uniform sampler2D mapTex;
uniform highp sampler2D heights;
uniform float plan,exterior;
out vec4 col;
float hash(vec3 v){
  v=fract(v*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);
}
float noise(vec3 p){
  vec3 q=floor(p),s=fract(p);s=s*s*(3.-2.*s);
  return mix(mix(mix(hash(q),hash(q+vec3(1,0,0)),s.x),
    mix(hash(q+vec3(0,1,0)),hash(q+vec3(1,1,0)),s.x),s.y),
    mix(mix(hash(q+vec3(0,0,1)),hash(q+vec3(1,0,1)),s.x),
    mix(hash(q+vec3(0,1,1)),hash(q+vec3(1)),s.x),s.y),s.z);
}
void main(){
  vec3 n=normalize(cross(dFdx(P),dFdy(P)));
  float typ=C.a;
  vec3 rgb=C.rgb/255.;
  float shade=.81+.23*dot(n,normalize(vec3(-.45,-.65,.87)))+.09*max(n.z,0.);
  float variation=1.;
  if(typ==1.||typ==2.){
    vec3 q=P*vec3(3.1,3.2,3.3);
    if(typ==1.) q*=vec3(.51,5.,6.);
    variation=.76+.38*noise(q)+.12*noise(q*4.);
  }
  if(typ==3.) rgb=mix(rgb,vec3(.17,.43,.37),smoothstep(.57,.76,noise(P*6.5))*.5);
  vec3 side=rgb*shade*variation;
  if(exterior>.5){
    float facing=max(dot(n,moon),0.);
    vec3 coord=projectMoon(P+n*.027)*.5+.5;
    float light=0.;
    vec2 unit=1./vec2(textureSize(heights,0));
    for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){
      light+=step(coord.z-.00073,texture(heights,coord.xy+vec2(i,j)*unit).r);
    }
    vec3 ambient=vec3(.58,.62,.69)+.085*max(n.z,0.);
    side=rgb*variation*(ambient+vec3(.42,.41,.39)*(light/9.)*sqrt(facing));
    side*=.68+.32*smoothstep(-5.4,1.4,P.z);
    if(typ==4.) side=rgb*vec3(1.,.96,.94);
    col=vec4(side,1.);
    return;
  }
  vec2 uv=P.xy/vec2(30.,40.)+.5;
  vec4 tex=texture(mapTex,uv);
  float highest=(.5-texture(heights,uv).r)*16.;
  float roof=1.-smoothstep(.045,.18,abs(highest-P.z));
  float isTop=smoothstep(.14,.86,n.z)*roof*smoothstep(.25,.83,tex.a);
  side*=.74+.26*smoothstep(-.12,.35,P.z);
  if(typ==4.) side=rgb*1.27;
  vec3 surface=pow(tex.rgb,vec3(.89)) * vec3(1.092,1.103,1.104);
  vec3 result=mix(side,surface,clamp(isTop*.98+plan*step(.55,tex.a)*.85,0.,1.));
  col=vec4(result,1.);
}`;
export function createRenderer(canvas) {
  const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:true,preserveDrawingBuffer:false});
  if(!gl) throw Error('WebGL 2');
  function program(v,f){
    const prog=gl.createProgram();
    for(const [type,src] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){
      const sh=gl.createShader(type);gl.shaderSource(sh,src);gl.compileShader(sh);
      if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
      gl.attachShader(prog,sh);gl.deleteShader(sh);
    }
    gl.linkProgram(prog);
    if(!gl.getProgramParameter(prog,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(prog));
    return prog;
  }
  const prog=program(vertexSource,fragmentSource);
  const depth=program(`#version 300 es
    layout(location=0) in vec3 p;
    void main(){ gl_Position=vec4(p.xy/vec2(15.,20.),-p.z/8.,1.); }`,`#version 300 es
    precision highp float;
    void main(){}`);
  const shadow=program(`#version 300 es
    precision highp float;
    ${moonProjection}
    layout(location=0) in vec3 p;
    void main(){gl_Position=vec4(projectMoon(p),1.);}`,`#version 300 es
    precision highp float;
    void main(){}`);
  const loc={};
  for(const name of ['eye','rightAxis','upAxis','scale','offset','zAdd','mapTex','heights','plan','assembled','exterior']) loc[name]=gl.getUniformLocation(prog,name);
  const cache=new Map();
  gl.enable(gl.DEPTH_TEST);
  gl.depthFunc(gl.LEQUAL);
  gl.clearColor(0,0,0,0);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
  const renderPart=part=>{if(!part.count)return;gl.bindVertexArray(part.vao);gl.drawElements(gl.TRIANGLES,part.count,gl.UNSIGNED_INT,0)};
  function publish(geometry,img){
    const {bounds,parts}=unpack(geometry,!img);
    const meshes=parts.map(({vertex,order})=>{
      const vao=gl.createVertexArray();gl.bindVertexArray(vao);
      for(const [kind,buf] of [[gl.ARRAY_BUFFER,vertex],[gl.ELEMENT_ARRAY_BUFFER,order]]){
        const target=gl.createBuffer();gl.bindBuffer(kind,target);gl.bufferData(kind,buf,gl.STATIC_DRAW);
      }
      gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0);
      gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,false,16,12);
      return {vao,count:order.length};
    });
    gl.activeTexture(gl.TEXTURE0);
    const color=img?gl.createTexture():null;
    if(img){
      gl.bindTexture(gl.TEXTURE_2D,color);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
      gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    }
    const size=img?[960,1280]:[2048,2048];
    const fb=gl.createFramebuffer(), height=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,height);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT16,...size,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_SHORT,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,height,0);
    gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('景深缓存不可用');
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindVertexArray(null);
    let shaded;
    function updateDepth(roof){
      if(shaded===roof)return;
      gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,...size);
      gl.useProgram(img?depth:shadow);gl.clear(gl.DEPTH_BUFFER_BIT);
      renderPart(meshes[0]);if(roof)renderPart(meshes[1]);
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindVertexArray(null);
      shaded=roof;
    }
    if(img){updateDepth(true);gl.deleteFramebuffer(fb)}
    return {bounds,meshes,color,height,updateDepth:img?null:updateDepth};
  }
  function load(id){
    if(!cache.has(id)){
      const key=id.toLowerCase();
      const img=key==='shell'?null:new Image();
      if(img)img.src=key+'.webp';
      const raw=fetch(key+'.bin?v=3',{credentials:'omit'}).then(res=>{if(!res.ok)throw Error('无法读取 '+id);return res.arrayBuffer()});
      cache.set(id,Promise.all([raw,img?.decode()]).then(([geo])=>publish(geo,img)).catch(e=>{cache.delete(id);throw e}));
    }
    return cache.get(id);
  }
  function draw(view,items){
    for(const item of items)if(item.shell)item.model.updateDepth(view.roof);
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.useProgram(prog);
    gl.uniform3fv(loc.eye,view.eye);gl.uniform3fv(loc.rightAxis,view.right);gl.uniform3fv(loc.upAxis,view.up);
    gl.uniform2f(loc.scale,2*view.factor/view.w,2*view.factor/view.h);
    gl.uniform2f(loc.offset,2*view.x/view.w-1,1-2*view.y/view.h);
    gl.uniform1i(loc.mapTex,0); gl.uniform1i(loc.heights,1);
    gl.uniform1f(loc.plan,view.up[2]<.015&&!items[0].whole?1:0);
    gl.uniform1f(loc.assembled,items[0].whole?1:0);
    for(const {model,z,whole,shell} of items){
      gl.uniform1f(loc.zAdd,z);
      gl.uniform1f(loc.exterior,shell?1:0);
      gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,model.height);
      if(shell){
        renderPart(model.meshes[0]);
        if(view.roof)renderPart(model.meshes[1]);
        continue;
      }
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,model.color);
      renderPart(model.meshes[0]);renderPart(model.meshes[whole?2:1]);
    }
    gl.bindVertexArray(null);
  }
  return {load,draw};
}
