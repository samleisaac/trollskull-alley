"""北街四段街坊：院落府第、连栋宅、低廊与角楼的轮廓研究。"""
from math import cos, sin, pi
from blocks import Builder, collection, rect, ridge, stack, cone, ring, facade, dist, dormer
from math import atan2
from streets import PADS


def _arched(m,x,y,z,w,h):
    # 以拱形体块约定外墙开间；此阶段不切进室内。
    r=w*.5
    points=[(-r,0),(r,0)]+[(r*cos(i*pi/10),h-r+r*sin(i*pi/10)) for i in range(11)]
    vs=[(x+a,yy,z+b) for yy in (y-.14,y+.025) for a,b in points]
    n=len(points)
    faces=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    m.mesh('拱窗',vs,faces,'shadow')
    m.box('窗台',(x,y-.11,z-.075),(w+.23,.48,.14),'edge')
    if w>1.4:m.box('中柱',(x,y-.15,z+h*.47),(.14,.117,h*.94),'stone')

def _oriel(m,x,y,z,w,h):
    q=[(x-w*.5,y+.14),(x-w*.5,y-.29),(x-w*.296,y-.94),(x+w*.296,y-.94),(x+w*.5,y-.29),(x+w*.5,y+.14)]
    m.prism('挑窗',q,z,z+h,'wall')
    m.prism('凸窗台',q,z-.22,z+.06,'stone')
    m.prism('雨檐',q,z+h,z+h+.24,'edge')
    m.mesh('小攒尖',[(*a,z+h+.23) for a in q]+[(x,y,z+h+1.28)],[(i,(i+1)%6,6) for i in range(6)]+[tuple(range(6))],'roof')
    m.box('开间',(x,y-.97,z+h*.55),(w*.494,.086,h*.61),'door')
    m.box('中挺',(x,y-1.015,z+h*.55),(.106,.095,h*.64),'edge')
    for dx in [-.221,.221]:m.beam('挑梁',(x+w*dx,y,z-1.56),(x+w*dx,y-.82,z-.196),.26,'stone')

def _wing(m, name, bounds, height, rise, axis='y', hip=0, poly=None):
    p = poly or rect(*bounds)
    m.part = '院落与翼楼'
    m.prism(name, p, .31, height, 'wall')
    m.prism('矮勒脚', p, -.15, .32, 'stone')
    m.part='墙身分段'
    floors=max(1,round(height/3.51))
    if name=='后长厅':
        for x in [105.7,108.95,112.2,115.45,124.9,128.15,131.4,134.65]:
            _arched(m,x,1.,.28,2.59,3.27)
            _arched(m,x-.43,1.,4.87,.69,3.52)
            _arched(m,x+.43,1.,4.87,.69,3.52)
        m.box('腰檐',(120.25,.92,3.9),(31.74,.5,.26),'stone')
        m.box('角檐',(120.25,.92,9.37),(31.74,.5,.24),'edge')
        for x in [107.32,113.82,126.52,133.02]:
            m.box('高扶壁',(x,.71,4.72),(.49,.81,9.48),'stone')
        stack(m,118.1,3.98,10,15.53,1.3,.83)
    elif name=='后主厅':
        _oriel(m,50.71,1.14,3.47,3.04,3.95)
        _oriel(m,60.66,1.14,3.47,3.04,3.95)
        for x in [53.51,55.81,58.11]:
            _arched(m,x,.9,1.01,1.61,5.76)
    elif name=='斜身':
        for x in [80.1,83.76,87.48]:
            _oriel(m,x,1.1+(x-78)*.028,3.99,2.92,4.06)
            _arched(m,x,1.06+(x-78)*.028,.1,1.74,2.51)
    elif name=='北厅':
        for x in [3.17,5.95,8.77,11.55,14.33,17.11,19.36]:
            _arched(m,x,.95,1.24,1.34,2.35)
            _arched(m,x,.95,5.19,1.91,3.94)
        for x in [6.27,15.89]:
            ridge(m,rect(x-1.97,.34,x+1.97,4.1),height,3.85,'y',0,lip=.16)
        m.box('北面横檐',(10.75,.8,4.37),(19.77,.55,.29),'edge')
    elif min(y for x,y in p)<4.0:
        facade(m,p[0],p[1],floors,height/floors,front=True)
    if axis=='y' and dist(p[1],p[2])>7:
        for j in (1,3):
            facade(m,p[j],p[(j+1)%4],floors,height/floors)
    elif axis=='x' and dist(p[0],p[1])>8:
        facade(m,p[2],p[3],floors,height/floors)
    if name in ('后长厅','后主厅','主厅','北厅'):
        m.part='沿坡小窗'
        for t in ((.23,.38,.64,.79) if name=='后长厅' else (.48,) if name=='北厅' else (.34,.66)):
            dormer(m,p[0],p[1],height,t)
        if name=='后长厅':
            m.prism('凸出中央门廊',rect(117.6,.48,122.88,2.8),-.14,12.23,'wall')
            ridge(m,rect(117.6,.48,122.88,4.25),12.2,4.62,'y',0,lip=.22)
            _arched(m,120.24,.48,.26,2.86,4.32)
            for x in (119.23,120.23,121.23):_arched(m,x,.48,6.08,.74,4.57)
    m.part = '错落屋面'
    ridge(m, p, height, rise, axis, hip, lip=.22)
    return p


def _gate(m, name, x0, x1, y0, y1, top, width=3.25, spring=2.35):
    """开到底面的真实拱门：拱腹贯穿进深，没有黑片代替洞口。"""
    cx = (x0+x1)/2
    radius = width/2
    profile = [(x0,0),(cx-radius,0),(cx-radius,spring)]
    profile += [(cx+radius*cos(pi-j*pi/12), spring+radius*sin(pi-j*pi/12))
                for j in range(1,13)]
    profile += [(cx+radius,0),(x1,0),(x1,top),(x0,top)]
    n = len(profile)
    vertices = [(x,y,z) for y in (y0,y1) for x,z in profile]
    faces = [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    m.part = '骑廊与门楼'
    m.mesh(name,vertices,faces,'wall')
    for y in (y0-.04,y1+.04):
        for j in range(12):
            a,b=pi-j*pi/12,pi-(j+1)*pi/12
            m.beam('拱沿',(cx+radius*cos(a),y,spring+radius*sin(a)),
                   (cx+radius*cos(b),y,spring+radius*sin(b)),.18,'stone')
    ridge(m,rect(x0,y0,x1,y1),top,1.75,'x',.08,lip=.19)


def _arcade(m,x0,x1,y0,y1,z=3.35):
    m.part='骑廊与门楼'
    m.box('骑廊檐',( (x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.26),'roof')
    for x in (x0+.35,(x0+x1)/2,x1-.35):
        m.box('石廊柱',(x,y1-.27,z/2),(.31,.31,z),'stone')
    m.beam('廊前通梁',(x0,y1-.27,z-.18),(x1,y1-.27,z-.18),.22,'edge')


def _court(m,p,height=1.35):
    m.part='内院'
    m.prism('院地',p,.008,.045,'pave')
    for a,b in zip(p,p[1:]+p[:1]):
        # 仅北/侧边短墙，南向开敞给门楼和廊道。
        if a[1]==b[1] and a[1]>sum(t[1] for t in p)/len(p):
            continue
        m.box('院墙',((a[0]+b[0])/2,(a[1]+b[1])/2,height/2),(dist(a,b),.19,height),'wall',atan2(b[1]-a[1],b[0]-a[0]))
        m.beam('院墙压顶',(*a,height),(*b,height),.24,'stone')


def _opening(m,x,y,z,w=1.6,h=2.0):
    m.part='少量深洞口'
    m.box('深窗',(x,y,z),(w,.14,h),'shadow')
    m.box('厚窗台',(x,y+.08,z-h/2-.06),(w+.24,.31,.13),'edge')


def _new(parent,name,ids,pad):
    col=collection(name,parent)
    col['初稿地块']='、'.join(ids)
    col['街坊地台']=pad+1
    col['地台边界']=str(PADS[pad])
    return Builder(col,anchor=True)


def build(groups):
    parent=groups['N']

    # 第一段：带进深院落的角楼府，与紧接的错脊联宅构成一段街墙。
    m=_new(parent,'N01　西角楼府',('N01','N02'),0)
    _wing(m,'北厅',(.95,.95,20.55,6.15),10.15,3.3,'x',.1)
    _wing(m,'高西翼',(.95,6.0,5.85,19.55),11.75,3.9,'y')
    _wing(m,'低东翼',(15.15,6.0,20.55,18.80),7.45,3.2,'y',.14)
    _court(m,rect(6.05,6.25,14.95,17.0))
    _gate(m,'南拱门楼',5.85,15.15,17.0,19.55,5.55,3.4)
    m.part='角楼天际线'
    m.cyl('八角楼',(3.72,4.05,6.85),2.60,13.7,'wall',8)
    m.cyl('楼顶收腰',(3.72,4.05,13.42),2.78,.30,'edge',8)
    cone(m,3.72,4.05,13.65,2.90,6.25)
    stack(m,18.4,3.7,10.6,14.4,.85,1.1)
    _opening(m,3.8,19.62,8.9,1.3,2.9)
    _opening(m,17.9,18.87,4.9,1.5,2.2)
    m.finish()

    m=_new(parent,'N03　折脊连栋宅',('N03',),0)
    _wing(m,'西山墙',None,7.5,3.2,'y',poly=[(23.7,3.3),(28.3,3.6),(28.4,17.6),(23.6,18.15)])
    _wing(m,'后进高宅',(28.15,1.2,32.75,17.85),10.45,3.7,'y',.1)
    _wing(m,'偏脊东宅',None,8.6,2.8,'x',.15,
          poly=[(32.75,2.2),(37.25,2.8),(37.55,16.4),(32.8,17.25)])
    m.part='外挑与入口'
    m.box('悬挑前厅',(30.5,18.07,6.4),(4.95,1.0,3.35),'wall')
    _opening(m,30.5,18.62,6.3,2.6,1.7)
    _opening(m,25.9,18.0,4.5,1.2,2.0)
    stack(m,30.65,4.4,11.0,15.1,.9,.8)
    m.finish()

    # 保留 x20.8—23.4 的进深通路；与三段地台间通路合计四条。
    m=_new(parent,'N04　双翼阶台府',('N04','N05'),1)
    _wing(m,'西长翼',(42.8,1.22,47.9,16.85),10.4,4.0,'y',.08)
    _wing(m,'后主厅',(47.7,.9,63.6,5.55),8.2,3.2,'x',.18)
    _wing(m,'东高翼',(58.65,5.3,63.6,18.85),12.15,3.6,'y')
    _court(m,rect(48.15,5.8,58.4,14.0))
    _gate(m,'双翼府门',47.9,58.65,14.0,17.45,5.9,3.6)
    m.part='高低阶台'
    m.box('阶台石栏',(61.15,18.0,10.3),(4.8,1.8,.3),'stone')
    _opening(m,61.1,18.92,8.6,2.4,2.8)
    _opening(m,45.35,16.92,6.0,1.6,3.0)
    stack(m,61.1,8.1,12.7,16.2,.95,1.25)
    m.finish()

    m=_new(parent,'N06　低廊小园宅',('N06',),1)
    _wing(m,'后矮厅',(65.35,1.1,76.35,5.3),5.7,2.15,'x',.24)
    _wing(m,'窄东舍',(72.40,5.2,76.35,17.7),8.1,3.0,'y')
    _court(m,rect(65.7,5.55,72.05,16.6),1.0)
    _arcade(m,65.7,72.4,16.7,19.2,3.4)
    m.finish()

    m=_new(parent,'N07　折角短楼宅',('N07',),1)
    _wing(m,'斜身',None,9.7,3.7,'y',.18,
          poly=[(78.05,1.05),(90.6,1.4),(91.1,17.65),(79.15,18.1)])
    _wing(m,'低前翼',(78.6,16.75,85.85,20.25),5.5,2.2,'x',.2)
    m.part='转角短楼'
    p=ring(88.45,17.05,2.15,6,pi/6)
    m.prism('六角窗楼',p,.04,10.35,'wall')
    cone(m,88.45,17.05,10.4,2.38,3.4,6)
    _opening(m,82.0,20.31,3.2,1.9,2.2)
    m.finish()

    # 第三地台：三翼深院，骑廊低于正门，屋脊互相垂直而不齐平。
    m=_new(parent,'N08　长脊门楼院',('N08','N09'),2)
    _wing(m,'后长厅',(104.4,1.0,136.1,5.6),9.75,3.6,'x',.12)
    _wing(m,'西翼',(104.4,5.4,109.65,16.5),8.1,3.0,'y',.12)
    _wing(m,'东翼',(130.5,5.4,136.1,18.3),11.65,3.5,'y',.13)
    _court(m,rect(109.9,5.85,130.1,15.3))
    _arcade(m,109.65,116.0,15.6,17.9,3.6)
    _gate(m,'高门楼',116.0,123.3,15.4,18.3,8.5,3.5,2.55)
    _arcade(m,123.3,130.5,16.0,18.3,4.0)
    _opening(m,119.6,18.37,6.6,1.8,2.3)
    _opening(m,133.4,18.37,8.7,2.5,2.8)
    stack(m,109.1,3.0,10.2,14.2,.9,1.25)
    stack(m,133.4,8.7,12.0,16.0,1.0,1.1)
    m.finish()

    # 第四地台：石砌马车院与高低不对称府第，不再增加塔。
    m=_new(parent,'N10　石廊马车院',('N10',),3)
    _wing(m,'后厅',(148.0,1.3,159.65,5.2),6.65,2.5,'x',.23)
    _wing(m,'西厢',(148.0,5.0,152.25,17.9),8.2,3.3,'y',.12)
    _wing(m,'低东厢',(156.2,5.2,160.1,18.8),5.9,2.4,'y',.15)
    _gate(m,'马车拱门',152.25,156.2,15.6,19.0,5.3,2.65,1.9)
    _court(m,rect(152.45,5.5,155.95,15.35),1.1)
    _opening(m,150.1,18.0,5.6,1.5,2.3)
    m.finish()

    m=_new(parent,'N11　双进退台府',('N11',),3)
    _wing(m,'主厅',None,10.45,3.7,'x',.19,
          poly=[(162.3,1.0),(178.9,1.35),(178.8,8.0),(162.3,7.55)])
    _wing(m,'西前翼',(162.3,7.5,167.0,18.8),8.4,3.4,'y',.1)
    _wing(m,'高东翼',(173.8,7.8,178.8,16.7),12.4,2.8,'y',.25)
    _court(m,[(167.25,8.1),(173.5,8.3),(173.5,16.5),(169.2,18.1),(167.25,16.9)],1.3)
    m.part='阶梯前台'
    for j in range(3):
        m.box('宽石阶',(170.05,17.9+.33*j,.10*(3-j)),(4.35,.35,.20*(3-j)),'stone')
    _opening(m,164.65,18.87,5.8,1.5,2.5)
    _opening(m,176.3,16.77,9.3,2.0,3.0)
    stack(m,176.1,10.6,12.8,16.15,.95,1.2)
    m.finish()
    return 8
