"""街区尺度的巨魔颅骨庄园白模；图纸格为单位，一层地面 z=0。

仅通过 build(m) 的几何适配器出图，不读取或修改原庄园工程。
保留塔楼观景柱廊、逐层退台、庭院和后院木廊，省略室内陈设。
"""

from math import atan2, cos, hypot, pi, sin


def _gable(m, name, bounds, axis, eave, rise, overhang=.22):
    x0, y0, x1, y1 = bounds
    x0, y0, x1, y1 = x0-overhang, y0-overhang, x1+overhang, y1+overhang
    if axis == 'X':
        mid = (y0+y1)/2
        points = [(x0,y0,eave),(x0,y1,eave),(x0,mid,eave+rise),
                  (x1,y0,eave),(x1,y1,eave),(x1,mid,eave+rise)]
        ridge = ((x0,mid,eave+rise+.025),(x1,mid,eave+rise+.025))
    else:
        mid = (x0+x1)/2
        points = [(x0,y0,eave),(x1,y0,eave),(mid,y0,eave+rise),
                  (x0,y1,eave),(x1,y1,eave),(mid,y1,eave+rise)]
        ridge = ((mid,y0,eave+rise+.025),(mid,y1,eave+rise+.025))
    m.mesh(name, points, [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)], 'roof')
    m.beam(name+'脊', *ridge, .10, 'edge')
    m.beam('屋檐',points[0],points[3],.18,'edge')
    m.beam('屋檐',points[1],points[4],.18,'edge')


def _face(m, p, q, z, windows=(), door=None):
    dx, dy = q[0]-p[0], q[1]-p[1]
    length, a = hypot(dx,dy), atan2(dy,dx)
    if length < .1:
        return
    def pos(t,h,offset=.045):
        return p[0]+t*cos(a)+offset*sin(a), p[1]+t*sin(a)-offset*cos(a), z+h
    for t in windows:
        if not .48<t<length-.48:
            continue
        m.box('窗洞',pos(t,1.20),(.78,.065,1.04),'shadow',angle=a)
        m.box('窗沿',pos(t,.65,.10),(.91,.18,.10),'stone',angle=a)
    if door is not None:
        m.box('门框',pos(door,.94),(1.12,.12,1.88),'edge',angle=a)
        m.box('入口',pos(door,.90,.12),(.91,.045,1.74),'door',angle=a)
        m.box('门阶',pos(door,.04,.25),(1.26,.54,.08),'stone',angle=a)


def _chain(m, points, z, width=.09, name='层间线'):
    for p,q in zip(points,points[1:]+points[:1]):
        if hypot(q[0]-p[0],q[1]-p[1])>.05:
            m.beam(name,(*p,z),(*q,z),width,'edge')


def _flat(m, bounds, z, name='退台屋面'):
    x,y,u,v = bounds
    m.box(name,((x+u)/2,(y+v)/2,z),(u-x,v-y,.14),'roof')


def _tower(m):
    low=[(0,2),(2,0),(4,0),(6,2),(6,6),(2,6),(0,4)]
    upper=[(.24,2.01),(2,.2),(4,.2),(5.76,1.98),(5.76,5.77),(2,5.77),(.24,3.94)]
    m.prism('临街塔厅',low,0,2.39,'wall')
    m.prism('塔楼书房',low,4.8,7.19,'wall')
    m.prism('塔顶静室',upper,7.2,9.52,'wall')
    m.prism('观景台',low,2.38,2.48,'stone')
    _chain(m,low,2.38,.12,'塔厅腰线')
    _chain(m,low,4.76,.14,'柱廊顶梁')
    _chain(m,low,7.16,.12,'塔楼腰线')
    for x,y in low:
        m.box('观景柱',(x,y,3.60),(.17,.17,2.34),'edge')
    for p,q in zip(low,low[1:]+low[:1]):
        # 东侧与住宅连接，不设横挡。
        if p[0]==q[0]==6:
            continue
        m.beam('观景台石栏',(*p,2.96),(*q,2.96),.12,'stone')
        mid=((p[0]+q[0])/2,(p[1]+q[1])/2,2.74)
        m.box('栏台短柱',mid,(.11,.11,.45),'stone')
        length=hypot(q[0]-p[0],q[1]-p[1])
        _face(m,p,q,0,[length/2])
        _face(m,p,q,4.8,[length/2])
    for p,q in zip(upper,upper[1:]+upper[:1]):
        if p[0]>5 and q[0]>5:
            continue
        length=hypot(q[0]-p[0],q[1]-p[1])
        _face(m,p,q,7.2,[length/2])
    # 轮廓沿用原屋顶的三段收尖，鳞瓦细节在街区尺度省略。
    stages=((3.35,9.63),(2.95,10.07),(.38,14.15),(.07,14.68))
    vertices=[]
    for r,z in stages:
        vertices.extend((3+r*cos(pi/8+j*pi/4),3+r*sin(pi/8+j*pi/4),z)
                        for j in range(8))
    faces=[tuple(range(7,-1,-1))]
    for k in range(3):
        for j in range(8):
            faces.append((k*8+j,k*8+(j+1)%8,(k+1)*8+(j+1)%8,(k+1)*8+j))
    faces.append(tuple(range(24,32)))
    m.mesh('八角塔尖',vertices,faces,'roof')
    for j in range(8):
        m.beam('塔尖檐口',vertices[j],vertices[(j+1)%8],.18,'edge')
    m.cyl('塔尖细轴',(3,3,14.99),.03,.75,'edge',n=8)
    m.mesh('塔尖风旗',[(3.03,3,15.30),(3.55,3,15.40),(3.36,3,15.20),(3.03,3,15.18)],
           [(0,1,2,3)],'edge')


def _dormer(m,x,front,width):
    base=9.6+(front-3.86)/3.095*3.25-.05
    m.box('老虎窗颊墙',(x,front+.43,base+.43),(width,.96,.86),'wall')
    m.box('老虎窗洞',(x,front-.065,base+.46),(width*.67,.055,.61),'shadow')
    _gable(m,'老虎窗顶',(x-width/2,front-.07,x+width/2,front+.96),
           'Y',base+.87,.65,.10)


def build(m):
    """m 提供 box/prism/mesh/beam/cyl；材质仅使用约定的七个字符串。"""
    lower=[(6,2),(16,2),(16,6),(18,6),(18,16),(16,16),(16,22),
           (6,22),(6,16),(8,16),(8,10),(4,10),(4,6),(6,6)]
    second=[(6,2),(16,2),(16,6),(18,6),(18,16),(16,16),(16,23),
            (17,24),(16,25),(16,26),(4,26),(4,22),(6,22),(6,16),
            (8,16),(8,10),(4,10),(4,6),(6,6)]
    third=[(12,2),(18,2),(18,16),(16,16),(16,23),(17,24),(16,25),
           (16,26),(4,26),(4,22),(6,22),(6,16),(8,16),(8,10),
           (4,10),(4,6),(6,6),(6,4),(12,4)]
    attic=[(5.76,4.08),(15.91,4.08),(15.91,17.92),(11.96,17.92),
           (11.96,22.04),(13.94,22.04),(13.94,23.92),(6.13,23.92),
           (6.13,16.02),(8.14,16.02),(8.14,12.04),(10.10,12.04),
           (10.10,9.83),(6.13,9.83),(6.13,5.77),(5.76,5.77)]
    for name,poly,bottom,top in (('一楼主体',lower,0,2.39),
                                ('二楼住宅',second,2.4,4.79),
                                ('三楼研究层',third,4.8,7.19),
                                ('内收阁楼',attic,7.2,9.52)):
        m.prism(name,poly,bottom,top,'wall')
        _chain(m,poly,top,.10)
    _tower(m)

    # 庭院开敞至天空，后院木廊从地面支承二楼，不建地下台基。
    yard=[(2,6),(4,6),(4,10),(8,10),(8,16),(2,16)]
    m.prism('庭院地面',yard,0,.035,'stone')
    m.box('庭院西墙',(2,11,.54),(.15,10,1.08),'wall')
    m.box('庭院南墙',(5,16,.54),(6,.15,1.08),'wall')
    m.box('庭院侧门',(1.91,13.90,.60),(.045,1.1,1.18),'door')
    rear=[(4,22),(16,22),(16,23),(17,24),(16,25),(16,26),(4,26)]
    m.prism('后院木廊',rear,0,.055,'stone')
    for x,y in ((4,22),(4,26),(8,26),(12,26),(16,26),(16,22)):
        m.box('后廊柱',(x,y,1.20),(.18,.18,2.4),'edge')
    _chain(m,rear,2.36,.14,'后廊通梁')

    # 立面窗洞只留能从街区辨识的暗块，省略铅格与钉饰。
    for z in (0,2.4):
        _face(m,(6,2),(16,2),z,[1.5,6.3,8.6],door=4.0 if z==0 else None)
    _face(m,(12,2),(18,2),4.8,[1.2,4.4])
    for z in (0,2.4,4.8):
        _face(m,(18,6),(18,16),z,[1.7,5.0,8.1],door=2.7 if z==0 else None)
        _face(m,(16,16),(16,22),z,[1.7,4.6])
        _face(m,(6,22),(6,16),z,[1.5,4.5])
        _face(m,(8,16),(8,10),z,[1.6,4.4])
        _face(m,(4,10),(4,6),z,[1.5])
    for z in (2.4,4.8):
        _face(m,(16,26),(4,26),z,[1.65,4.3,7.9,10.3])
        _face(m,(4,26),(4,22),z,[2.0])
    _face(m,(16,22),(6,22),0,[1.6,7.9],door=5.3)
    _face(m,(16,2),(16,6),2.4,[],door=3.45)
    for p,q in zip(attic,attic[1:]+attic[:1]):
        length=hypot(q[0]-p[0],q[1]-p[1])
        if length>2:
            _face(m,p,q,7.2,[length*.5])
    m.box('酒馆招牌',(10,1.48,2.02),(1.25,.12,.54),'edge')
    m.box('招牌暗面',(10,1.40,2.02),(1.08,.045,.40),'shadow')

    # 临街外梯只到二楼；侧门卸货台仍位于东侧原坐标。
    for j in range(10):
        height=(j+1)*.24
        m.box('临街梯',(17,2.15+(j+.5)*.30,height/2),(1.68,.30,height),'stone')
    m.box('外梯平台',(17,5.55,2.35),(1.85,.92,.13),'stone')
    m.beam('外梯扶栏',(17.84,2.15,.65),(17.84,5.20,3.05),.09,'edge')
    m.box('卸货台',(18.81,8.74,.10),(1.82,3.89,.20),'stone')
    for j in range(2):
        m.box('卸货门阶',(18.85,6.63-j*.30,.07-j*.025),
              (1.40,.31,.12-j*.045),'stone')
    m.beam('卸货栏',(19.63,6.80,.82),(19.63,10.60,.82),.085,'edge')
    for y in (6.8,10.6):
        m.box('卸货栏柱',(19.63,y,.43),(.10,.10,.86),'edge')

    # 三楼屋面退台、四楼以外的低屋面，保持旧工程的高低关系。
    m.box('前露台',(9,3,4.83),(6,2,.12),'stone')
    for p,q in (((6,2),(12,2)),((6,2),(6,4)),((12,2),(12,4))):
        m.beam('露台低栏',(*p,5.30),(*q,5.30),.13,'stone')
    for bounds in ((12,1.8,18.22,4.07),(15.91,4.06,18.22,16.18),
                   (4,5.95,6.18,10.05),(8,9.84,10.12,12.12),
                   (11.97,17.91,16.19,21.99),(3.75,21.98,6.16,26.26),
                   (6.1,23.9,16.21,26.26),(13.94,21.98,16.18,24)):
        _flat(m,bounds,7.17)
    m.prism('后翼挑窗顶',[(15.8,22.67),(17.38,24),(15.8,25.29)],7.15,7.28,'roof')

    # 与原屋顶相同的相接脊线，仅用清楚的实体坡面。
    for name,bounds,axis,rise in (
        ('前翼顶',(5.74,4.08,15.91,9.83),'X',3.25),
        ('东翼顶',(10.1,6.95,15.91,17.92),'Y',3.25),
        ('横屋顶',(8.14,12.04,15.91,17.92),'X',3.16),
        ('南翼顶',(6.13,16,11.96,23.92),'Y',3.12),
        ('东南短顶',(9.05,22.04,13.94,23.92),'X',1.25),
        ('塔楼接顶',(4.1,4.08,6.1,5.77),'X',1.25)):
        _gable(m,name,bounds,axis,9.60,rise)
    for x,y,bottom,h in ((14.63,10.82,10.92,2.48),(10.70,20.78,10.96,2.07)):
        m.box('烟囱',(x,y,bottom+h/2),(.69,.61,h),'stone')
        m.box('烟囱帽',(x,y,bottom+h+.04),(.89,.81,.15),'edge')
        for dx in (-.17,.17):
            m.cyl('双烟管',(x+dx,y,bottom+h+.24),.13,.34,'shadow',n=8)
    _dormer(m,8.15,4.96,1.08)
    _dormer(m,13.84,4.80,.98)
