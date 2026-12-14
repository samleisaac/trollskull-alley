"""弯钉木匠店与蒸汽和钢铁的一楼陈设，单位为米。

仅使用 Builder 的几何接口，不创建地板、外墙、门窗、楼梯或灯。
FOCI 给总装提供灯光锚点；炉火和水纹本身使用既有发光材质。
"""
from math import atan2, cos, sin, pi, hypot
from random import Random


FOCI = {
    'T2': (('雕棋样品', (3.65, 10.55, 1.65), '#FFD29A'),
           ('木工案', (3.0, 4.25, 1.7), '#E6C399')),
    'T3': (('炉中火元素', (3.0, 2.55, .90), '#FF9D57'),
           ('水池回旋', (9.55, 2.80, .90), '#72C7D5'),
           ('民用铸件', (10.65, 10.2, 1.5), '#FFDCB0')),
}


class _Kit:
    def __init__(self,m,code):
        self.m,self.code=m,code
        self.rng=Random(code+'-craft-interior-1492')

    def group(self,name):self.m.part=name

    def table(self,x,y,w,d,h=.91,a=0,mat='oak'):
        for j in range(5):
            yy=(j-2)*d/5
            px,py=x-yy*sin(a),y+yy*cos(a)
            self.m.box('厚案拼板',(px,py,h),(w,d/5-.012,.095),mat,angle=a)
        for sx in (-1,1):
            for sy in (-1,1):
                dx,dy=sx*w*.39,sy*d*.32
                xx,yy=x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)
                self.m.box('榫接案腿',(xx,yy,(h-.07)/2),(.13,.13,h-.07),'timber',angle=a)
        self.m.beam('案下横枨',(x-w*.36*cos(a),y-w*.36*sin(a),.27),
                    (x+w*.36*cos(a),y+w*.36*sin(a),.27),.095,'beamlight')

    def stool(self,x,y,h=.49,r=.29):
        self.m.cyl('凳面',(x,y,h),r,.09,'beamlight',n=12)
        for j in range(3):
            a=j*2*pi/3
            self.m.beam('八字凳腿',(x+.17*cos(a),y+.17*sin(a),h-.03),
                        (x+.24*cos(a),y+.24*sin(a),.04),.07,'timber')

    def pot(self,x,y,z,r=.18,h=.28,mat='iron'):
        n=12
        vs=[]
        for radius,height in ((r*.78,z),(r,z+h),(r*.88,z+h),(r*.66,z+.05)):
            vs.extend((x+radius*cos(j*2*pi/n),y+radius*sin(j*2*pi/n),height) for j in range(n))
        fs=[tuple(range(3*n,4*n))]
        for j in range(n):
            q=(j+1)%n
            fs.extend(((j,q,n+q,n+j),(n+j,n+q,2*n+q,2*n+j),
                       (2*n+j,2*n+q,3*n+q,3*n+j)))
        self.m.mesh('敞口器皿',vs,fs,mat)
        for side in (-1,1):
            self.m.beam('器皿短耳',(x+side*r*.94,y,z+h*.75),
                        (x+side*r*1.25,y,z+h*.75),.055,mat)

    def cabinet(self,x,y,w=1.2,d=.55,h=1.6,a=0,unfinished=False):
        self.m.box('柜体阴缝',(x,y,h/2+.05),(w,d,h),'oldwood',angle=a)
        for side in (-1,1):
            xx,yy=x+side*w*.25*cos(a)-d*.51*sin(a),y+side*w*.25*sin(a)+d*.51*cos(a)
            self.m.box('柜门嵌板',(xx,yy,h/2+.06),(w*.47,.06,h-.12),
                       'beamlight' if unfinished else 'oak',angle=a)
        self.m.box('柜顶线脚',(x,y,h+.09),(w+.12,d+.10,.10),'beamlight',angle=a)
        if not unfinished:
            for side in (-1,1):
                xx,yy=x+side*.07*cos(a)-(d*.5+.07)*sin(a),y+side*.07*sin(a)+(d*.5+.07)*cos(a)
                self.m.cyl('铜柜扣',(xx,yy,h*.52),.035,.045,'bronze',n=8)

    def curl(self,x,y,z=.025,scale=1,a=0):
        vs=[]
        for j in range(15):
            t=j/14*1.65*pi
            r=(.035+.060*j/14)*scale
            for side in (-1,1):
                dx,dy=cos(t)*r,sin(t)*r+side*.015*scale
                vs.append((x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),
                           z+.04*scale*(1+sin(t))))
        self.m.mesh('卷曲刨花',vs,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(14)],'beamlight')

    def cloth(self,x,y,z,w=.66,d=.45,a=.1,mat='canvas'):
        self.m.box('搭放布料',(x,y,z),(w,d,.045),mat,angle=a)
        for j in range(4):
            dx=(j-1.5)*w/5
            self.m.box('布料松褶',(x+dx*cos(a),y+dx*sin(a),z+.025),
                       (.025,d*.85,.025),mat,angle=a)

    def scroll(self,x,y,z,a=.2):
        self.m.box('家具草图',(x,y,z),(.52,.38,.012),'canvas',angle=a)
        for j in range(3):
            self.m.box('草图线',(x-.06+j*.06,y,z+.012),(.015,.22,.004),'timber',angle=a+.18)

    def chair(self,x,y,a=0,unfinished=False):
        self.m.box('椅坐',(x,y,.49),(.60,.56,.10),'beamlight',angle=a)
        for sx in (-1,1):
            for sy in (-1,1):
                dx,dy=sx*.23,sy*.20
                xx,yy=x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)
                self.m.box('椅脚',(xx,yy,.25),(.075,.075,.48),'oak',angle=a)
        for side in (-1,1):
            dx,dy=side*.245,-.24
            xx,yy=x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)
            self.m.box('椅背柱',(xx,yy,.78),(.065,.065,.73),'oak',angle=a)
        if not unfinished:
            self.m.box('弧背横木',(x+.24*sin(a),y-.24*cos(a),1.08),(.60,.08,.12),'beamlight',angle=a)
            for j in (-1,0,1):
                dx,dy=j*.13,-.24
                self.m.beam('椅背细条',(x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),.60),
                            (x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),1.04),.035,'oak')


def _horse(m,x,y,z,scale=1,mat='oak'):
    m.cyl('棋子底座',(x,y,z+.05*scale),.21*scale,.10*scale,mat,n=12)
    profile=[(-.13,.10),(.12,.10),(.17,.32),(.34,.43),(.28,.52),
             (.12,.53),(.05,.71),(-.03,.69),(-.16,.51),(-.18,.27)]
    vs=[(x+dx*scale,y+side*.085*scale,z+h*scale) for side in (-1,1) for dx,h in profile]
    n=len(profile)
    fs=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
    fs += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    m.mesh('塔利精雕马棋',vs,fs,mat)
    for j in range(4):
        m.beam('马鬃细刻',(x-.16*scale,y-.09*scale,z+(.29+.055*j)*scale),
               (x-.085*scale,y-.09*scale,z+(.32+.055*j)*scale),.018*scale,'timber')
    m.cyl('棋马眼饰',(x+.07*scale,y-.087*scale,z+.53*scale),.018*scale,.025*scale,'bronze',n=8)


def _carpenter(k):
    m=k.m
    k.group('前店·精雕棋样')
    # 切角样品台远离中间通路，观者从南偏西能先看到棋样再看到后坊。
    poly=[(1.45,10.25),(4.6,10.04),(5.65,10.55),(5.20,11.65),(2.1,11.87),(1.35,11.20)]
    m.prism('异形样品案',poly,1.00,1.12,'oak')
    for x,y in ((1.85,10.65),(4.85,10.62),(4.55,11.32)):
        m.box('样品案厚脚',(x,y,.52),(.20,.20,1.04),'timber')
    m.box('棋盘厚框',(3.63,10.89,1.16),(1.50,1.50,.075),'timber',angle=.07)
    for j in range(8):
        for i in range(8):
            dx,dy=(i-3.5)*.17,(j-3.5)*.17
            m.box('木质棋格',(3.63+dx*cos(.07)-dy*sin(.07),10.89+dx*sin(.07)+dy*cos(.07),1.205),
                  (.166,.166,.012),'ivory' if (i+j)%2 else 'chestnut',angle=.07)
    for j,(x,y) in enumerate(((3.13,10.54),(3.48,10.39),(3.97,10.51),(3.28,11.20),(4.02,11.27))):
        m.cyl('棋子圆足',(x,y,1.26),.065,.075,'ivory' if j%2 else 'oak',n=10)
        m.cyl('棋子瘦腰',(x,y,1.37),.038,.16,'ivory' if j%2 else 'oak',n=8)
        m.cyl('棋子冠顶',(x,y,1.47),.07,.065,'ivory' if j%2 else 'oak',n=8)
    _horse(m,3.77,10.82,1.23,.43,'ivory')
    m.cyl('独件雕样座',(1.76,12.71,.66),.46,1.22,'chestnut',n=8)
    _horse(m,1.76,12.71,1.31,.90)
    k.scroll(4.86,10.64,1.19,-.19)
    k.pot(2.07,10.73,1.16,.10,.17,'tilepot')

    k.group('前店·高低待交家具')
    k.cabinet(1.22,14.72,1.37,.60,1.92,a=.06)
    k.chair(3.5,14.42,a=.28)
    k.chair(4.63,13.92,a=-.18,unfinished=True)
    k.table(11.0,13.70,2.30,1.10,.79,a=-.12)
    k.cloth(11.25,13.78,.88,1.35,.74,-.18)
    k.cabinet(13.45,13.55,1.25,.63,2.10,a=-.04)
    k.stool(10.30,15.07,.48,.30)
    k.stool(12.20,14.82,.63,.25)
    m.box('靠放桌面',(13.75,11.34,1.04),(.14,1.33,1.78),'beamlight',angle=.13)

    k.group('前店后坊·半高木隔断')
    for x,w in ((2.9,4.95),(11.15,2.55)):
        m.box('矮木屏',(x,8.23,.58),(w,.12,1.16),'timber')
        m.box('木屏透空顶边',(x,8.23,1.23),(w+.10,.20,.12),'beamlight')
    for x in (.48,5.32,9.92,12.38):
        m.box('隔屏雕柱',(x,8.23,1.15),(.14,.14,2.30),'oak')
    # 中间 x5.5—9.7 是前店、后坊和楼梯之间的连续转身空间。

    k.group('后坊·木料与木工案')
    k.table(2.95,4.24,3.90,1.22,1.00,a=-.075)
    k.table(9.25,2.35,3.25,1.08,.96,a=.08)
    k.stool(4.48,5.52,.59,.27)
    m.box('木工钳内颚',(4.66,4.65,.96),(.30,.30,.30),'chestnut')
    m.box('木工钳外颚',(4.66,5.03,.96),(.34,.13,.30),'beamlight')
    m.beam('木钳横柄',(4.42,5.13,.87),(4.94,5.13,.87),.055,'oak')
    m.box('案上半成品',(2.46,4.11,1.15),(1.70,.45,.18),'beamlight',angle=-.10)
    m.box('案上木刨',(3.65,4.30,1.16),(.38,.15,.16),'chestnut',angle=.18)
    m.beam('木刨手柄',(3.65,4.3,1.22),(3.72,4.3,1.38),.065,'oak')
    k.scroll(9.22,2.34,1.02,.14)
    m.box('案上小木槌',(10.21,2.39,1.09),(.27,.10,.10),'oak',angle=.21)
    m.beam('木槌柄',(10.22,2.39,1.06),(10.17,2.10,1.06),.04,'beamlight')
    # 架板与板料高低错开，右后角楼梯区域完全空置。
    for x in (.95,4.95):
        m.box('木料架柱',(x,1.0,1.25),(.13,.13,2.5),'timber')
    for z in (.42,1.16,1.93):
        m.box('木料架托',(2.95,1.0,z),(4.3,.67,.10),'timber')
    for j in range(10):
        z=.52+(j//4)*.74+(j%2)*.035
        m.box('长短木料',(2.86+.08*(j%3),1.03+(j%4-1.5)*.13,z),
              (3.45+.20*(j%3),.115,.10),'beamlight' if j%3 else 'oak',angle=.012*(j%3-1))
    for j in range(5):
        m.box('靠放窄板',(11.72+.16*j,1.10,1.20-.07*j),
              (.12,.35,2.28-.14*j),'oak' if j%2 else 'beamlight',angle=.03*j)
    for j in range(20):
        k.curl(k.rng.uniform(1.1,4.65),k.rng.uniform(3.35,5.58),
               .025,k.rng.uniform(.65,1.35),k.rng.uniform(0,pi))
    for j in range(13):
        m.box('零散小木屑',(k.rng.uniform(1.5,4.75),k.rng.uniform(3.5,5.8),.025),
              (.12+k.rng.random()*.12,.025,.020),'beamlight',angle=k.rng.uniform(0,pi))
    k.cabinet(10.75,6.65,1.9,.66,1.38,a=.11,unfinished=True)
    k.cloth(10.83,6.64,1.52,.78,.55,.23,mat='tealfabric')


def _forge_arch(m):
    cx,y0,y1=3.0,2.70,3.43
    radius,spring=.80,.91
    profile=[(1.53,.16),(cx-radius,.16),(cx-radius,spring)]
    profile += [(cx+radius*cos(pi-j*pi/12),spring+radius*sin(pi-j*pi/12)) for j in range(1,13)]
    profile += [(cx+radius,.16),(4.47,.16),(4.47,2.46),(1.53,2.46)]
    n=len(profile)
    vs=[(x,y,z) for y in (y0,y1) for x,z in profile]
    fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    fs += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    m.mesh('真正贯通的拱炉',vs,fs,'oldbrick')
    for j in range(12):
        a,b=pi-j*pi/12,pi-(j+1)*pi/12
        m.beam('炉口拱石',(cx+.86*cos(a),3.48,spring+.86*sin(a)),
               (cx+.86*cos(b),3.48,spring+.86*sin(b)),.18,'mortar')
    m.box('炉内暗壁',(3.0,1.88,1.00),(1.87,.18,1.73),'shadow')
    m.box('炉侧烟罩',(3.0,1.45,2.35),(1.70,1.02,2.64),'chimney')
    m.box('烟罩铜箍',(3.0,1.45,3.58),(1.80,1.12,.10),'bronze')
    m.cyl('炉中炽光',(3.0,2.54,.27),.60,.11,'fire',n=12)
    for x,y,h in ((2.66,2.45,.66),(3.02,2.63,.94),(3.35,2.38,.54)):
        vs=[(x-.14,y-.10,.32),(x+.14,y-.10,.32),(x+.13,y+.12,.32),
            (x-.13,y+.12,.32),(x+.08,y-.02,.32+h)]
        m.mesh('火元素焰舌',vs,[(0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'fire')
        m.cyl('焰心',(x,y,.38),.10,.15,'amber',n=8)


def _water(k):
    m=k.m
    x,y=9.55,2.80
    shape=[(-1.92,-.80),(-.80,-1.27),(1.55,-1.09),(2.08,-.26),
           (1.78,.92),(.47,1.25),(-1.57,1.06),(-2.06,.25)]
    outer=[(x+a,y+b) for a,b in shape]
    m.prism('多边水池底',outer,.035,.18,'greyblock')
    inner=[(x+a*.84,y+b*.81) for a,b in shape]
    m.prism('冷却水面',inner,.18,.50,'water')
    for j,(a,b) in enumerate(zip(outer,outer[1:]+outer[:1])):
        length=hypot(b[0]-a[0],b[1]-a[1])
        m.box('厚石池沿',((a[0]+b[0])/2,(a[1]+b[1])/2,.37),
              (length+.07,.24,.62),'stone' if j%3 else 'greyblock',angle=atan2(b[1]-a[1],b[0]-a[0]))
    for r,start,end in ((.38,.2,4.9),(.67,-.4,3.8),(.96,2.7,5.8)):
        for j in range(18):
            a,b=start+(end-start)*j/18,start+(end-start)*(j+1)/18
            m.beam('回旋水纹',(x+r*cos(a),y+.55*r*sin(a),.518),
                   (x+r*cos(b),y+.55*r*sin(b),.518),.018,'seafoam')
    # 水元素的低螺旋从池面生长，没有脱离水面的悬空模型。
    vs=[]
    for j in range(22):
        t=j/21
        a=t*2.1*pi
        r=.36*(1-t*.75)
        for side in (-1,1):
            vs.append((x+r*cos(a)+side*.055,y+r*sin(a),.51+.83*t))
    m.mesh('水元素回旋',vs,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(21)],'seafoam')


def _smith(k):
    m=k.m
    k.group('后坊·拱炉与火元素')
    m.prism('炉前局部石台',[(1.13,.78),(4.9,.78),(5.12,3.72),(4.60,4.10),(1.02,4.04)],.02,.15,'castle')
    _forge_arch(m)
    k.group('后坊·水池与水元素')
    _water(k)
    k.group('后坊·铁砧与民用构件')
    m.cyl('铁砧木墩',(4.62,5.50,.31),.49,.62,'oldwood',n=10)
    m.box('铁砧腰',(4.62,5.50,.80),(.48,.32,.45),'iron')
    plan=[(3.87,5.28),(4.93,5.28),(5.45,5.50),(4.93,5.72),(3.87,5.72)]
    m.prism('带角铁砧',plan,.98,1.17,'steel')
    k.table(1.30,5.95,2.5,.76,.86,a=pi/2,mat='oldwood')
    for j,(x,y) in enumerate(((1.15,5.2),(1.32,5.83),(1.18,6.48))):
        k.pot(x,y,.92,.16+.025*j,.19+.035*j,'iron')
    m.beam('小木柄',(4.44,5.48,1.22),(4.78,5.42,1.22),.045,'oak')
    m.box('方锤头',(4.44,5.48,1.23),(.15,.12,.12),'iron',angle=.14)
    k.stool(3.43,6.56,.50,.28)
    # 前店后坊的低隔断留出约四米的中轴通路。
    k.group('前后坊·锻铁矮隔断')
    for x,w in ((2.45,3.9),(11.23,3.45)):
        m.box('矮石分隔',(x,7.65,.40),(w,.22,.80),'greyblock')
        m.box('铜压顶',(x,7.65,.84),(w+.12,.27,.075),'bronze')
        for j in range(4):
            px=x+(j-1.5)*w/4.6
            m.beam('隔断短铁杆',(px,7.65,.90),(px,7.65,1.29),.045,'iron')
    k.group('前店·民用铸件展示')
    left=[(.90,9.2),(3.85,8.95),(4.9,9.53),(4.32,10.47),(1.1,10.65),(.68,10.08)]
    m.prism('切角接待柜',left,.04,1.02,'oldwood')
    m.prism('接待柜铜边',left,1.02,1.08,'bronze')
    k.scroll(3.20,9.71,1.10,-.10)
    k.pot(1.54,9.73,1.10,.15,.22,'patina')
    k.stool(2.80,11.47,.54,.30)
    right=[(9.10,9.35),(11.56,9.04),(12.64,9.59),(12.42,10.67),
           (10.07,11.10),(8.95,10.56)]
    m.prism('弧角铸件台',right,.07,.81,'castle')
    m.prism('铸件台木面',right,.81,.88,'chestnut')
    for x,y,r,h,mat in ((9.68,10.1,.27,.32,'iron'),(10.71,9.70,.19,.43,'patina'),
                         (11.58,10.15,.32,.22,'iron')):
        k.pot(x,y,.90,r,h,mat)
    # 独立烛架、门环和灯罩均为民用品，不出现武器陈列。
    m.cyl('铸铜烛架底',(10.72,10.46,.95),.19,.10,'bronze',n=12)
    m.cyl('铸铜烛架柱',(10.72,10.46,1.22),.055,.48,'bronze',n=10)
    m.cyl('铸铜烛架盘',(10.72,10.46,1.49),.15,.065,'bronze',n=12)
    for x,y in ((9.50,9.48),(11.97,9.65)):
        for j in range(16):
            a,b=j*2*pi/16,(j+1)*2*pi/16
            m.beam('展示门环',(x+.13*cos(a),y+.13*sin(a),.925),
                   (x+.13*cos(b),y+.13*sin(b),.925),.03,'iron')
    k.group('前店·壁边展示架')
    for y in (8.85,11.20):
        m.box('展示架边柱',(13.12,y,1.12),(.11,.11,2.24),'iron')
    for z in (.27,1.06,1.88):
        m.box('窄展示架板',(13.12,10.02,z),(.62,2.49,.07),'oldwood')
    k.pot(13.12,9.30,1.10,.18,.26,'iron')
    k.pot(13.12,10.55,.31,.22,.25,'patina')
    k.cloth(11.85,10.55,.93,.62,.42,.19,mat='canvas')


def furnish(m,code,level):
    """T2：15×16 m；T3：14×13 m。门口和右后方楼梯由总装维护。"""
    if level!=1 or code not in ('T2','T3'):
        return
    previous=m.part
    try:
        kit=_Kit(m,code)
        if code=='T2':_carpenter(kit)
        else:_smith(kit)
    finally:
        m.part=previous
