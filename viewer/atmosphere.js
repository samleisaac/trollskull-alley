/* 云层使用相机方向取样；雨夜把街面和深度缓存一次，移动相机时才重绘建筑。 */
function makeClimate(gl,program) {
  const sky=program(`#version 300 es
    out vec2 screen;
    void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));screen=p;gl_Position=vec4(p*2.-1.,0.,1.);}`,
    `#version 300 es
    precision highp float;
    in vec2 screen;
    uniform vec4 view; // 方位、仰角、垂直范围、宽高比
    uniform int mode;
    uniform bool inStreet;
    out vec4 col;
    float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    float noise(vec2 p){
      vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
    }
    float fbm(vec2 p){
      float v=0.,a=.5;
      for(int i=0;i<5;i++){v+=a*noise(p);p=mat2(1.61,1.24,-1.24,1.61)*p+15.1;a*=.50;}
      return v;
    }
    float stars(vec2 p,float chance,float r) {
      vec2 i=floor(p);float v=hash(i);float d=length(fract(p)-.25-.5*vec2(hash(i+1.),hash(i+2.)));
      return step(chance,v)*(1.-smoothstep(.002,r,d)+exp(-d*23.)*.34);
    }
    void main(){
      vec2 uv=screen,aspect=vec2(view.w,1.);
      vec2 loc=(2.*uv-1.)*aspect*view.z;
      float a=view.x,t=view.y;
      vec3 ray=normalize(vec3(cos(a),sin(a),0.)*(cos(t)-loc.y*sin(t))+vec3(sin(a),-cos(a),0.)*loc.x+vec3(0,0,sin(t)+loc.y*cos(t)));
      float v=inStreet?max(.0,ray.z):uv.y;
      vec2 p=inStreet?vec2(atan(ray.y,ray.x)/6.2831853+.5,asin(ray.z)/3.1415927)*vec2(5.5,3.):uv*aspect;
      vec2 wrap=p-vec2(5.5,0.);
      float seam=inStreet?smoothstep(4.83,5.5,p.x):0.;
      vec3 ink;
      float star=stars(p*61.,.924,.109)*.66+stars(p*23.,.966,.059)*.89;
      float n=fbm(p*vec2(2.,7.8)+1.94);
      if(seam>0.){
        star=mix(star,stars(wrap*61.,.924,.109)*.66+stars(wrap*23.,.966,.059)*.89,seam);
        n=mix(n,fbm(wrap*vec2(2.,7.8)+1.94),seam);
      }
      if(!inStreet){
        float vignette=1.-smoothstep(.26,1.28,length((uv-.5)*vec2(1.53,1.19)));
        vec3 top=mode==0?vec3(.125,.217,.268):mode==1?vec3(.112,.09,.161):vec3(.018,.045,.104);
        vec3 bottom=mode==0?vec3(.235,.308,.32):mode==1?vec3(.204,.128,.129):vec3(.074,.14,.18);
        ink=mix(bottom,top,smoothstep(.05,1.,uv.y))*(.67+.49*vignette+n*.14);
        if(mode==2||mode==1)ink+=vec3(.7,.83,1.)*star*(mode==1?.51:1.);
      }else if(mode==2){
        float cloud=1.-smoothstep(.018,.193,abs(dot(ray,vec3(-.17,.62,.74))+.035*(n-.5)));
        ink=mix(vec3(.111,.175,.249),vec3(.022,.041,.098),smoothstep(.01,.87,v))+
            vec3(.057,.11,.13)*cloud*n+vec3(.76,.91,1.)*(star+cloud*stars(p*104.,.945,.097)*.35);
      }else{
        float side=dot(ray,normalize(vec3(.77,-.42,.12)));
        float cirrus=fbm(p*vec2(3.73,18.)+n*2.);
        if(seam>0.)cirrus=mix(cirrus,fbm(wrap*vec2(3.73,18.)+n*2.),seam);
        float stratus=smoothstep(.354,.786,n*.63+cirrus*.37);
        if(mode==0){
          ink=mix(vec3(.942,.793,.598),vec3(.401,.62,.774),smoothstep(0.,.26,v));
          ink=mix(ink,vec3(.174,.347,.571),smoothstep(.14,.92,v));
          ink=mix(ink,vec3(.92,.9,.806),stratus*.78);
          ink+=vec3(1.,.758,.426)*pow(max(side,0.),17.)*.288;
        }else if(mode==1){
          ink=mix(vec3(1.,.604,.277),vec3(.75,.372,.352),smoothstep(0.,.205,v));
          ink=mix(ink,vec3(.181,.153,.346),smoothstep(.107,.59,v));
          ink=mix(ink,vec3(.052,.087,.191),smoothstep(.56,.99,v));
          ink=mix(ink,mix(vec3(.441,.19,.258),vec3(.198,.191,.33),smoothstep(.01,.48,v)),stratus*.83);
          ink+=vec3(.197,.102,.038)*smoothstep(.33,.54,cirrus)*(1.-smoothstep(.49,.613,cirrus))*(1.-v);
          ink+=vec3(.797,.859,1.)*star*(1.-stratus)*smoothstep(.34,.85,v)*.63;
        }else{
          ink=mix(vec3(.171,.257,.322),vec3(.041,.077,.15),smoothstep(.0,.7,v));
          ink=mix(ink,vec3(.018,.066,.124),stratus*.86)+vec3(.053,.061,.089)*cirrus*.38;
        }
      }
      col=vec4(ink+(hash(gl_FragCoord.xy)-.5)*.013,1.);
    }`);
  const rain=program(`#version 300 es
    precision highp float;
    uniform mat4 pv;
    uniform float clock;
    uniform vec2 size;
    uniform int style;
    uniform vec3 origin;
    out float alpha;
    out vec2 local;
    flat out int ring;
    float hash(float p){vec3 q=fract(vec3(p)*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    void main(){
      float id=float(gl_InstanceID)+123.;
      int k=gl_VertexID;
      vec2 corner=vec2(k==0||k==3||k==5?-1.:1.,k==2||k==4||k==5?1.:0.);
      float s=hash(id*1.43),t=hash(id*3.37);
      float z=hash(id*1.73);
      bool street=style==1;
      float wide=street?39.:87.;
      float high=street?18.:27.;
      vec2 center=street?origin.xy:vec2(.0);
      vec2 xy=(vec2(hash(id*9.25),hash(id*5.23))-.5)*2.*vec2(wide,street?36.:58.)+center;
      ring=gl_InstanceID<1300?1:0;
      if(ring==1){
        float phase=fract(hash(id+.831)+clock*(1.34+s*.86));
        xy=origin.xy+(vec2(s,t)-.5)*27.;
        local=corner*vec2(1.,2.)-vec2(0.,1.);
        gl_Position=pv*vec4(xy+local*(.032+phase*.154),-.129,1.);
        alpha=(1.-phase)*.31;
        if(!street)alpha=0.;
      }else{
        float age=fract(z+clock*(7.73+2.61*t)/high);
        vec3 pos=vec3(xy+age*high*vec2(.166,-.074),high*(1.-age));
        vec3 stepv=vec3(-.166,.074,1.)*mix(.124,.44,s)*(street?1.:1.68);
        vec4 a=pv*vec4(pos,1.),b=pv*vec4(pos+stepv,1.);
        vec2 axis=(b.xy/max(b.w,.01)-a.xy/max(a.w,.01))*size;
        vec2 wing=normalize(vec2(axis.y,-axis.x)+vec2(.0001));
        vec4 outp=mix(a,b,corner.y);
        outp.xy+=wing*corner.x*vec2(1.37)/size*outp.w;
        gl_Position=outp;
        alpha=(street?.39:.21)*(.52+.48*t)*smoothstep(.0,.028,age);
        if(street)alpha*=smoothstep(.94,3.33,a.w)*(1.-smoothstep(14.,40.,a.w));
        local=corner;
      }
    }`,
    `#version 300 es
    precision highp float;
    uniform highp sampler2D rangeMap;
    uniform vec2 size;
    in float alpha;in vec2 local;flat in int ring;
    out vec4 color;
    void main(){
      if(alpha<.002||gl_FragCoord.z>texture(rangeMap,gl_FragCoord.xy/size).r+.000001)discard;
      float tip=ring==1?1.-smoothstep(.018,.122,abs(length(local)-.89)):
        (1.-abs(local.x))*(1.-abs(local.y-.5)*1.7);
      color=vec4(.673,.834,.966,alpha*tip);
    }`);
  const b=gl.createFramebuffer(),rgba=gl.createTexture(),z=gl.createTexture();
  let width=0,height=0,valid=false,at=0;
  function store(w,h){
    gl.bindFramebuffer(gl.FRAMEBUFFER,b);
    if(w!==width||h!==height){
      width=w;height=h;gl.activeTexture(gl.TEXTURE5);
      for(const [texture,fmt,chan,type,attachment] of [[rgba,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,gl.COLOR_ATTACHMENT0],[z,gl.DEPTH_COMPONENT24,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,gl.DEPTH_ATTACHMENT]]){
        gl.bindTexture(gl.TEXTURE_2D,texture);
        gl.texImage2D(gl.TEXTURE_2D,0,fmt,w,h,0,chan,type,null);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
        gl.framebufferTexture2D(gl.FRAMEBUFFER,attachment,gl.TEXTURE_2D,texture,0);
      }
      valid=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;
      gl.activeTexture(gl.TEXTURE0);
    }
    if(!valid)gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  const show=program(`#version 300 es
    out vec2 st;
    void main(){st=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(st*2.-1.,0.,1.);}`,
    `#version 300 es
    precision highp float;
    uniform sampler2D base;in vec2 st;out vec4 color;
    void main(){color=texture(base,st);}`);
  function draw(now,refresh,pv,eye,street,paused){
    if(!valid||(!refresh&&(paused||now-at<39)))return;
    at=now;gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindVertexArray(null);gl.disable(gl.DEPTH_TEST);gl.useProgram(show);
    gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,rgba);
    gl.uniform1i(gl.getUniformLocation(show,'base'),5);gl.drawArrays(gl.TRIANGLES,0,3);
    gl.activeTexture(gl.TEXTURE6);gl.bindTexture(gl.TEXTURE_2D,z);gl.useProgram(rain);
    gl.uniform1i(gl.getUniformLocation(rain,'rangeMap'),6);gl.uniform2f(gl.getUniformLocation(rain,'size'),width,height);
    gl.uniform3fv(gl.getUniformLocation(rain,'origin'),eye);
    gl.uniformMatrix4fv(gl.getUniformLocation(rain,'pv'),false,pv);
    gl.uniform1f(gl.getUniformLocation(rain,'clock'),paused?0:now/1000);
    gl.uniform1i(gl.getUniformLocation(rain,'style'),street?1:0);
    gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    gl.drawArraysInstanced(gl.TRIANGLES,0,6,street?14300:18500);
    gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.activeTexture(gl.TEXTURE0);
  }
  function backdrop(mode,street,turn,tilt,ratio,lens){
    gl.useProgram(sky);gl.uniform4f(gl.getUniformLocation(sky,'view'),turn,tilt,lens,ratio);
    gl.uniform1i(gl.getUniformLocation(sky,'mode'),mode);gl.uniform1i(gl.getUniformLocation(sky,'inStreet'),street?1:0);
    gl.drawArrays(gl.TRIANGLES,0,3);
  }
  // 烟道位置按各自的屋面高度布置，深度测试使后方炊烟能被墙和老虎窗遮住。
  const chimney=program(`#version 300 es
    precision highp float;
    uniform highp int mode;
    uniform mat4 viewProjection;
    uniform vec3 tangent;
    out vec2 uv;
    flat out float seed;
    void main(){
      vec4 source[4]=vec4[4](vec4(-29.6,-11.7,15.36,5.41),vec4(-70.29,6.88,13.12,5.73),
        vec4(28.30,12.51,20.96,5.46),vec4(-27.15,-11.85,13.03,3.46));
      vec4 o=source[gl_InstanceID];seed=float(gl_InstanceID);
      int j=gl_VertexID;
      uv=vec2((j==0||j==3||j==5)?-1.:1.,(j==2||j==4||j==5)?1.:0.);
      float wind=mode==0?-.44:mode==1?.56:mode==2?.25:.97;
      vec3 path=o.xyz+vec3(o.w*wind*uv.y,-uv.y,uv.y*o.w);
      gl_Position=viewProjection*vec4(path+tangent*uv.x*1.9,1.);
    }`,
    `#version 300 es
    precision highp float;
    in vec2 uv;flat in float seed;uniform highp int mode;
    out vec4 color;
    float hash(vec2 p){return fract(sin(dot(p,vec2(17.29,137.1)))*659.873);}
    float noise(vec2 p){
      vec2 i=floor(p),w=fract(p);w=w*w*(3.-2.*w);
      return mix(mix(hash(i),hash(i+vec2(1.,0.)),w.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),w.x),w.y);
    }
    void main(){
      float y=uv.y;
      float drift=.12*sin(y*13.+seed)*sqrt(y)+.053*sin(y*27.+seed);
      float blur=.106+.52*y;
      float n=noise(uv*vec2(4.3,6.9)+seed*733.)*.71+noise(uv*vec2(12.,14.))*.29;
      float layer=1.-smoothstep(.01,blur,abs(uv.x-drift+(n-.46)*blur));
      color=vec4(mode==2||mode==3?vec3(.41,.51,.58):vec3(.836,.794,.739),layer*(.17+.27*n)*(1.-y)*smoothstep(0.,.081,y));
    }`);
  function smoke(mode,pv,tangent){
    gl.useProgram(chimney);gl.bindVertexArray(null);
    gl.uniformMatrix4fv(gl.getUniformLocation(chimney,'viewProjection'),false,pv);
    gl.uniform3fv(gl.getUniformLocation(chimney,'tangent'),tangent);
    gl.uniform1i(gl.getUniformLocation(chimney,'mode'),mode);
    gl.depthMask(false);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    gl.drawArraysInstanced(gl.TRIANGLES,0,6,4);gl.disable(gl.BLEND);gl.depthMask(true);
  }
  return {store,draw,backdrop,smoke};
}
