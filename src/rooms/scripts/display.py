"""补货架、灯具和陈列细节。各店的展示面朝向南边的入门视线。"""
from math import pi,cos,sin
from random import Random

def enrich(m,code):
    B=m.box;C=m.cyl;R=m.beam
    rnd=Random(30)
    def trim(x,y,z,w,mat='bronze'):
        B('柜沿嵌线',(x,y,z),(w,.041,.043),mat)
    def rack(x,y,width,high,levels):
        for j in range(levels):
            z=.17+j*(high-.24)/(levels-1)
            B('陈列架',(x,y,z),(width,.59,.072),'chestnut')
            trim(x,y+.302,z,width)
        for s in (-1,1):
            B('立板',(x+s*(width-.071)*.5,y,high*.5),(.093,.60,high),'timber')
            B('角铜',(x+s*(width-.071)*.5,y,high+.019),(.121,.68,.124),'trim')
    def pennant(x,y,z,mat):
        m.mesh('叉尾幡',[(x+dx,y-.024*cos(dx*14),z+dz) for dx,dz in
             [(-.46,.06),(-.25,.05),(0,.06),(.25,.05),(.46,.06),(.45,-.98),(0,-.75),(-.46,-.98)]],
             [(0,1,6,7),(1,2,6),(2,3,6),(3,4,5,6)],mat)
        R('挂杆',(x-.56,y,z+.09),(x+.56,y,z+.09),.046,'bronze')
        for s in (-1,1):
            R('吊带',(x+s*.34,y,z+.08),(x+s*.34,y,3.87),.021,'rope')
            for v in (-1,1):R('金菱',(x,y+.047,z-.4+v*.29),(x+s*.21,y+.047,z-.4),.031,'gold')
    if code=='T2':
        m.part='弯钉 · 柜上小样与彩绘马具'
        # 棋马的脸侧和马鬃朝店门，样件前方有一套可近看的牙色与栗木棋子。
        x,y=3.51,10.30
        for sign in (-1,1):
            for j in range(6):
                R('金鬃线',(x-.27-j*.017,y+sign*.21,1.56-j*.073),(x-.034-j*.022,y+sign*.21,2.117-j*.074),.062,'beamlight')
            R('金辔',(x-.13,y+sign*.226,2.1),(x+.56,y+sign*.226,1.59),.046,'bronze')
            R('兽首缰',(x+.49,y+sign*.221,1.79),(x+.389,y+sign*.221,1.559),.063,'gold')
            B('黑曜石马眼',(x+.13,y+sign*.216,1.721),(.095,.04,.098),'iron')
        for z,r in [(.72,.477),(.872,.42)]:C('鎏金底座',(x,y,z),r,.06,'bronze',16)
        for a in range(8):
            for b in range(4):
                xx=2.61+a*.256;yy=11.04-b*.19
                if 3.02<xx<4 and b>0:continue
                tone='ivory' if a%2 else 'paint'
                C('棋子',(xx,yy,.732),.069,.124,tone,8)
                C('棋子花冠',(xx,yy,.832),.047,.109,tone,8)
        for i in range(3):pennant(1.41+1.29*i,8.49,3.32-.13*(i%2),['claret','olive','claret'][i])
        rack(10.61,7.36,3.74,1.93,4)
        for j in range(3):
            for i in range(5):
                xx=9.24+i*.695;z=.211+j*.563
                B('各色细木盒',(xx,7.41,z+.211),(.607,.468,.386),('oak','paint','chestnut','pine','claret')[(j+i)%5])
                B('盒盖线脚',(xx,7.41,z+.41),(.642,.492,.052),'beamlight')
                B('黄铜锁叶',(xx,7.66,z+.291),(.105,.04,.134),'bronze')
        for j in range(5):
            x=10.43+j*.366
            B('柜上抛光样板',(x,14.21,1.243),(.305,.269,.078),('pine','chestnut','oak','oldwood','claret')[j])
    if code=='T3':
        m.part='蒸汽与钢铁 · 弧光灯列与星盘配件'
        for j in range(12):
            a=j*pi/6;x=9.43+.616*cos(a);y=8.23+.616*sin(a)
            C('曜星',(x,y,1.933),.051,.083,'gold',8)
        for j in range(6):
            x=7.978+j*.656
            C('烛台样品',(x,7.74,.71),.128,.11,'bronze',9)
            C('灯座',(x,7.74,.878),.053,.252,'patina',8)
            C('水晶盏',(x,7.74,1.042),.115,.158,'seafoam' if j%2 else 'amber',8)
        for j in range(3):
            x=2.31+j*.698
            for k in range(1):
                y=7.964
                C('备货铸盆',(x,y,.24),.283,.46,'iron',12)
                for i in range(4):
                    C('叠口铜盆',(x,y,.485+i*.095),.294,.061,'patina' if k else 'bronze',12)
                    C('盆心',(x,y,.521+i*.095),.238,.041,'band',12)
        for j in range(4):
            x=6.61+j*1.12
            h=2.66+.41*cos(j*2)
            R('灯链',(x,1.42,h),(x,1.42,4.82),.029,'iron')
            C('灯上盖',(x,1.42,h),.257,.114,'bronze',8)
            C('吊灯',(x,1.42,h-.267),.199,.492,'amber' if j%2 else 'seafoam',8)
            C('灯下托',(x,1.42,h-.512),.233,.088,'bronze',8)
    if code=='T5':
        m.part='接待 · 旧信格与黄铜猫眼徽'
        rack(4.143,3.713,2.51,1.91,5)
        for i in range(4):
            x=3.23+i*.605
            for j in range(4):
                c=['claret','pine','bark','oldwood','sea','oak'][(i+j)%6];z=.398+j*.418
                B('收件匣',(x,3.71,z),(.565,.506,.349),c)
                B('象牙标签',(x,3.981,z+.039),(.221,.016,.082),'ivory')
                B('铜环',(x,4.006,z-.078),(.12,.045,.042),'bronze')
        x=3.16
        for j in range(20):
            a=2*pi*j/20;b=a+pi/10
            R('虎眼徽',(x+.54*cos(a),3.48,2.48+.29*sin(a)),(x+.54*cos(b),3.48,2.48+.29*sin(b)),.038,'bronze')
        B('猫瞳',(x,3.464,2.48),(.083,.11,.348),'honey')
        R('牌杆',(x,3.359,2.01),(x,3.359,2.71),.046,'iron')
    if code=='T4':
        m.part='药铺 · 沿墙陈列花篮与悬垂药串'
        for i in range(5):
            x=.9+i*1.08
            for j in range(5):
                yy=3.52+.016*j
                R('晒草系带',(x,yy,2.91),(x+(.088*j-.18),yy,2.22),.021,'rope')
                for q in range(4):
                    h=2.59-.16*q
                    B('晾草',(x+(.094*j-.188),yy,h),(.127,.126,.217),('leafb','leafa','leafc','sage')[(q+j+i)%4],.624*q)
                C('花穗',(x+(.086*j-.18),yy,1.97),.072,.172,['violet','apple','honey','ivory','violet'][i],6)
        R('晾药架',(.39,3.51,2.94),(5.86,3.51,2.94),.095,'beamlight')
        for x in [.57,5.73]:R('柱',(x,3.46,1.47),(x,3.51,2.99),.082,'timber')
        for i in range(2):
            x=8.836+.64*i
            for j in range(3):
                y=10.33+.641*j
                C('编篓',(x,y,.34),.288,.635,'rope',14)
                C('篓口',(x,y,.654),.307,.066,'beamlight',12)
                for k in range(14):
                    a=2*pi*k/14
                    C('浆果',(x+.17*cos(a),y+.17*sin(a),.729+rnd.random()*.075),.059,.088,('apple','honey','violet')[i],7)
    if code=='A2':
        m.part='陈列 · 帷幕与银线珠饰'
        for j in range(3):
            x=1.52+j*1.21
            pennant(x,5.85,3.76+.17*(j%2),'tealfabric' if j==1 else 'claret')
        # 衣裙轮廓以同心织带、盘扣与领缘重申
        for x,y,variant in [(3.35,7.7,1),(1.84,7.10,0),(2.,8.35,0)]:
            h=1.1 if variant else 1.
            for rad,z in [(.539,.321),(.517,.426),(.221,1.328),(.287,1.602)]:
                for j in range(32):
                    def p(i):
                        a=2*pi*i/32;rr=rad*(1.045+.044*cos(a*8))
                        return x+rr*cos(a),y+rr*.79*sin(a),.22+z*h
                    R('衣裙金线',p(j),p(j+1),.022 if variant else .016,'gold' if variant else 'trim')
            for j in range(5):C('琥珀盘扣',(x,y-.227,.22+h*(1.43+.074*j)),.021,.04,'honey',8)
        for j in range(6):
            y=7.04+j*.39
            for i in range(3):
                x=9.407-i*.263
                B('备货叠绒',(x,y,.256),(.232,.35,.498),['violet','redfabric','tealfabric','linen','ochre','olive'][(i+j)%6])
                B('丝带',(x,y,.514),(.044,.363,.037),'cloth')
