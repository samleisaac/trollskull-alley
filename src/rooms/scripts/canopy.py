"""与剖面分开的室内上壁和梁架，门口视角启用。"""
from math import cos,sin,pi
from random import Random
def build(m,code,lv,w,d,wood,plaster,paint):
    m.part='入店上壁'
    B=m.box
    rng=Random(code+str(lv))
    if code=='T4' and lv==3:
        for i in range(8):
            y=d*i/7
            for n in range(18):
                def a(t,u):return (w*.5+(w/2+.104)*cos(t*pi/18),u,1.92+3.46*sin(t*pi/18))
                m.beam('温室高肋',a(n,y),a(n+1,y),.084,'patina')
                if i<7:m.mesh('夜玻璃',[a(n,y),a(n+1,y),a(n+1,y+d/7),a(n,y+d/7)],[(0,1,2,3)],'window2')
        for x in [-.115,w+.115]:B('玻璃侧墙',(x,d/2,1.241),(.035,d,1.396),'window2')
        return
    high={'T2':4.97,'T3':5.11,'T6':4.68,'T4':4.37,'A2':4.44,'A1':4.09,'T5':3.82}[code]
    if lv>1:high=4.19
    B('头墙',(w/2,-.18,(high+3.49)/2),(w+.82,.27,high-3.49),plaster)
    for x in (-.266,w+.266):
        B('整墙',(x,d/2,high/2),(.144,d+.54,high),plaster)
        for z in [1.05,3.34,high-.29]:
            B('墙枋',(x,d/2,z),(.362,d+.52,.156),wood)
    for x in [w*.25-.46,w*.75+.46]:
        B('迎街半墙',(x,d+.197,high/2),(w*.5-.91,.226,high),plaster)
    B('门楣',(w/2,d+.183,3.108),(2.27,.28,1.24),wood)
    count=max(3,round(d/2.48))
    for i in range(count+1):
        y=i*d/count
        B('穿梁',(w/2,y,high-.26),(w+.64,.217,.322),wood)
        for x,s in ((-.08,1),(w+.08,-1)):
            B('边柱',(x,y,high*.5),(.26,.259,high),wood)
            m.beam('雀替',(x,y,high-1.13),(x+s*.96,y,high-.365),.159,wood)
            if i in (1,2,3,4) and y<d-.7:
                xx=x+s*.075
                B('内檐软幔',(xx,y+.674,2.408),(.061,1.11,1.437),paint)
                for z in (1.85,3.05):B('刺绣幅边',(xx+s*.032,y+.674,z),(.048,1.11,.067),'trim')
                for a in (1,-1):
                    m.beam('菱绣',(xx+s*.045,y+.674+a*.34,2.42),(xx+s*.045,y+.674,2.87),.046,'trim')
                    m.beam('菱绣',(xx+s*.045,y+.674+a*.34,2.42),(xx+s*.045,y+.674,1.995),.046,'trim')
            if i%2==1 and i<count:
                B('灯臂',(x+s*.33,y,3.26),(.66,.067,.08),'iron')
                B('格灯',(x+s*.55,y,3.01),(.175,.174,.305),'amber')
                for z in [2.82,3.19]:B('铜沿',(x+s*.55,y,z),(.231,.229,.069),'bronze')
    m.part='入店顶板'
    for i in range(12):
        B('旧杉板',(w*(i+.5)/12,d/2,high),(w/12-.016,d+.85,.19),rng.choice(['bark','timber','oldwood']))
    for i in range(4):B('纵枋',(w*i/3,d/2,high-.133),(.19,d+.68,.204),wood)
