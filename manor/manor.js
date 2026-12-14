import {createRenderer} from './renderer.js?v=3';
const $=q=>document.querySelector(q), all=q=>[...document.querySelectorAll(q)];
const stage=$('#stage'),canvas=$('canvas'),status=$('.status'),still=$('#still'),nav=$('#floors');
const floors=['B1','1F','2F','3F','4F'];
const rooms={
  B1:[['食材间',-1,6],['大酒窖',7,5],['洗桶间',7,0],['后库',-2,-10]],
  '1F':[['酒馆大厅',-3.5,10],['厨房',5.7,5],['庭院',-5.35,2.4],['会客室',3.6,.2],['后院',.3,-9.8]],
  '2F':[['观景台',-6,11],['前翼卧室',0,10.4],['宿舍',-1,6],['客房',7,1],['浴场',-2.35,-10]],
  '3F':[['塔楼书房',-6,11],['露台',.35,10.8],['研究室',-1,6],['制图室',5,-6],['工坊',1,-10]],
  '4F':[['塔尖静室',-6,11],['卧房',0,6],['修补间',1,0],['器具间',6,.5],['箱柜间',-1,-9]]
};
const portrait=matchMedia('(max-width:760px),(orientation:portrait)'),short=matchMedia('(max-height:610px) and (orientation:landscape)');
const pad=()=>portrait.matches&&!short.matches;
const pi=Math.PI,clamp=(x,a,b)=>Math.min(Math.max(x,a),b);
let level='1F',mode='one',markers=false,plan=false,zoom=1,panX=0,panY=0;
let yaw=0,pitch=0,renderer,items=[],generation=0,flat=false,frame=0,view,hot=[],focus=null;
let fit=null,roof=true;
const speed=$('#speed'),flipX=$('#flipX'),flipY=$('#flipY'),prefKey='trollskull-camera-v2';
function showPrefs(){
  $('#rate').textContent=(Number(speed.value)/100).toFixed(1)+'×';
}
function savePrefs(){
  showPrefs();
  try{localStorage.setItem(prefKey,JSON.stringify([Number(speed.value),flipX.checked,flipY.checked]))}catch{}
}
try{
  const prefs=JSON.parse(localStorage.getItem(prefKey));
  if(Array.isArray(prefs)&&prefs.length===3&&Number.isFinite(prefs[0])){
    speed.value=prefs[0];flipX.checked=prefs[1]===true;flipY.checked=prefs[2]===true;
  }
}catch{}
showPrefs();
speed.oninput=showPrefs;
for(const el of [speed,flipX,flipY])el.onchange=savePrefs;
$('#defaults').onclick=()=>{speed.value=100;flipX.checked=flipY.checked=false;savePrefs()};
const activated=(el,on)=>el.setAttribute('aria-pressed',String(on));
const redraw=()=>{if(!frame)frame=requestAnimationFrame(draw)};
function initial(){
  const mobile=pad();
  if(mode==='house')return [-2.51,.47];
  if(mode==='split')return [mobile?.25:.68,mobile?.32:.245];
  return [mobile?.20:.95,mobile?.94:.74];
}
function home(top=false){
  fit=null;
  plan=top;
  [yaw,pitch]=plan?[0,pi/2]:initial();
  zoom=1;panX=panY=0;focus=null;
  activated($('#top'),plan);
  redraw();
}
function resize(){
  const ratio=Math.min(devicePixelRatio||1,2,Math.sqrt(3700000/(innerWidth*innerHeight)));
  canvas.width=Math.round(innerWidth*ratio);canvas.height=Math.round(innerHeight*ratio);
  fit=null;
  if(!items.length) home(plan);
  redraw();
}
function makePins(){
  hot=[];$('#pins').replaceChildren();
  if(flat||!items.length||(!markers&&mode!=='split'))return;
  const labels=mode==='split'?items.slice().reverse().map(i=>[i.name,-6,0,i.z]):mode==='one'?rooms[level]:[];
  for(const [name,x,y,z=.68] of labels){
    const el=document.createElement('button');el.className='pin';el.textContent=name;
    el.addEventListener('click',e=>{
      e.stopPropagation();
      if(mode==='split'){select('one',name);return}
      if(focus?.name===name){home();return}
      focus={x,y,z,name};panX=panY=0;zoom=pad()?2.15:2.5;redraw();
    });
    $('#pins').append(el);hot.push({el,x,y,z,name});
  }
}
function placePins(){
  if(!hot.length)return;
  const boxes=all('#floors,.tools,.views,.heading,.utilities,#compass:not([hidden])').map(a=>a.getBoundingClientRect());
  for(const {el,x,y,z} of hot){
    const p=project(x,y,z);
    if(mode==='split')p.x=view.x-12*view.factor;
    el.style.left=p.x+'px';el.style.top=p.y+'px';el.hidden=false;
    const b=el.getBoundingClientRect();
    if(b.left<12||b.top<12||b.right>view.w-12||b.bottom>view.h-8||boxes.some(r=>r.right>b.left-5&&r.left<b.right+5&&r.bottom>b.top-9&&r.top<b.bottom+9)){
      el.hidden=true;
    }else boxes.push(b);
  }
}
function project(x,y,z){
  const {right,up,factor}=view;
  return {x:view.x+factor*(right[0]*x+right[1]*y),y:view.y-factor*(up[0]*x+up[1]*y+up[2]*z)};
}
function camera(){
  const w=innerWidth,h=innerHeight;
  const c=Math.cos(yaw),s=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
  const right=[c,s,0],up=[-s*sp,c*sp,cp],eye=[s*cp,-c*cp,sp];
  let ox=nav.getBoundingClientRect().right+20,oy=short.matches?27:48;
  let vw=w-ox-($('.tools').offsetWidth+(short.matches?24:62)),vh=h-oy-(short.matches?63:123);
  if(pad()){
    ox=13;oy=$('header').getBoundingClientRect().bottom+16;vw=w-26;vh=$('.tools').getBoundingClientRect().top-oy-10;
  }
  // 仅在进层、复位或窗口改变时取景。转动期间保留同一空间中心与倍率。
  if(!fit){
    let l=1e3,r=-1e3,b=1e3,t=-1e3;
    for(const item of items){
      const p=item.model.bounds;
      for(let j=0;j<p.length;j+=3){
        const xx=p[j]*c+p[j+1]*s,yy=-s*sp*p[j]+c*sp*p[j+1]+cp*(p[j+2]+item.z);
        l=Math.min(l,xx);r=Math.max(r,xx);b=Math.min(b,yy);t=Math.max(t,yy);
      }
    }
    if(mode==='split'){l=Math.min(l,-14);r=Math.max(r,14)}
    const centerX=(l+r)/2,centerY=(t+b)/2;
    const z=mode==='house'?1.95:.68, depth=(centerY-cp*z)/sp;
    fit={scale:Math.min(vw/(r-l),vh/(t-b))*.983,x:c*centerX-s*depth,y:s*centerX+c*depth,z};
  }
  const f=fit.scale*zoom, pivot=focus||fit;
  const cx=pivot.x*c+pivot.y*s;
  const cy=up[0]*pivot.x+up[1]*pivot.y+up[2]*pivot.z;
  const x=ox+vw*.5+panX-cx*f,y=oy+vh*.5+panY+cy*f;
  return {w,h,x,y,right,up,eye,roof,factor:f,midX:ox+vw*.5,midY:oy+vh*.5};
}
function draw(){
  frame=0;
  document.body.classList.toggle('closeup',zoom>1.17||Math.abs(panX)+Math.abs(panY)>80);
  if(flat){
    still.style.transform='translate(-50%,-50%) translate('+panX+'px,'+panY+'px) scale('+zoom+')';
    return;
  }
  if(!items.length)return;
  view=camera();
  renderer.draw(view,items);
  $('#compass svg').style.transform='rotate('+yaw+'rad)';
  placePins();
}
function sync(){
  for(const el of all('[data-level]'))activated(el,mode==='one'&&el.dataset.level===level);
  for(const el of all('[data-view]'))activated(el,el.dataset.view===mode);
  activated($('#markers'),markers&&mode==='one');
  $('#markers').disabled=flat||mode!=='one';
  $('#markers').hidden=mode==='house';
  $('#roofBtn').hidden=mode!=='house';
  activated($('#roofBtn'),mode==='house'&&roof);
  $('#roofBtn').title=roof?'收起屋顶':'显示屋顶';
  $('#top').disabled=flat||mode==='split';
  $('#compass').hidden=flat;
  $('#stage').setAttribute('aria-busy','false');
}
async function select(next,id=level){
  const seq=++generation;
  const keep=mode==='one'&&next==='one'&&items.length;
  mode=next;level=id;
  sync();
  if(flat){
    still.src=mode==='one'?level.toLowerCase()+'.webp':'all.webp';
    still.alt=mode==='one'?level+' 楼层俯视图':'庄园分层轴测图';
    home();return;
  }
  stage.setAttribute('aria-busy','true');
  const slow=setTimeout(()=>{if(seq===generation)status.textContent='正在打开庄园…'},300);
  try{
    const shown=mode==='one'?[id]:mode==='house'?[...floors,'shell']:floors;
    const models=await Promise.all(shown.map(key=>renderer.load(key)));
    if(seq!==generation)return;
    items=shown.map((name,i)=>({name,model:models[i],whole:mode==='house',shell:name==='shell',
      z:mode==='one'||name==='shell'?0:(i-2)*(mode==='split'?10.9:2.4)}));
    if(keep){zoom=1;panX=panY=0;focus=null;fit=null;redraw()}else home();
    makePins();sync();status.textContent='';
  }catch(err){
    if(seq===generation)fallback(err);
  }finally{clearTimeout(slow)}
}
function fallback(err){
  console.warn('三维视图暂不可用',err);
  flat=true;canvas.hidden=true;still.hidden=false;items=[];
  $('[data-view="house"]').hidden=true;
  $('.hint span').textContent='拖动平移　·　滚轮缩放';
  status.textContent='设备暂未开启三维显示，已切换到楼层图';
  status.className='status fallback';
  setTimeout(()=>{status.textContent=''},4800);
  makePins();select(mode==='one'?'one':'split');
}
function changeZoom(f,fx,fy){
  const old=zoom;
  zoom=clamp(old*f,.56,6);
  if(view&&fx!==undefined){
    panX+=(fx-view.midX-panX)*(1-zoom/old);panY+=(fy-view.midY-panY)*(1-zoom/old);
  }
  limitPan();redraw();
}
function limitPan(){
  panX=clamp(panX,-innerWidth*zoom*.65,innerWidth*zoom*.65);
  panY=clamp(panY,-innerHeight*zoom*.65,innerHeight*zoom*.65);
}
function rotate(dx,dy){
  if(flat||!fit||(!dx&&!dy))return;
  // 将缩放或平移后正看着的位置作为新转轴，防止近看时房间甩出画面。
  if((panX||panY)&&zoom>1.01&&pitch>.27&&mode!=='split'){
    const pivot=focus||fit;
    const sx=-panX/(fit.scale*zoom),sy=panY/(fit.scale*zoom*Math.sin(pitch));
    const x=pivot.x+Math.cos(yaw)*sx-Math.sin(yaw)*sy;
    const y=pivot.y+Math.sin(yaw)*sx+Math.cos(yaw)*sy;
    if(Math.abs(x)<14&&Math.abs(y)<17){
      focus={x,y,z:pivot.z};panX=panY=0;
    }
  }
  plan=false;activated($('#top'),false);
  const gain=Number(speed.value)/100/Math.sqrt(Math.max(zoom,1));
  yaw-=dx*.0028*gain*(flipX.checked?-1:1);
  pitch=clamp(pitch+dy*.0024*gain*(flipY.checked?-1:1),.098,mode==='split'?.70:pi/2);
  redraw();
}
const pointers=new Map();
let lastTap=0,moved=0,dragPan=false;
const touches=()=>[...pointers.values()];
function pair(){
  const [a,b]=touches();
  return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)};
}
stage.addEventListener('pointerdown',e=>{
  if(e.target.closest('button'))return;
  stage.setPointerCapture(e.pointerId);stage.classList.add('held');
  if(!pointers.size){moved=0;dragPan=flat||e.button!==0||e.shiftKey}
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(pointers.size>1)moved=100;
});
stage.addEventListener('pointermove',e=>{
  const prev=pointers.get(e.pointerId);if(!prev)return;
  const old=pointers.size===2?pair():null;
  const x=e.clientX,y=e.clientY,dx=x-prev.x,dy=y-prev.y;
  moved+=Math.abs(dx)+Math.abs(dy);pointers.set(e.pointerId,{x,y});
  if(old){
    const next=pair();
    panX+=next.x-old.x;panY+=next.y-old.y;
    if(old.d>8)changeZoom(next.d/old.d,next.x,next.y);
  }else if(dragPan){
    panX+=dx;panY+=dy;limitPan();redraw();
  }else if(pointers.size===1)rotate(dx,dy);
});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(ev,e=>{
  if(!pointers.delete(e.pointerId))return;
  if(!pointers.size){
    stage.classList.remove('held');
    if(ev==='pointerup'&&moved<6){
      const now=performance.now();
      if(lastTap&&now-lastTap<300){lastTap=0;home()}else lastTap=now;
    }
  }
});
stage.addEventListener('contextmenu',e=>e.preventDefault());
stage.addEventListener('wheel',e=>{
  e.preventDefault();changeZoom(Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1),-180,180)*.00084),e.clientX,e.clientY);
},{passive:false});
for(const btn of all('[data-level]'))btn.onclick=()=>select('one',btn.dataset.level);
for(const btn of all('[data-view]'))btn.onclick=()=>select(btn.dataset.view);
$('#markers').onclick=()=>{markers=!markers;sync();makePins();redraw()};
$('#roofBtn').onclick=()=>{roof=!roof;sync();redraw()};
$('#closer').onclick=()=>changeZoom(1.18);
$('#farther').onclick=()=>changeZoom(1/1.18);
$('#resetBtn').onclick=()=>home();
$('#top').onclick=()=>home(!plan);
const help=$('dialog');
$('#helpBtn').onclick=()=>help.showModal();
$('.close').onclick=()=>help.close();
help.addEventListener('click',e=>{if(e.target===help){
  const b=help.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)help.close();
}});
$('#fullBtn').hidden=!document.fullscreenEnabled;
$('#fullBtn').onclick=async()=>{
  try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}
  catch{$('#fullBtn').hidden=true}
};
document.addEventListener('fullscreenchange',()=>{
  const el=$('#fullBtn');el.title=document.fullscreenElement?'退出全屏':'全屏';el.setAttribute('aria-label',el.title);
});
window.addEventListener('keydown',e=>{
  if(help.open||e.altKey||e.ctrlKey||e.metaKey)return;
  const commands={ArrowLeft:()=>rotate(-19,0),ArrowRight:()=>rotate(19,0),ArrowUp:()=>rotate(0,16),ArrowDown:()=>rotate(0,-16),'+':()=>changeZoom(1.2),'=':()=>changeZoom(1.2),'-':()=>changeZoom(1/1.2),' ':()=>home(),'0':()=>home()};
  if(e.key===' '&&e.target.closest('button'))return;
  if('1234'.includes(e.key)&&e.key.length===1)select('one',e.key+'F');
  if(e.key.toLowerCase()==='b')select('one','B1');
  if(Object.hasOwn(commands,e.key)){e.preventDefault();commands[e.key]()}
});
window.addEventListener('resize',resize);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fallback('显存已释放')});
resize();
function openEntry(){
  select(location.hash==='#house'&&!flat?'house':'one','1F');
}
window.addEventListener('hashchange',openEntry);
try{renderer=createRenderer(canvas);openEntry()}catch(err){fallback(err)}
