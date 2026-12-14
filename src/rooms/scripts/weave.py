"""局部手织毯、铺地织物与使用痕迹，尺寸以米计。"""
from math import sin,cos,pi
from random import Random
def finish(m,code,lv):
    key=(code,lv);rng=Random(code+str(lv))
    m.part='旧织物与使用痕迹'
    def carpet(x,y,rx,ry,ang,hue,edge):
        def point(t,ratio):
            r=ratio*(1+.01*sin(t*7)+.011*sin(t*17+.5)+.006*sin(t*24))
            u,v=rx*cos(t)*r,ry*sin(t)*r
            return x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang)
        for j,(r,mat) in enumerate([(1,'timber'),(.978,edge),(.956,hue),(.864,edge),(.842,hue),(.53,edge),(.516,hue)]):
            m.prism('磨毛边', [point(i*pi/32,r) for i in range(64)],.006+j*.001,.017+j*.001,mat)
        for j in range(30):
            if rng.random()<.1:continue
            t=j*pi/15
            m.prism('勾边花叶',[point(t,.871),point(t-.044,.902),point(t,.949),point(t+.042,.907)],.022,.025,edge)
        for j in range(12):
            t=j*pi/6
            m.prism('环纹',[point(t,.75),point(t-.082,.642),point(t,.576),point(t+.082,.642)],.023,.025,edge)
        m.prism('花心',[point(i*pi/12,.416 if i%2 else .18) for i in range(24)],.024,.026,edge)
    if key==('T6',2):carpet(5.76,3.51,3.46,2.04,-.041,'claret','trim')
    if key==('T6',3):carpet(3.57,4.71,1.56,.82,-.78,'sea','cloth')
    if key==('T5',1):carpet(6.49,5.94,1.82,1.52,.23,'pine','honey')
    if key==('T4',2):carpet(4.01,8.79,2.19,1.61,-.22,'tealfabric','cloth')
    if key==('T3',2):carpet(6.98,8.89,2.72,2.01,.106,'sea','trim')
    if key==('A2',1):carpet(2.48,8.11,1.91,1.44,.32,'violet','cloth')
    if key==('A1',2):carpet(2.36,2.17,1.91,1.31,.27,'claret','trim')
    if key==('A1',1):
        for i in range(5):
            x,y=(.57,4.2+i*.37)
            m.cyl('茶果篮',(x,y,.24),.205,.44,'crate',10)
            for j in range(6):
                t=2*pi*j/6
                m.cyl('苹果',(x+.131*cos(t),y+.131*sin(t),.47),.066,.113,rng.choice(['apple','honey']),9)
        for i in range(10):
            x,y=rng.uniform(6.3,9.55),rng.uniform(2.97,3.46)
            m.cyl('铜币',(x,y,.924),.049,.016,'bronze',10)
