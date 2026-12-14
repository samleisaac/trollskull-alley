"""按宅院逐组搭建街区，支翼、呼应塔、骑楼和街墙分别组织。"""
from blocks import *
from lots import landmark
from streets import tree
class House(Builder):
    def __init__(self,c,k,name):
        super().__init__(collection(k+'　'+name,c),anchor=True)
        self.idx=0
    def wing(self,b,ht,rise=3.,along='x',hip=0.,face='n',slant=0.,offset=0.,shop=False,jetty=0.,mat='roof',base=.02,lip=.29):
        self.idx+=1
        x,y,u,v=b
        p=[(x,y),(u,y+offset),(u+slant,v),(x+slant,v-offset)]
        self.part='第%d翼 · 墙身'%self.idx
        if base<=.03:
            self.prism('石基',p,-.15,.36,'stone')
            base=.35
        if jetty:
            self.prism('底层',p,base,3.47,'stone')
            p=[(a+dx*jetty,b1+dy*jetty) for (a,b1),(dx,dy) in zip(p,rect(-.37,-1,.37,1))]
            self.prism('挑楼',p,3.46,ht,'wall')
            self.prism('檐边',p,3.39,3.62,'edge')
        else:
            self.prism('主屋',p,base,ht,'wall')
        self.part='第%d翼 · 开口'%self.idx
        levels=max(1,round((ht-base)/3.53))
        for j,(l,r) in enumerate(zip(p,p[1:]+p[:1])):
            side='nesw'[j]
            if side not in face:continue
            length=dist(l,r);a=atan2(r[1]-l[1],r[0]-l[0])
            def add(t,z,w,h,thick,col,d=.082):
                dd=d-(jetty if side in 'ns' else .37*jetty) if z<3.3 else d
                self.box('正面',(l[0]+cos(a)*t+sin(a)*dd,l[1]+sin(a)*t-cos(a)*dd,z),(w,thick,h),col,a)
            kind=(int(x*.713)+int(y)+self.idx)%4
            count=max(1,round(length/([3.86,3.01,4.24,3.49][kind] if not shop else 3.28)))
            pitch=length/count
            for i in range(levels):
                h=(ht-base)/levels
                if i and (levels>=3 or shop):add(length/2,base+i*h,length+.108,.17,.26,'stone')
                for j1 in range(count):
                    t=(j1+.5)*pitch
                    if i==0 and j1==count//2 and base<.4 and side==face[0]:
                        wd=min(pitch*.68,2.01 if shop else 1.58)
                        add(t,1.364,wd+.41,2.84,.24,'stone')
                        add(t,1.366,wd,2.675,.144,'shadow',.226)
                        add(t,.166,wd+.716,.265,.868,'stone',.394)
                        if shop:add(t,2.81,wd+.775,.125,.765,'edge',.219)
                    elif (side in 'ew' and j1%3==0 and not shop) or (i==0 and count>3 and j1==0 and not shop):continue
                    else:
                        z=base+(i+.551)*h
                        w=min(pitch*.69,1.48 if not shop or i else 2.45)
                        if i==levels-1 and i>1:w*=.736
                        hh=min(1.89,h*.47)
                        if kind==0 and i>0:
                            for offset in (-w*.368,w*.368):add(t+offset,z,w*.47,hh*1.19,.175,'door')
                            add(t,z-hh*.59,w*1.44,.158,.538,'edge')
                        elif kind==2 and i>0:
                            add(t,z,w*1.62,hh,.38,'stone',.15)
                            add(t,z,w*1.48,hh*.91,.12,'door',.36)
                            add(t,z-hh/2,w*1.83,.148,.75,'edge',.25)
                            add(t,z+hh/2,w*1.72,.15,.65,'edge',.24)
                            for d in (-.26,.26):add(t+w*d,z,.106,hh,.14,'edge',.42)
                        else:
                            add(t,z,w,hh,.165,'glass' if shop else 'door')
                            add(t,z-hh/2,w+.228,.115,.337,'edge')
                            if w>1.44:add(t,z,.093,hh,.146,'edge',.18)
            if jetty and side in 'ns':
                for j1 in range(count+1):
                    t=.21+(length-.42)*j1/count
                    pt=(l[0]+cos(a)*t,l[1]+sin(a)*t)
                    self.beam('托木',(pt[0]-jetty*sin(a),pt[1]+jetty*cos(a),2.68),(*pt,3.49),.18,'stone')
        self.part='第%d翼 · 屋架'%self.idx
        if rise>0:
            ridge(self,p,ht,rise,along,hip,mat,lip)
        else:
            self.prism('平台',p,ht-.09,ht+.046,'stone')
            for l,r in zip(p,p[1:]+p[:1]):self.beam('矮墙',(*l,ht+.192),(*r,ht+.192),.342,'edge')
        return p
    def turret(self,x,y,rad,h,tip=4.,n=8,base=.12):
        self.part='角楼'
        self.cyl('塔体',(x,y,(h+base)*.5),rad,h-base,'wall',n)
        self.cyl('檐',(x,y,h-.43),rad+.2,.44,'edge',n)
        self.cyl('环',(x,y,h-2.93),rad+.14,.179,'stone',n)
        for j in range(n):
            a=2*pi*j/n
            self.box('拱窗',(x+rad*cos(pi/n)*cos(a),y+rad*cos(pi/n)*sin(a),h-1.66),(.24,rad*.407,1.34),'door',a)
        if tip:cone(self,x,y,h,rad+.41,tip,n)
        else:
            self.cyl('平台',(x,y,h),rad+.15,.22,'stone',n)
            for j in range(n):
                a=2*pi*j/n
                self.box('垛口',(x+rad*.94*cos(a),y+rad*.94*sin(a),h+.392),(.36,rad*.39,.7),'edge',a)
    def portico(self,x1,x2,y,h,span):
        self.part='街廊'
        w=(x2-x1)/span
        for j in range(span+1):
            cx=x1+j*w
            self.box('柱',(cx,y,h/2),(.564,.626,h),'stone')
            self.box('柱础',(cx,y,.41),(.762,.805,.86),'edge')
            self.box('柱头',(cx,y,h-1.23),(.804,.778,.237),'edge')
            for s in (-1,1):
                if not 0<=j+s<=span:continue
                self.beam('斜撑',(cx,y,h-1.3),(cx+s*.96,y,h-.206),.342,'stone')
        self.box('过梁',((x1+x2)/2,y,h-.14),(x2-x1+.76,.74,.351),'edge')
    def bridge(self,b,h=3.65,roof=2.4,direction='x'):
        self.wing(b,h+2.63,roof,direction,.06,'ns',base=h)
        self.portico(b[0]+.25,b[2]-.25,b[1]+.29,h,max(1,round((b[2]-b[0])/3.9)))
        self.portico(b[0]+.25,b[2]-.25,b[3]-.29,h,max(1,round((b[2]-b[0])/3.9)))
def inner(groups):
    result=[]
    def pin(name,x,y,z):
        result.append(dict(name=name,x=x-90,y=60-y,z=z))
    count=0
    def new(g,k,name):
        nonlocal count
        count+=1
        return House(groups[g],k,name)

    m=new('W','W01','西口双山墙')
    m.wing((.72,35.14,10.6,44.3),10.17,5.21,'y',0,'ne',-.14,.55,jetty=.54)
    m.wing((.93,44.18,8,57.97),6.54,3.2,'y',.22,'se',.35,-.27)
    m.wing((7.32,44.37,10.96,53.5),4.8,1.66,'y',0,'e')
    stack(m,6,39,8,16.55);m.finish()
    m=new('W','A1','赤脚板酒馆')
    p=m.wing((11.27,34.37,24,43.28),7.42,4.07,'x',.1,'nw',.19,-1.06,shop=True)
    m.wing((11.48,42.5,17.39,52.61),6.59,3.57,'y',0,'e',.29)
    m.wing((17.9,42.64,24.68,56),4.16,2.79,'y',.18,'w',.38)
    m.wing((11.06,50.63,25.04,56.44),7.84,3.89,'x',.18,'swe',-.04,.13,shop=True,jetty=.52)
    m.turret(13.49,36.51,2.58,10.27,3.88,8)
    m.portico(12.07,23.93,58.29,3.3,4)
    m.box('低廊',(18,57.66,3.41),(12.8,2.144,.23),'roof')
    for j in range(17):
        h=.228*(j+1);m.box('客房外梯',(26,56.68-j*.345,h/2),(1.53,.346,h),'stone')
    m.beam('栏杆',(26.6,56.71,1.12),(26.6,51.18,4.79),.094,'edge')
    stack(m,19.71,53.12,7,12.64)
    pin('赤脚板酒馆',17,53,11.6);m.finish()
    m=new('W','W02','木料院北宅')
    m.wing((25.12,32.98,35.62,42.95),10.68,4.16,'x',.22,'nw',.61,-.86)
    m.wing((26.02,41.52,31.1,48.83),5.82,2.31,'y',.18,'s',1.02,.63)
    m.wing((30.99,42.24,35.79,46.81),3.52,0,face='e')
    stack(m,26.91,37.56,9.71,14.99);m.finish()
    m=new('W','T2','弯钉木匠店')
    p=m.wing((36.85,32.53,51.42,40.54),7.82,3.35,'x',.23,'n',.37,-.56,jetty=.65)
    for t in (.21,.49,.76):dormer(m,p[0],p[1],7.82,t)
    m.wing((44.2,40,51.7,56.72),5.56,4.39,'y',0,'sw',1.01,0,shop=True)
    m.wing((37.51,42.07,44.67,54.51),3.95,3.49,'y',0,'sw',.87,.32,shop=True)
    m.wing((39.44,38.28,44.81,45.61),8.07,2.12,'x',.1,'w',.12)
    stack(m,49.06,39.02,6.1,12.4)
    landmark(m,'T2',rect(37.49,32,52.77,56.7),3,7)
    pin('弯钉木匠店',46.1,47.3,10);m.finish()
    m=new('W','W03','北街退台宅')
    m.wing((52.57,32.3,60.95,49.66),10.95,5.06,'y',0,'nw',.38,.18,jetty=.36,mat='slate')
    m.wing((53.38,48.17,63.1,56.54),8.66,3.55,'x',.17,'s',.63,-.68)
    m.turret(55.43,55.46,2.21,11.44,0,8)
    stack(m,58.1,37.83,10.1,16.97);m.finish()
    m=new('W','W04','拱廊宅')
    m.wing((61.65,33.57,75.92,42.76),7,4.42,'x',.19,'n',.37,1.2)
    m.wing((61.99,41.63,68.21,51.52),7.46,3.05,'y',.1,'se',-.67,.5)
    m.bridge((67.87,43.12,76.7,47.35),3.95,2.79)
    m.wing((70.21,47.42,75.93,51.21),3.97,1.81,'x',0,'s')
    stack(m,70,38.5,6.3,12.82);m.finish()
    m=new('W','T6','书龙宝藏')
    p=m.wing((76.81,33.91,88.31,43.32),10.79,5.12,'x',.21,'ne',.25,-.73,jetty=.48)
    from north import _oriel
    _oriel(m,82.82,32.53,3.66,3.19,5.06)
    m.wing((80.2,32.53,85.37,39.18),11.36,4.86,'y',0,'n',shop=True)
    m.wing((78.14,41.98,84.45,51.08),7.67,2.58,'y',0,'e')
    m.wing((77.26,50.06,88.74,58.9),10.29,4.94,'x',.11,'sew',.34,.12,shop=True,mat='slate')
    m.wing((84.17,41.94,88.12,49.93),4.1,0,face='e')
    landmark(m,'T6',rect(76.7,33.65,88.77,58.9),3.48,12.84)
    m.turret(87.05,56.74,1.948,13.3,4.09,8)
    dormer(m,(77.26,50.06),(88.74,50.18),10.29,.312)
    dormer(m,(77.26,50.06),(88.74,50.18),10.29,.71)
    m.turret(79.88,40.65,2.53,15.42,4.12,8)
    stack(m,83.91,57.6,9.9,15.87)
    pin('书龙宝藏',83,52,15.5);m.finish()

    m=new('E','A2','银梭裁缝铺')
    m.wing((132.09,33.65,142.71,44.25),8.09,5.36,'y',0,'new',.26,.22,shop=True,jetty=.35)
    m.wing((132.68,42.33,139.2,52.81),10.61,3.2,'y',.24,'sw',-.37,.42)
    m.bridge((138.78,46.71,143.71,52.41),3.76,1.68,'y')
    landmark(m,'A2',rect(132.09,33.65,142.71,44.25),3.7,8)
    stack(m,136.1,46.1,10.34,14.87);pin('银梭裁缝铺',137.6,38.9,13.66);m.finish()
    m=new('E','E02','卸货院小楼')
    m.wing((132.48,53.54,143.15,61.25),6.89,3.25,'x',.16,'sw',.63,-.32)
    canopy(m,(142.9,61.43),(134.02,61.43),3.2,2.49)
    m.finish()
    m=new('E','E03','东口双连宅')
    m.wing((150.34,34.68,159.44,42.61),11.31,4.69,'y',0,'nw',.36,-.45,jetty=.73,mat='slate')
    m.wing((150.76,42.34,156.28,51.84),6.94,3.68,'y',0,'ws',.91,.29)
    m.turret(157.17,48.69,2.41,8.25,2.54,6)
    stack(m,156.55,39.73,9.78,16.26);m.finish()
    m=new('E','E04','东街围院府邸')
    p=m.wing((160.48,34,178.48,41.19),10.92,4.15,'x',.18,'ns',.11,-.49)
    m.portico(161.22,171.06,32.34,3.38,3)
    m.box('露台',(166.14,33.06,3.5),(10.77,2.47,.25),'stone')
    for t in (.209,.458):dormer(m,p[0],p[1],10.92,t)
    m.wing((160.73,40.98,166.47,51.87),7.07,3.46,'y',0,'ew',.1)
    m.wing((172.66,40.22,178.67,54.83),10.72,4.76,'y',0,'sw',.02)
    m.bridge((161.66,50.96,173.17,54.82),3.38,2.45)
    m.turret(175.03,37.2,3.18,15.3,5.18,10)
    stack(m,163.87,37.46,9.8,15.82)
    tree(m,169.53,46.11,6.65,2.57,101);m.finish()
    m=new('E','T5','虎眼侦探社')
    m.wing((149.79,57.55,158.12,65.11),6.98,5.27,'y',0,'wn',.49,.08,mat='slate')
    m.wing((153.16,64.63,159.55,68.14),4.71,1.84,'x',.18,'s')
    landmark(m,'T5',rect(149.6,57.55,158.12,67.84),3.5,7)
    stack(m,154,62.75,8,13.28)
    pin('虎眼侦探社',154,61,12.17);m.finish()
    m=new('E','E06','坡角三宅')
    m.wing((159.82,59.47,165.31,70.97),9.75,3.1,'y',0,'ns',1.05,.54)
    m.wing((166.04,60.39,171.93,69.28),7.42,3.87,'y',0,'ns',.99,-.54)
    m.wing((172.55,59.12,178.67,70.44),6.77,2.64,'y',.2,'ns',.21,.16)
    stack(m,168.7,65.94,7.6,11.52);m.finish()
    return count,result
