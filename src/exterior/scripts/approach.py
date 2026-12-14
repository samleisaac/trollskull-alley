"""外圈屋脊只供行人高度的视线延伸，不计入可编辑街坊或门牌。"""
from blocks import Builder,rect,ring,collection
import random,math
def build():
    group=collection('10　街景远处屋脊')
    m=Builder(group);m.part='远巷'
    m.box('道路延伸',(90,60,-.26),(750,700,.19),'street')
    r=random.Random(279)
    for angle in (0,90,180,270):
        a=math.radians(angle);cs=math.cos(a);sn=math.sin(a)
        def to(x,y):return (90+x*cs-y*sn,60+x*sn+y*cs)
        for j in range(2):
            y=(69 if angle%180==0 else 99)+25*j
            t=-(99 if angle%180==0 else 72)-32*j
            while t<(99 if angle%180==0 else 72)+32*j:
                w=r.uniform(7,16);d=r.uniform(8,17);h=r.uniform(7,15)+j*4
                x=t+w*.5;t+=w+.76
                front=y+r.uniform(0,5)
                if j==0 and (abs(x-33)<8 or abs(x+8)<7):continue
                e=[to(u,v) for u,v in rect(x-w*.5,front,x+w*.5,front+d)]
                m.prism('远屋',e,-.28,h,r.choice(['greyblock','bone','grey','sand','oldbrick']))
                m.mesh('远瓦',[(*p,h) for p in e]+[(*to(x,front),h+4),(*to(x,front+d),h+4)],[(0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4),(0,3,2,1)],r.choice(['smoke','slate','brownroof']))
                for k in range(3):
                    for row in range(int(h//3)):
                        m.box('灯火',(*to(x+w*.28*(k-1),front-.076),1.76+row*3.03),(1.06,.21,1.67),r.choice(['door','window','amber','window2']),a)
                if r.random()<.21:
                    xx,yy=to(x+w*.2,front+4)
                    m.cyl('尖拱塔',(xx,yy,h*.5+4),2.66,h+8,'block',8)
                    m.mesh('塔尖',[(px,py,h+7.9) for px,py in ring(xx,yy,3,8)]+[(xx,yy,h+16)],[(k,(k+1)%8,8) for k in range(8)]+[tuple(range(8))],'peak')
    m.finish()
    group.hide_render=True
    for ob in group.objects:ob.hide_set(True)
    return group
