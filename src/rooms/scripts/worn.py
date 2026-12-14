"""已有工艺店及寝居的使用痕迹和层叠物件，不生成地毯、灯或外墙。"""
from math import cos, sin, pi
from lodgings import _Rooms


def _crate(m,x,y,z=0,w=.72,d=.53,h=.48,a=0):
    # 木箱用边框与分板，不用实心方块填满内部。
    for side in (-1,1):
        for dx,dy in ((side*w/2,-d/2),(side*w/2,d/2)):
            m.box('箱角木柱',(x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),z+h/2),
                  (.065,.065,h),'oldwood',angle=a)
        for row in range(3):
            dy=side*d/2
            m.box('箱侧拼板',(x-dy*sin(a),y+dy*cos(a),z+.08+row*h*.29),
                  (w,.045,h*.24),'crate',angle=a)
    for j in range(5):
        dx=(j-2)*w/5
        m.box('敞箱底板',(x+dx*cos(a),y+dx*sin(a),z+.045),(w/5-.01,d,.055),'oak',angle=a)


def _bag(m,x,y,z=0,mat='oldwood',a=.1):
    m.box('旧行李',(x,y,z+.20),(.64,.43,.36),mat,angle=a)
    for dx in (-.18,.18):
        m.box('行李旧皮带',(x+dx*cos(a),y+dx*sin(a),z+.39),(.045,.44,.025),'timber',angle=a)
    m.beam('行李提手',(x-.13*cos(a),y-.13*sin(a),z+.46),
           (x+.13*cos(a),y+.13*sin(a),z+.46),.035,'beamlight')


def _boots(m,x,y,a=.1):
    for j in range(2):
        m.box('旧短靴',(x+.19*j,y+.06*j,.12),(.14,.29,.21),'oldwood',angle=a+.14*j)
        m.box('磨旧靴尖',(x+.19*j,y+.06*j+.11,.065),(.15,.18,.10),'timber',angle=a+.14*j)


def _curve(m,name,x,y,z,r,start,end,mat='iron',vertical=False,steps=16):
    for j in range(steps):
        a,b=start+(end-start)*j/steps,start+(end-start)*(j+1)/steps
        if vertical:
            p,q=(x+r*cos(a),y,z+r*sin(a)),(x+r*cos(b),y,z+r*sin(b))
        else:
            p,q=(x+r*cos(a),y+r*sin(a),z),(x+r*cos(b),y+r*sin(b),z)
        m.beam(name,p,q,.027,mat)


def _frame(m,x,y,w=1.25,h=1.6,z=.12):
    for side in (-1,1):
        m.beam('待交椅架立边',(x+side*w/2,y,z),(x+side*w/2,y,z+h),.075,'oak')
    for hh in (.12,.62,h):
        m.beam('待交架横木',(x-w/2,y,z+hh),(x+w/2,y,z+hh),.075,'beamlight')
    m.beam('后斜脚',(x,y,z+h*.88),(x,y+.54,.04),.075,'oak')


def _woodshop(k):
    m=k.m
    k.group('木坊使用·挂架与大轮廓')
    # 一眼可辨的木夹、样板、椅架都落在边侧，主通路继续留空。
    for x in (5.57,7.00):
        m.box('样板架柱',(x,1.08,1.07),(.10,.10,2.14),'timber')
    m.box('木夹横架',(6.28,1.08,1.85),(1.68,.12,.16),'beamlight')
    for j in range(5):
        x=5.72+j*.27
        m.box('悬挂长木夹',(x,1.15,1.39),(.065,.12,.79-.07*(j%3)),'oak')
        for z in (1.12,1.61):
            m.box('木夹方颚',(x+.065,1.16,z),(.22,.16,.11),'chestnut')
    _frame(m,11.9,10.53,1.13,1.31)
    _frame(m,12.38,11.50,.83,.91)
    for j in range(5):
        m.box('成捆线脚木料',(.62+j*.11,6.75,.21+j*.055),
              (.09,1.92-.11*j,.08),'beamlight' if j%2 else 'oak',angle=.03*j)
    k.table(10.65,4.73,2.12,.90,.83,a=.13,mat='oldwood')
    # 仅为待交的空柜架与小样，不串联制造工序。
    _crate(m,10.57,4.67,.90,1.30,.56,.45,.12)
    m.box('木框内散板',(10.56,4.65,.98),(1.06,.14,.08),'beamlight',angle=-.04)
    k.stool(11.40,5.67,.46,.27)
    k.group('木坊使用·刨花与零料')
    for j,(x,y) in enumerate(((1.02,5.68),(4.98,3.15))):
        k.pot(x,y,.025,.30,.36,'rope')
        for t in range(7):
            a=t*2*pi/7
            k.curl(x+.15*cos(a),y+.15*sin(a),.38+.035*(t%2),1.2,a)
    for j in range(21):
        x=1.12+k.rng.random()*3.7
        y=3.11+k.rng.random()*2.72
        k.curl(x,y,.028,.8+k.rng.random()*.75,k.rng.random()*pi)
    for j in range(7):
        m.box('案边木块',(1.73+.19*j,4.0+.035*(j%2),1.29+.05*(j%3)),
              (.24,.18,.10),'beamlight',angle=.05*j)
    _crate(m,1.05,7.72,0,.66,.55,.45,-.11)
    for j in range(4):
        m.box('敞箱余木',(1.02+.07*j,7.7,.33+.08*j),(.30,.16,.13),'oak',angle=.17*j)
    k.group('木坊使用·打包与茶歇')
    _crate(m,13.17,12.11,0,.74,.61,.61,.08)
    k.cloth(13.15,12.11,.67,.72,.56,.20,mat='canvas')
    _bag(m,10.30,14.49,.08,'crate',-.10)
    k.pot(8.95,2.28,1.02,.10,.14,'tilepot')
    m.cyl('茶歇木托盘',(9.98,2.30,1.04),.23,.045,'oak',n=12)
    for j in range(2):
        m.cyl('用过的茶杯',(9.89+j*.20,2.31,1.12),.065,.12,'tilepot',n=10)
    k.cloth(2.21,4.54,1.075,.63,.38,.20,mat='linen')


def _metalshop(k):
    m=k.m
    k.group('金工使用·水火纹与生活器物')
    # 纹样是实体金属线，仍贴在既有拱炉与池边，不另建灯光。
    _curve(m,'炉楣火轮',3.0,3.50,2.08,.19,0,2*pi,'patina',True,14)
    for j in range(8):
        a=j*2*pi/8
        m.beam('火轮短芒',(3+.23*cos(a),3.50,2.08+.23*sin(a)),
               (3+.32*cos(a),3.50,2.08+.32*sin(a)),.033,'iron')
    _curve(m,'池边卷波',10.2,4.03,.67,.17,0,1.7*pi,'patina',True,14)
    _curve(m,'池边卷波',10.56,4.03,.67,.14,.2,1.8*pi,'patina',True,14)
    k.stool(7.0,3.25,.44,.29)
    _crate(m,11.47,5.23,0,.63,.63,.51,.09)
    k.linen(11.47,5.23,.57,'linen',.17)
    k.pot(8.05,1.18,.07,.24,.30,'patina')
    k.pot(9.08,1.14,.07,.17,.37,'tilepot')
    k.group('金工使用·待交民用铁件')
    # 独立小栏与卷曲支架，不出现武器与工艺流程装置。
    for x in (9.17,11.11):
        m.box('栏样托座',(x,6.34,.17),(.40,.49,.31),'oldwood')
        m.beam('栏样立边',(x,6.34,.28),(x,6.34,1.53),.065,'iron')
    m.beam('栏样上横杆',(9.17,6.34,1.47),(11.11,6.34,1.47),.055,'iron')
    m.beam('栏样下横杆',(9.17,6.34,.46),(11.11,6.34,.46),.055,'iron')
    for j in range(3):
        x=9.50+j*.49
        _curve(m,'栏样卷花',x,6.34,.92,.21,-.2,1.70*pi,'iron',True,14)
        m.beam('栏样细杆',(x,6.34,.47),(x,6.34,1.46),.025,'iron')
    k.pot(12.51,11.63,.10,.33,.41,'iron')
    _curve(m,'锅具木提梁',12.51,11.63,.49,.30,0,pi,'oldwood',True,12)
    _crate(m,1.17,7.09,0,.58,.61,.39,-.13)
    k.cloth(1.20,7.10,.46,.52,.43,-.21,mat='canvas')
    k.group('金工使用·零件与日常痕迹')
    for j in range(4):
        m.box('整叠家用铰片',(10.07,10.40,.96+.035*j),(.30,.11,.028),'iron',angle=.14*(j%2))
        m.cyl('铰片扣耳',(10.17,10.40,1.00+.035*j),.035,.05,'iron',n=8)
    k.book(2.53,9.85,1.11,.10,'oldwood')
    k.book(2.56,9.86,1.20,-.07,'olive')
    k.cloth(3.95,9.78,1.12,.55,.34,-.19,mat='linen')
    for j in range(11):
        x=1.72+k.rng.random()*2.77
        y=4.13+k.rng.random()*.47
        m.cyl('炉边零落小炭',(x,y,.025),.025+k.rng.random()*.025,.04,'ash',n=5)
    k.pot(1.30,6.54,.92,.09,.16,'tilepot')
    k.scroll(1.25,5.92,.93,pi/2+.12)


def _upperwood(k):
    m=k.m
    k.group('木匠寝居·画架与收藏')
    _frame(m,6.92,1.94,1.28,1.78,.14)
    m.box('新画样板',(6.92,1.91,1.13),(1.10,.055,1.30),'beamlight')
    for j in range(6):
        x=6.52+j*.15
        m.beam('雕样浅枝纹',(x,1.87,.81),(x+.19,1.87,1.16+.09*sin(j)),.035,'oak')
    _crate(m,12.36,2.08,0,.62,.55,.49,-.05)
    for j in range(4):
        m.box('箱里卷稿',(12.17+.11*j,2.08,.61),(.07,.28,.43),'canvas',angle=.09*j)
    k.cloth(3.62,3.34,1.26,.80,.45,.18,mat='canvas')
    k.group('木匠寝居·床脚与茶饭')
    _bag(m,4.49,14.41,.04,'crate',-.14)
    _boots(m,3.74,12.89,.13)
    k.linen(1.37,14.70,2.045,'linen',.11)
    k.pot(13.85,11.61,.06,.25,.40,'tilepot')
    _crate(m,8.47,14.47,0,.74,.56,.45,.17)
    k.book(8.48,14.47,.49,.19,'sea')
    k.book(8.45,14.47,.58,-.12,'claret')
    k.cloth(12.89,8.98,.76,.73,.55,-.13,mat='linen')
    m.cyl('饭桌木盘',(10.10,11.78,.89),.20,.045,'oak',n=12)
    for j in range(3):
        m.cyl('盘内坚果',(10.03+.08*j,11.78,.94),.045,.05,'honey',n=8)


def _uppermetal(k):
    m=k.m
    k.group('水火寝居·日常收纳')
    _bag(m,5.12,4.94,.03,'oldwood',.12)
    _boots(m,1.24,4.72,.18)
    _boots(m,4.25,4.93,-.18)
    k.cloth(5.10,4.95,.45,.60,.37,.22,mat='redfabric')
    _crate(m,11.48,3.58,0,.54,.57,.43,.10)
    k.linen(11.48,3.58,.49,'linen',-.08)
    k.group('水火寝居·共享生活小物')
    k.pot(2.88,10.49,.89,.10,.23,'tilepot')
    k.book(7.54,9.02,.90,.16,'sea')
    k.scroll(6.93,9.11,.88,-.10)
    k.cloth(11.68,10.43,.76,.56,.69,-.20,mat='canvas')
    _crate(m,4.23,11.82,0,.71,.58,.53,-.08)
    k.linen(4.23,11.82,.59,'tealfabric',.08)
    k.pot(10.57,11.78,.56,.10,.14,'patina')
    for j in range(3):
        m.cyl('用过的木碟',(2.49,12.06,1.403+.035*j),.18,.027,'oak',n=12)
    _curve(m,'共居杯托',11.58,6.95,.80,.12,0,2*pi,'patina',False,12)


def _inn(k):
    m=k.m
    k.group('客房使用·错落行李与鞋')
    for x,y,a in ((1.47,4.73,.10),(1.45,10.95,-.13),(11.37,3.73,.04)):
        _bag(m,x,y,.03,'crate',a)
    _boots(m,3.13,3.94,.11)
    _boots(m,3.16,10.12,-.20)
    _boots(m,9.22,3.78,.24)
    k.linen(1.35,.92,1.75,'linen',.09)
    k.linen(1.35,6.66,1.75,'linen',-.12)
    k.book(3.97,9.91,.91,.16,'sea')
    k.scroll(3.91,3.73,.88,-.17)
    k.group('浴间使用·洗涤与床品')
    k.pot(9.35,10.82,.04,.30,.46,'rope')
    for j in range(3):
        k.cloth(9.35+.04*j,10.82,.49+.05*j,.43,.37,.13*j,mat='canvas')
    for x in (12.91,13.52):
        m.box('浴巾架立柱',(x,7.38,.76),(.07,.07,1.52),'oldwood')
    m.beam('浴巾架横杆',(12.91,7.38,1.43),(13.52,7.38,1.43),.065,'oldwood')
    m.box('搭下的浴巾',(13.19,7.41,1.09),(.45,.045,.70),'linen')
    m.box('叠下的浴巾角',(13.31,7.43,.74),(.22,.06,.11),'canvas',angle=.06)
    k.pot(10.83,10.91,.08,.14,.22,'tilepot')
    k.cloth(10.48,10.90,.80,.53,.39,.18,mat='linen')
    m.cyl('浴间皂盒',(12.69,6.82,.93),.10,.075,'oak',n=10)
    m.box('用过的皂角',(12.69,6.82,.99),(.12,.07,.04),'honey',angle=.18)


def enrich(m,code,level):
    """叠加细节，保留全部外墙、地板、楼梯和既有家具。"""
    dispatch={('T2',1):_woodshop,('T2',2):_upperwood,
              ('T3',1):_metalshop,('T3',2):_uppermetal,('A1',2):_inn}
    fn=dispatch.get((code,level))
    if fn is None:return
    previous=m.part
    try:
        fn(_Rooms(m,code))
    finally:
        m.part=previous
