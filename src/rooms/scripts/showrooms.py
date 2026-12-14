"""T2/T3 一楼的整店陈列。替代 crafts+worn 的一楼调用，不叠加旧布局。"""
from math import cos, sin, pi, hypot, atan2
from crafts import _Kit, _horse, _forge_arch, _water
from worn import _crate, _curve, _frame
from lodgings import _Rooms


HIGHLIGHTS = {
    ('T2',1): [(3.5,10.4,2.5),(10.65,9.55,2.0),(3.1,5.9,1.8),(10.8,2.5,2.0)],
    ('T3',1): [(3.0,2.55,1.35),(9.55,2.8,1.35),(9.45,8.35,2.75),(2.45,10.75,1.70)],
}

# 供总装的 BVH 检查复用：中心线预留至少 1.04 m 宽，不穿过货架。
WALKS = {
    'T2': [(7.5,15.3),(7.5,9.5),(8.25,8.8),(8.25,5.4),(14.0,5.4)],
    'T3': [(7.0,12.3),(7.0,10.7),(5.8,10.7),(5.8,7.4),(6.6,6.0),(6.6,5.4),(13.0,5.4)],
}


def _tag(m,x,y,z,a=0):
    m.box('样品价签架',(x,y,z+.035),(.23,.14,.055),'oldwood',angle=a)
    m.box('象牙价签',(x,y,z+.073),(.20,.12,.018),'ivory',angle=a)
    # 小牌仅有抽象刻线，不擅自给战役商品设定价格。
    for j in range(3):
        m.box('价签短刻线',(x-.05+j*.047,y,z+.086),(.012,.047,.004),'timber',angle=a)


def _lowwall(m,a,b,door=None,h=1.03,mat='oak'):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    angle=atan2(dy,dx)
    spans=[(0,length)] if door is None else [(0,door[0]),(door[1],length)]
    for lo,hi in spans:
        if hi-lo<.05:continue
        x,y=a[0]+(lo+hi)/2*cos(angle),a[1]+(lo+hi)/2*sin(angle)
        m.box('库房低隔墙',(x,y,h/2),(hi-lo,.13,h),mat,angle=angle)
        m.box('隔墙压顶',(x,y,h+.04),(hi-lo+.03,.19,.08),'beamlight',angle=angle)
    if door:
        for t in door:
            m.box('库房门柱',(a[0]+t*cos(angle),a[1]+t*sin(angle),1.12),(.12,.12,2.24),'timber')
        t=sum(door)/2
        m.box('库房门楣',(a[0]+t*cos(angle),a[1]+t*sin(angle),2.20),
              (door[1]-door[0]+.17,.15,.12),'timber',angle=angle)


def _shelf(m,x,y,w=2.5,d=.65,h=2.15,a=0):
    for sx in (-1,1):
        for sy in (-1,1):
            dx,dy=sx*(w/2-.06),sy*(d/2-.05)
            m.box('货架立柱',(x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),h/2),
                  (.10,.10,h),'timber',angle=a)
    levels=(.16,.78,1.40,2.02) if h>2 else (.16,.79,1.42)
    for z in levels:
        m.box('厚货架板',(x,y,z),(w,d,.075),'beamlight',angle=a)
    return levels


def _chest(m,x,y,z=0,w=.75,d=.48,h=.40,mat='oak',a=0,open_lid=False):
    m.box('精制箱盒',(x,y,z+h/2),(w,d,h),mat,angle=a)
    for side in (-1,1):
        dx=side*w*.31
        m.box('箱盒铜带',(x+dx*cos(a),y+dx*sin(a),z+h+.02),(.045,d+.015,.027),'bronze',angle=a)
    m.box('铜扣',(x-d*.5*sin(a),y+d*.5*cos(a),z+h*.68),(.075,.035,.12),'bronze',angle=a)
    if open_lid:
        m.box('竖起箱盖',(x+d*.5*sin(a),y-d*.5*cos(a),z+h+d*.42),
              (w,.055,d*.84),mat,angle=a)
    else:
        m.box('嵌线箱盖',(x,y,z+h+.025),(w+.025,d+.025,.055),'beamlight',angle=a)


def _panel(m,x,y,w,h,a=0,side=False):
    # 厚门样及三层雕框，侧向样板面朝西；没有复制成平整窗墙。
    m.box('雕花门样',(x,y,h/2+.08),(.12,w,h) if side else (w,.12,h),'chestnut',angle=a)
    if side:
        for edge in (-1,1):
            m.box('门样框',(x-.08,y+edge*w*.42,h/2+.08),(.08,.09,h-.14),'beamlight')
        for z in (.25,h*.5,h-.10):
            m.box('门样横框',(x-.08,y,z),(.08,w-.10,.09),'beamlight')
        for j in range(12):
            yy=y+(j-5.5)*w/14
            m.beam('门样回旋木纹',(x-.105,yy,h*.67),
                   (x-.105,yy+.07,h*.67+.20*sin(j*.7)),.025,'oak')
    else:
        for edge in (-1,1):
            m.box('门样框',(x+edge*w*.42,y+.08,h/2+.08),(.09,.08,h-.14),'beamlight')
        for z in (.24,h*.53,h-.1):
            m.box('门样横框',(x,y+.08,z),(w-.10,.08,.09),'beamlight')


def _carpenter(k):
    m=k.m
    k.group('木匠前店·精雕主件与成套家具')
    podium=[(2.25,9.65),(4.55,9.48),(4.92,10.28),(4.56,11.17),(2.48,11.26),(2.07,10.52)]
    m.prism('雕马展示座',podium,.02,.61,'chestnut')
    m.prism('展示座镶边',podium,.61,.67,'beamlight')
    _horse(m,3.51,10.30,.67,2.22,'beamlight')
    _horse(m,2.56,10.65,.67,.60,'ivory')
    _tag(m,4.30,10.96,.67,-.10)
    k.table(3.14,13.61,2.55,1.13,.83,a=-.08)
    for x,y,a in ((2.20,12.39,-.04),(4.02,12.39,.03),(2.16,14.80,pi+.05),(4.03,14.80,pi-.08)):
        k.chair(x,y,a=a)
    k.cabinet(1.09,11.91,1.24,.61,2.08,a=.03)
    k.cabinet(5.24,14.64,1.26,.61,1.46,a=-.07)
    _chest(m,1.27,14.76,w=.85,d=.56,h=.58,mat='chestnut')
    for j,(x,y,z) in enumerate(((2.56,13.58,.89),(3.22,13.58,.89),(3.91,13.58,.89))):
        _chest(m,x,y,z,w=.46,d=.33,h=.24,mat=('oak','chestnut','paint')[j],a=.06*j,open_lid=j==1)
    _tag(m,3.92,14.03,.89)

    k.group('木匠前店·箱盒与雕样多层岛台')
    shape=[(9.25,8.00),(11.88,7.71),(12.29,8.43),(12.02,10.94),(9.37,11.18),(9.12,10.25)]
    m.prism('多层货岛底座',shape,.04,.66,'oldwood')
    m.prism('货岛厚木面',shape,.66,.75,'oak')
    m.box('岛台二层',(10.74,8.47,1.02),(2.31,.76,.54),'chestnut')
    m.box('岛台三层',(10.86,8.20,1.37),(1.48,.40,.15),'beamlight')
    for j,(x,y,z,w,d,h) in enumerate(((9.70,10.45,.75,.70,.47,.41),(10.62,10.23,.75,.85,.52,.43),
           (11.55,10.40,.75,.63,.44,.36),(9.82,9.33,.75,.62,.48,.40),
           (11.55,9.31,.75,.70,.46,.37),(10.0,8.46,1.29,.52,.39,.28),
           (10.77,8.46,1.29,.58,.39,.28),(11.55,8.46,1.29,.48,.37,.27),
           (10.45,8.19,1.445,.49,.34,.28),(11.12,8.19,1.445,.45,.33,.25))):
        _chest(m,x,y,z,w,d,h,('oak','chestnut','paint','beamlight')[j%4],a=.03*(j%3-1),open_lid=j in (1,5,9))
    for x,y,z in ((9.65,10.88,.80),(11.56,10.94,.80),(10.2,8.80,1.34)):
        _tag(m,x,y,z,-.05)
    for j,(x,y,z,s) in enumerate(((9.75,9.23,1.25,.38),(11.54,9.25,1.21,.41))):
        _horse(m,x,y,z,s,'ivory' if j else 'oak')
    for j in range(4):
        _panel(m,14.48,7.02+j*1.51,1.10,2.15+.12*(j%2),side=True)
        _tag(m,14.26,7.02+j*1.51,1.31)

    k.group('木匠前台·接待交易')
    counter=[(9.65,13.37),(13.94,13.37),(14.18,14.34),(13.85,14.74),(9.57,14.74)]
    m.prism('接待柜台',counter,.03,1.07,'chestnut')
    m.prism('接待柜台线脚',counter,1.07,1.16,'beamlight')
    k.scroll(11.72,13.89,1.19,-.05)
    _chest(m,13.12,13.93,1.165,.63,.40,.25,'oldwood')
    k.pot(10.40,13.93,1.18,.10,.16,'tilepot')
    for j in range(5):
        m.cyl('柜台样品铜钉',(11.10+.05*j,13.94,1.20),.018,.015,'bronze',n=8)

    k.group('木匠后坊·雕案与线脚')
    _lowwall(m,(.45,8.55),(6.58,8.55),door=(4.85,6.13),h=1.03)
    k.table(3.10,5.97,4.62,1.42,1.01,a=-.045,mat='beamlight')
    m.box('雕刻台钳座',(5.11,6.48,1.06),(.49,.24,.28),'chestnut')
    m.beam('台钳横木柄',(4.88,6.71,.97),(5.44,6.71,.97),.06,'oak')
    for j in range(4):
        m.box('雕案厚坯',(1.56+.67*j,5.86,1.19),(.58,.62,.24),'oak' if j%2 else 'beamlight',angle=.05*(j-1))
        _curve(m,'雕坯弧线',1.56+.67*j,5.86,1.32,.18,0,1.75*pi,'timber',False,12)
    k.stool(4.80,7.29,.58,.28)
    k.stool(1.62,7.25,.48,.29)
    for x in (5.66,7.05):
        m.box('工具样架柱',(x,1.07,1.05),(.10,.10,2.10),'timber')
    m.box('工具样架横木',(6.35,1.07,1.80),(1.65,.12,.16),'beamlight')
    for j in range(5):
        x=5.79+j*.27
        m.box('悬挂木夹',(x,1.14,1.36),(.06,.13,.83),'oak')
        m.box('木夹颚',(x+.06,1.17,1.60),(.22,.15,.12),'chestnut')
    for j in range(9):
        m.box('成捆线脚',(.83+.07*j,7.03,.15+.045*j),(.065,1.57,.06),
              'beamlight' if j%2 else 'oak',angle=.025*(j%3))
    for x,y in ((1.1,4.52),(5.13,4.85)):
        k.pot(x,y,.02,.30,.37,'rope')
        for j in range(7):k.curl(x+.13*cos(j),y+.13*sin(j),.41,1.1,j)
    for j in range(24):k.curl(k.rng.uniform(1.1,5.1),k.rng.uniform(5.1,7.7),.025,1.0,k.rng.random()*pi)

    k.group('木匠仓库·满库木料与备货')
    _lowwall(m,(.45,3.88),(5.23,3.88),door=(1.66,3.05),h=1.20)
    _lowwall(m,(9.10,4.43),(12.76,4.43),door=(1.05,2.40),h=1.10)
    _lowwall(m,(9.10,.48),(9.10,4.43),h=1.10)
    levels=_shelf(m,2.86,1.02,4.14,.76,2.25)
    for row,z in enumerate(levels):
        for j in range(5):
            m.box('库内成摞长木',(2.8+.03*j,1.03+(j-2)*.11,z+.13+.05*(j%2)),
                  (3.55+.07*(j%3),.10,.11),'oak' if (j+row)%3 else 'beamlight',angle=.008*(j%3-1))
    for j in range(7):
        m.box('库内竖木',(1.0+j*.13,2.65,1.14-.05*j),(.10,.43,2.10-.10*j),'beamlight',angle=.012*j)
    for j in range(4):
        _crate(m,4.36,2.38,.03+.38*j,.78,.64,.35,.03*(j%2))
    levels=_shelf(m,10.94,1.05,2.91,.75,2.25)
    for row,z in enumerate(levels):
        for j in range(4):
            _chest(m,9.93+j*.68,1.04,z+.05,.54,.48,.34,
                   ('crate','oak','chestnut')[(j+row)%3],a=.025*(j%2))
    for j in range(3):
        _crate(m,12.19,2.96,.04+j*.48,.74,.76,.44,.02*j)


def _lantern(m,x,y,z,h=.65,r=.22):
    n=8
    m.cyl('灯具铜足',(x,y,z+.04),r*.94,.08,'bronze',n=n)
    m.cyl('晶灯八角玻璃',(x,y,z+h*.43),r*.72,h*.64,'glass',n=n)
    for j in range(n):
        a=j*2*pi/n+pi/n
        m.beam('灯具铜棱',(x+r*.79*cos(a),y+r*.79*sin(a),z+.10),
               (x+r*.79*cos(a),y+r*.79*sin(a),z+h*.80),.025,'bronze')
    m.cyl('灯具铜冠',(x,y,z+h*.84),r,.07,'patina',n=n)
    m.mesh('晶灯尖顶',[(x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n),z+h*.87) for j in range(n)]+[(x,y,z+h*1.08)],
           [(j,(j+1)%n,n) for j in range(n)],'bronze')


def _orb(m,x,y,z,r=.57):
    m.cyl('天球仪底盘',(x,y,z+.045),r*.68,.09,'patina',n=16)
    m.cyl('天球仪立轴',(x,y,z+.28),.05,.48,'bronze',n=10)
    center=z+.78
    for plane,offset in (('xy',0),('xz',0),('yz',0),('tilt',.43)):
        for j in range(36):
            a,b=j*2*pi/36,(j+1)*2*pi/36
            def p(t):
                if plane=='xy':return x+r*cos(t),y+r*sin(t),center
                if plane=='xz':return x+r*cos(t),y,center+r*sin(t)
                if plane=='yz':return x,y+r*cos(t),center+r*sin(t)
                return x+r*cos(t),y+r*sin(t)*.65,center+r*sin(t)*.76
            m.beam('天球仪黄铜弧环',p(a),p(b),.028,'bronze' if plane!='tilt' else 'patina')
    m.cyl('天球仪球心',(x,y,center),.12,.20,'steel',n=12)
    for j in range(10):
        a=j*2*pi/10
        m.box('天球仪刻度',(x+r*cos(a),y+r*sin(a),center),(.035,.05,.07),'trim',angle=a)


def _smith(k):
    m=k.m
    k.group('蒸汽与钢铁·水火工坊')
    m.prism('炉前局部石台',[(1.13,.78),(4.9,.78),(5.12,3.72),(4.60,4.10),(1.02,4.04)],.02,.15,'castle')
    _forge_arch(m)
    _water(k)
    _curve(m,'炉楣火轮',3.0,3.51,2.08,.20,0,2*pi,'patina',True,16)
    for j in range(8):
        a=j*2*pi/8
        m.beam('炉楣短芒',(3+.24*cos(a),3.51,2.08+.24*sin(a)),
               (3+.32*cos(a),3.51,2.08+.32*sin(a)),.03,'iron')
    k.table(1.21,5.36,2.13,.72,.87,a=pi/2,mat='oldwood')
    for j in range(3):k.pot(1.22,4.65+j*.64,.93,.16+.02*j,.21+.03*j,'iron')
    m.cyl('铁砧木墩',(4.27,5.40,.30),.43,.60,'oldwood',n=10)
    m.box('铁砧腰',(4.27,5.40,.77),(.45,.30,.40),'iron')
    m.prism('民用铁砧',[(3.64,5.20),(4.58,5.20),(4.98,5.40),(4.58,5.60),(3.64,5.60)],.94,1.10,'steel')
    k.stool(3.22,6.03,.50,.27)

    k.group('中央精品岛·黄铜天球与水晶灯')
    island=[(7.60,7.42),(10.80,7.05),(11.80,7.72),(11.80,9.40),
            (10.70,10.00),(7.60,9.92),(7.25,9.00)]
    m.prism('精品岛石底',island,.03,.51,'castle')
    m.prism('精品岛木边',island,.51,.62,'chestnut')
    m.cyl('天球仪高展座',(9.43,8.23,.88),.62,.53,'oldwood',n=10)
    _orb(m,9.43,8.23,1.145,.61)
    m.cyl('晶灯高台',(10.95,8.43,.87),.41,.50,'chestnut',n=8)
    _lantern(m,10.95,8.43,1.12,.88,.28)
    _lantern(m,8.03,8.56,.62,.74,.25)
    _lantern(m,8.56,9.39,.62,.55,.20)
    _lantern(m,11.02,9.43,.62,.55,.19)
    for x,y,z in ((7.81,9.56,.67),(10.10,9.60,.67),(11.45,9.45,.67)):
        _tag(m,x,y,z,-.10)
    for j,(x,y) in enumerate(((9.08,9.43),(9.58,9.43),(10.07,9.36))):
        m.cyl('灯台铜足',(x,y,.71),.14,.09,'bronze',n=10)
        m.cyl('灯台铜柱',(x,y,.93+.035*j),.04,.39+.07*j,'bronze',n=10)
        m.cyl('灯台烛盘',(x,y,1.16+.07*j),.12,.05,'patina',n=10)

    k.group('前台·接待账柜与铜器杂货')
    counter=[(.60,10.36),(3.70,10.21),(4.43,10.70),(4.23,11.52),(.75,11.61)]
    m.prism('接待交易柜',counter,.03,1.04,'oldwood')
    m.prism('接待交易柜台面',counter,1.04,1.13,'chestnut')
    k.scroll(2.69,10.82,1.16,-.07)
    k.book(1.78,10.86,1.16,.10,'olive')
    _chest(m,3.55,10.85,1.135,.63,.40,.25,'oldwood')
    for j in range(4):
        k.pot(1.02+j*.56,9.95,.09,.18+.025*(j%2),.30+.06*(j%3),'patina' if j%2 else 'iron')
    k.group('沿墙满架·铜壶与家用铁件')
    levels=_shelf(m,13.24,8.97,4.09,.61,2.25,a=pi/2)
    for row,z in enumerate(levels):
        for j in range(6):
            yy=7.30+j*.65
            if (row+j)%3==0:_lantern(m,13.21,yy,z+.05,.38,.13)
            else:k.pot(13.21,yy,z+.05,.14,.24+.04*(j%2),'patina' if row%2 else 'iron')
    for j in range(7):
        y=7.2+j*.62
        _curve(m,'门环样品',12.86,y,1.80,.115,0,2*pi,'iron',True,12)
    for x,y in ((12.43,11.52),(11.55,11.54)):
        k.pot(x,y,.07,.32,.42,'iron')
        _tag(m,x-.30,y+.29,.06)

    k.group('独立备货库·低墙门口与囤货')
    _lowwall(m,(.45,6.73),(4.74,6.73),h=1.10,mat='greyblock')
    _lowwall(m,(4.74,6.73),(4.74,9.59),door=(.76,2.12),h=1.10,mat='greyblock')
    _lowwall(m,(.45,9.59),(4.74,9.59),h=1.10,mat='greyblock')
    levels=_shelf(m,1.02,8.12,2.13,.65,2.10,a=pi/2)
    for row,z in enumerate(levels):
        for j in range(3):k.pot(1.02,7.45+j*.66,z+.05,.18,.23+.04*((j+row)%2),'iron')
    levels=_shelf(m,3.00,7.17,2.01,.56,1.70)
    for row,z in enumerate(levels):
        for j in range(3):
            _chest(m,2.40+j*.57,7.17,z+.05,.43,.38,.29,'crate',a=.02*j)
    for j in range(3):
        _crate(m,3.70,8.92,.04+j*.44,.78,.70,.40,.025*j)
    _crate(m,2.29,8.89,.03,.64,.58,.45,-.04)
    k.cloth(2.29,8.89,.52,.65,.48,.13,mat='canvas')
    for j in range(4):
        m.box('备货整叠铰件',(2.3+.10*j,8.86,.60+.035*j),(.30,.12,.028),'iron',angle=.07*j)


def furnish(m,code,level):
    if level!=1 or code not in ('T2','T3'):return
    part=m.part
    try:
        k=_Rooms(m,code)
        if code=='T2':_carpenter(k)
        else:_smith(k)
    finally:
        m.part=part
