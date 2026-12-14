"""两家商户的一楼空间重排；上层接回既有陈设。只生成可编辑几何。"""
from math import sin, cos, pi, tau
from random import Random


HIGHLIGHTS = {
    ('T4', 1): [(4.25, 8.55, 2.10), (3.45, 5.40, 1.48), (6.72, 1.80, 2.33), (1.70, 11.15, 1.22)],
    ('T4', 2): [(3.92, 8.44, 1.15), (6.62, 2.51, 2.1), (2.22, 2.79, .92)],
    ('T4', 3): [(2.70, 6.50, 2.65), (7.30, 8.90, 2.00), (6.90, 2.90, 1.65)],
    ('A2', 1): [(3.35, 7.70, 2.33), (3.00, 4.90, 1.45), (7.67, 3.10, 2.25), (8.00, 8.60, 1.28)],
    ('A2', 2): [(7.30, 2.20, 1.14), (1.38, 7.49, .85), (2.48, 7.53, 1.32)],
}
WALK_PATHS = {
    ('T4', 1): [(5.5,12.3),(6.7,11.2),(6.8,8.0),(8.6,6.5),(10,5.4)],
    ('A2', 1): [(5.5,9.3),(6.4,8.8),(6.45,6.1),(8.3,5.4),(10,5.4)],
}


def furnish(m, code, level):
    if code not in ('T4','A2'):
        return
    if level != 1:
        import greenery
        if level == 2:
            import upstairs
            upstairs.furnish(m,code,level)
        else:
            import gardens
            gardens.furnish(m,code,level)
        greenery.enrich(m,code,level)
        return
    rng=Random('full-bazaar-'+code)

    def lathe(name,x,y,z,profile,material,n=12,sx=1,sy=1):
        vs=[(x+r*cos(i*tau/n)*sx,y+r*sin(i*tau/n)*sy,z+h) for r,h in profile for i in range(n)]
        fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
            for j in range(len(profile)-1) for i in range(n)]
        m.mesh(name,vs,fs,material)

    def leaf(x,y,z,a,length,width,rise,material):
        vs=[]
        for t in (0,.25,.58,.83,1):
            w=width*.5*sin(pi*t)**.7
            for side in (-1,0,1):
                vs.append((x+cos(a)*length*t-sin(a)*side*w,
                           y+sin(a)*length*t+cos(a)*side*w,
                           z+rise*t+length*.10*sin(pi*t)-abs(side)*length*.055*sin(pi*t)))
        fs=[]
        for j in range(4):
            for i in range(2):
                k=j*3+i;fs.extend(((k,k+1,k+4),(k,k+4,k+3)))
        m.mesh('弯脊叶片',vs,fs,material)
        m.beam('叶片细脊',vs[1],vs[-2],.010,'sage')

    def foliage(x,y,z,h=1.3,size=.65,silver=False):
        m.beam('银白幼干' if silver else '分枝主干',(x,y,z),(x+.03,y,z+h*.9),.045,'chalk' if silver else 'bark')
        for i in range(7):
            a=i*2.399+.6
            leaf(x,y,z+h*(.16+i*.10),a,size*(1-i*.025),size*.36,h*.22,
                 ('chalk','sage','leafc')[i%3] if silver else ('leafa','leafb','leafc')[i%3])

    def pot(x,y,z=0,r=.27,h=.38,material='tilepot'):
        lathe('手烧陶盆',x,y,z,[(r*.64,.01),(r*.78,h*.4),(r,h*.95),(r,h),(r*.82,h),(r*.75,h*.79)],material,12)
        m.cyl('盆内土',(x,y,z+h*.80),r*.76,.025,'ash',12)
        return z+h*.82

    def bottle(x,y,z,color='glassgreen',size=1,shape=0):
        r=.063*size;h=.28*size
        if shape%3==0:profile=[(r*.70,0),(r,.035*size),(r,h*.63),(r*.42,h*.79),(r*.42,h)]
        elif shape%3==1:profile=[(r*.68,0),(r*1.14,h*.20),(r*1.12,h*.48),(r*.40,h*.73),(r*.40,h)]
        else:profile=[(r*.66,0),(r*.85,.04*size),(r*.78,h*.73),(r*.37,h*.82),(r*.37,h)]
        lathe('分色药剂瓶',x,y,z,profile,color,10)
        m.cyl('瓶底',(x,y,z+.009),r*.69,.018,color,10)
        m.cyl('封口与旧蜡',(x,y,z+h+.014),r*.47,.036,'honey' if shape%4==0 else 'crate',10)
        if shape%3!=2:
            m.box('无字麻纸瓶签',(x,y+r*.96,z+h*.43),(r*.94,.009,h*.21),'linen',.045*(shape%3-1))

    def boxgoods(x,y,z,w=.72,d=.55,h=.55):
        m.box('满货木箱',(x,y,z+h/2),(w,d,h),'crate')
        for dx in (-w*.39,w*.39):m.box('货箱侧压条',(x+dx,y-d/2-.025,z+h/2+.0125),(.065,.055,h+.025),'beamlight')
        m.beam('箱盖斜木',(x-w*.39,y-d*.38,z+h+.024),(x+w*.39,y+d*.38,z+h+.024),.045,'timber')

    def rack(x1,x2,y,levels,depth=.52):
        for x in (x1,x2):
            for yy in (y-depth*.39,y+depth*.39):
                m.box('满货架立木',(x,yy,1.30),(.075,.075,2.60),'timber')
        for z in levels:m.box('满货架层板',((x1+x2)/2,y,z),(x2-x1+.11,depth,.065),'oak')

    def curved_counter(front,back,height=.96,material='paint'):
        poly=back+list(reversed(front))
        m.prism('长弧柜柜体',poly,.035,height-.07,material)
        m.prism('长弧柜厚橡木面',poly,height-.07,height+.035,'oak')
        for i,(x,y) in enumerate(front):
            if i%2==0:m.box('弧柜立向花框',(x,y+.018,height*.46),(.045,.045,height*.76),'trim')
        for a,b in zip(front,front[1:]):
            m.beam('柜前浅铜压边',(*a,height-.15),(*b,height-.15),.025,'bronze')

    def warehouse(x1,x2,yfront,door1,door2):
        m.part='仓库 · 低隔墙与明确门口'
        for a,b in ((x1,door1),(door2,x2)):
            m.box('仓库低隔墙',((a+b)/2,yfront,.73),(b-a,.12,1.46),'oldwood')
            m.box('仓库压顶',((a+b)/2,yfront,1.49),(b-a+.04,.17,.07),'oak')
        m.box('仓库侧隔墙',(x2,(yfront+.25)/2,.73),(.12,yfront-.25,1.46),'pine')
        for x in (door1,door2):m.box('仓库门口端柱',(x,yfront,.84),(.09,.17,1.68),'timber')
        # 门口完全无门槛、无叶片；宽度直接可读而非以黑面模拟通路。

    def basket(x,y,z=0,r=.30,h=.36):
        lathe('敞口药草花篮',x,y,z,[(r*.72,.015),(r*.86,h*.50),(r,h),(r*.83,h),(r*.76,h*.79)],'rope',14)
        m.cyl('篮底草叶',(x,y,z+h*.79),r*.75,.027,'olive',12)
        for i in range(5):leaf(x,y,z+h*.82,i*tau/5,.25,.09,.11,('sage','leafb','honey')[i%3])

    def herb_bundle(x,y,z,size=.60):
        for i in range(7):
            a=i*tau/7
            end=(x+.09*cos(a),y+.09*sin(a),z-size*(.82+.025*i))
            m.beam('悬挂干草茎',(x,y,z),end,.012,'honey')
            leaf(*end,a,.16,.057,.09,('olive','sage','honey')[i%3])
        m.cyl('束草细结',(x,y,z-.09),.052,.04,'rope',10)

    def stool(x,y):
        m.cyl('圆凳座',(x,y,.44),.22,.075,'oak',14)
        for a in (0,tau/3,2*tau/3):m.beam('圆凳腿',(x+.18*cos(a),y+.18*sin(a),.025),(x+.13*cos(a),y+.13*sin(a),.40),.055,'timber')

    def table(x,y,w,d,z=.76):
        m.box('实木台面',(x,y,z),(w,d,.10),'oak')
        for dx in (-w*.4,w*.4):
            for dy in (-d*.32,d*.32):m.box('台腿',(x+dx,y+dy,(z-.05)/2),(.085,.085,z-.05),'timber')

    def folds(x,y,z,w=.65,d=.42,count=5):
        for i in range(count):
            material=('tealfabric','linen','redfabric','violet','cloth','sage')[i%6]
            m.box('层叠备货布料',(x+.018*sin(i),y+.013*cos(i),z+.03+i*.061),(w-i*.013,d,.058),material,.035*sin(i*1.5))
            m.box('布料折边',(x,y+d*.48,z+.033+i*.061),(w*.93-i*.013,.028,.031),material)

    def roll(x,y,z,length,r,material,angle=0):
        n=14;vs=[]
        for side in (-1,1):
            for i in range(n):
                a=i*tau/n
                vs.append((x+side*length/2*cos(angle)-sin(angle)*r*cos(a),
                           y+side*length/2*sin(angle)+cos(angle)*r*cos(a),z+r*sin(a)))
        fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        fs += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        m.mesh('高卷彩色布匹',vs,fs,material)
        for side in (-1,1):
            ex=x+side*length/2*cos(angle);ey=y+side*length/2*sin(angle)
            m.beam('布卷浅芯',(ex,ey,z),(ex+side*.025*cos(angle),ey+side*.025*sin(angle),z),r*.40,'canvas')

    if code=='T4':
        warehouse(.30,8.54,3.30,6.25,7.70)
        m.part='药铺仓库 · 四层满货彩色药柜'
        rack(.56,8.12,.69,(.39,.96,1.53,2.10),.60)
        colors=('glassgreen','seafoam','amber','violet','claret','sea','olive','tilepot')
        for row,z in enumerate((.43,1.00,1.57,2.14)):
            for i in range(26):
                bottle(.70+i*.282,.71+rng.uniform(-.05,.05),z,colors[(i//3+row)%8],
                       rng.uniform(.83,1.18),(i+row)%5)
        for x,y,w,d,h in ((.91,2.42,.88,.67,.66),(2.02,2.35,.77,.65,.58),
                           (3.18,2.40,.94,.69,.77),(4.55,2.39,.94,.69,.60)):
            boxgoods(x,y,0,w,d,h)
            for i in range(3):bottle(x+(i-1)*.19,y,h+.05,colors[i],.86,i)
        for x,y in ((5.37,1.72),(5.48,2.52)):basket(x,y,r=.32)
        m.part='药铺前台 · 满货长弧柜与药师天平'
        back=[];front=[]
        for i in range(17):
            t=i/16;x=.65+t*6.45
            back.append((x,4.62+.18*sin(pi*t)))
            front.append((x,5.55+.39*sin(pi*t)))
        curved_counter(front,back,.99)
        for row,z in enumerate((1.03,1.36)):
            for i in range(20):
                x=.94+i*.303;y=4.92+.15*sin(pi*i/19)+row*.23
                if row==1:m.box('药瓶高低陈列座',(x,y,1.17),(.24,.25,.37),'pine')
                bottle(x,y,z,colors[(i//4+row*2)%8],.90+.04*(i%3),i)
        m.cyl('天平铜座',(3.85,5.64,1.08),.17,.10,'bronze',12)
        m.beam('天平立柱',(3.85,5.64,1.12),(3.85,5.64,1.69),.032,'bronze')
        m.beam('天平横梁',(3.42,5.64,1.62),(4.29,5.64,1.65),.026,'bronze')
        for x in (3.45,4.25):
            m.beam('秤盘细绳',(x,5.64,1.62),(x,5.64,1.37),.007,'rope')
            m.cyl('悬挂秤盘',(x,5.64,1.36),.14,.023,'bronze',14)
        m.box('开包药材纸',(5.35,5.59,1.042),(.62,.31,.014),'linen',-.13)
        for i in range(9):leaf(5.3,5.6,1.06,i*.8,.14,.038,.018,'sage')
        basket(1.05,5.19,1.04,.23,.20)
        m.part='药铺主视觉 · 盘旋奇树与三层药水塔'
        cx,cy=4.25,8.55
        m.cyl('奇树药塔大石台',(cx,cy,.14),1.35,.28,'mortar',24)
        for z,r,number in ((.59,1.21,30),(1.21,.97,24),(1.85,.70,18)):
            m.cyl('药水塔圆层盘',(cx,cy,z),r,.10,'oak',28)
            m.cyl('药水塔旧铜沿',(cx,cy,z+.05),r+.019,.034,'patina',28)
            for i in range(number):
                a=i*tau/number
                bottle(cx+(r-.13)*cos(a),cy+(r-.13)*sin(a),z+.079,
                       colors[(i//3+round(z*3))%8],.83+.08*(i%3),i)
        prev=None
        for i in range(23):
            t=i/22;a=t*tau*1.55
            p=(cx+.18*cos(a),cy+.18*sin(a),.27+t*2.47)
            if prev:
                m.beam('盘旋古木主干',prev,p,.19-.07*t,'bark')
                m.beam('蓝绿树脉',(prev[0]+.081,prev[1]-.04,prev[2]),
                       (p[0]+.081,p[1]-.04,p[2]),.029,'seafoam')
            prev=p
        for i in range(10):
            a=i*2.399;z=1.93+(i%3)*.24;r=.65+.12*(i%3)
            end=(cx+r*cos(a),cy+r*sin(a),z+.32)
            m.beam('奇树展开枝',(cx,cy,z-.12),end,.052,'patina')
            leaf(*end,a,.63,.36,.10,'seafoam' if i%3 else 'leafb')
            leaf(*end,a+.7,.43,.28,-.10,'glassgreen')
        m.cyl('树心淡光种',(cx,cy,2.76),.085,.23,'seafoam',12)
        m.part='药铺侧墙 · 满挂草木与种子抽斗'
        m.beam('西墙悬草长杆',(.41,4.12,2.35),(.41,10.0,2.35),.055,'timber')
        for i,y in enumerate((4.35,5.24,6.14,7.08,8.11,9.25)):
            herb_bundle(.56,y,2.27,.57+.08*(i%3))
        for j,y in enumerate((7.56,8.26,8.96,9.66,10.36,11.06)):
            m.box('种子架后板',(10.47,y,1.14),(.14,.64,2.25),'timber')
            for k,z in enumerate((.46,.92,1.38,1.84)):
                m.box('种子浅斗',(10.20,y,z),(.48,.61,.20),'crate')
                for q in range(3):
                    m.box('纸装种子袋',(10.04,y+(q-1)*.16,z+.15),(.08,.13,.23),'linen' if (q+k)%2 else 'canvas',.03*(q-1))
        soil=pot(1.90,7.65,0,.39,.53)
        foliage(1.90,7.65,soil,1.65,.70,True)
        for x,y in ((1.30,9.02),(2.13,9.58),(8.22,10.14),(8.20,11.30)):
            basket(x,y,r=.29)
        m.part='药铺茶座 · 两壶茶与等候凳'
        table(1.72,11.23,1.53,.84,.72);stool(.94,12.02);stool(2.79,11.58)
        for x,y in ((1.42,11.13),(1.99,11.20)):
            lathe('法拉小茶壶',x,y,.78,[(.06,0),(.13,.08),(.10,.18),(.05,.23)],'tilepot',14)
            m.cyl('茶壶小盖',(x,y,1.03),.065,.03,'bronze',12)
            m.beam('短茶嘴',(x+.09,y,.93),(x+.23,y,.99),.032,'tilepot')
            lathe('茶杯',x+.02,y+.23,.78,[(.04,0),(.065,.10),(.05,.10)],'ivory',12)
        return

    # A2：独立布库与接待弧柜，礼装岛和成排垂衣架共同构成入店景深。
    warehouse(.30,4.22,3.38,1.96,3.31)
    m.part='银梭布库 · 满货高卷墙与备货箱'
    rack(.53,3.91,.72,(.39,.98,1.57,2.16),.66)
    cloth_colors=('tealfabric','redfabric','linen','violet','cloth','sage','canvas','salmon')
    for j,z in enumerate((.64,1.23,1.82,2.41)):
        for i in range(5):roll(.83+i*.67,.73,z,.56,.205,cloth_colors[(i+j*2)%8])
    boxgoods(.98,2.38,0,.91,.68,.57);folds(.98,2.38,.60,.73,.54,5)
    folds(3.58,2.35,.04,.63,.62,6)
    m.part='银梭前台 · 长弧接待柜与样布簿'
    back=[];front=[]
    for i in range(13):
        t=i/12;x=.63+5.02*t
        back.append((x,4.37+.11*sin(t*pi)))
        front.append((x,5.22+.21*sin(t*pi)))
    curved_counter(front,back,.96,'chestnut')
    for x,y,z,w,d,n in ((1.22,4.77,1.00,.73,.45,6),(2.18,4.82,1.00,.67,.42,4),
                         (4.85,4.83,1.00,.65,.42,5)):
        folds(x,y,z,w,d,n)
    m.box('样布簿旧皮封',(3.42,4.89,1.02),(1.02,.48,.07),'claret',.12)
    m.box('摊开的样布簿',(3.42,4.89,1.067),(.96,.46,.026),'linen',.12)
    for i in range(6):
        m.box('逐色样布页签',(3.05+i*.14,4.90,1.09),(.115,.30,.012),cloth_colors[i],.12)
    m.cyl('柜上丝绒针包',(4.15,4.96,1.07),.11,.09,'redfabric',12)
    m.part='银梭北墙 · 三层华彩长卷陈列'
    rack(4.61,8.56,.71,(.43,1.05,1.67,2.29),.69)
    for j,z in enumerate((.68,1.30,1.92,2.54)):
        for i in range(5):roll(4.98+i*.72,.72,z,.61,.21,cloth_colors[(i+j)%8])
    m.part='银梭礼装焦点 · 金线星绣与层叠裙摆'
    island=[(.98,6.86),(1.70,6.25),(3.48,6.18),(4.76,6.99),(4.91,8.10),
            (4.52,8.85),(2.82,9.08),(1.15,8.56)]
    m.prism('礼装岛削角矮台',island,.025,.17,'oldwood')
    m.prism('礼装岛浅木包边',island,.17,.205,'oak')

    def dress(x,y,z,tone,grand=False):
        m.cyl('礼装木座',(x,y,z+.045),.29,.09,'oak',16)
        m.cyl('人台细立柱',(x,y,z+.52),.035,.98,'bronze',10)
        n=24 if grand else 18
        rows=[(.54,.30),(.48,.57),(.36,.94),(.19,1.35),(.28,1.60),(.32,1.80),(.12,1.92)]
        vs=[]
        for r,hh in rows:
            for i in range(n):
                a=i*tau/n
                ripple=1+.045*cos(a*8)
                vs.append((x+r*cos(a)*ripple,y+r*sin(a)*.79*ripple,z+hh*(1.10 if grand else 1)))
        fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
            for j in range(len(rows)-1) for i in range(n)]
        m.mesh('金线星绣大礼裙' if grand else '层褶展示礼装',vs,fs,tone)
        m.cyl('人台无头颈木',(x,y,z+(2.18 if grand else 2.0)),.062,.18,'oak',12)
        for i in range(10 if grand else 5):
            a=i*tau/(10 if grand else 5)
            for (r1,h1),(r2,h2) in zip(rows[:4],rows[1:4]):
                def st(r,h):
                    return x+(r+.018)*cos(a),y+(r+.018)*sin(a)*.79,z+h*(1.1 if grand else 1)
                m.beam('礼裙垂直金线',st(r1,h1),st(r2,h2),.015,'gold')
        if grand:
            for i in range(13):
                a=-pi+i*.47;r=.40+.035*sin(i)
                xx=x+r*cos(a);yy=y+r*sin(a)*.79;zz=z+.65+.046*(i%4)
                # 小星绣面向俯斜相机，不用贴纸或发光点代替工艺。
                pts=[]
                for j in range(10):
                    aa=j*pi/5;rr=.045 if j%2==0 else .019
                    pts.append((xx+rr*cos(aa),yy-.012,zz+rr*sin(aa)))
                m.mesh('五芒金线星绣',pts,[tuple(range(10))],'gold')
        m.beam('礼装腰封',(x-.20,y-.17,z+1.36),(x+.20,y-.17,z+1.36),.035,'trim')

    dress(3.35,7.70,.22,'tealfabric',True)
    dress(1.84,7.10,.22,'redfabric')
    dress(2.00,8.35,.22,'violet')
    m.part='银梭侧墙 · 层层垂挂裙袍'

    def garment(x,y,z,tone,angle=0):
        # 纵向织物曲面，肩部窄、下摆展开，多个软褶产生真实遮挡。
        nu,nv=8,10;vs=[]
        for j in range(nv+1):
            t=j/nv;width=.31+.20*t
            for i in range(nu+1):
                u=(i/nu-.5)*width*2
                depth=.055*cos(i*.92+t*.6)+.065*sin(pi*t)
                vs.append((x+u*cos(angle)-depth*sin(angle),y+u*sin(angle)+depth*cos(angle),z-1.56*t))
        fs=[]
        for j in range(nv):
            for i in range(nu):
                a=j*(nu+1)+i;fs.extend(((a,a+1,a+nu+2),(a,a+nu+2,a+nu+1)))
        m.mesh('有重量的悬垂裙袍',vs,fs,tone)
        m.beam('木衣架',(x-.24*cos(angle),y-.24*sin(angle),z-.03),
                   (x+.24*cos(angle),y+.24*sin(angle),z-.03),.027,'beamlight')
        for side in (-1,1):
            m.beam('裙袍窄滚边',(x+side*.15*cos(angle),y+side*.15*sin(angle),z-.12),
                   (x+side*.47*cos(angle),y+side*.47*sin(angle),z-1.50),.012,'trim')

    m.beam('西墙挂衣铜杆',(.38,5.83,2.47),(.38,9.17,2.47),.04,'bronze')
    for i,y in enumerate((6.18,6.95,7.72,8.50)):
        garment(.56,y,2.35,cloth_colors[i],pi/2)
    m.beam('东侧挂衣铜杆',(10.45,6.77,2.44),(10.45,9.22,2.44),.04,'bronze')
    for i,y in enumerate((7.17,7.98,8.79)):
        garment(10.28,y,2.33,cloth_colors[i+3],pi/2)
    m.part='银梭更衣区 · 丝绒帷幕与试衣镜'
    for x in (6.68,8.75):
        m.box('更衣木细框',(x,3.04,1.15),(.06,2.72,2.30),'timber')
        for j in range(16):
            y=1.76+j*.164
            m.box('侧面丝绒软帷',(x+.021*sin(j),y,1.14),(.054,.18,2.20),'violet' if j%3 else 'claret')
    m.box('更衣后低屏',(7.72,1.70,.75),(2.13,.065,1.50),'chestnut')
    m.beam('更衣门帘杆',(6.68,4.40,2.35),(8.75,4.40,2.35),.033,'bronze')
    for x in (6.78,6.96,8.49,8.65):
        m.box('收至两侧的丝绒门帘',(x,4.40,1.18),(.16,.09,2.24),'redfabric')
    # 净开口 x7.04..8.41，宽1.37m。
    m.cyl('更衣小圆台',(7.72,2.99,.08),.65,.16,'oak',20)
    m.box('高试衣镜铜框',(6.76,2.88,1.27),(.08,1.10,1.86),'bronze')
    m.box('高试衣镜面',(6.808,2.88,1.27),(.014,.94,1.69),'glass')
    m.part='银梭接待 · 软座与待选样布'
    table(8.03,7.45,.61,1.86,.42)
    m.box('接待软垫',(8.03,7.45,.52),(.57,1.78,.11),'tealfabric')
    m.box('接待靠背',(8.35,7.45,.83),(.075,1.83,.61),'chestnut')
    table(8.02,8.96,.91,.59,.64)
    folds(8.02,8.96,.71,.61,.39,3)
    boxgoods(5.55,1.70,0,.68,.43,.40)
    roll(5.55,1.70,.57,.58,.13,'canvas',.13)
