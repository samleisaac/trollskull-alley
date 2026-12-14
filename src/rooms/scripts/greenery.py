"""在既有家具之后增补植栽与使用中的生活陈设；不改变壳、动线或照明。"""
from math import sin, cos, pi, tau
from random import Random


ROOMS = {('T4', 1), ('T4', 2), ('T4', 3), ('A2', 1), ('A2', 2)}


def enrich(m, code, level):
    if (code, level) not in ROOMS:
        return
    rng = Random('greenery-and-textiles-%s-%s' % (code, level))

    def profile(name, x, y, z, rows, material, n=12):
        vs=[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z+h) for r,h in rows for i in range(n)]
        fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
            for j in range(len(rows)-1) for i in range(n)]
        m.mesh(name,vs,fs,material)

    def leaf(name, x, y, z, angle, length, width, rise, material):
        # 有拱脊与扭转的宽叶，而非直立三角纸片；较大的轮廓供远看辨认。
        vs=[]
        for j,t in enumerate((0,.22,.52,.80,1)):
            half=width*.5*sin(pi*t)**.70
            zz=z+rise*t+.10*length*sin(pi*t)
            for side in (-1,0,1):
                offset=side*half
                bend=.055*length*sin(t*pi)*sin(angle*1.7)
                vs.append((x+cos(angle)*length*t-sin(angle)*(offset+bend),
                           y+sin(angle)*length*t+cos(angle)*(offset+bend),
                           zz-(abs(side)*.075*length*sin(pi*t))))
        fs=[]
        for j in range(4):
            for i in range(2):
                a=j*3+i
                fs.extend(((a,a+1,a+4),(a,a+4,a+3)))
        m.mesh(name,vs,fs,material)
        for j in range(4):
            m.beam('宽叶浅脊',vs[j*3+1],vs[(j+1)*3+1],.009,'leafb')

    def planter(x,y,r=.30,h=.44,z=0):
        profile('旧陶盆',x,y,z,[(r*.62,.02),(r*.80,h*.44),(r,h*.94),(r,h),(r*.82,h),(r*.76,h*.79)],'tilepot',14)
        m.cyl('陶盆底',(x,y,z+.025),r*.64,.05,'tilepot',12)
        m.cyl('盆内土',(x,y,z+h*.79),r*.76,.025,'ash',12)
        return z+h*.83

    def foliage(x,y,z,size=.9,height=1.2,kind='broad',angle=0):
        m.beam('植株主茎',(x,y,z),(x+.025,y,z+height*.84),.033,'bark')
        count=8 if kind=='broad' else 6
        for i in range(count):
            a=angle+i*2.399+rng.uniform(-.12,.12)
            t=.12+i*.085
            length=size*(.83 if kind=='broad' else .58)*(1-.025*i)
            material=('leafa','leafb','leafc')[i%3]
            if kind=='silver':material=('grey','sage','chalk')[i%3]
            leaf('层叠大药叶' if kind=='broad' else '银蓝叶片',x,y,z+height*t,a,length,
                 length*(.50 if kind=='broad' else .32),height*.32,material)

    def potplant(x,y,size=.8,height=1.15,r=.27,z=0,kind='broad'):
        soil=planter(x,y,r,r*1.45,z)
        foliage(x,y,soil,size,height,kind,rng.uniform(0,tau))

    def bloom(x,y,z,size=.17):
        for i in range(6):
            a=i*tau/6
            leaf('银蓝奇花花瓣',x,y,z,a,size,size*.54,.08,'grey' if i%2 else 'chalk')
        m.cyl('奇花淡紫花蕊',(x,y,z+.046),size*.20,.052,'violet',10)

    def basket(x,y,r=.31,h=.37,z=0,material='rope'):
        profile('开口编篮',x,y,z,[(r*.73,.02),(r*.91,h*.5),(r,h),(r*.85,h),(r*.79,h*.78)],material,14)
        m.cyl('篮中衬底',(x,y,z+h*.75),r*.78,.025,'canvas',12)
        for j in range(3):
            zz=z+h*(.24+j*.29)
            for i in range(12):
                a,b=i*tau/12,(i+1)*tau/12
                rr=r*(.80+j*.06)
                m.beam('篮身横篾',(x+rr*cos(a),y+rr*sin(a),zz),
                       (x+rr*cos(b),y+rr*sin(b),zz),.015,'beamlight')
        return z+h*.80

    def bundle(x,y,z,length=.58,angle=0):
        # 上方结绳、下方参差草穗；每束有独立长度和稍偏的吊向。
        m.beam('干草束吊绳',(x,y,z+.12),(x,y,z),.009,'rope')
        for i in range(7):
            a=i*tau/7+angle
            dx,dy=.06*cos(a),.06*sin(a)
            end=(x+dx*1.8,y+dy*1.8,z-length*rng.uniform(.78,1.05))
            m.beam('垂挂干草茎',(x+dx*.2,y+dy*.2,z),end,.011,'honey')
            leaf('垂挂干叶',end[0],end[1],end[2]+.11,a,.15,.055,-.09,
                 ('olive','sage','honey')[i%3])
        m.cyl('干草束绳结',(x,y,z-.08),.058,.04,'rope',10)

    def sack(x,y,z=.0,size=.44):
        profile('皱麻药材袋',x,y,z,[(size*.25,.01),(size*.46,size*.20),
                (size*.43,size*.69),(size*.25,size*.90),(size*.19,size)],'canvas',12)
        m.cyl('麻袋扎口',(x,y,z+size*.91),size*.21,.035,'rope',10)
        for i in range(5):
            a=i*tau/5
            m.beam('麻袋收口折痕',(x+size*.41*cos(a),y+size*.41*sin(a),z+size*.66),
                   (x+size*.19*cos(a),y+size*.19*sin(a),z+size*.97),.012,'linen')

    def cloth(name,x,y,z,w,d,material,angle=0,drop=0):
        # 小块布料/衣片的软褶，非铺地毯；边缘缺口与重力垂落可见。
        n=6;vs=[]
        for j in range(n+1):
            v=(j/n-.5)*d
            for i in range(n+1):
                u=(i/n-.5)*w
                u+=.027*sin(j*1.3+i*.8)
                h=z+.018*sin(i*1.9+j*.55)+.012*cos(j*1.7)
                h-=drop*max(0,(j/n-.63)/.37)
                vs.append((x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),h))
        fs=[]
        for j in range(n):
            for i in range(n):
                a=j*(n+1)+i
                fs.extend(((a,a+1,a+n+2),(a,a+n+2,a+n+1)))
        m.mesh(name,vs,fs,material)

    def folds(x,y,z,w=.65,d=.43,count=5):
        colors=('canvas','redfabric','tealfabric','violet','linen','pine')
        for i in range(count):
            a=.035*sin(i*2.1)
            m.box('错叠折布',(x+.025*sin(i),y+.018*cos(i*1.7),z+.032+i*.061),
                  (w-i*.018,d,.059),colors[i%len(colors)],a)
            m.box('折布柔软翻边',(x,y+d*.48,z+.036+i*.061),
                  (w*.91-i*.018,.025,.035),colors[i%len(colors)],a)

    def spool(x,y,z,r=.065,h=.15,tone='redfabric'):
        m.cyl('线轴木芯',(x,y,z+h/2),r*.42,h+.045,'crate',10)
        m.cyl('绕满的旧丝线',(x,y,z+h/2),r,h,tone,12)
        for zz in (z-.005,z+h+.005):m.cyl('线轴木沿',(x,y,zz),r*1.13,.02,'beamlight',12)

    if code=='T4' and level==3:
        m.part='增补 · 花房丛生大叶与层层花床'
        for x,y,size,h in ((1.18,5.8,.80,1.1),(1.48,6.60,.90,1.4),(2.12,4.95,.96,1.5),
                           (2.95,5.20,1.02,1.6),(3.23,6.20,.88,1.1),(3.05,7.53,.86,1.2),
                           (2.04,7.67,.74,1.0),(1.38,7.28,.69,.9)):
            foliage(x,y,.405,size,h,'broad',rng.random()*tau)
        for x,y,size,h in ((7.12,8.52,.88,1.6),(7.70,9.48,.83,1.25),
                           (7.40,9.94,.72,1.0),(7.98,8.04,.65,1.2)):
            foliage(x,y,.64,size,h,'broad',rng.random()*tau)
        for x,y,z in ((7.00,8.15,1.65),(7.63,9.22,1.92),(7.92,9.84,1.47),
                       (2.9,5.19,1.85),(1.8,7.15,1.42)):
            m.beam('银蓝花梗',(x,y,z-.72),(x+.06,y,z),.023,'sage')
            bloom(x+.06,y,z,.22)
        potplant(.92,9.02,.78,2.05,.31)
        potplant(3.34,11.69,.95,2.0,.36,kind='silver')
        # 空花床下增一圈不齐的蕨叶，不在中央通道撒盆。
        for x,y in ((1.03,4.80),(3.63,7.10),(6.87,10.13),(8.28,9.53)):
            for i in range(4):
                leaf('花床边缘舒展叶',x,y,.49 if x<5 else .73,i*tau/4+.4,.38,.14,.16,'leafb')
        m.part='增补 · 花房悬吊绿萝与攀缘藤'
        for x,y in ((3.2,3.2),(6.9,5.5)):
            for j in range(5):
                a=j*tau/5
                px,py=x+.14*cos(a),y+.14*sin(a)
                for i in range(7):
                    t=i/6;z=2.48-t*(.98+.12*(j%2))
                    xx=px+.15*sin(i*.71+j);yy=py+.12*cos(i*.61+j)
                    if i:
                        m.beam('绿萝垂藤',prev,(xx,yy,z),.013,'bark')
                    leaf('绿萝心形大叶',xx,yy,z,a+(i%2)*pi,.24,.18,-.06,
                         'leafa' if (i+j)%2 else 'leafb')
                    prev=(xx,yy,z)
        for i in range(15):
            x=1.05+i*.48;z=2.25+.28*sin(i*.54)
            if i:m.beam('后窗横生藤',previous,(x,.30,z),.025,'bark')
            leaf('后窗攀缘大叶',x,.32,z,pi/2,.34,.23,.13,'leafb' if i%2 else 'leafa')
            previous=(x,.30,z)
        m.part='增补 · 育苗案下的土袋与栽培篮'
        sack(7.80,3.16,.03,.52);sack(7.35,3.11,.03,.43)
        basket(6.39,3.17,.25,.30)
        return

    if code=='T4' and level==1:
        m.part='增补 · 药铺垂挂草束'
        m.beam('墙边晾草木杆',(.48,2.05,2.52),(.48,7.39,2.52),.055,'timber')
        for i,y in enumerate((2.23,3.62,5.05,6.75)):
            bundle(.59,y,2.42,.62+.09*(i%2),i*.4)
        m.part='增补 · 药柜包药纸与密藏陶罐'
        for x,z in ((3.19,.57),(6.19,.57),(3.19,1.17),(6.19,1.95)):
            for j in range(3):
                m.box('捆好的小药包',(x+.025*j,1.14,z+.035+j*.064),
                      (.29-j*.015,.24,.06),'linen' if j%2 else 'canvas',.07*j)
                m.beam('药包细扎绳',(x-.13,1.15,z+.067+j*.064),
                       (x+.13,1.15,z+.067+j*.064),.008,'rope')
        for x,y,z,h in ((1.12,1.10,1.95,.40),(5.18,1.11,1.95,.33),
                         (7.18,1.13,.57,.38)):
            profile('磨旧储药陶罐',x,y,z,[(.11,0),(.17,h*.25),(.16,h*.73),(.09,h),(.07,h)],'tilepot',14)
            m.cyl('储药木封口',(x,y,z+h+.018),.10,.035,'oak',12)
        m.part='增补 · 入货麻袋与药草篮'
        for x,y,z,s in ((6.72,1.92,0,.61),(7.48,2.10,0,.48),(.64,8.61,0,.53),
                         (1.12,8.88,0,.46),(7.63,11.65,0,.58)):
            sack(x,y,z,s)
        for x,y in ((7.99,2.13),(.88,8.20),(7.23,11.65)):
            top=basket(x,y,.28,.34)
            for i in range(5):
                leaf('篮中干药草',x,y,top,i*tau/5,.21,.06,.11,('sage','olive','honey')[i%3])
        potplant(8.12,5.80,.62,1.05,.24)
        return

    if code=='T4' and level==2:
        m.part='增补 · 晾草起居室西侧备茶架'
        for x in (.49,1.88):m.box('小茶架柱',(x,5.30,.70),(.07,.07,1.40),'timber')
        for j in range(3):
            z=.31+j*.43
            m.box('晒盘层板',(1.18,5.30,z),(1.53,.62,.07),'oak')
            for x in (.82,1.47):
                top=basket(x,5.30,.235,.10,z+.05)
                for i in range(5):
                    leaf('晒盘草叶',x,5.30,top,i*tau/5,.16,.045,.015,'sage' if (j+i)%2 else 'honey')
        m.part='增补 · 房梁侧的丰厚干草'
        m.beam('西侧悬草杆',(.45,6.24,2.53),(.45,10.80,2.53),.05,'timber')
        for j,y in enumerate((6.45,7.05,9.63,10.42)):
            bundle(.60,y,2.42,.59+j*.035,j*.4)
        m.part='增补 · 分拣草木与日常布篮'
        for x in (6.40,8.20):
            for y in (8.62,9.27):m.box('分拣案腿',(x,y,.39),(.08,.08,.78),'timber')
        m.box('分拣旧木案',(7.30,8.95,.82),(2.14,.91,.09),'oak')
        for x,y in ((6.72,8.91),(7.45,8.99)):
            top=basket(x,y,.24,.105,.87)
            for i in range(4):leaf('新分拣叶',x,y,top,i*tau/4,.16,.05,.02,'olive')
        cloth('案边垂下麻巾',7.88,8.98,.91,.48,.91,'linen',.03,.30)
        for x,y in ((6.72,9.0),(7.35,9.0)):sack(x,y,0,.46)
        basket(1.18,10.73,.34,.40)
        folds(1.18,10.73,.34,.48,.37,3)
        sack(2.61,11.65,0,.55)
        potplant(7.80,11.17,.59,.89,.25)
        return

    # 两层裁缝铺：叠布既有重量也有软褶，裁片仅在工作区边缘。
    if code=='A2' and level==1:
        m.part='增补 · 裁缝前店堆布与软帷'
        for x,y,z,w,d,n in ((.85,5.63,.04,.71,.52,6),(1.52,5.83,.04,.59,.44,4),
                             (3.77,6.78,.04,.68,.43,5),(3.26,1.65,.04,.56,.39,3)):
            folds(x,y,z,w,d,n)
        top=basket(2.91,6.11,.31,.34)
        cloth('布篮外搭的淡麻布',2.98,6.13,top+.16,.55,.59,'linen',.15,.30)
        for x,y,t in ((3.30,6.40,'redfabric'),(3.92,4.70,'tealfabric'),(3.99,7.33,'canvas')):
            cloth('落在案边的小裁片',x,y,.052,.42,.24,t,rng.uniform(-.6,.6))
        for i in range(5):spool(3.55+i*.10,6.65,.35,.04,.11,('redfabric','linen','violet')[i%3])
        m.beam('墙边挂披肩木杆',(.34,4.93,2.17),(.34,6.64,2.17),.04,'timber')
        for i,y in enumerate((5.15,5.72,6.29)):
            # 披肩薄片贴着西墙垂下，不覆盖人台或行走区。
            vs=[(.40,y-.20,2.11),(.40,y+.20,2.11),(.43,y+.17,1.23-.12*i),
                (.51,y,1.18-.12*i),(.44,y-.18,1.25-.12*i)]
            m.mesh('待改披肩',vs,[(0,1,2,3,4)],('violet','canvas','sea')[i])
        return

    if code=='A2' and level==2:
        m.part='增补 · 裁剪间成摞待用布'
        for x,y in ((.53,4.83),(2.32,4.83),(.53,5.44),(2.32,5.44)):
            m.box('备料案脚',(x,y,.32),(.08,.08,.64),'timber')
        m.box('矮备料案',(1.43,5.13,.69),(2.05,.78,.10),'oak')
        folds(.87,5.13,.75,.69,.52,5)
        folds(1.77,5.18,.75,.73,.49,7)
        cloth('矮案垂布',1.32,5.46,.77,.18,.63,'canvas',0,.49)
        m.part='增补 · 后窗布样与散开的裁片'
        m.beam('布样杆',(2.08,.47,2.5),(4.16,.47,2.5),.04,'timber')
        for i,x in enumerate((2.36,3.05,3.75)):
            vs=[(x-.23,.50,2.46),(x+.23,.50,2.46),(x+.21,.55,1.48),
                (x,.59,1.40-.12*(i%2)),(x-.22,.55,1.51)]
            m.mesh('垂挂布样',vs,[(0,1,2,3,4)],('redfabric','tealfabric','linen')[i])
        for x,y,t in ((4.25,3.78,'linen'),(3.80,5.81,'violet'),(3.91,8.99,'tealfabric')):
            cloth('细小裁衣余片',x,y,.052,.41,.27,t,rng.uniform(-.7,.7))
        m.part='增补 · 绣工卷线与满布篮'
        top=basket(4.02,8.69,.30,.37)
        cloth('篮中卷布垂边',4.04,8.69,top+.16,.47,.57,'tealfabric',.1,.25)
        for i,x in enumerate((.67,.86,1.05,1.55,1.75,1.95)):
            spool(x,5.04,1.06 if i<3 else 1.182,.047,.14,('redfabric','violet','linen')[i%3])
        for i in range(4):
            spool(3.72+i*.13,8.52,.026,.047,.13,('canvas','sea','redfabric','violet')[i])
        folds(7.86,9.46,.04,.72,.43,5)
