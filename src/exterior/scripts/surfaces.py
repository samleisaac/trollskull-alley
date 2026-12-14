"""米制 UV、无缝瓦石纹理及北区街道的磨损与积垢。Blender 和离线查看器读取相同的图层。"""
from pathlib import Path
import sys,struct,zlib,math,random
import bpy, numpy as np
from mathutils import Vector
from blocks import MATS,COLORS,linear

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'textures'
DIR.mkdir(exist_ok=True)
NAMES=['石灰抹面','橡木','蓝灰鳞瓦','板岩砌块','街面卵石','退台瓦','旧铜','斧砍木门','玻璃','枝叶','平陶瓦','街巷磨损']
maps={}
def png(name,arr):
    def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
    h,w,_=arr.shape
    rgba=np.clip(arr[::-1]*255,0,255).astype('uint8')
    buf=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))
    buf+=chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in rgba),5))+chunk(b'IEND',b'')
    (DIR/(name+'.png')).write_bytes(buf)
def fields(w,h):
    rng=np.random.default_rng(7729)
    y,x=np.mgrid[:h,:w].astype(np.float32);y/=h;x/=w
    def noise(s,t=None):
        t=t or s
        tex=rng.standard_normal((t,s)).astype(np.float32)
        dx=x*s;dy=y*t;ix=dx.astype('i');iy=dy.astype('i');dx-=ix;dy-=iy
        dx=dx*dx*(3-2*dx);dy=dy*dy*(3-2*dy)
        return (tex[iy,ix]*(1-dx)+tex[iy,(ix+1)%s]*dx)*(1-dy)+(tex[(iy+1)%t,ix]*(1-dx)+tex[(iy+1)%t,(ix+1)%s]*dx)*dy
    return x,y,noise,rng
def textures():
    x,y,noise,rng=fields(512,512)
    soft=noise(4)*.44+noise(11)*.32+noise(26)*.22+noise(59)*.17
    dust=noise(153)*.48+noise(311)*.45+noise(57)*.4
    clip=lambda a:np.clip(a,0,1)
    def layer(i,v,h,b=None):
        # 红通道控制明暗，绿通道驱动凹凸，蓝通道控制表面差异。
        png(NAMES[i],np.stack([.69*v,clip(h),clip(.47+.28*soft if b is None else b)],axis=-1))
    # 用弯折分叉的细线和不规则斑块共同控制颜色、凹凸和露底。
    crack=np.zeros_like(x)
    def fissure(a,b,ang,steps,w):
        for j in range(steps):
            ang+=rng.uniform(-.6,.6)
            length=rng.uniform(2.1,8.4)
            c=a+length*math.cos(ang);d=b+length*math.sin(ang)
            ix,iy=np.meshgrid(np.arange(int(a)-12,int(a)+13),np.arange(int(b)-12,int(b)+13))
            u=ix-a;v=iy-b;t=clip((u*(c-a)+v*(d-b))/(length*length))
            strength=clip(w*(1-.72*j/steps)+.57-np.hypot(u-t*(c-a),v-t*(d-b)))
            np.maximum.at(crack,(iy%512,ix%512),strength)
            if j%6==4 and steps>11:fissure(a,b,ang+rng.choice([-1,1])*1.16,7,.52)
            a,b=c,d
    for _ in range(19):fissure(*rng.uniform(0,512,2),rng.uniform(0,math.tau),int(rng.integers(7,23)),rng.uniform(.6,1.26))
    decay=soft+.33*noise(33)+.135*dust+.15*noise(103)
    flake=clip((-decay-.72)*6.2)
    lip=clip(1-abs(decay+.71)*9)
    plaster=1+.24*soft+.105*dust-.32*flake+.26*lip-.52*crack
    layer(0,plaster,.646+.117*soft+.13*dust-.346*flake+.117*lip-.43*crack,clip(flake+crack))
    vein=noise(16,3)*.52+noise(71,4)*.4+noise(193,6)*.31
    grain=np.sin((x*90+3.1*vein+soft)*math.tau)
    layer(1,1+.33*vein+.058*grain+.13*dust-.12*flake,.53+.24*vein+.062*grain+.15*dust-.15*flake)
    for mode,cols,rows in [(2,16,19),(3,9,14),(4,15,22),(5,8,11),(7,12,1),(10,15,20)]:
        roof=mode in (2,5,10);door=mode==7
        u=x*cols+(.014 if roof or door else .047)*(soft+dust*.33)
        v=y*rows+(.012 if roof or door else .049)*(noise(12)+dust*.47)
        if not door:u+=(np.floor(v)%2)*.5
        if mode in (3,4):u+=rng.random(rows)[np.floor(v).astype(int)%rows]*.26
        du=(u%1)-.5;dv=v%1
        if mode==2:
            trim=.315*(1-np.sqrt(clip(1-(2*du)**2)))
            under=dv<trim
            u=np.where(under,u+.5,u)
            v=np.where(under,v-1,v)
            du=u%1-.5;dv=v%1+under-.315*(1-np.sqrt(clip(1-(2*du)**2)))
        seed=rng.uniform(-1,1,(rows,cols))[np.floor(v).astype(int)%rows,np.floor(u).astype(int)%cols]
        edgex=.5-abs(du)
        if roof:
            line=clip(edgex*29)*clip(dv*15)
            height=.13+line*(.77-.50*dv)+.074*dust
            color=(.46+.59*line)*(.865+.22*dv+.21*seed+.114*soft+.083*dust)
            color+=.16*clip(1-abs(dv-.092)*18)
            if mode==10:color+=.125*np.cos(du*math.tau)
        elif door:
            line=clip(edgex*22)
            height=.19+.54*line+.092*dust+.126*vein
            color=(.4+.59*line)*(1+.16*seed+.215*vein+.094*dust)
        else:
            d=.5-abs(dv-.5)
            inset=.116 if mode==4 else .077
            gap=np.sqrt(np.maximum(inset-edgex,0)**2+np.maximum(inset-d,0)**2)
            line=clip((inset-gap-.009)*15)
            height=.13+line*(.57+seed*.095)+.09*soft+.1*dust
            color=(.38+.67*line)*(1+.16*seed+.13*soft+.125*dust)
        if roof:
            # 断口集中在下沿、一侧和裂口附近，每行和每片都单独取样。
            mask=clip((.46-abs(dv)+.36*du*np.sign(seed)-.27+decay*.21)*8)*clip((-seed-.51)*8)
            chips=clip(mask+crack*.91+clip((-.88-decay)*3.4)*clip(.71-dv))
            color*=1.01-.66*chips-.09*flake
            height-=chips*.419
        else:
            chips=clip(crack*.93+.69*flake*clip(1-line+.48))
            color*=1-.54*chips
            height-=.34*chips
        layer(mode,color,height,clip(chips))
    layer(6,1+.27*soft+.085*dust,.5+.12*soft+.1*dust)
    dx=x*8+y*6;dy=x*8-y*6
    line=clip(np.minimum(.5-abs((dx%1)-.5),.5-abs((dy%1)-.5))*23)
    layer(8,(.084+.958*line**2)*(1+.23*soft),.55-.33*line+.06*dust)
    layer(9,1+.33*soft+.22*dust,.46+.23*soft+.18*dust)
    patina()
def patina():
    from streets import PADS
    u,v,noise,rng=fields(1536,1024)
    x=180*u;y=120*(1-v)
    fbm=noise(17,11)*.37+noise(38,24)*.25+noise(112,73)*.21+noise(320,192)*.17
    def field(lines,r):
        result=np.full_like(x,200.)
        for p,q in lines:
            a,b=p;c,d=q
            col=slice(max(0,int((min(a,c)-r)*1536/180)),int((max(a,c)+r)*1536/180)+1)
            row=slice(max(0,int((120-max(b,d)-r)*1024/120)),int((120-min(b,d)+r)*1024/120)+1)
            xx=x[row,col]-a;yy=y[row,col]-b
            t=np.clip((xx*(c-a)+yy*(d-b))/max(.0001,(c-a)**2+(d-b)**2),0,1)
            dd=np.sqrt((xx-t*(c-a))**2+(yy-t*(d-b))**2)
            result[row,col]=np.minimum(result[row,col],dd)
        return result
    edges=field([(p,q) for poly in PADS for p,q in zip(poly,poly[1:]+poly[:1])],4.3)
    road=[[(0,26.6),(33,24.54),(91,26.75),(124,25.38),(180,26.21)],
          [(0,102.63),(75,100.42),(129,102.92),(180,108.45)],
          [(0,63.34),(51,62),(75,63.55),(92,64.46),(101,74.21),(119,74.52),(128,69.61),(128.42,32),(127,28.1),(123,25.39)],
          [(92.72,25.6),(92.13,52.5),(94.64,66.1)],[(74.42,63.1),(74.66,101.94)]]
    tracks=field([(p,q) for poly in road for p,q in zip(poly,poly[1:])],4.8)
    dirt=np.clip(np.exp(-edges*1.26)*(.86+.48*fbm),0,1)
    wear=np.exp(-tracks*.54)*(.61-.38*fbm)
    rut=np.exp(-((tracks-.807+.075*fbm)/.132)**2)*.31
    moss=np.clip((fbm+.15)*1.8,0,1)*np.exp(-edges*.74)
    stain=np.clip(.80+fbm*.19-.47*dirt+.146*wear-rut,.23,1)
    png(NAMES[-1],np.stack([stain-.14*moss,stain+.06*moss,stain-.21*moss-.08*wear],axis=-1))

# 材质键、纹理层号、基色与米制重复长度
PALETTE={}
def series(layer,size,txt):
    for pair in txt.split():
        k,c=pair.split('=')
        PALETTE[k]=(layer,c,size)
series(0,3.64,'wall=d1bc91 warm=e4cc9f ochre=d6ac73 ivory=f1d8ac ash=484747 white=d6d0bb sage=839477 adobe=be8466 bone=bcad91 chalk=e3d9c1 sand=bb966d grey=9ba7a2 linen=dac6aa salmon=ce997c')
series(1,2.75,'timber=503328 beamlight=895431 bark=554236 chestnut=673c2a oldwood=493839 paint=235251 pine=416753 claret=783c35 sea=315065 olive=5e603e trim=b79561 edge=724832 rope=ae8758')
series(2,6.35,'roof=475970 mainroof=3e5875 slate=364558 smoke=545165 searoof=3b5b63 steel=626776 night=2c4056 peak=42626d')
series(3,5.22,'stone=837969 mortar=a69a85 block=9b9186 castle=958977 greyblock=738083 creamblock=b0a38b')
series(3,3.24,'chimney=896659 brick=9a6551 oldbrick=775346')
series(4,6.45,'street=878685')
series(3,5.07,'pave=b1a698')
series(5,4.2,'roofedge=4f6073 step=7a807b')
series(6,1.87,'gold=e4b250 bronze=b47c40 patina=49877a iron=373b3d band=5a5a51 line=4f4d46 water=3a696d')
series(7,2.68,'oak=74412a door=68412c crate=986338 shutter=346461')
series(8,2.29,'glass=557888 window=4e6576 window2=426269 amber=fdc26f fire=d8823d yellow=f1ad54 glassgreen=549886 seafoam=639d92')
series(9,2.78,'leaf=56673f leafa=455d3f leafb=647c44 leafc=809352 apple=b13528 honey=dda040')
series(10,5.63,'redroof=994e3b clay=975f47 brownroof=764839 port=753f38 tilepot=ac5a3c barkroof=72564a')
series(0,1.53,'tealfabric=317573 canvas=d0b27c redfabric=973734 violet=704368 cloth=bc944c')
series(-1,1.,'back=18243a set=3c454b lamp=ffd88a shadow=242832 body=d3c4a7 coldstar=8eacda star=d1e6ff')
def make():
    if not all((DIR/(s+'.png')).is_file() for s in NAMES):textures()
    for i,name in enumerate(NAMES):
        im=bpy.data.images.load(str(DIR/(name+'.png')))
        im.colorspace_settings.name='Non-Color'
        im.pack();maps[i]=im
    for key,(layer,c,size) in PALETTE.items():
        color=tuple(bytes.fromhex(c));COLORS[key]=color
        mat=bpy.data.materials.new('北区 · '+key)
        MATS[key]=mat;mat['色号']=key
        mat.diffuse_color=linear(color);mat.use_nodes=True
        nt=mat.node_tree
        bs=nt.nodes.get('Principled BSDF')
        def node(ty,x,y):
            n=nt.nodes.new('ShaderNode'+ty);n.location=x,y;return n
        def link(a,b):nt.links.new(a,b)
        bs.inputs['Base Color'].default_value=linear(color)
        bs.inputs['Roughness'].default_value=.79 if layer!=8 else .32
        bs.inputs['Specular IOR Level'].default_value=.18
        if layer==6:bs.inputs['Metallic'].default_value=.41
        if layer>=0:
            im=node('TexImage',-840,240);im.image=maps[layer]
            parts=node('SeparateXYZ',-505,215);link(im.outputs[0],parts.inputs[0])
            tint=node('VectorMath',-280,217);tint.operation='SCALE'
            tint.inputs[0].default_value=tuple(v*1.46 for v in linear(color)[:3])
            link(parts.outputs[0],tint.inputs['Scale'])
            shade=tint.outputs[0]
            if key in ('street','pave'):
                uv=node('UVMap',-1190,600);uv.uv_map='Wear'
                age=node('TexImage',-850,586);age.image=maps[11];age.label='车辙 · 檐下积垢 · 街沿返青'
                link(uv.outputs[0],age.inputs['Vector'])
                dark=node('VectorMath',-267,544);dark.operation='MULTIPLY'
                link(shade,dark.inputs[0]);link(age.outputs[0],dark.inputs[1]);shade=dark.outputs[0]
            link(shade,bs.inputs['Base Color'])
            if layer not in [8,9]:
                bump=node('Bump',-285,-118)
                bump.inputs['Strength'].default_value=.52
                bump.inputs['Distance'].default_value=.071 if layer in (2,3,4,5,10) else .021
                link(parts.outputs[1],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        else:shade=None
        emit={'lamp':3.4,'amber':.92,'fire':.8,'yellow':.96,'glassgreen':.08,'seafoam':.13}.get(key,0.)
        if key in ('star','coldstar'):emit=1.3 if key=='star' else .61
        if emit:
            if shade is None:bs.inputs['Emission Color'].default_value=linear(color)
            else:link(shade,bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value=emit
        mat['发光']=emit

def project(obj):
    # 每个坡面沿等高线铺瓦，门窗沿立面，水平石板在全街共用世界坐标。
    me=obj.data
    xyz=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',xyz)
    xyz=xyz.reshape((-1,3))+np.array(obj.matrix_world.translation,dtype='f')
    loops=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',loops)
    pos=xyz[loops]
    normal=np.empty(3*len(me.polygons),'f');me.polygons.foreach_get('normal',normal)
    idx=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',idx)
    count=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_total',count)
    n=np.repeat(normal.reshape(-1,3),count,axis=0)
    scale=np.repeat(np.array([PALETTE[m['色号']][2] for m in me.materials],dtype='f')[idx],count)
    planar=np.abs(n[:,2])>.986
    u=np.stack([-n[:,1],n[:,0],np.zeros(len(n),'f')],axis=1)
    u/=np.maximum(np.linalg.norm(u,axis=1)[:,None],.00001)
    v=np.cross(n,u);u[planar]=[1,0,0];v[planar]=[0,1,0]
    coords=np.stack([(u*pos).sum(axis=1),(v*pos).sum(axis=1)],axis=1)/scale[:,None]
    uv=me.uv_layers.new(name='Stone')
    uv.data.foreach_set('uv',coords.astype('f').ravel())
    if any(m['色号'] in ('street','pave') for m in me.materials):
        me.uv_layers.new(name='Wear').data.foreach_set('uv',((pos[:,:2]/[180,120])+.5).astype('f').ravel())
        me.uv_layers.active_index=0
        uv=me.uv_layers['Stone'];uv.active_render=True
    me.update()
