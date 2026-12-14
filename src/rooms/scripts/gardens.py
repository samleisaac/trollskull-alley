"""柯瑞隆之冠草药铺/弧顶花房与银梭裁缝铺的室内陈设。

只向传入 Builder 写家具与布景，不建立建筑壳、楼梯、相机或灯。
东侧 x9.10..10.77 全长通道保持空；入口均从南侧中点进入。
"""
from math import sin, cos, pi, tau, sqrt
from random import Random


LIGHT_FOCI = {
    ('T4', 1): [(3.6, 3.15, 1.45), (2.55, 10.15, 1.12), (7.30, 9.65, 2.00)],
    ('T4', 3): [(2.70, 6.50, 2.65), (7.30, 8.90, 2.00), (6.90, 2.90, 1.65)],
    ('A2', 1): [(3.00, 3.80, 1.55), (1.85, 8.15, 2.10), (7.55, 3.00, 2.10)],
}


def furnish(m, code, level):
    if (code, level) not in LIGHT_FOCI:
        raise ValueError('gardens 不负责此店铺楼层：%s / %s' % (code, level))
    rng = Random('alley-interior-%s-%s' % (code, level))

    def oval(name, x, y, z, sx, sy, sz, material, sides=12, rings=6):
        verts = [(x, y, z - sz / 2)]
        for j in range(1, rings):
            a = pi * j / rings
            for i in range(sides):
                b = tau * i / sides
                verts.append((x + sin(a) * cos(b) * sx / 2,
                              y + sin(a) * sin(b) * sy / 2, z - cos(a) * sz / 2))
        verts.append((x, y, z + sz / 2))
        faces = []
        for i in range(sides):
            k = (i + 1) % sides
            faces.append((0, 1 + k, 1 + i))
            for j in range(rings - 2):
                a = 1 + j * sides
                faces.extend(((a+i, a+k, a+sides+i), (a+k, a+sides+k, a+sides+i)))
            a = 1 + (rings - 2) * sides
            faces.append((a+i, a+k, len(verts)-1))
        m.mesh(name, verts, faces, material)

    def lathe(name, x, y, z, profile, material, n=14, sx=1, sy=1):
        verts = [(x + r * cos(tau*i/n) * sx, y + r * sin(tau*i/n) * sy, z+h)
                 for r, h in profile for i in range(n)]
        faces = [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i)
                 for j in range(len(profile)-1) for i in range(n)]
        m.mesh(name, verts, faces, material)

    def pot(x, y, radius=.28, height=.38, z=0, material='tilepot'):
        lathe('手制陶盆', x, y, z,
              [(radius*.62, .015), (radius*.69, height*.18),
               (radius*.96, height*.84), (radius, height),
               (radius*.82, height), (radius*.77, height*.77)], material)
        m.cyl('盆底', (x, y, z+.025), radius*.63, .05, material, 14)
        m.cyl('盆中暗土', (x, y, z+height*.79), radius*.77, .025, 'ash', 12)
        return z + height * .83

    def blade(name, origin, angle, length, width, rise, material):
        x, y, z = origin
        u = (cos(angle), sin(angle))
        v = (-sin(angle), cos(angle))
        verts = [(x, y, z),
                 (x+u[0]*length*.46+v[0]*width/2,
                  y+u[1]*length*.46+v[1]*width/2, z+rise*.70),
                 (x+u[0]*length*.54, y+u[1]*length*.54, z+rise*.82),
                 (x+u[0]*length*.46-v[0]*width/2,
                  y+u[1]*length*.46-v[1]*width/2, z+rise*.70),
                 (x+u[0]*length, y+u[1]*length, z+rise)]
        m.mesh(name, verts, [(0,1,2), (0,2,3), (1,4,2), (2,4,3)], material)
        m.beam(name+'叶脊', verts[0], verts[4], .012, 'leafb')

    def plant(x, y, size=.8, radius=.25, z=0, kind='herb'):
        soil = pot(x, y, radius, radius*1.45, z)
        if kind == 'fern':
            for i in range(7):
                a = i*tau/7 + .17
                tip = (x+cos(a)*size*.53, y+sin(a)*size*.53, soil+size*.36)
                m.beam('蕨叶中脉', (x,y,soil), tip, .018, 'leafb')
                for j in range(1, 5):
                    t = j/5
                    o = (x+(tip[0]-x)*t, y+(tip[1]-y)*t, soil+(tip[2]-soil)*t)
                    for side in (-1, 1):
                        blade('细羽蕨叶', o, a+side*.78, size*(.18-.024*j), .055*size,
                              .025, 'leafa' if j%2 else 'leafb')
            return
        trunk = size * (.83 if kind == 'silver' else .62)
        m.beam('银树皮幼干' if kind == 'silver' else '草木茎',
               (x,y,soil), (x+.035,y,soil+trunk),
               .045 if kind == 'silver' else .021, 'chalk' if kind == 'silver' else 'bark')
        for i in range(6 if size > 1.1 else 5):
            a = i*2.31 + rng.uniform(-.15,.15)
            t = .23 + i*.105
            start = (x+.035*t, y, soil+trunk*t)
            length = size*(.38 if kind == 'silver' else .36)
            blade('银树细叶' if kind == 'silver' else '阔药草叶', start, a,
                  length, size*.17, size*.18,
                  ('sage','leafc','leafb')[i%3] if kind == 'silver' else ('leafa','leafb','leafc')[i%3])
            if kind == 'flower' and i%2:
                xx, yy = start[0]+cos(a)*length*.87, start[1]+sin(a)*length*.87
                for j in range(5):
                    aa=j*tau/5
                    oval('紫花瓣',xx+cos(aa)*.045,yy+sin(aa)*.045,start[2]+size*.18,
                         .09,.07,.05,'violet',8,4)
                m.cyl('花中浅蕊',(xx,yy,start[2]+size*.18+.03),.023,.025,'honey',8)

    def stand(name, x, y, width, depth, height=.80):
        for dx in (-width*.41,width*.41):
            for dy in (-depth*.34,depth*.34):
                m.box(name+'桌腿',(x+dx,y+dy,height/2),(.08,.08,height),'timber')
        m.box(name+'案面',(x,y,height+.045),(width,depth,.09),'oak')
        m.box(name+'桌下枨',(x,y,.24),(width*.84,.065,.065),'beamlight')

    def stool(x,y,z=.42):
        m.cyl('磨旧圆凳',(x,y,z),.22,.08,'oak',14)
        for a in (0,tau/3,2*tau/3):
            m.beam('凳腿',(x+cos(a)*.18,y+sin(a)*.18,.03),
                   (x+cos(a)*.13,y+sin(a)*.13,z-.04),.055,'timber')

    def vial(x,y,z,material='glassgreen',size=1):
        lathe('草药小瓶',x,y,z,[(.045*size,0),(.065*size,.04*size),
              (.067*size,.18*size),(.028*size,.23*size),(.028*size,.29*size)],material,10)
        m.cyl('瓶口木塞',(x,y,z+.302*size),.033*size,.035*size,'crate',10)

    def teacup(x,y,z):
        lathe('法拉小茶杯',x,y,z,[(.040,.01),(.061,.035),(.073,.105),(.057,.105)],'ivory',12)
        m.cyl('浅琥珀茶汤',(x,y,z+.095),.052,.006,'honey',12)
        # 小耳与杯壁相连，避免实体杯把挡住俯视茶汤。
        for i in range(6):
            a,b=-pi/2+i*pi/6,-pi/2+(i+1)*pi/6
            m.beam('茶杯细耳',(x+.064+.034*cos(a),y,z+.057+.04*sin(a)),
                   (x+.064+.034*cos(b),y,z+.057+.04*sin(b)),.010,'bronze')

    def lantern(x,y,z):
        m.cyl('小铜灯底',(x,y,z+.035),.10,.065,'bronze',12)
        m.cyl('暖灯玻璃',(x,y,z+.17),.059,.21,'amber',12)
        for a in (0,pi/2,pi,pi*1.5):
            m.beam('灯骨',(x+.072*cos(a),y+.072*sin(a),z+.07),
                   (x+.072*cos(a),y+.072*sin(a),z+.29),.012,'iron')
        m.cyl('铜灯帽',(x,y,z+.30),.10,.045,'bronze',12)

    def cabinet(x,y,w,d,h):
        m.box('旧木柜身',(x,y,h/2),(w,d,h),'timber')
        m.box('木柜压顶',(x,y,h+.035),(w+.08,d+.07,.07),'oak')
        divisions=max(2,round(w/.72))
        for i in range(divisions):
            xx=x-w/2+(i+.5)*w/divisions
            m.box('窄抽屉面',(xx,y+d/2+.025,h*.62),(w/divisions-.025,.05,h*.46),'chestnut')
            m.box('铜拉手',(xx,y+d/2+.061,h*.69),(.14,.035,.025),'bronze')

    if code == 'T4' and level == 1:
        m.part='草药铺 · 弧角药柜与抓药案'
        cabinet(4.25,.69,7.6,.64,1.85)
        for z in (.53,1.13,1.91):
            m.box('药柜开放浅层板',(4.25,1.08,z),(7.45,.46,.065),'oak')
            for i in range(12):
                if i in (4,9):continue
                vial(.79+i*.60,1.11+rng.uniform(-.05,.05),z+.04,
                     ('glassgreen','tilepot','amber','seafoam')[i%4],rng.uniform(.85,1.22))
        counter=[(1.00,2.30),(3.20,2.12),(5.00,2.42),(5.43,2.76),
                 (5.35,3.17),(4.72,3.43),(2.54,3.52),(1.02,3.27)]
        m.prism('弧角草药柜',counter,.05,.91,'paint')
        m.prism('弧角厚橡木台',counter,.91,1.00,'oak')
        for x in (1.40,2.65,4.25):
            m.box('柜前浅木花框',(x,3.37,.49),(.75,.065,.60),'beamlight')
        m.cyl('药师铜秤脚',(3.80,2.82,1.08),.17,.10,'bronze',12)
        m.beam('药师小天平',(3.80,2.82,1.12),(3.80,2.82,1.57),.035,'bronze')
        m.beam('天平横梁',(3.45,2.82,1.50),(4.14,2.82,1.54),.025,'bronze')
        for x,z in ((3.48,1.33),(4.10,1.37)):
            m.beam('秤盘绳',(x,2.82,z+.17),(x,2.82,z+.02),.007,'rope')
            m.cyl('小秤盘',(x,2.82,z),.12,.023,'bronze',12)
        for x,y in ((1.49,2.71),(1.72,2.84),(4.63,2.88)):
            vial(x,y,1.02,'glassgreen',.86)
        m.box('敞开的包药纸',(2.70,2.93,1.014),(.54,.37,.015),'linen',-.13)
        for i in range(8):
            m.box('纸上干草叶',(2.68+rng.uniform(-.15,.15),2.94+rng.uniform(-.09,.09),1.029),
                  (.07,.024,.008),'sage',rng.uniform(-pi,pi))
        lantern(4.88,2.70,1.01)

        m.part='草药铺 · 不对称植栽与样品台'
        stand('西侧草木案',1.15,6.25,1.38,2.9,.64)
        for x,y,s in ((.82,5.24,.72),(1.34,6.01,.91),(.92,7.19,.60)):
            plant(x,y,s,.23,.73,'flower' if s>.8 else 'herb')
        m.cyl('样品圆木台',(6.96,5.28,.43),.65,.86,'timber',16)
        m.cyl('样品台石面',(6.96,5.28,.90),.71,.09,'mortar',16)
        for x,y in ((6.70,5.07),(7.19,5.33),(6.74,5.57)):
            plant(x,y,.41,.15,.955)
        plant(7.31,9.57,2.1,.47,0,'silver')
        m.cyl('银树皮搬盆底托',(7.31,9.57,.035),.56,.07,'oak',14)
        m.box('幼苗旁浇水铜壶',(7.91,10.27,.20),(.26,.25,.37),'patina')
        m.beam('浇水壶长嘴',(8.02,10.23,.27),(8.24,10.09,.45),.045,'bronze')
        m.part='法拉的茶角 · 两壶试茶'
        stand('旧茶案',2.53,10.13,1.55,.91,.69)
        stool(1.55,10.28);stool(3.23,11.04)
        m.box('折角麻布茶巾',(2.53,10.12,.786),(.85,.52,.012),'linen',.09)
        for x,y in ((2.22,10.06),(2.77,10.07)):
            lathe('法拉小茶壶',x,y,.80,[(.06,0),(.11,.05),(.12,.14),(.07,.20),(.055,.23)],'tilepot',14)
            m.cyl('小茶壶盖',(x,y,1.045),.068,.025,'bronze',12)
            m.beam('茶壶短嘴',(x+.09,y,.92),(x+.22,y,1.0),.033,'tilepot')
            teacup(x+.03,y+.27,.80)
        m.cyl('茶叶小碟',(3.01,10.0,.803),.12,.024,'ivory',12)
        lantern(1.91,9.97,.79)
        plant(.82,11.85,.72,.27)
        return

    if code == 'T4' and level == 3:
        m.part='弧顶花房 · 台地与育苗阶架'
        # 通过左低右高的种植岛构成大弧线，中央与东侧皆可通行。
        west=[(.85,4.63),(2.20,4.14),(3.67,4.80),(4.14,6.10),
              (3.80,7.88),(2.69,8.43),(1.03,7.82)]
        m.prism('西侧异形花床',west,.04,.36,'oldbrick')
        inset=[(x*.92+.19,y*.96+.25) for x,y in west]
        m.prism('花床暗土',inset,.36,.39,'ash')
        m.prism('东侧肾形高花坛',[(6.67,7.72),(7.35,7.22),(8.30,7.66),
                (8.62,8.95),(8.27,10.21),(7.43,10.51),(6.68,9.91),(6.53,8.86)],.03,.60,'mortar')
        for x,y,s in ((1.48,5.12,1.12),(2.42,6.19,2.15),(1.65,7.39,.97),(3.25,7.15,1.30)):
            plant(x,y,s,.27,.40,'fern' if s<1.5 else 'silver')
        for x,y,s,k in ((7.14,8.07,1.15,'flower'),(7.90,8.76,1.75,'herb'),
                         (7.23,9.65,.97,'fern')):
            plant(x,y,s,.25,.63,k)
        for row in range(3):
            y=.83+row*.57;z=.44+row*.41
            stand('北侧育苗阶架',4.1,y,6.0,.52,z)
            for j in range(6):
                x=1.51+j*.98+(row%2)*.15
                plant(x,y,.35+.12*((j+row)%3),.13,z+.10,
                      'flower' if (j+row)%5==0 else 'herb')
        m.part='弧顶花房 · 爬藤与吊篮'
        for y in (4.52,6.01):
            m.box('旧木藤架立柱',(8.46,y,1.25),(.07,.07,2.5),'timber')
        for z in (.67,1.20,1.77,2.34):
            m.beam('藤架横木',(8.46,4.52,z),(8.46,6.01,z),.045,'beamlight')
        for i in range(9):
            z=.36+i*.23;y=5.14+.34*sin(i*.72)
            m.beam('攀藤茎',(8.44,y,z),(8.44,5.14+.34*sin((i+1)*.72),z+.23),.019,'bark')
            blade('攀藤叶',(8.40,y,z),pi+rng.uniform(-.4,.4),.34,.16,.12,'leafb')
        for x,y in ((3.2,3.20),(6.9,5.50)):
            soil=pot(x,y,.23,.29,2.22,'crate')
            for a in (0,tau/3,2*tau/3):
                m.beam('吊篮细绳',(x+.21*cos(a),y+.21*sin(a),2.49),(x,y,3.07),.009,'rope')
                blade('吊篮垂叶',(x,y,soil),a,.48,.17,-.55,'leafa')
        m.part='弧顶花房 · 分苗工作与水钵'
        stand('分苗长案',7.16,3.21,2.38,.85,.83)
        plant(7.95,3.18,.47,.17,.93)
        for x in (6.35,6.66,7.04):
            pot(x,3.26,.13,.18,.93)
        m.box('育苗木浅盘',(7.12,3.11,.97),(.54,.38,.09),'crate',-.12)
        m.beam('分苗小铲柄',(6.59,3.01,.96),(7.02,3.04,.97),.025,'beamlight')
        m.box('小铲铜刃',(7.04,3.04,.97),(.14,.11,.025),'bronze',.08)
        lathe('花房浅水钵',2.0,3.10,.04,[(.43,0),(.61,.24),(.65,.40),(.55,.40),(.52,.24)],'patina',18,1.35,.90)
        m.cyl('水钵静水',(2.0,3.10,.37),.51,.018,'water',18)
        for x,y in ((1.07,10.05),(2.36,10.91),(3.67,10.38)):
            plant(x,y,.65+rng.random()*.35,.27,0,'fern')
        stool(7.19,4.28)
        lantern(7.79,3.27,.93)
        return

    # 银梭裁缝铺：后场裁剪、右后试衣、左前橱窗人台，中央通道贯通。
    def roll(x,y,z,length,radius,material,angle=0):
        n=14
        verts=[]
        for side in (-1,1):
            for i in range(n):
                a=i*tau/n
                verts.append((x+side*length/2*cos(angle)-sin(angle)*radius*cos(a),
                              y+side*length/2*sin(angle)+cos(angle)*radius*cos(a),z+radius*sin(a)))
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        m.mesh('织物卷',verts,faces,material)
        end=(x+length/2*cos(angle),y+length/2*sin(angle),z)
        for j in range(10):
            a,b=j*tau/10,(j+1)*tau/10
            r=radius*.64
            m.beam('卷布端面旧线',
                   (end[0]+.004*cos(angle)-sin(angle)*r*cos(a),end[1]+.004*sin(angle)+cos(angle)*r*cos(a),z+r*sin(a)),
                   (end[0]+.004*cos(angle)-sin(angle)*r*cos(b),end[1]+.004*sin(angle)+cos(angle)*r*cos(b),z+r*sin(b)),
                   .007,'linen')

    def dressform(x,y,material,skirt=False,angle=0):
        m.cyl('人台木底盘',(x,y,.07),.31,.14,'oak',14)
        m.cyl('人台细轴',(x,y,.68),.032,1.17,'bronze',10)
        profile=[(.16,.71),(.25,.96),(.16,1.19),(.25,1.42),(.29,1.58),(.11,1.70)]
        lathe('裁缝木人台',x,y,0,profile,'linen',14,1,.66)
        m.cyl('人台颈木钮',(x,y,1.76),.066,.14,'oak',12)
        if skirt:
            lathe('海蓝礼裙垂褶',x,y,0,[(.43,.28),(.38,.58),(.27,.96),(.17,1.19),(.25,1.43),(.27,1.56)],material,18,1,.80)
            for a in (0,.7,1.4,2.3,3.1,4.1,5.3):
                m.beam('礼裙银线',(x+.43*cos(a),y+.34*sin(a),.31),
                       (x+.17*cos(a),y+.135*sin(a),1.16),.008,'chalk')
        else:
            lathe('裁剪中的短礼装',x,y,0,[(.26,.88),(.24,1.07),(.17,1.20),(.25,1.43),(.27,1.59)],material,14,1,.71)
            for side in (-1,1):
                m.beam('礼装滚边',(x+side*.09,y-.18,.92),
                       (x+side*.035,y-.17,1.57),.014,'gold')
        m.beam('人台腰围软尺',(x-.20,y-.14,1.16),(x+.20,y-.14,1.16),.015,'canvas')

    m.part='银梭 · 布卷与旧木分格架'
    cabinet(4.24,.71,7.66,.62,1.10)
    for z in (1.18,1.77,2.36):
        m.box('布卷架横板',(4.24,.91,z),(7.70,.84,.065),'oak')
        for i in range(7):
            roll(1.03+i*1.05,.91,z+.20, .79,.18,
                 ('tealfabric','redfabric','canvas','violet','sea','linen','pine')[i],.02*(i%3-1))
    for x in (.43,3.2,5.7,8.05):
        m.box('布卷架立柱',(x,.54,1.29),(.08,.08,2.58),'timber')
    m.part='银梭 · 弧面裁衣案与手作工具'
    shape=[(1.10,3.14),(2.41,2.85),(4.66,3.09),(4.98,3.52),
           (4.65,4.11),(3.40,4.42),(1.30,4.13)]
    for x,y in ((1.52,3.36),(4.45,3.52),(1.72,3.97),(4.06,4.05)):
        m.box('裁衣案腿',(x,y,.43),(.12,.12,.86),'timber')
    m.prism('弧形裁衣厚板',shape,.86,.97,'oak')
    m.mesh('摊开的孔雀绿衣料',[(1.52,3.17,.982),(3.62,3.26,.982),(3.92,3.93,.982),
             (2.81,4.19,.982),(1.58,3.95,.982)],[(0,1,2,3,4)],'tealfabric')
    m.box('斜放纸样',(3.05,3.53,.991),(.61,.43,.012),'linen',.14)
    for i in range(5):
        m.box('纸样淡划线',(2.87+i*.08,3.55,1.000),(.008,.29,.003),'ash',.14)
    for side in (-1,1):
        m.beam('银剪刀刃',(3.86,3.66,1.01),(4.14,3.66+side*.085,1.01),.022,'chalk')
        lathe('剪刀细耳',3.78,3.66+side*.064,1.002,[(.043,0),(.046,.018),(.029,.018),(.028,0)],'bronze',10)
    for i,color in enumerate(('redfabric','canvas','pine','linen','violet')):
        m.cyl('线轴木芯',(1.68+i*.18,3.28,1.055),.036,.17,'oak',10)
        m.cyl('彩色丝线轴',(1.68+i*.18,3.28,1.055),.052,.12,color,12)
    m.cyl('红丝绒针包',(4.36,3.46,1.034),.103,.074,'redfabric',12)
    for i in range(7):
        m.beam('针包细银针',(4.36+.075*cos(i),3.46+.075*sin(i),1.06),
               (4.36+.085*cos(i),3.46+.085*sin(i),1.13),.003,'chalk')
    m.box('熨烫折巾',(4.23,3.99,1.015),(.52,.23,.055),'linen',-.11)
    m.prism('旧熨斗',[(4.01,3.97),(4.35,3.94),(4.27,4.10)],1.047,1.16,'iron')
    m.beam('熨斗拱把',(4.08,3.99,1.16),(4.27,3.99,1.27),.045,'timber')
    stool(2.55,5.19)
    lantern(1.31,3.62,.98)

    m.part='银梭 · 可进入试衣隔间'
    for x,y in ((6.35,1.40),(8.72,1.40),(6.35,4.45),(8.72,4.45)):
        m.box('试衣细木柱',(x,y,1.04),(.065,.065,2.08),'timber')
    for x in (6.35,8.72):
        m.box('试衣侧屏',(x,2.92,.98),(.045,3.02,1.96),'pine')
    m.box('试衣后屏',(7.54,1.40,.98),(2.38,.045,1.96),'pine')
    m.beam('帘杆',(6.34,4.45,2.1),(8.73,4.45,2.1),.027,'bronze')
    for x in (6.51,6.69,6.88,8.41,8.58):
        m.box('向两边收起的试衣帘',(x,4.44,1.12),(.16,.07,1.86),'redfabric')
        m.box('试衣帘褶高光',(x-.045,4.39,1.14),(.024,.02,1.80),'claret')
    m.cyl('试衣矮圆台',(7.54,3.05,.08),.76,.16,'oak',18)
    m.box('试衣镜铜框',(6.42,2.62,1.15),(.09,1.11,1.73),'bronze')
    m.box('试衣镜面',(6.477,2.62,1.15),(.018,.94,1.55),'glass')
    m.part='银梭 · 橱窗三具礼装与候客角'
    dressform(1.17,7.30,'sea',True)
    dressform(2.66,8.08,'redfabric',False)
    dressform(1.15,9.03,'violet',False)
    stand('候客长凳',7.63,7.39,.61,1.80,.40)
    m.box('长凳柔软座垫',(7.63,7.39,.49),(.57,1.72,.11),'tealfabric')
    m.box('长凳木靠背',(7.95,7.39,.77),(.07,1.77,.55),'chestnut')
    cabinet(7.41,9.12,1.85,.53,.75)
    roll(7.1,9.12,.98,.63,.13,'canvas',.18)
    plant(8.28,8.90,.45,.16,.84,'flower')
    lantern(7.84,9.08,.84)
