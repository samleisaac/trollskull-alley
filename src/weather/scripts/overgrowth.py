"""北区旧街的窗花、畦边和院内衣绳。整街米制图纸坐标。"""
from math import atan2, cos, hypot, pi, sin
from random import Random


GREENS = ('leafa', 'leafb', 'leafc', 'olive', 'sage')


def leaf(m, pos, size, angle, lean, color, broad=.41):
    x, y, z = pos
    c, s = cos(angle), sin(angle)
    def at(u, v, h):
        return x + c * u - s * v, y + s * u + c * v, z + h
    d = size
    w = d * broad
    points = [at(0., 0., 0.), at(.27*d, -w*.77, lean*.26), at(.56*d, -w, lean*.50),
              at(d, 0., lean), at(.53*d, w*.94, lean*.45), at(.23*d, w*.62, lean*.22),
              at(.49*d, .013*d, lean*.52 + d*.111)]
    m.mesh('有折脊的叶', points, [(j, (j+1) % 6, 6) for j in range(6)], color)


def flower(m, pos, size, turn, color):
    x, y, z = pos
    n = 5
    points = [(x, y, z)]
    for j in range(n * 4):
        angle = turn + j * pi / (2*n)
        radius = size * (.99 if j % 4 in (1, 2) else .51)
        points.append((x + radius*cos(angle), y + radius*sin(angle), z + size * (.43 if j % 4 in (1, 2) else .26)))
    m.mesh('五瓣花冠', points, [(0, j + 1, (j + 1) % (n*4) + 1) for j in range(n*4)], color)
    m.cyl('花蕊', (x, y, z + size*.22), size*.22, size*.15, 'honey', n=5)


def herb(m, x, y, z, h, spread, seed, count=5, bloom=None, wet=False, dew=False):
    rng = Random(seed)
    for j in range(count):
        angle = j * 2.40 + rng.uniform(-.5, .5)
        r = spread * rng.uniform(.28, .70)
        dx, dy = r*cos(angle), r*sin(angle)
        ht = h*rng.uniform(.66, 1.)
        tip = (x + dx, y + dy, z + ht)
        m.beam('弯生的草木茎', (x, y, z), (x + dx*.43, y + dy*.43, z + ht*.52), max(.010, h*.029), 'bark')
        m.beam('弯生的草木茎', (x + dx*.43, y + dy*.43, z + ht*.52), tip, max(.009, h*.022), 'olive')
        for k in range(2):
            t = .37 + k*.31
            loc = (x + dx*t, y + dy*t, z + ht*t)
            size = spread*rng.uniform(.30, .57)
            heading = angle + (1 if k else -1)*rng.uniform(.52, 1.48)
            lift = h*rng.uniform(.03, .23)
            leaf(m, loc, size, heading, lift, GREENS[(seed + k + j) % (3 if wet else 5)], .27 if seed % 3 else .43)
            if dew and (j+k)%3 == 0:
                xx,yy,zz = (loc[0]+size*.49*cos(heading),loc[1]+size*.49*sin(heading),
                            loc[2]+lift*.52+size*.111)
                m.mesh('叶脊晨露的微小亮面',[(xx-.018,yy-.012,zz),(xx+.022,yy-.006,zz),
                       (xx+.007,yy+.021,zz),(xx-.003,yy-.002,zz+.030)],
                       [(0,2,1),(0,1,3),(0,3,2),(1,2,3)],'seafoam')
        if bloom and j % 4 != 2:
            flower(m, tip, h*rng.uniform(.17,.25), angle, bloom[(j+seed) % len(bloom)])
        else:
            leaf(m, tip, spread*.49, angle, h*.15, GREENS[(seed+j+1) % (3 if wet else 5)])


def wall_frame(p, q):
    dx, dy = q[0]-p[0], q[1]-p[1]
    distance = hypot(dx, dy)
    u, v = dx/distance, dy/distance
    def at(t, out, z):
        return p[0]+u*t+v*out, p[1]+v*t-u*out, z
    return at, distance, atan2(v, u)


def ivy(m, p, q, bottom, height, seed, stems, hang=False, wet=False):
    at, length, angle = wall_frame(p, q)
    rng = Random(seed)
    for j in range(stems):
        start = length*(j+.37)/(stems+.13)
        h = height*rng.uniform(.71, 1.03)
        sign = -1 if j % 2 else 1
        knots = []
        for k in range(10):
            t = k/9
            t0 = start + sign*length*.20*sin(t*pi*.63) + .121*cos(t*8+j)
            z = bottom + (-1 if hang else 1)*t*h
            knots.append((t0, .065+.085*sin(t*pi), z))
        for k,(a,b) in enumerate(zip(knots, knots[1:])):
            m.beam('贴墙攀行的木质老藤', at(*a), at(*b), max(.013, (.042 if not hang else .023)-k*.003), 'bark')
            count = rng.randrange(2, 5 if not wet else 6)
            for idx in range(count):
                t = (idx+.7)/(count+.2)
                u = a[0]+t*(b[0]-a[0])
                d = a[1]+t*(b[1]-a[1])
                zz = a[2]+t*(b[2]-a[2])
                step = (1 if idx % 2 else -1)*rng.uniform(.069,.245)
                end_z = zz+rng.uniform(-.141,.162)
                drift = rng.uniform(-.144,.093)
                end_z = max(end_z,.013-min(0.,drift))
                end = at(u+step,d+rng.uniform(.044,.126),end_z)
                trunk = at(u,d,zz)
                if idx == 0:
                    m.beam('主藤叶柄', trunk, end, .012, 'olive')
                else:
                    xx,yy,ee = end
                    m.mesh('细藤叶柄', [trunk,(xx+.006,yy,ee),(xx-.006,yy,ee),(xx,yy,ee+.006)],
                           [(0,1,3),(0,3,2),(0,2,1),(1,2,3)],'olive')
                leaf(m, end, rng.uniform(.114,.246), angle + (pi if step<0 else 0)+rng.uniform(-.38,.38),
                     drift, GREENS[(seed+j+k+idx) % (3 if wet else 5)], .43)


def pot(m, x, y, z, scale, shade):
    for radius, bottom, top in ((.214,.015,.06),(.254,.056,.322),(.292,.314,.388)):
        m.cyl('厚壁花盆', (x,y,z+(bottom+top)*scale/2), radius*scale, (top-bottom)*scale, shade, n=12)
    m.cyl('盆内筛过的泥', (x,y,z+.382*scale), .237*scale, .034*scale, 'ash', n=12)
    return z+.403*scale


def wall_box(m, p, q, z, width, seed, bloom, tall=False):
    at, length, angle = wall_frame(p,q)
    mid = length/2
    m.box('窗沿花箱的木背', at(mid,.132,z+.16), (width,.224,.312), 'chestnut', angle)
    m.box('窗沿花箱的前板', at(mid,.351,z+.163), (width,.077,.27), 'oak', angle)
    m.box('窗沿花箱的底', at(mid,.218,z+.043), (width,.382,.082), 'oldwood', angle)
    m.box('窗沿花箱的覆土', at(mid,.230,z+.257), (width-.075,.218,.067), 'ash', angle)
    for edge in (-1,1):
        m.box('花箱铁托', at(mid+edge*width*.34,.236,z-.021), (.075,.348,.137), 'iron', angle)
        m.box('端封板', at(mid+edge*width*.465,.221,z+.159), (.08,.340,.246), 'timber', angle)
    count = max(3, round(width/.36))
    for j in range(count):
        x,y,zz = at(mid+width*((j+.52)/count-.5),.267-(.04 if j%3==0 else 0.),z+.285)
        herb(m,x,y,zz, (.46 if tall else .32)+.064*(j%3),.34+.025*(j%2),seed+j,4,bloom)


def basket(m,x,y,z,drop,seed,bloom):
    r=.326
    tip=z-drop
    m.cyl('吊篮编底', (x,y,tip-.215), .196,.118,'rope', n=13)
    m.cyl('吊篮编腹', (x,y,tip-.095), .277,.198,'canvas', n=13)
    m.cyl('吊篮箍口', (x,y,tip+.018), r,.071,'rope', n=16)
    m.cyl('吊篮覆土', (x,y,tip+.041), .278,.028,'ash', n=15)
    for k in range(6):
        a=k*pi/3 + seed*.37
        xx,yy=x+.294*cos(a),y+.294*sin(a)
        if k%2==0:
            m.beam('吊篮三根麻索',(xx,yy,tip+.04),(x,y,z+.003),.022,'rope')
        herb(m, .53*x+.47*xx,.53*y+.47*yy,tip+.048,.274+(k%3)*.063,.37,seed+k,4,bloom if k%3!=2 else None)
        if k%2==1:
            out=(x+.443*cos(a),y+.443*sin(a),tip-.194)
            m.beam('越过篮边的垂柄',(xx,yy,tip+.10),out,.022,'olive')
            leaf(m,out,.233,a,-.193,'leafb',.38)
    m.cyl('吊环木铆',(x,y,z+.029),.045,.081,'iron',n=9)


def patch(m, x, y, size, seed, z=.015, wet=False, count=8):
    rng=Random(seed)
    colors=('leafa','olive','ash','leafb') if wet else ('olive','sage','leafa','leafb','bark')
    for j in range(count):
        ang = rng.uniform(0.,2*pi)
        r = size*rng.uniform(.09,.94)
        xx,yy=x+cos(ang)*r,y+sin(ang)*r
        rad=size*rng.uniform(.10,.24)
        tri=[(xx+cos(ang+k*2*pi/5)*rad*rng.uniform(.7,1.28),yy+sin(ang+k*2*pi/5)*rad)
             for k in range(5)]
        m.mesh('石缝不规则苔斑',[(a,b,z) for a,b in tri]+[(xx+.019,yy-.024,z+rng.uniform(.011,.043))],
               [(k,(k+1)%5,5) for k in range(5)],colors[j % len(colors)])
        if j%2==0:
            leaf(m,(xx,yy,z+.031),.069+rng.uniform(0.,.116),ang,.014,('oldbrick','sage','gold','clay','olive')[j%5])


def rake_border(m,x,y,size,seed):
    rng=Random(seed)
    n=11
    shape=[(x+size*.98*cos(i*2*pi/n)*rng.uniform(.88,1.10),
            y+size*.41*sin(i*2*pi/n)*rng.uniform(.91,1.10)) for i in range(n)]
    m.prism('板根小畦的露土',shape,.008,.060,'bark')
    for i,(a,b) in enumerate(zip(shape,shape[1:]+shape[:1])):
        if i%4!=2:
            m.beam('断续矮石边',(*a,.071),(*b,.071),.132 if i%2 else .10,'mortar')
    for i in range(5):
        herb(m,x+size*(i/5-.4),y+.05*cos(i*2),.058,.25+.12*(i%3),.41,seed+i,5)


def common(m):
    m.part='共用 · 庄园花畦与攀藤'
    # 正门在 x=111.24；藤与花畦保持在它西边，侧院门另在 y=52.18。
    ivy(m,(105.32,34.026),(107.10,34.026),.035,4.57,43,6)
    ivy(m,(98.93,46.21),(98.93,42.47),.036,.99,67,5)
    rake_border(m,100.22,45.11,.88,12)
    rake_border(m,101.06,54.02,1.21,7)
    wall_box(m,(106.92,33.936),(108.10,33.936),4.416,1.20,16,('chalk','claret'))
    wall_box(m,(117.82,33.963),(119.14,33.963),4.418,1.21,29,('linen','violet'))
    for i,(x,y) in enumerate(((99.78,44.31),(99.63,46.77),(104.66,49.23),(106.93,53.70))):
        z=pot(m,x,y,.04,1.05-i*.11,'tilepot')
        herb(m,x,y,z,.41+i*.055,.49,10+i,7,('chalk','leafc') if i==0 else None)
    m.part='共用 · 书龙窗花、旧酒馆藤与药草'
    wall_box(m,(81.76,60.068),(80.19,60.068),3.703,1.32,7,('claret','linen'))
    wall_box(m,(85.12,60.071),(83.69,60.071),3.711,1.17,12,('violet','linen'),True)
    ivy(m,(78.02,59.072),(77.59,59.072),.043,2.72,14,4)
    ivy(m,(12.01,58.533),(11.79,58.533),.042,2.78,61,4)
    basket(m,20.41,58.67,3.285,.544,17,('claret','ivory'))
    wall_box(m,(22.72,56.869),(21.66,56.869),4.669,1.07,16,('linen','redfabric'))
    basket(m,95.77,77.14,3.665,.51,6,('chalk','violet'))
    ivy(m,(99.78,77.154),(100.30,77.154),.045,3.55,31,5)
    rake_border(m,101.14,84.49,.54,19)
    for i,(x,y,s) in enumerate(((101.10,80.28,1.11),(101.47,81.97,.65),(87.94,77.43,.77),
                               (47.21,67.13,.62),(60.62,67.22,.96))):
        z=pot(m,x,y,.013,s,'tilepot' if i%2==0 else 'clay')
        herb(m,x,y,z,.39*s,.63*s,33+i,5,('ivory','leafc') if i<2 else None)
    m.part='共用 · 墙脚的苔斑、被扫到边上的叶'
    corners=[(54.39,31.34,.47),(38.61,31.14,.69),(88.56,33.09,.71),(90.21,39.24,.58),
             (99.27,44.03,.74),(98.95,53.71,.73),(110.48,34.11,.52),(125.27,52.31,.63),
             (16.46,59.19,.62),(65.72,57.90,.61),(77.78,60.13,.47),(88.18,60.28,.64),
             (41.30,68.44,.45),(48.01,66.08,.59),(57.82,66.87,.51),(71.09,74.23,.49),
             (89.34,76.95,.79),(98.99,77.04,.63),(103.78,78.89,.59),(118.00,78.08,.51),
             (132.03,57.99,.64),(154.62,70.90,.81),(157.98,53.27,.49),(140.42,97.57,.68),
             (112.81,95.66,.53),(18.65,96.36,.72),(42.85,71.11,.60)]
    for i,(x,y,radius) in enumerate(corners):
        patch(m,x,y,radius,65+i,count=6+(i%3)*2)
        if i%4==2:
            herb(m,x,y,.022,.29,.36,i+16,4)


def clothes_line(m, p, q, sag, seed, colors, herbs=False):
    at,length,angle=wall_frame(p[:2],q[:2])
    rng=Random(seed)
    for x,y,z in (p,q):
        m.beam('晾绳削顶木杆',(x,y,.043),(x,y,z+.136),.101,'oak')
        m.beam('晾绳立木斜撑',(x-.286*cos(angle),y-.286*sin(angle),.100),
               (x,y,.803),.069,'oldwood')
    def point(t, offset=0., below=0.):
        return at(t*length, offset, p[2]*(1-t)+q[2]*t-sag*sin(pi*t)-below)
    for j in range(12):
        m.beam('弧落的麻绳',point(j/12),point((j+1)/12),.023,'rope')
    if herbs:
        for idx,t in enumerate((.17,.31,.49,.63,.79)):
            root=point(t)
            x,y,z=root
            for j in range(7):
                a=rng.uniform(-pi,pi)
                r=rng.uniform(.11,.276)
                end=(x+r*cos(a),y+r*sin(a),z-rng.uniform(.38,.64))
                m.beam('倒晾芳草茎',root,end,.018,'rope' if j%2==0 else 'olive')
                leaf(m,end,.158,j*1.98,-.177,GREENS[(j+idx)%5],.24)
            m.cyl('束草的小绳结',(x,y,z-.043),.058,.046,'rope',n=9)
        return
    for idx,(mid,w,d,shade) in enumerate(colors):
        rows,cols=6,9
        vertices=[]
        for row in range(rows+1):
            v=row/rows
            for col in range(cols+1):
                u=col/cols-.5
                wave=.04*v*cos((col*.81+row)*.73+idx)+.15*v**1.45*(i_sign(idx))
                below=v*(d+.12*sin(3.8*u+idx)+.038*cos(col+idx))
                vertices.append(point(mid+u*w/length + .037*v*v*cos(idx), wave, below))
        faces=[]
        for j in range(rows):
            for k in range(cols):
                a=j*(cols+1)+k
                b=a+cols+1
                faces.extend(((a,a+1,b+1),(a,b+1,b)))
        n=len(vertices)
        backside=[at(0,.014,0)[i]-at(0,0,0)[i] for i in range(3)]
        outer=faces+[tuple(i+n for i in reversed(face)) for face in faces]
        ribbon=list(range(cols))+[r*(cols+1)+cols for r in range(rows)]
        ribbon.extend(rows*(cols+1)+c for c in range(cols,0,-1))
        ribbon.extend(r*(cols+1) for r in range(rows,0,-1))
        outer.extend((a,b,b+n,a+n) for a,b in zip(ribbon,ribbon[1:]+ribbon[:1]))
        vertices.extend(tuple(p[i]+backside[i] for i in range(3)) for p in list(vertices))
        m.mesh('朝下垂又被风挑起的布面', vertices,outer,shade)
        for j,k in zip(range(cols),range(1,cols+1)):
            m.beam('布巾的手缝下缘',vertices[-n-1-cols+j],vertices[-n-1-cols+k],.016,'linen' if idx%2 else 'trim')
        for side in (-1,1):
            m.box('拴住湿衣的短木夹', point(mid+side*w*.36/length,0.,-.017),(.031,.065,.126),'oak',angle)


def i_sign(i):
    return -1 if i%2 else 1


def dawn(m):
    m.part='清晨 · 庄园内院两弧晾衣与药花'
    clothes_line(m,(99.74,47.68,2.81),(104.26,47.81,2.67),.31,33,
                 ((.26,1.09,.89,'linen'),(.57,.77,1.031,'sage'),(.82,.72,.53,'canvas')))
    clothes_line(m,(100.58,50.38,2.42),(103.86,50.20,2.71),.17,41,
                 ((.20,.59,.59,'ivory'),(.50,.91,.91,'sea'),(.81,.66,.52,'canvas')))
    clothes_line(m,(101.14,79.24,2.68),(101.51,82.85,2.40),.25,82,(),True)
    m.part='清晨 · 院沿带露的叶子'
    for i,(x,y) in enumerate(((100.27,44.66),(101.96,52.76),(103.04,53.88),(88.14,77.59),(101.63,84.82))):
        herb(m,x,y,.021,.45,.45,i+72,5,('chalk','sage'),dew=True)


def dusk(m):
    m.part='暮后 · 倚墙收拢的衣架'
    for x,y,a in ((103.72,52.94,.34),(101.17,82.04,pi*.49)):
        at, length, angle=wall_frame((x,y),(x+cos(a),y+sin(a)))
        for t in (-.417,.417):
            m.beam('折拢了的晒衣架细脚',at(t,-.18,.07),at(t,.074,1.21),.058,'oldwood')
            m.beam('折拢了的晒衣架细脚',at(t,.197,.071),at(t,-.052,1.08),.058,'oak')
        for row in range(4):
            z=1.081-row*.192
            m.beam('细横杆',at(-.445,.007,z),at(.445,.007,z),.033,'timber')
        m.box('收下未叠的旧布',at(0,.031,1.08),(.493,.137,.104),'linen',angle)
        m.box('折在架肩的衣角',at(-.104,.098,.961),(.273,.061,.236),'canvas',angle)
    m.part='暮后 · 夜花和窗边月叶'
    wall_box(m,(82.94,60.072),(81.94,60.072),5.747,.91,62,('chalk','violet','ivory'))
    wall_box(m,(16.15,56.886),(14.96,56.886),4.67,1.08,61,('ivory','chalk','violet'))
    wall_box(m,(114.27,33.960),(115.53,33.960),4.420,1.18,27,('ivory','chalk'))
    for i,(x,y) in enumerate(((100.1,44.85),(103.2,53.99),(86.12,60.99),(93.77,77.07),(101.39,84.61))):
        herb(m,x,y,.018,.48,.47,31+i,6,('chalk','ivory','violet'))


def rain(m):
    m.part='雨后 · 沿檐垂下的湿藤与墙根暗苔'
    ivy(m,(20.25,58.771),(22.77,58.771),3.324,.78,73,4,hang=True,wet=True)
    ivy(m,(79.37,60.337),(81.03,60.337),6.765,.89,38,4,hang=True,wet=True)
    ivy(m,(96.19,77.124),(98.14,77.124),3.757,1.01,66,4,hang=True,wet=True)
    for j,(x,y,r) in enumerate(((104.62,34.96,.55),(98.94,45.33,.86),(99.63,53.63,.80),
                               (89.03,59.98,.62),(78.31,60.51,.69),(12.49,59.01,.65),(14.70,59.23,.44),
                               (48.09,66.43,.78),(60.19,66.88,.70),(91.88,76.59,.91),
                               (132.42,63.44,.69),(158.94,70.63,.71))):
        patch(m,x,y,r,111+j,z=.032,wet=True,count=13)
    m.part='雨后 · 被风甩到边角的折枝'
    for i,(x,y,a) in enumerate(((99.53,45.33,.28),(106.92,54.11,.2),(87.94,61.12,.65),
                               (18.81,60.10,.90),(58.12,67.10,-.70),(93.38,76.72,.10),
                               (111.58,78.45,1.37),(145.55,79.17,.81))):
        dx,dy=cos(a),sin(a)
        m.beam('落枝的折口',(x,y,.051),(x+.64*dx,y+.64*dy,.097),.041,'bark')
        for j in range(3):
            side=-1 if j%2 else 1
            t=.19+j*.138
            tip=(x+dx*(t+.18)-dy*.161*side,y+dy*(t+.18)+dx*.161*side,.097+j*.012)
            m.beam('枝上的破裂侧叉',(x+dx*t,y+dy*t,.078),tip,.019,'oldwood')
            leaf(m,tip,.207,a+side*.91,-.032,('leafb','olive','leafa')[j],.30)


MODES={'all':common,'dawn':dawn,'dusk':dusk,'rain':rain}


def build(m,mode):
    decorator=MODES[mode]
    previous=m.part
    try:
        decorator(m)
    finally:
        m.part=previous
