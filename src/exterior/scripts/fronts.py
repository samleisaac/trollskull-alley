"""将白模的墙段和开口装配成北区外立面；保留每个独立楼组的父级。"""
import random,math
from math import pi,sin,cos,hypot,atan2
from blocks import Builder,mid,rect
from functools import lru_cache
import bpy

# 石灰粉刷、屋顶、构架、窗扇、立面语汇
SHOPS={
 'T1':('warm','mainroof','timber','paint',1),
 'T2':('ochre','brownroof','chestnut','olive',2),
 'T3':('greyblock','smoke','oldwood','iron',0),
 'T4':('chalk','searoof','paint','pine',3),
 'T5':('grey','night','oldwood','claret',0),
 'T6':('bone','night','chestnut','sea',1),
 'A1':('salmon','redroof','timber','claret',2),
 'A2':('linen','searoof','chestnut','sea',3)}
@lru_cache(None)
def style(code):
    if code in SHOPS:return SHOPS[code]
    i=int(code[1:]);r=random.Random(code+'1492')
    s=0 if code in ('N01','N08','N11','E04','S12') else (i+ord(code[0]))%4
    plaster=r.choice(('chalk','white','bone','ivory','sand','grey','ochre','linen','adobe','salmon'))
    return (plaster,
            r.choice(('roof','smoke','brownroof','redroof','searoof','slate','steel','clay','barkroof','port')),
            r.choice(('timber','chestnut','oldwood')),r.choice(('pine','sea','olive','claret','paint')),s)
def old(m):return m.anchor and not getattr(m,'extra',False) and m.part!='脊檐细部'
def codeof(m):return m.col.name.split('　')[0]
def pick(m,name,mat,vs):
    if not old(m):
        if m.col.name.startswith('01'):
            return {'沿':'bronze','格栅':'iron','井圈':'band','街沿':'step','压顶':'mortar','院墙':'castle'}.get(name,mat)
        return mat
    code=codeof(m);wall,roof,wood,sh,mode=style(code)
    if name in ('玻璃体','细框','拱肋','长脊'):return 'glassgreen' if mat=='glass' else 'patina'
    if name=='水面':return 'water'
    if name in ('披檐','雨篷'):return {'T2':'sage','A2':'tealfabric','T6':'sea'}.get(code,'redfabric')
    if name in ('雕件上端','八尺雕件','待用木料'):return 'beamlight'
    if name in ('烟管帽','烟囱帽','双烟管','烟道口','腰圈'):return 'tilepot' if '管' in name else 'mortar'
    if name in ('门框','垂柱','小窗','老虎窗洞','栏杆'):return wood
    if name in ('退台屋面','挑窗顶','后翼挑窗顶','平台','前露台','观景台'):return 'roofedge'
    if name in ('檐线','檐部','环','檐板','檐','层间线','檐边','过梁','护栏','烟道箍','塔厅腰线','塔楼腰线','柱廊顶梁','柱','观景柱','廊柱','托木'):return wood
    if name in ('尖顶','屋脊','塔尖风旗','塔尖细轴','塔尖檐口','塔尖','尖角'):return 'bronze'
    if name in ('楼角窗塔','塔体','六角窗楼','八角楼'):return wall
    if name in ('拱窗','深窗','开间','横廊小窗','拱腹'):return 'window2'
    if name in ('庭院西墙','庭院南墙','石基','炉座','工坊副屋','底层','矮勒脚'):return 'castle' if mode!=2 else 'oldbrick'
    if mat in ('roof','slate','mainroof'):
        return roof if mat!='slate' else ('night' if mode==0 else 'slate')
    if mat=='wall':
        if mode==0 and name not in ('山墙','阁楼','耳房','三楼研究层'):
            return 'creamblock' if code.startswith('N') else 'block'
        return wall
    if mat=='edge':return 'mortar' if mode==0 else wood
    if mat=='stone' and name in ('正面','立面','石台','柱础','拱沿'):return 'mortar' if mode==0 else wood
    if mat=='leaf':return 'leafb'
    if mat=='door' and name=='干':return 'bark'
    return mat

def trim_wall(m,poly,lo,hi):
    code=codeof(m);wall,roof,beam,sh,mode=style(code)
    rng=random.Random(code+str(poly)+str(lo))
    hh=hi-lo;unit=m.unit
    n=max(1,round(hh*unit/3.5))
    zstep=hh/n
    for j,(p,q) in enumerate(zip(poly,poly[1:]+poly[:1])):
        dx,dy=q[0]-p[0],q[1]-p[1];length=hypot(dx,dy)
        if length*unit<1.5:continue
        a=atan2(dy,dx);w=.173/unit
        def at(t,z,e=.081):
            return (p[0]+cos(a)*t+sin(a)*e/unit,p[1]+sin(a)*t-cos(a)*e/unit,z)
        def strip(t,z,wd,h,material,e=.08,d=.16):
            m.box('壁面细部',at(t,z,e),(wd,d/unit,h),material,a)
        if length*unit>=3.9 and hi-lo>1.15 and min(p[0],p[1],q[0],q[1])>.3:
            # 墙脚和梁下断续掉灰，沿原墙面露出不连续砌块；立面靠近窗口时由窗框自然遮住。
            for k in range(1+int(length*unit//9)):
                midx=rng.uniform(.14,.86)*length
                midz=lo+(.98 if lo*unit<1.3 else .55)/unit
                if k%2:midz=hi-.58/unit
                nrow=rng.choice([2,3,4])
                for row in range(nrow):
                    start=midx+rng.uniform(-.22,.15)/unit
                    for ix in range(rng.choice([1,2,3])):
                        w1=rng.uniform(.262,.548)/unit
                        t=start+ix*.39/unit
                        if t>length-.33/unit:continue
                        zz=midz+(row-(nrow-1)*.5)*.176/unit
                        seg=[(-.52,-.37),(-.33,-.5),(.43,-.44),(.51,.13),(.29,.49),(-.44,.41)]
                        vs=[at(t+w1*i,zz+.18*b/unit,ext) for ext in (-.014,.019) for i,b in seg]
                        m.mesh('剥落的墙灰',vs,[tuple(range(6)),tuple(range(11,5,-1))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],rng.choice(['oldbrick','stone','castle','block']))
        if lo*unit<1.2:
            strip(.5*length,lo+.33/unit,length+.08/unit,.67/unit,'greyblock' if mode==0 else 'castle',.051,.179)
            strip(.5*length,lo+.672/unit,length+.14/unit,.13/unit,'mortar',.115,.184)
        if mode==0 and code!='T1':
            for t in (0,length):
                for k in range(int(hh*unit/.61)):
                    strip(t,lo+(.31+.61*k)/unit,(.46+.19*(k%2))/unit,.58/unit,'mortar' if k%3 else 'stone',.09,.224)
            strip(length*.5,hi-.26/unit,length+.08/unit,.225/unit,'mortar',.12,.3)
            continue
        for k in range(n+1):
            z=lo+zstep*k
            strip(length*.5,z-.12/unit if k else z+.12/unit,length+.1/unit,.232/unit,beam,.094,.213)
            if k:
                strip(length*.5,z-.286/unit,length+.125/unit,.081/unit,'beamlight',.125,.155)
        # 错开窗区的短叉手连接顶梁，底层开间保留门洞。
        count=max(1,round(length*unit/(3.28 if code in SHOPS else 3.6)))
        for t in (0,length):
            strip(t,(hi+lo)/2,.248/unit,hh,beam,.096,.223)
        for k in range(n):
            top=lo+zstep*(k+1)
            for t,sg in ((0,1),(length,-1)):
                if length*unit>2.32:m.beam('叉手',at(t,top-.94/unit,.156),at(t+sg*.89/unit,top-.17/unit,.156),.14/unit,beam)
        if code=='T1':continue
        # 立柱在墙面略内，避免盖住前凸的窗和店招。
        if mode!=3 and count>1:
            for k in range(1,count):
                t=k*length/count
                strip(t,(lo+hi)/2,.132/unit,hh,beam,.036,.104)
                if mode==2 and k%2:
                    for s in (-1,1):
                        m.beam('斜撑',at(t,hi-.95/unit,.083),at(t+s*.74/unit,hi-.18/unit,.083),.113/unit,beam)
def opening(m,name,loc,size,angle,mat):
    x,y,z=loc;w,d,h=size;r=m.unit
    if name=='拱窗' and d>w:w,d=d,w;angle+=pi/2
    if name=='书廊拱窗':angle=pi
    if name=='开间' and y<.24:return 'window'
    code=codeof(m);wall,roof,wood,sh,mode=style(code)
    k1,k2=cos(angle),sin(angle)
    def at(t,q,v):return (x+k1*t+k2*q,y+k2*t-k1*q,z+v)
    def bar(t,q,v,wd,th,ht,key):m.box('窗饰',at(t,q,v),(wd,th,ht),key,angle)
    f=d*.5+.025/r
    door=name in ('入口','关门','庭院侧门','宽车厩门') or mat=='shadow' and (z-h*.5)*r<.56 and h*r>2.0
    rng=random.Random(round(x*109+y*235+z*483))
    if door:
        for s in (-1,1):bar(s*w*.55,f,0,.158/r,.196/r,h+.22/r,wood)
        bar(0,f,h/2,w+.51/r,.273/r,.235/r,wood)
        for pos in (-.31,.26):
            bar(-.08*w,f+.021/r,h*pos,w*.775,.065/r,.086/r,'band')
        bar(w*.321,f+.068/r,-h*.078,.109/r,.097/r,.187/r,'gold')
        if w*r>1.54:bar(0,f,0,.048/r,.069/r,h,'iron')
        return 'oak' if mode!=3 else sh
    if w*r<.38 or h*r<.49:return 'window'
    lit=rng.random()<(.53 if code in ('A1','T1','T6','T3') else .24 if not code.startswith('F') else .17)
    key=rng.choice(('amber','fire','yellow')) if lit else rng.choice(('window','glass','window2'))
    if code=='T4' and not lit:key='seafoam'
    if code=='T5' and z>3:key='window2'
    for s in (-1,1):
        bar(s*w*.518,f,0,.121/r,.171/r,h+.167/r,wood)
        bar(0,f,s*h*.511,w+.254/r,.185/r,.117/r,wood)
    bar(0,f+.043/r,-h*.536,w+.356/r,.359/r,.142/r,'mortar' if mode==0 else 'beamlight')
    if w*r>.91:bar(0,f+.02/r,0,.069/r,.104/r,h,wood)
    if h*r>1.22:
        bar(0,f+.024/r,h*.203,w,.128/r,.084/r,wood)
    if w*r>1.81:
        for s in (-1,1):bar(s*w*.26,f+.023/r,0,.067/r,.114/r,h,wood)
    if (mode!=0 or code=='T1') and .95<w*r<1.74 and rng.random()<(.83 if code=='T1' else .58):
        for s in [-1,1]:
            a=.285*w
            bar(s*w*.738,f-.074/r,0,a,.11/r,h*.968,sh)
            for q in [-1,1]:bar(s*w*.738,f-.013/r,h*q*.32,a*1.08,.081/r,.084/r,'band')
    if y>.82 and z*r>3.7 and mode==3 and rng.random()<.24:
        bar(0,f+.149/r,-h*.505,w+.19/r,.359/r,.3/r,wood)
        for t in (-.34,-.17,0,.17,.34):
            bar(t*w,f+.137/r,-h*.505+.23/r,.236/r,.255/r,.24/r,'leafb')
    return key

def install():
    mesh=Builder.mesh;box=Builder.box;prism=Builder.prism;finish=Builder.finish
    def surface(self,name,vs,fs,mat):
        if name in ('酒馆招牌','招牌暗面') and self.unit!=1:return
        mesh(self,name,vs,fs,pick(self,name,mat,vs),)
    def panel(self,name,loc,size,mat,angle=0):
        if old(self) and name in ('立面','正面','窗洞','开间','入口','书廊拱窗','拱窗','关门','长橱窗','深窗','老虎窗洞','横廊小窗','宽车厩门') and mat in ('door','shadow','glass'):
            part=self.part;self.part='门窗与百叶';self.extra=True
            try:
                key=opening(self,name,loc,size,angle,mat)
                box(self,name,loc,size,key,angle)
            finally:self.extra=False;self.part=part
            return
        box(self,name,loc,size,mat,angle)
    def wall(self,name,poly,bottom_z,top_z,mat):
        prism(self,name,poly,bottom_z,top_z,mat)
        if not old(self) or mat not in ('wall','stone') or (top_z-bottom_z)*self.unit<2.81:return
        if len(poly)>10 and name not in ('一楼主体','二楼住宅','三楼研究层','内收阁楼'):return
        if min(max(q[i] for q in poly)-min(q[i] for q in poly) for i in (0,1))*self.unit<2.68:return
        part=self.part;self.part='墙脚与木架';self.extra=True
        try:trim_wall(self,poly,bottom_z,top_z)
        finally:self.extra=False;self.part=part
    def complete(self):
        code=codeof(self)
        if code in SHOPS and self.anchor:
            import shopfront
            aux=Builder(self.col);aux.part='铺面与招幌';aux.extra=True
            shopfront.dress(aux,code)
            if code=='T1':manor_trim(aux)
            for key,parts in aux.geo.items():
                key='店面 · '+key
                self.geo[key]=parts
        finish(self)
    Builder.mesh=surface;Builder.box=panel;Builder.prism=wall;Builder.finish=complete

def manor_trim(m):
    m.part='庄园 · 铜脊与观景台'
    x,y,r=100.572,35.572,1.524
    import chips
    rng=random.Random(159)
    for i,(a,b,c,d,axis,rise) in enumerate([(5.74,4.08,15.91,9.83,'x',3.25),(10.1,6.95,15.91,17.92,'y',3.25),(8.14,12.04,15.91,17.92,'x',3.16),(6.13,16,11.96,23.92,'y',3.12)]):
        corners=[(96+u*r,31+v*r) for u,v in rect(a-.22,b-.22,c+.22,d+.22)]
        slope=rise*2/((d-b if axis=='x' else c-a)+.44)
        for j in ([0,2] if axis=='x' else [1,3]):
            chips._band(m,corners[j],corners[(j+1)%4],9.6*r-.038,slope,rng,chips.EDGE_MATERIALS['mainroof'],9,.47)
    for j in range(8):
        a=pi/8+j*pi/4
        v=[(x+r*rad*cos(a),y+r*rad*sin(a),r*z) for rad,z in [(3.35,9.66),(2.96,10.08),(.38,14.18),(.07,14.69)]]
        for p,q in zip(v,v[1:]):m.beam('铜脊',p,q,.074,'bronze')
        theta=a+pi/4
        def edge(t):return (x+r*3.35*cos(t),y+r*3.35*sin(t))
        if j%3!=0:chips._band(m,edge(a),edge(theta),9.63*r-.038,1.16,rng,chips.EDGE_MATERIALS['mainroof'],5,.45)
    m.cyl('风旗铜顶',(x,y,22.47),.24,.414,'gold')
    polygon=[(0,2),(2,0),(4,0),(6,2),(6,6),(2,6),(0,4)]
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        if a[0]==b[0]==6:continue
        for i in range(1,10):
            u,v=mid(a,b,i/10)
            m.box('车木栏杆',(96+u*r,31+v*r,4.127),(.077,.077,.786),'beamlight')
    # 正门旁的悬挑窗、庭院侧挑窗及高处的多面窗。
    for xx,yy,wd,dp,ang,z in [(7.64,2.04,2.86,1.32,0,0),(10.44,2.04,2.31,1.18,0,2.4),
            (18.03,13.83,3.02,1.55,pi/2,0),(18.01,9.3,3.08,1.62,pi/2,4.8),
            (6.68,26.04,3.91,1.57,pi,2.4),(11.68,25.99,4.74,1.83,pi,4.8),(3.97,7.96,3.15,1.42,-pi/2,4.8)]:
        def pt(t,s):return (96+(xx+t*wd*cos(ang)+s*dp*sin(ang))*r,31+(yy+t*wd*sin(ang)-s*dp*cos(ang))*r)
        rim=[pt(t,s) for t,s in [(-.5,-.02),(-.41,.57),(-.225,1),(.2,1),(.43,.55),(.5,-.02)]]
        base=z*r
        for h1,h2,key in [(-.06,.09,'timber'),(.08,.53,'warm'),(.52,.66,'timber'),(.65,.73,'bronze'),(.72,1.56,'amber' if z<2.4 else 'window'),(1.56,1.71,'timber'),(1.71,2.04,'warm'),(2.04,2.12,'timber')]:
            m.prism('悬窗',rim,base+h1*r,base+h2*r,key)
        for i,p in enumerate(rim):
            m.box('竖梁',(*p,base+1.04*r),(.171,.178,2.15*r),'timber',ang)
            if i<5:m.box('铅窗中框',(*mid(p,rim[i+1]),base+1.14*r),(.091,.091,.873*r),'timber')
        m.mesh('挑窗瓦',[(*q,base+2.08*r) for q in rim]+[(*pt(0,-.025),base+2.43*r)],[(j,j+1,6) for j in range(5)],'mainroof')
        if z>0:
            for s in [-.36,.36]:m.beam('短挑梁',(*pt(s,0),base-.752),(*pt(s,.61),base-.06),.166,'timber')
