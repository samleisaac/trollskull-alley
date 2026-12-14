"""工艺店二楼与赤脚板客房。只生成家具、内部矮隔间及生活物件。"""
from math import atan2, cos, sin, pi, hypot
from crafts import _Kit, _horse


FOCI = {
    'T2': (('木雕画样', (3.8, 3.3, 1.9), '#FFE0AF'),
           ('起居茶桌', (10.2, 11.6, 1.65), '#FFD29D')),
    'T3': (('生活炉火', (1.5, 6.8, .9), '#FFAE68'),
           ('共同居所水光', (10.2, 2.3, .9), '#8ACCD6'),
           ('共享餐桌', (7.4, 9.1, 1.7), '#FFD6A8')),
    'A1': (('公共走廊', (7.2, 8.4, 1.8), '#FFD7A0'),
           ('浴间烛光', (10.8, 8.7, 1.0), '#FFD09A')),
}


def _partition(m,a,b,door=None,h=1.68):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    ang=atan2(dy,dx)
    intervals=[(0,length)] if door is None else [(0,door[0]),(door[1],length)]
    for lo,hi in intervals:
        if hi-lo<.05:continue
        t=(lo+hi)/2
        x,y=a[0]+t*cos(ang),a[1]+t*sin(ang)
        m.box('半高灰泥隔间',(x,y,h/2),(hi-lo,.13,h),'bone',angle=ang)
        m.box('隔间木压顶',(x,y,h+.04),(hi-lo+.04,.17,.09),'timber',angle=ang)
    if door:
        for t in door:
            x,y=a[0]+t*cos(ang),a[1]+t*sin(ang)
            m.box('内门木柱',(x,y,1.12),(.11,.11,2.24),'timber')
        t=sum(door)/2
        m.box('内门过梁',(a[0]+t*cos(ang),a[1]+t*sin(ang),2.20),
              (door[1]-door[0]+.16,.15,.13),'beamlight',angle=ang)


class _Rooms(_Kit):
    def bed(self,x,y,color='canvas',wide=False,a=0):
        w,d=(1.75 if wide else 1.10),2.12
        self.m.box('床框',(x,y,.29),(w+.12,d+.10,.23),'chestnut',angle=a)
        polygon=[(-w/2+.12,-d/2),(w/2-.12,-d/2),(w/2,-d/2+.12),
                 (w/2,d/2-.12),(w/2-.12,d/2),(-w/2+.12,d/2),
                 (-w/2,d/2-.12),(-w/2,-d/2+.12)]
        poly=[(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in polygon]
        self.m.prism('切角厚床垫',poly,.39,.59,'canvas')
        for side in (-1,1):
            dx,dy=side*w*.40,-d*.46
            xx,yy=x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a)
            self.m.box('床头柱',(xx,yy,.68),(.11,.11,1.20),'oak',angle=a)
        xx,yy=x+d*.48*sin(a),y-d*.48*cos(a)
        self.m.box('床头镂空横板',(xx,yy,.88),(w,.08,.39),'beamlight',angle=a)
        xx,yy=x+.68*sin(a),y-.68*cos(a)
        self.m.box('蓬松枕',(xx,yy,.68),(w*.74,.39,.16),'linen',angle=a+.02)
        self.cloth(x-.10*sin(a),y+.10*cos(a),.64,w+.02,1.30,a-.025,mat=color)
        for j in range(3):
            dx=(j-1)*w*.20
            self.m.box('被角织边',(x+dx*cos(a)-.64*sin(a),y+dx*sin(a)+.64*cos(a),.68),
                       (.06,.17,.025),'trim',angle=a)
        for sx in (-1,1):
            for sy in (-1,1):
                dx,dy=sx*w*.39,sy*d*.40
                self.m.box('床足',(x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a),.13),
                           (.11,.11,.26),'timber',angle=a)

    def candle(self,x,y,z):
        self.m.cyl('烛盘',(x,y,z+.025),.09,.05,'bronze',n=10)
        self.m.cyl('蜡烛',(x,y,z+.14),.035,.20,'canvas',n=8)
        self.m.mesh('小烛火',[(x-.025,y-.025,z+.24),(x+.025,y-.025,z+.24),
                             (x+.025,y+.025,z+.24),(x-.025,y+.025,z+.24),
                             (x+.012,y,z+.33)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'amber')

    def book(self,x,y,z,a=0,color='claret'):
        self.m.box('书封',(x,y,z),(.31,.43,.025),color,angle=a)
        self.m.box('书页',(x,y,z+.035),(.285,.40,.055),'linen',angle=a)
        self.m.box('书封',(x,y,z+.07),(.31,.43,.025),color,angle=a)

    def shelf(self,x,y,w=2.0,h=1.7):
        for side in (-1,1):
            self.m.box('书架边柱',(x+side*(w/2-.05),y,h/2),(.10,.36,h),'timber')
        for z in (.16,.73,1.34):
            self.m.box('架板',(x,y,z),(w,.42,.07),'beamlight')
        for j,(dx,z) in enumerate(((-.63,.79),(-.31,.79),(.12,1.40),(.49,.22))):
            self.book(x+dx,y,z,a=.08*(j-1),color=('claret','sea','olive','chestnut')[j])
        self.pot(x+.51,y,.77,.10,.17,'tilepot')

    def tub(self,x,y,w=2.1,d=1.25):
        n=12
        outer=[(x+w*.5*cos(j*2*pi/n),y+d*.5*sin(j*2*pi/n)) for j in range(n)]
        inner=[(x+w*.41*cos(j*2*pi/n),y+d*.36*sin(j*2*pi/n)) for j in range(n)]
        vs=[(a,b,z) for z,p in ((.11,outer),(.62,outer),(.62,inner),(.22,inner)) for a,b in p]
        fs=[]
        for j in range(n):
            q=(j+1)%n
            fs.extend(((j,q,n+q,n+j),(n+j,n+q,2*n+q,2*n+j),
                       (2*n+j,2*n+q,3*n+q,3*n+j)))
        self.m.mesh('椭圆铜浴盆',vs,fs,'bronze')
        self.m.prism('浴水',inner,.21,.49,'water')
        for j in range(18):
            a,b=j*1.6*pi/18,(j+1)*1.6*pi/18
            self.m.beam('浴水弧纹',(x+.44*cos(a),y+.22*sin(a),.506),
                        (x+.44*cos(b),y+.22*sin(b),.506),.015,'seafoam')

    def linen(self,x,y,z,color='linen',a=.1):
        for j in range(3):
            self.m.box('叠放床布',(x+j*.018,y,z+.045+j*.07),(.60,.39,.065),
                       color if j%2 else 'canvas',angle=a+j*.035)


def _carver(k):
    m=k.m
    k.group('木雕画样间·隔间')
    _partition(m,(.4,7.35),(6.45,7.35),h=1.48)
    _partition(m,(9.30,7.35),(14.5,7.35),h=1.36)
    _partition(m,(5.85,8.25),(5.85,15.5),door=(2.85,4.10))
    _partition(m,(.4,8.25),(5.85,8.25))
    k.group('木雕画样间·大型雕样')
    k.table(3.65,3.30,4.0,1.45,1.03,a=-.07,mat='beamlight')
    # 浅浮雕画板与起伏木纹，避免重复一楼棋盘陈列。
    m.box('浅浮雕木底',(3.5,3.25,1.13),(1.83,.98,.12),'chestnut',angle=-.08)
    for j in range(12):
        x=2.76+j*.13
        m.beam('浮雕枝叶纹',(x,3.03,1.21),(x+.11,3.28+.14*sin(j*.8),1.23),.045,'beamlight')
    _horse(m,4.73,3.18,1.11,.48,'oak')
    k.scroll(2.43,3.54,1.10,-.16)
    k.stool(4.50,4.72,.57,.28)
    k.stool(2.55,4.64,.48,.28)
    for x,y,w,h,angle in ((1.00,1.1,1.35,1.90,-.06),(3.28,1.0,1.62,2.15,.03),
                           (6.05,1.15,1.37,1.73,-.13)):
        m.box('靠放雕花画框',(x,y,h/2+.08),(w,.12,h),'chestnut',angle=angle)
        m.box('框内木样',(x,y+.072,h/2+.08),(w-.16,.025,h-.19),'beamlight',angle=angle)
        for side in (-1,1):
            m.beam('画框枝纹',(x-w*.32,y+.10,.42),(x+side*w*.24,y+.10,h*.78),.035,'oak')
    k.shelf(10.63,1.05,2.35,1.85)
    k.table(10.65,3.65,2.30,.84,.86,a=.10)
    k.chair(10.35,4.80,a=pi+.18)
    k.scroll(10.43,3.62,.92,-.08)
    k.pot(11.37,3.58,.92,.09,.14,'tilepot')
    k.book(9.91,3.65,.92,.12,'olive')
    k.cabinet(2.17,6.42,2.43,.59,1.45,a=.02,unfinished=True)
    k.linen(2.52,6.42,1.58,'linen')

    k.group('木匠起居·寝室')
    k.bed(2.40,11.15,'olive',wide=True,a=.025)
    k.cabinet(1.35,14.69,1.60,.62,1.92,a=-.02)
    k.table(4.37,9.28,1.45,.65,.77)
    k.book(4.25,9.28,.83,.10,'chestnut')
    k.candle(4.78,9.27,.83)
    k.stool(4.30,10.18,.48,.27)
    k.cloth(2.48,12.04,.70,.97,.52,.18,mat='linen')
    k.group('木匠起居·茶饭与坐卧')
    k.table(10.28,11.75,2.55,1.28,.80,a=-.09)
    k.chair(9.42,10.62,a=-.11)
    k.chair(11.03,12.93,a=pi+.15)
    k.pot(10.22,11.70,.86,.14,.25,'patina')
    for x,y in ((9.66,11.73),(10.83,11.90)):
        m.cyl('茶杯',(x,y,.92),.075,.13,'tilepot',n=10)
    m.box('起居长榻',(12.83,9.05,.40),(2.72,.88,.48),'oak',angle=.04)
    m.box('长榻靠背',(12.85,8.66,.83),(2.72,.12,.73),'chestnut',angle=.04)
    k.cloth(12.11,9.12,.69,.81,.63,.17,mat='tealfabric')
    k.cloth(13.52,9.08,.69,.69,.58,-.12,mat='canvas')
    k.shelf(8.3,15.15,2.25,1.65)
    k.cabinet(13.20,14.78,1.70,.62,1.20)
    k.pot(13.10,14.78,1.35,.21,.27,'tilepot')
    k.linen(13.62,14.72,1.34,'linen')


def _couple(k):
    m=k.m
    k.group('水火共居·内部隔间')
    _partition(m,(6.25,.40),(6.25,5.87),door=(3.05,4.35))
    _partition(m,(.4,5.87),(6.25,5.87),h=1.30)
    _partition(m,(8.12,.45),(8.12,4.35),door=(2.15,3.38),h=1.46)
    _partition(m,(8.12,4.35),(11.77,4.35),h=1.30)
    k.group('水火共居·共同寝室')
    k.bed(3.12,2.88,'tealfabric',wide=True,a=-.015)
    k.cloth(3.65,3.02,.70,.63,1.25,.04,mat='redfabric')
    for x,color in ((1.40,'claret'),(4.79,'sea')):
        k.table(x,2.10,.65,.59,.65,mat='chestnut')
        k.book(x,2.10,.71,.06,color)
    k.candle(1.40,2.10,.80)
    k.pot(4.79,2.10,.82,.11,.16,'seafoam')
    k.cabinet(2.10,.91,2.20,.61,1.90)
    k.linen(4.62,4.97,.07,'tealfabric',.15)
    k.group('水火共居·沐浴小室')
    k.tub(10.08,2.20,2.16,1.26)
    k.table(10.31,.88,1.65,.57,.67)
    k.pot(10.55,.88,.73,.20,.11,'patina')
    k.linen(11.25,3.59,.10,'linen')
    k.candle(11.10,1.0,.73)

    k.group('水火共居·围炉起居')
    m.prism('小壁炉石座',[(.53,6.19),(2.28,6.05),(2.55,6.96),(2.07,7.49),(.48,7.36)],.02,.18,'castle')
    m.cyl('家用铜火盆',(1.48,6.78,.34),.49,.35,'bronze',n=12)
    m.cyl('盆中暖火',(1.48,6.78,.54),.34,.08,'fire',n=12)
    for j in range(3):
        x,y=1.28+j*.20,6.78+.06*(j%2)
        vs=[(x-.07,y-.06,.55),(x+.07,y-.06,.55),(x+.07,y+.06,.55),
            (x-.07,y+.06,.55),(x+.03,y,.85+.13*(j%2))]
        m.mesh('生活火光',vs,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'amber')
    k.table(7.38,9.05,2.70,1.34,.80,a=.065)
    k.chair(6.55,7.88,a=.10)
    k.chair(8.22,10.25,a=pi-.08)
    for x,y,mat in ((6.70,8.94,'tilepot'),(8.08,9.18,'patina')):
        k.pot(x,y,.86,.11,.16,mat)
    m.cyl('共同果盘',(7.34,9.08,.88),.24,.07,'bronze',n=12)
    for j in range(4):
        m.cyl('果盘果实',(7.23+.09*(j%2),9.02+.09*(j//2),.96),.065,.10,'apple',n=8)
    k.table(2.26,10.49,2.60,.77,.82,a=-.06)
    k.pot(1.58,10.40,.88,.21,.27,'iron')
    k.pot(2.30,10.49,.88,.17,.24,'patina')
    k.cloth(3.1,10.52,.92,.53,.39,.14,mat='linen')
    m.box('双人长榻',(11.17,10.51,.42),(2.56,.88,.48),'chestnut',angle=-.06)
    m.box('长榻木背',(11.14,10.13,.86),(2.56,.12,.75),'oak',angle=-.06)
    k.cloth(10.48,10.53,.71,.86,.63,.13,mat='redfabric')
    k.cloth(11.83,10.45,.71,.82,.65,-.16,mat='tealfabric')
    k.table(11.14,11.73,1.36,.62,.47,a=.05)
    k.book(11.04,11.73,.53,-.12,'sea')
    k.shelf(7.20,12.25,2.25,1.7)
    k.cabinet(2.5,12.06,2.35,.59,1.25)
    k.group('水火共居·生活陈设')
    k.table(10.65,6.91,1.95,.59,.72)
    k.pot(10.11,6.91,.78,.17,.20,'patina')
    k.candle(11.18,6.91,.78)
    k.book(10.63,6.87,.78,.06,'claret')


def _guest(k,x,y,color,desk):
    k.bed(x,y,color,a=.025 if x<6 else -.025)
    k.table(desk[0],desk[1],1.20,.62,.75)
    k.book(desk[0]-.12,desk[1],.81,-.10,'chestnut')
    k.candle(desk[0]+.38,desk[1],.81)
    k.stool(desk[0],desk[1]+.78,.48,.26)
    k.linen(x-.21,y+.98,.07,'linen',.12)


def _inn(k):
    m=k.m
    k.group('赤脚板·客房与浴间隔墙')
    _partition(m,(5.35,.38),(5.35,5.35),door=(2.35,3.60))
    _partition(m,(.38,5.35),(5.35,5.35))
    _partition(m,(.38,6.03),(5.35,6.03))
    _partition(m,(5.35,6.03),(5.35,11.62),door=(2.15,3.42))
    _partition(m,(8.65,.38),(8.65,4.62),door=(1.45,2.70))
    _partition(m,(8.65,4.62),(11.74,4.62),h=1.22)
    _partition(m,(8.65,6.32),(13.63,6.32),h=1.36)
    _partition(m,(8.65,6.32),(8.65,11.62),door=(1.60,2.88))

    k.group('赤脚板·西北客房')
    _guest(k,2.08,2.53,'claret',(3.99,3.74))
    k.cabinet(1.35,.92,1.35,.56,1.62)
    k.group('赤脚板·西南客房')
    _guest(k,2.03,8.47,'olive',(4.00,9.86))
    k.cabinet(1.35,6.66,1.35,.56,1.62)
    k.group('赤脚板·东北客房')
    k.bed(10.14,2.46,'sea')
    k.cabinet(10.18,.80,1.45,.49,1.52)
    k.table(10.45,4.00,1.30,.56,.73)
    k.book(10.28,4.0,.79,-.07,'sea')
    k.candle(10.89,4.0,.79)

    k.group('赤脚板·公共浴间')
    k.tub(11.31,8.36,2.25,1.42)
    k.table(10.69,10.89,2.03,.62,.52)
    k.linen(10.27,10.89,.60,'linen')
    k.candle(11.35,10.89,.60)
    k.table(12.81,6.80,.75,.58,.67)
    k.pot(12.81,6.80,.73,.25,.13,'patina')
    m.cyl('木水桶',(12.72,10.72,.31),.25,.58,'oak',n=12)
    m.cyl('水桶铜箍',(12.72,10.72,.49),.265,.05,'bronze',n=12)
    for j in range(2):
        m.box('浴间折屏',(12.63,9.45+j*.49,.68),(.065,.56,1.36),'pine',angle=(-.16 if j else .16))
    k.group('赤脚板·走廊床品')
    k.cabinet(7.02,11.38,1.70,.47,1.32)
    k.linen(7.02,11.38,1.47,'linen')
    m.box('走廊窄长凳',(6.18,8.0,.45),(.47,1.67,.11),'oak')
    for y in (7.35,8.65):
        m.box('长凳足',(6.18,y,.22),(.35,.12,.44),'timber')


def furnish(m,code,level):
    if level!=2 or code not in ('T2','T3','A1'):
        return
    previous=m.part
    try:
        k=_Rooms(m,code)
        if code=='T2':_carver(k)
        elif code=='T3':_couple(k)
        else:_inn(k)
    finally:
        m.part=previous
