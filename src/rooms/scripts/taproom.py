"""赤脚板酒馆。矮桌、高桌和侧门旅客分流。"""
from math import sin,cos,pi,atan2
from random import Random
def inn(m):
    r=Random(310)
    B=m.box;C=m.cyl
    m.part='石砌壁炉与备餐灶'
    for i in range(6):
        for x in (1.68,4.02):B('砂岩炉边',(x,.61,.22+i*.385),(.51,.94,.377),'stone' if i%2 else 'mortar')
    B('黑膛',(2.85,.29,1.07),(1.98,.46,2.14),'shadow')
    B('石座',(2.85,1.01,.137),(3.48,1.87,.27),'stone')
    B('炉楣',(2.85,.62,2.21),(3.19,1.01,.33),'brick')
    B('旧木楣',(2.85,.66,2.48),(3.53,1.17,.23),'timber')
    for i in range(4):B('收口烟道',(2.85,.46,2.745+.268*i),(2.91-.34*i,.91,.276),'block')
    for i in range(6):
        x=2.2+i*.26
        B('瘤木炭',(x,.91,.36),(.21,.77,.199),'oldwood',.28-i*.077)
        for j in range(2):
            z=r.uniform(.42,1.14);y=r.uniform(.67,1.13)
            m.mesh('炉焰',[(x-.156,y,.41),(x+.156,y,.41),(x,y+.21,.41),(x+r.uniform(-.15,.15),y,.4+z)],
                   [(0,1,3),(1,2,3),(2,0,3),(0,2,1)],'fire' if j else 'yellow')
    for x in [1.65,4.05]:C('柴架',(x,.93,2.71),.088,.43,'iron',8)
    m.beam('横杆',(1.6,1.12,1.62),(4.1,1.12,1.62),.06,'iron')
    for x in (2.5,3.2):m.beam('挂链',(x,1.11,1.63),(x,1.11,1.13),.025,'band')
    for radius,z,h,mat in [(.37,.93,.16,'iron'),(.48,1.049,.17,'band'),(.55,1.156,.109,'iron'),(.51,1.209,.042,'honey')]:
        C('炖锅',(2.85,1.12,z),radius,h,mat,20)
    m.part='曲尺吧台与酒柜'
    for i in range(4):B('靠墙酒架',(8.71,.45,.34+.549*i),(5.77,.68,.104),'chestnut')
    for i in range(6):B('格板',(5.82+i*1.15,.45,1.17),(.078,.66,2.08),'timber')
    def bottle(x,y,z):
        c=r.choice(['olive','glassgreen','claret','window2','tealfabric','pine'])
        C('大肚瓶',(x,y,z+.13),.093,.264,c,9);C('细颈',(x,y,z+.326),.045,.158,c,9)
        C('瓶封',(x,y,z+.41),.049,.051,'honey',8)
    for i in range(3):
        for k in range(5):
            for j in range(r.randint(2,4)):bottle(6.03+k*1.15+.232*j,.41+r.uniform(-.11,.19),.396+.549*i)
    def cask(x,y,s):
        for a,z,h,t in [(.4,.47,.84,'oak'),(.43,.21,.068,'iron'),(.43,.76,.069,'iron'),(.39,.91,.087,'beamlight'),(.058,.961,.031,'timber')]:
            C('酒桶',(x,y,z*s),a*s,h*s,t,14)
    for x,y,k in [(5.11,1.34,1.13),(5.74,1.99,.91),(11.17,1.46,.95),(11.15,2.37,1),(1.24,3.18,.84),(1.91,3.62,.96)]:cask(x,y,k)
    def counter(a,b,h):
        x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        length=((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
        ang=atan2(b[1]-a[1],b[0]-a[0])
        B('橡木柜',(x,y,h/2),(length+.075,.62,h),'oak',ang)
        B('圆角案沿',(x,y,h),(length+.26,.91,.14),'beamlight',ang)
        B('铜脚边',(x,y,.17),(length+.14,.68,.057),'bronze',ang)
    counter((6.04,3.28),(9.84,3.28),.84);counter((9.84,3.28),(11.48,4.19),1.14)
    for x in (6.4,6.79,9.29):bottle(x,3.19,.915)
    B('账簿',(8,3.32,.937),(.69,.38,.06),'canvas',-.23)
    def stool(x,y,h):
        C('木凳',(x,y,h),.315,.1,'chestnut')
        for j in range(3):
            a=j*2*pi/3
            m.beam('八字凳腿',(x+.24*cos(a),y+.24*sin(a),.02),(x+.16*cos(a),y+.16*sin(a),h),.076,'timber')
        C('凳面',(x,y,h+.058),.274,.035,'claret',16)
    for x in [6.32,7.51,8.74,9.55]:stool(x,r.uniform(4.02,4.29),.49)
    m.part='半身人矮席与旅客高桌'
    def feast(x,y,rad,h,n):
        C('多面桌',(x,y,h),rad,.151,'beamlight',16)
        C('铜圈',(x,y,h-.079),rad+.009,.031,'bronze',16)
        C('桌足',(x,y,.106),rad*.52,.17,'timber',10)
        C('柱',(x,y,h*.48),.221,h,'chestnut',10)
        for i in range(n):
            a=i*2*pi/n+r.uniform(-.2,.2)
            d=rad+r.uniform(.38,.65)
            if x<5 or cos(a)>-.88:stool(x+d*cos(a),y+d*sin(a),h*.535)
            u=x+(rad-.24)*cos(a);v=y+(rad-.24)*sin(a)
            C('餐盘',(u,v,h+.102),.19,.038,'linen',14)
            C('馅饼',(u,v,h+.145),.138,.054,'honey',11)
            C('酒杯',(u-.24*sin(a),v+.24*cos(a),h+.163),.077,.174,'bronze',9)
        C('烛台',(x,y,h+.101),.142,.051,'bronze',10)
        C('蜡',(x,y,h+.253),.061,.304,'ivory',9)
        C('火芯',(x,y,h+.429),.034,.089,'lamp',8)
    feast(3.55,5.96,1.13,.63,5);feast(2.76,9.6,.82,.59,4)
    feast(10.56,8.97,1.34,.86,6)
    m.part='靠窗长椅与行李'
    for y in (6.88,9.1):
        B('长凳',(.45,y,.36),(.7,2.081,.38),'timber')
        B('窗垫',(.45,y,.602),(.75,2.052,.17),'tealfabric')
        B('扶手',(.46,y+.97,.71),(.81,.16,.48),'beamlight')
    for x,y in [(4.6,11.27),(5.5,11.34),(12.98,10.64)]:
        B('皮包',(x,y,.34),(.71,.66,.66),'claret',.082)
        for k in (-.191,.191):B('铜箍',(x+k,y,.349),(.065,.69,.7),'bronze',.082)
    m.part='后厨与储藏 · 木屏风与出菜口'
    def loaf(x,y,z,rad=.14,mat='honey',ang=0):
        vs=[];fs=[]
        for j in range(6):
            a=(j/5-.5)*pi*.94
            for i in range(10):
                b=i*pi/5;u=cos(a)*cos(b)*rad*1.36;v=cos(a)*sin(b)*rad*.9
                vs.append((x+u*cos(ang)-v*sin(ang),y+v*cos(ang)+u*sin(ang),z+rad*.78*sin(a)))
                if j:
                    k=(j-1)*10+i;q=(j-1)*10+(i+1)%10
                    fs.append((k,q,q+10,k+10))
        fs+= [tuple(range(10)),tuple(range(50,60))]
        m.mesh('焙烤麦面包',vs,fs,mat)
    for x in [.31,2.35,4.53]:
        B('立柱',(x,3.86,1.2),(.17,.17,2.42),'timber')
        B('包铜柱脚',(x,3.86,.25),(.21,.21,.21),'bronze')
        for s in [-1,1]:
            if .1<x+s*.5<4.67:m.beam('斜撑',(x,3.86,1.78),(x+s*.51,3.86,2.34),.115,'beamlight')
    B('楣木',(2.41,3.86,2.36),(4.47,.19,.2),'chestnut')
    B('矮隔柜',(2.39,3.91,.431),(4.18,.35,.853),'oak')
    B('出菜台',(2.38,3.89,.889),(4.31,.58,.129),'beamlight')
    for i in range(4):
        x=.79+i*.9
        C('大陶碟',(x,3.91,.989),.26,.054,'mortar',14)
        loaf(x,3.93,1.11,.172,'honey',r.uniform(-.6,.58))
        for q in range(3):
            B('斜纹',(x-.098+q*.082,3.93,1.232),(.029,.118,.018),'ivory',.21)
    for i in range(6):
        x=.69+i*.57
        m.beam('铜钩',(x,3.86,2.28),(x,3.87,2.042),.032,'band')
        if i%2==0:
            for y,rad,mat in [(3.88,.191,'bronze'),(3.91,.146,'ash')]:
                v=C('挂锅',(x,y,1.918),rad,.06,mat,14)
            B('长柄',(x,3.87,1.94),(.045,.045,.36),'bronze')
        else:
            for k in range(4):loaf(x+r.uniform(-.1,.1),3.87,1.95-.113*k,.088,'leafb',r.uniform(-1,1))
    # 靠墙的开架食品间，给炉口与吧台间留下送餐口。
    for y in [.55,1.67,2.72]:
        B('架板',(.45,y,.94),(.76,1.086,.128),'beamlight')
        B('柜身',(.45,y,.452),(.698,1.018,.89),'oldwood')
        for j in range(3):
            x=.28+r.uniform(0,.31);yy=y+(j-1)*.31
            C('腌渍坛',(x,yy,1.168),.158,.343,['tilepot','glassgreen','olive'][j],10)
            C('坛口',(x,yy,1.362),.114,.045,'cloth',9)
    for x in (10.25,11.91):B('备货间壁柱',(x,2.71,1.03),(.14,.186,2.08),'oldwood')
    B('斜板腰墙',(11.16,2.79,.663),(1.7,.12,1.31),'oak')
    B('库房短墙',(11.93,1.63,1.061),(.158,2.43,2.116),'timber')
    B('开口顶梁',(10.93,2.763,2.085),(2.15,.213,.167),'beamlight')
    for j in range(2):
        B('木箱',(10.32,1.18,.284+j*.561),(.761,.636,.526),'crate',.056)
        for k in [-.27,.27]:B('铁皮束',(10.32+k,1.18,.284+j*.56),(.04,.675,.566),'band')
    m.part='吧台 · 龙纹啤酒桶与悬杯架'
    for i in range(3):
        xx=7.33+1.19*i
        for dia,yy,mat in [(.537,.45,'beamlight'),(.491,.72,'oak'),(.445,.796,'beamlight'),(.368,.803,'chestnut')]:
            p=[(xx+dia*cos(j*pi/10),yy+offset,2.683+dia*sin(j*pi/10)) for offset in (-.073,.076) for j in range(20)]
            m.mesh('悬桶面',p,[tuple(range(20)),tuple(range(20,40))]+[(j,(j+1)%20,20+(j+1)%20,20+j) for j in range(20)],mat)
        B('铜龙头',(xx,.975,2.506),(.108,.341,.105),'bronze')
        B('拧柄',(xx,1.071,2.588),(.054,.044,.221),'gold')
        B('压架',(xx,.515,2.119),(1.178,.841,.119),'timber')
    for i in range(6):
        x=8.44+i*.219
        C('杯子',(x,3.493,1.041),.094,.245,'bronze',10)
        C('酒面',(x,3.493,1.164),.078,.012,'honey',10)
    m.part='香肠与奶酪 · 临街供餐车'
    for x in [4.86,5.67]:
        for y in [8.12,9.92]:C('小车脚',(x,y,.473),.076,.856,'timber',7)
    for z in [.295,.944]:B('手推案',(5.25,9,z),(1.057,2.09,.119),'beamlight')
    for x,y in [(5.25,8.44),(5.25,9.16),(5.33,9.79)]:
        C('托盘',(x,y,1.027),.294,.039,'gold',14)
        for j in range(6):
            loaf(x+.174*cos(j*pi/3),y+.174*sin(j*pi/3),1.119,.092,'apple' if j%2 else 'honey',j)
    for x in (5.01,5.48):bottle(x,8.77,.36)
    for x,y in [(13.25,6.96),(12.76,7.49),(12.85,6.69)]:cask(x,y,r.uniform(.62,1.02))
    m.part='低垂的吊灯与旧招幌'
    for x,y in [(3.41,5.94),(10.52,8.93)]:
        # 剖面保留吊索下端与烛盘
        for j in range(8):
            a=j*pi/4;u=x+.66*cos(a);v=y+.66*sin(a)
            m.beam('八角铜烛架',(u,v,2.51),(x+.66*cos(a+pi/4),y+.66*sin(a+pi/4),2.51),.078,'bronze')
            if j%2==0:m.beam('吊链',(u,v,2.52),(x,y,3.18),.027,'iron')
            C('蜡',(u,v,2.628),.043,.239,'ivory',7);C('烛光',(u,v,2.772),.034,.085,'lamp',7)
        C('灯顶',(x,y,3.187),.103,.165,'gold',10)
