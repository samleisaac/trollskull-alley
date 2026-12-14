"""三景共用街具与清晨送货、黄昏加摊、雨夜收摊；米制图纸坐标。

不生成角色、树、晾衣绳、旧手推车、桶或花盆，也不 finish Builder。
新增陈设均离开五条既有主通路；活动送货车也不借通行豁免占车线。
"""
from math import cos, sin, pi


STORY_POINTS = {
    'all': [(86.3,59.7),(154.2,56.8),(141.9,32.1)],
    'dawn': [(61.0,22.55),(39.0,58.2),(97.1,76.4),(86.3,60.0),(142.0,32.0)],
    'dusk': [(16.0,60.1),(20.2,60.5),(23.0,60.2),(117.3,31.9)],
    'rain': [(39.0,58.2),(16.0,60.1),(22.0,58.4),(86.3,60.0),(142.0,32.0)],
}


def _p(x,y,u,v,z,a=0):
    return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z


def _box(m,name,x,y,u,v,z,size,mat,a=0):
    m.box(name,_p(x,y,u,v,z,a),size,mat,angle=a)


def _crate(m,x,y,z=0,w=.72,d=.55,h=.46,a=0):
    for side in (-1,1):
        for yy in (-d/2,d/2):
            _box(m,'交货箱立角',x,y,side*w/2,yy,z+h/2,(.065,.065,h),'oldwood',a)
        for j in range(3):
            _box(m,'交货箱板',x,y,0,side*d/2,z+.09+j*h*.28,
                 (w,.045,h*.23),'crate',a)
    for j in range(4):
        _box(m,'箱底错板',x,y,(j-1.5)*w/4,0,z+.05,(w/4-.01,d,.07),'oak',a)


def _basket(m,x,y,z=0,r=.28,h=.34,kind=0):
    n=10
    vs=[]
    for radius,height in ((r*.70,z),(r,z+h),(r*.86,z+h),(r*.58,z+.07)):
        vs += [(x+radius*cos(j*2*pi/n),y+radius*sin(j*2*pi/n),height) for j in range(n)]
    fs=[tuple(range(3*n,4*n))]
    for j in range(n):
        k=(j+1)%n
        fs += [(j,k,n+k,n+j),(n+j,n+k,2*n+k,2*n+j),(2*n+j,2*n+k,3*n+k,3*n+j)]
    m.mesh('敞口果蔬篓',vs,fs,'rope')
    for j in range(7):
        a=j*2.4
        xx,yy=x+.57*r*cos(a),y+.57*r*sin(a)
        if kind==1:
            m.box('篓内长蔬',(xx,yy,z+h+.04),(.065,.20,.075),'honey',angle=a)
        else:
            m.cyl('篓内果蔬',(xx,yy,z+h+.025),.065,.11,
                  'apple' if kind==0 else 'leafc',n=8)


def _table(m,x,y,w=1.8,d=.7,h=.78,a=0,cloth=False):
    for j in range(5):
        _box(m,'外摆桌面板',x,y,0,(j-2)*d/5,h,(w,d/5-.009,.08),'crate',a)
    for sx in (-1,1):
        for sy in (-1,1):
            _box(m,'外摆桌腿',x,y,sx*w*.36,sy*d*.31,(h-.04)/2,(.10,.10,h-.04),'timber',a)
    if cloth:
        m.box('案边搭布',_p(x,y,w*.28,d*.40,h+.05,a),(.55,.43,.026),'canvas',angle=a+.08)
        _box(m,'垂下的搭布',x,y,w*.28,d/2+.025,h-.19,(.55,.025,.45),'canvas',a)


def _stool(m,x,y,h=.43):
    m.cyl('酒馆矮凳',(x,y,h),.24,.075,'beamlight',n=10)
    for j in range(3):
        a=j*2*pi/3
        m.beam('矮凳斜脚',(x+.15*cos(a),y+.15*sin(a),h-.03),
               (x+.21*cos(a),y+.21*sin(a),.03),.06,'timber')


def _cover(m,x,y,w=1.45,d=.85,h=.88,a=0,mat='sea',base=0):
    _crate(m,x,y,base+.02,w*.94,d*.93,h*.82,a)
    corners=[(-w/2,-d/2),(.5*w,-d/2),(w/2,d/2),(-w/2,d/2)]
    lower=[_p(x,y,u,v,base+.30+.035*(j%2),a) for j,(u,v) in enumerate(corners)]
    shoulder=[_p(x,y,u*.91,v*.91,base+h,a) for u,v in corners]
    top=[_p(x,y,-w*.31,0,base+h+.16,a),_p(x,y,w*.31,0,base+h+.12,a)]
    vs=lower+shoulder+top
    fs=[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
    fs += [(4,5,9,8),(5,6,9),(6,7,8,9),(7,4,8)]
    m.mesh('静止油布盖货',vs,fs,mat)
    for side in (-1,1):
        m.beam('油布压绳',_p(x,y,side*w*.29,-d*.51,base+.32,a),
               _p(x,y,side*w*.29,0,base+h+.17,a),.018,'rope')
        m.beam('油布压绳',_p(x,y,side*w*.29,0,base+h+.17,a),
               _p(x,y,side*w*.29,d*.51,base+.32,a),.018,'rope')


def _roll(m,x,y,z,length=1.7,r=.12,a=0,mat='canvas'):
    n=12
    vs=[_p(x,y,u,r*cos(j*2*pi/n),z+r*sin(j*2*pi/n),a)
        for u in (-length/2,length/2) for j in range(n)]
    fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    fs += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    m.mesh('收起的布卷',vs,fs,mat)
    for u in (-length*.30,length*.30):
        for j in range(n):
            aa,bb=j*2*pi/n,(j+1)*2*pi/n
            m.beam('布卷束绳',_p(x,y,u,(r+.009)*cos(aa),z+(r+.009)*sin(aa),a),
                   _p(x,y,u,(r+.009)*cos(bb),z+(r+.009)*sin(bb),a),.012,'rope')


def _hood(m,x,y,w=2.1,depth=.95,z=2.93,mat='canvas'):
    # 全悬挑墙托，无地面立柱；前沿在头顶上方。
    vs=[]
    for height in (0,.035):
        vs += [(x-w/2,y,z+height),(x+w/2,y,z+height),
               (x+w/2+.06,y-depth,z-.25+height),
               (x,y-depth-.13,z-.31+height),(x-w/2-.06,y-depth,z-.25+height)]
    fs=[(0,1,2,3,4),(5,9,8,7,6)]
    fs += [(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)]
    m.mesh('短悬挑雨篷',vs,fs,mat)
    for side in (-1,1):
        m.beam('雨篷墙托',(x+side*w*.38,y,z-.54),
               (x+side*w*.38,y-depth*.76,z-.18),.07,'iron')


def _wheel(m,x,y,z,side,axle,a):
    n,r=12,.43
    vs=[_p(x,y,axle+rr*cos(j*2*pi/n),side*(.78+t),z+rr*sin(j*2*pi/n),a)
        for t in (0,.075) for rr in (r,r-.060) for j in range(n)]
    fs=[]
    for j in range(n):
        k=(j+1)%n
        fs += [(j,k,2*n+k,2*n+j),(n+j,3*n+j,3*n+k,n+k),
               (j,n+j,n+k,k),(2*n+j,2*n+k,3*n+k,3*n+j)]
    m.mesh('送货四轮铁圈',vs,fs,'iron')
    for j in range(6):
        t=j*2*pi/6
        m.beam('四轮车木辐',_p(x,y,axle,side*.815,z,a),
               _p(x,y,axle+r*cos(t),side*.815,z+r*sin(t),a),.045,'beamlight')


def _delivery(m):
    x,y,a=61.0,22.55,-.025
    # 与旧手推车不同，使用低矮四轮送货车；整车停在北街车线以北。
    for j in range(7):
        _box(m,'送货车长板',x,y,0,(j-3)*.20,.72,(3.65,.185,.095),'crate',a)
    for axle in (-1.13,1.13):
        for side in (-1,1):_wheel(m,x,y,.45,side,axle,a)
        _box(m,'送货车轮轴',x,y,axle,0,.45,(.09,1.80,.09),'iron',a)
    for side in (-1,1):
        _box(m,'送货车矮栏',x,y,0,side*.73,1.03,(3.5,.065,.53),'timber',a)
    for u in (-1.33,-.40,.62):
        p=_p(x,y,u,-.27,.78,a)
        _crate(m,p[0],p[1],p[2],.76,.62,.49,a)
    for j,(u,v) in enumerate(((-1.30,-.24),(-.40,-.24),(.63,-.24))):
        p=_p(x,y,u,v,1.28,a)
        _basket(m,p[0],p[1],p[2],.25,.30,j)
    for j in range(2):
        for i in range(4):
            p=_p(x,y,-1.59+i*.49,.22+j*.25,.806,a)
            _basket(m,*p,.186,.313,(i+2*j)%3)
    for i in range(5):
        _box(m,'货栏加固',x,y,-1.66+.83*i,.755,1.04,(.093,.064,.613),'beamlight',a)
        _box(m,'铜包钉',x,y,-1.66+.83*i,.796,1.26,(.055,.041,.058),'bronze',a)
    for j in (-1,1):
        _box(m,'长车沿',x,y,0,j*.736,1.326,(3.54,.11,.10),'beamlight',a)
    _roll(m,60.11,23.04,1.38,1.46,.145,-.08,'tealfabric')
    _cover(m,62.10,22.92,1.02,.54,.93,a,'canvas',base=.78)
    for side in (-1,1):
        m.beam('低垂车辕',_p(x,y,1.45,side*.46,.62,a),
               _p(x,y,3.08,side*.46,.53,a),.08,'oldwood')


def _furniture(m,closed=False):
    if closed:
        _cover(m,39.1,58.20,2.50,1.35,1.15,.07,'olive')
        _roll(m,39.04,58.20,1.36,2.11,.13,.07,'canvas')
        for dx in (-.55,.55):
            m.beam('靠放收起的椅架',(39.1+dx,57.73,.10),(39.1+dx,57.90,1.52),.075,'oak')
        return
    _table(m,39.02,58.17,2.10,.91,.81,.07)
    for x,y,a in ((38.25,59.17,pi+.06),(39.80,59.22,pi-.09)):
        m.box('交货椅坐',(x,y,.48),(.58,.53,.10),'oak',angle=a)
        for side in (-1,1):
            m.box('交货椅背柱',(x+side*.23,y+.23,.76),(.065,.065,.91),'chestnut',angle=a)
        m.box('交货椅雕背',(x,y+.23,1.12),(.57,.08,.19),'beamlight',angle=a)
        for sx in (-1,1):
            for sy in (-1,1):m.box('交货椅足',(x+sx*.23,y+sy*.19,.22),(.075,.075,.43),'oak',angle=a)
    for j in range(3):
        _crate(m,40.50,58.48,.04+j*.29,.61,.55,.26,.05)


def _steam(m,x,y,z):
    for s in (-1,1):
        vs=[]
        for j in range(15):
            t=j/14
            xx=x+s*.08+.10*sin(t*2.1*pi+s)
            yy=y+.07*cos(t*1.8*pi)
            width=.021*sin(pi*(t*.90+.04))
            vs += [(xx-width,yy,z+t*.83),(xx+width,yy,z+t*.83)]
        m.mesh('热食盘细蒸气',vs,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(14)],'linen')


def _meal(m,x,y,z):
    m.cyl('外带食盘',(x,y,z+.025),.18,.04,'tilepot',n=12)
    for j in range(3):
        m.cyl('盘内麦饼',(x-.09+j*.08,y,z+.07),.055,.04,'honey',n=8)
    m.cyl('外带陶杯',(x+.27,y+.07,z+.11),.065,.18,'tilepot',n=10)


def _folded(m,x,y,w=1.05,h=1.56):
    for side in (-1,1):
        m.beam('收摊折架',(x+side*w/2,y-.12,.06),(x+side*w/2,y+.10,h),.065,'oldwood')
        m.beam('折架横挡',(x-w/2,y,h*.39),(x+w/2,y,h*.39),.065,'beamlight')
    m.box('折起案板',(x,y+.04,h*.55),(w,.10,h*.72),'crate',angle=.03)


def build(m,mode):
    if mode not in ('all','dawn','dusk','rain'):
        raise ValueError('未知街巷天候模式：'+str(mode))
    previous=m.part
    try:
        if mode=='all':
            m.part='常驻·小铺短雨篷'
            _hood(m,86.28,59.03,2.17,-1.24,3.06,'olive')
            _hood(m,154.15,57.44,1.90,.85,3.01,'iron')
            _hood(m,142.0,33.53,1.45,.95,3.15,'violet')
            m.part='常驻·门外细街具'
            for x,y in ((113.48,32.70),(55.48,66.77),(156.85,57.20)):
                for j in range(5):
                    m.box('门外刮泥细铁格',(x+(j-2)*.085,y,.035),(.035,.30,.045),'iron')
            for x,y in ((84.98,60.0),(143.10,32.18)):
                m.box('檐下窄货架柱',(x,y,.82),(.065,.065,1.64),'oldwood')
                m.box('檐下窄货架柱',(x+.78,y,.82),(.065,.065,1.64),'oldwood')
                for z in (.18,.80,1.45):m.box('檐下窄货架板',(x+.39,y,z),(.91,.38,.06),'crate')
        elif mode=='dawn':
            m.part='清晨·北街送货车'
            _delivery(m)
            m.part='清晨·木匠成套交货'
            _furniture(m)
            m.part='清晨·温室门外果蔬'
            _table(m,97.12,76.36,1.61,.69,.64,-.04)
            for j,(x,y) in enumerate(((96.63,76.34),(97.14,76.35),(97.64,76.32))):
                _basket(m,x,y,.70,.21,.25,j)
            _basket(m,96.69,75.55,.04,.27,.33,2)
            m.part='清晨·书箱与衣料到货'
            for j in range(3):_crate(m,86.34,59.98,.04+j*.36,.69,.62,.33,-.04)
            for j in range(4):
                m.box('待验收书包',(86.34,59.98,1.18+j*.065),(.55,.40,.06),
                      'sea' if j%2 else 'claret',angle=.04*j)
            _table(m,142.01,32.01,1.18,.46,.66)
            for j,mat in enumerate(('tealfabric','canvas','violet')):
                _roll(m,141.99,32.02,.82+j*.20,1.04,.10,.03,mat)
        elif mode=='dusk':
            m.part='黄昏·热食摊加摊'
            _table(m,15.94,60.04,1.91,1.06,.82,.025,True)
            for x in (15.47,16.18):
                m.cyl('加摊炖盅',(x,60.04,1.04),.22,.32,'tilepot',n=12)
                m.cyl('盅内热汤',(x,60.04,1.205),.18,.015,'honey',n=12)
                _steam(m,x,60.04,1.23)
            _meal(m,16.60,60.16,.89)
            m.part='黄昏·赤脚板外带小桌'
            for x,y in ((20.20,60.48),(23.00,60.20)):
                m.cyl('酒馆圆矮桌',(x,y,.64),.46,.08,'oak',n=12)
                m.cyl('圆桌短支柱',(x,y,.31),.075,.60,'timber',n=8)
                for a in (0,2*pi/3,4*pi/3):
                    m.beam('圆桌三脚',(x,y,.22),(x+.34*cos(a),y+.34*sin(a),.035),.065,'oldwood')
                _meal(m,x-.10,y,.69)
                _stool(m,x-.80,y+.05)
                _stool(m,x+.60,y+.58)
            m.part='黄昏·庄园门侧外带'
            _table(m,117.25,31.93,1.53,.62,.87,-.02,True)
            for j in range(3):_meal(m,116.78+j*.44,31.93,.94)
            _stool(m,118.73,32.44,.44)
        else:
            m.part='雨夜·木匠收摊'
            _furniture(m,True)
            m.part='雨夜·热食摊折架与油布'
            _cover(m,15.94,60.04,1.91,1.06,.92,.025,'sea')
            _folded(m,15.83,59.34,1.57,1.71)
            _roll(m,15.83,59.40,1.76,1.66,.11,0,'redfabric')
            _folded(m,21.97,58.35,.96,1.45)
            _roll(m,22.0,58.4,1.57,1.13,.095,0,'canvas')
            m.part='雨夜·檐下盖货'
            _cover(m,86.34,59.98,.84,.68,1.25,-.04,'olive')
            _cover(m,97.12,76.36,1.61,.69,.74,-.04,'sea')
            for j in range(2):_roll(m,142.0,32.02,.29+j*.20,1.05,.10,.03,'violet' if j else 'canvas')
            _folded(m,157.67,57.16,.59,1.23)
    finally:
        m.part=previous
