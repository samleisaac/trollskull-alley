"""北区街坊体量研究。输入坐标是自西北角向东、向南的米数，向上为正。"""
import math,random
from math import sin,cos,pi,hypot,atan2,ceil
from collections import defaultdict
import bpy,bmesh
from mathutils import Vector

W,H=180,120
PAL={
'wall':('粉灰墙体','E7E3DA'),'roof':('屋面','C0BFB9'),'edge':('檐口与石框','F3EFE6'),
'stone':('石基','C9C7BF'),'shadow':('深洞口','7E8485'),'door':('入口','979994'),
'glass':('玻璃体块','B4BDBD'),'street':('车道','AAAFAF'),'pave':('门廊与步道','D4D2CA'),
'set':('地台','BEBFB9'),'line':('切面阴缝','838A8B'),'leaf':('树冠体积','CBCFC5'),
'body':('比例人形','F8F5ED'),'back':('摄影台','313E43'),'warm':('庄园主墙','EFE7D6'),
'mainroof':('庄园屋面','C7C4BA'),'slate':('陡屋面','ADAFAD'),'chimney':('烟道','D6D3CB')}
COLORS={k:tuple(bytes.fromhex(v[1])) for k,v in PAL.items()}
MATS={}
def linear(c):
    return tuple(((i/255+.055)/1.055)**2.4 for i in c)+(1,)
def prepare():
    for k,c in COLORS.items():
        a=bpy.data.materials.new(PAL[k][0])
        a.diffuse_color=linear(c);a.roughness=.92
        a.use_nodes=True
        shader=a.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=linear(c)
        shader.inputs['Roughness'].default_value=.91
        shader.inputs['Specular IOR Level'].default_value=.16
        a['色号']=k
        MATS[k]=a
def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c
def point(p):
    return (p[0]-W/2,H/2-p[1],p[2])
def mid(p,q,t=.5):return tuple(a+(b-a)*t for a,b in zip(p,q))
def dist(p,q):return hypot(p[0]-q[0],p[1]-q[1])
def rect(x,y,a,b):return [(x,y),(a,y),(a,b),(x,b)]
def ring(x,y,r,n,ang=0):
    return [(x+r*cos(ang+i*2*pi/n),y+r*sin(ang+i*2*pi/n)) for i in range(n)]

class Builder:
    def __init__(self,col,origin=(0.,0.),unit=1.,anchor=False):
        self.col=col;self.o=origin;self.unit=unit;self.part='体块';self.anchor=anchor
        self.geo=defaultdict(lambda:[[],[],[]])
        self.axis=None
        if anchor:
            self.axis=bpy.data.objects.new(col.name+' · 整体移位',None)
            col.objects.link(self.axis)
            self.axis.empty_display_size=.5;self.axis.empty_display_type='PLAIN_AXES'
    def mesh(self,name,vs,fs,mat):
        if not vs:return
        if self.unit!=1.:
            mat={'wall':'warm','roof':'mainroof'}.get(mat,mat)
            part=next((k for k,words in [('屋顶',('屋面','烟囱','塔尖','山墙','屋脊','老虎窗','坡顶','屋顶','檐瓦','尖顶')),('门窗',('门','窗','招牌')),('柱廊',('台阶','柱','栏','井','台','梯'))] if any(w in name for w in words)), '主体')
        else:part=self.part
        vert,faces,ids=self.geo[part]
        i=len(vert)
        for x,y,z in vs:
            vert.append(point((self.o[0]+self.unit*x,self.o[1]+self.unit*y,self.unit*z)))
        for face in fs:
            faces.append(tuple(i+q for q in face));ids.append(mat)
    def prism(self,name,poly,bottom_z,top_z,mat):
        n=len(poly);assert top_z>bottom_z and n>=3,(name,poly)
        self.mesh(name,[(x,y,h) for h in (bottom_z,top_z) for x,y in poly],
            [list(range(n)),list(reversed(range(n,n*2)))]+[(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)],mat)
    def box(self,name,loc,size,mat,angle=0):
        x,y,z=loc;a,b,c=(v*.5 for v in size)
        assert min(a,b,c)>0,(name,size)
        self.prism(name,[(x+dx*cos(angle)-dy*sin(angle),y+dy*cos(angle)+dx*sin(angle)) for dx,dy in rect(-a,-b,a,b)],z-c,z+c,mat)
    def cyl(self,name,loc,radius,height,mat,n=12):
        x,y,z=loc
        self.prism(name,ring(x,y,radius,n,pi/n),z-height/2,z+height/2,mat)
    def beam(self,name,a,b,width,mat):
        u,v=Vector(a),Vector(b);d=(v-u).normalized()
        if (v-u).length<.0001:return
        r=d.cross(Vector((0,0,1) if abs(d.z)<.98 else (1,0,0))).normalized()*width/2
        s=d.cross(r)
        self.mesh(name,[tuple(p+i*r+j*s) for p in (u,v) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat)
    def finish(self):
        nums=[v for vs,_,_ in self.geo.values() for v in vs]
        if not nums:return
        center=Vector(tuple((min(v[i] for v in nums)+max(v[i] for v in nums))*.5 for i in range(2))+(0.,))
        if self.axis:self.axis.location=center
        for part,(vs,fs,ids) in self.geo.items():
            name=self.col.name+' · '+part
            me=bpy.data.meshes.new(name)
            me.from_pydata([Vector(p)-center for p in vs],[],fs)
            slots=list(dict.fromkeys(ids))
            for key in slots:me.materials.append(MATS[key])
            lookup={key:i for i,key in enumerate(slots)}
            me.polygons.foreach_set('material_index',[lookup[k] for k in ids])
            me.update()
            bm=bmesh.new();bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(me);bm.free();me.update()
            obj=bpy.data.objects.new(name,me)
            self.col.objects.link(obj)
            if self.axis:obj.parent=self.axis
            else:obj.location=center
        self.geo.clear()

def ridge(m,p,z,h,axis='y',hip=0.,mat='roof',lip=.29):
    # 山墙、四坡和半截山沿各自地块的斜边展开。
    a,b,c,d=p if axis=='y' else [p[1],p[2],p[3],p[0]]
    cx,cy=mid(mid(a,b),mid(d,c))
    sx=1+lip*2/(dist(a,b) if axis=='y' else dist(a,d))
    sy=1+lip*2/(dist(a,d) if axis=='y' else dist(a,b))
    e=[(cx+(x-cx)*sx,cy+(y-cy)*sy) for x,y in (a,b,c,d)]
    j,k=mid(e[0],e[1]),mid(e[3],e[2])
    ra,rb=mid(j,k,hip),mid(k,j,hip)
    m.prism('檐板',e,z-.18,z+.04,'edge')
    m.mesh('坡顶',[(*pt,z+.04) for pt in e]+[(*ra,z+h),(*rb,z+h)],[(0,3,2,1),(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],mat)
    if not hip:
        for i in (0,2):
            u,v=e[i],e[i+1];pk=ra if i==0 else rb
            midx,midy=mid(u,v)
            ang=atan2(v[1]-u[1],v[0]-u[0])
            nx,ny=sin(ang)*.026,-cos(ang)*.026
            vs=[(q[0]+nx*f,q[1]+ny*f,zz) for f in (0,1) for q,zz in ((u,z+.05),(v,z+.05),(pk,z+h))]
            m.mesh('山墙',vs,[(0,1,2),(3,5,4),(0,3,4,1),(0,2,5,3),(1,4,5,2)],'wall')
            for q in (u,v):m.beam('檐线',(*q,z+.05),(*pk,z+h),.146,'edge')
            if h>2.2:
                m.beam('垂柱',(midx+nx,midy+ny,z),(pk[0]+nx,pk[1]+ny,z+h),.152,'edge')
    m.beam('屋脊',(*ra,z+h),(*rb,z+h),.144,'stone')
    return ra,rb
def stack(m,x,y,low,top,a=.83,b=1.1):
    m.box('烟道',(x,y,(low+top)/2),(a,b,top-low),'chimney')
    m.box('烟道口',(x,y,top),(a+.19,b+.19,.22),'edge')
    m.box('孔',(x,y,top+.117),(a*.76,b*.76,.027),'shadow')
    m.box('腰圈',(x,y,top-.42),(a+.09,b+.09,.115),'stone')
def cone(m,x,y,z,r,h,n=8):
    p=ring(x,y,r,n,pi/n)
    m.prism('檐部',p,z-.16,z+.05,'edge')
    m.mesh('攒尖',[(*q,z) for q in p]+[(x,y,z+h)],[tuple(range(n))]+[(i,(i+1)%n,n) for i in range(n)],'slate')
    m.cyl('尖顶',(x,y,z+h+.16),.085,.64,'edge',8)

def facade(m,p,q,levels,floor,front=False,shop=False,blank=False):
    length=dist(p,q);angle=atan2(q[1]-p[1],q[0]-p[0])
    def add(t,d,z,w,b,h,mat):
        m.box('立面',(p[0]+cos(angle)*t+sin(angle)*d,p[1]+sin(angle)*t-cos(angle)*d,z),(w,b,h),mat,angle)
    count=max(2,round(length/3.12));spacing=length/count
    door=(count-1)//2 if count<=3 else (1 if count%2==0 else count//2)
    for i in range(levels):
        z=i*floor
        if i:add(length/2,.067,z,length+.08,.208,.175,'stone' if i==1 else 'edge')
        if blank:continue
        for j in range(count):
            t=(j+.5)*spacing
            if not i and front and j==door:
                add(t,.13,1.445,1.8,.32,2.73,'stone')
                add(t,.317,1.373,1.34,.09,2.53,'door')
                add(t,.374,2.78,2.1,.57,.19,'edge')
                add(t,.54,.141,2.04,1.02,.18,'stone')
                continue
            if not front and j%3==2:continue
            w=min(1.21,spacing*.41)
            if shop and i==0:w=spacing*.78
            h=1.5 if i else 1.77
            add(t,.069,z+floor*.556,w,.174,h,'glass' if shop else 'door')
            add(t,.155,z+floor*.556-h/2,w+.255,.36,.14,'edge')
            if shop or front:add(t,.088,z+floor*.556+h/2,w+.236,.25,.135,'edge')
            if w>1.55:add(t,.172,z+floor*.556,.105,.14,h,'edge')
def canopy(m,p,q,z=3.14,depth=1.92):
    length=dist(p,q);a=atan2(q[1]-p[1],q[0]-p[0])
    def pt(t,d,h):return (p[0]+t*cos(a)+d*sin(a),p[1]+t*sin(a)-d*cos(a),h)
    for t in [.28,length-.28]:
        m.box('廊柱',pt(t,depth-.21,(z-.5)/2),(.192,.192,z-.5),'stone')
        m.box('柱础',pt(t,depth-.21,.28),(.328,.328,.56),'edge')
    v=[pt(j,d,h+off) for off in [0,.146] for j,d,h in [(0,0,z),(length,0,z),(length,depth,z-.53),(0,depth,z-.53)]]
    m.mesh('雨篷',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'stone')

def dormer(m,p,q,top,midpt):
    x,y=mid(p,q,midpt)
    a=atan2(q[1]-p[1],q[0]-p[0])
    def at(t,d):return (x+t*cos(a)-d*sin(a),y+t*sin(a)+d*cos(a))
    f=[at(-.89,1.26),at(.89,1.26),at(.89,3.6),at(-.89,3.6)]
    m.prism('老虎窗',f,top+.27,top+2.09,'wall')
    m.box('小窗',(*at(0,1.205),top+1.51),(.846,.186,.93),'door',a)
    # 前窗短脊
    u,v=at(0,1.01),at(0,3.84)
    m.mesh('窗檐',[(*at(t,d),top+2.06) for t,d in ((-1.09,1.01),(1.09,1.01),(1.09,3.84),(-1.09,3.84))]+[(*u,top+2.92),(*v,top+2.92)],[(0,3,2,1),(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],'roof')
