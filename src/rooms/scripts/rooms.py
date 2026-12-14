"""店内舞台与外景共用米制、材质及木架色系，前壁剖低。"""
from math import pi,sin,cos,atan2,hypot
from random import Random
from blocks import rect
SHOPS={
'T2':('弯钉木匠店',15,16,'ochre','chestnut','olive',['前店与木作坊','画样间与起居室']),
'T3':('蒸汽与钢铁',14,13,'greyblock','oldwood','patina',['铸件铺与炉房','夫妻居所']),
'T4':('柯瑞隆之冠',11,13,'chalk','paint','pine',['药铺与茶座','晾草与起居室','弧顶温室']),
'T5':('虎眼侦探社',9,8,'grey','oldwood','claret',['接待室与后办公室']),
'T6':('书龙宝藏',12,9,'bone','chestnut','sea',['书铺与藏书廊','阅览与抄录室','修书间与私宅']),
'A1':('赤脚板酒馆',14,12,'salmon','timber','claret',['炉边酒厅','客房与浴间']),
'A2':('银梭裁缝铺',11,10,'linen','chestnut','violet',['布料与试衣间','裁剪与刺绣间'])}
def floor(m,w,d,code,level,rng,stairs):
    m.part='楼板与剖面'
    stone=(code in ('T3','T4') and level==1) or (code=='T4' and level==3)
    # 阶井真实镂空。窄面挑檐为陈列用下缘。
    def base(x,y,a,b):
        m.prism('暗底',rect(x,y,a,b),-.515,-.097,'oldwood')
    if level==1:base(-.3,-.3,w+.3,d+.3)
    else:
        base(-.3,-.3,w-1.85,d+.3);base(w-1.85,4.61,w+.3,d+.3)
        base(w-1.85,-.3,w+.3,.12);base(w-.14,.12,w+.3,4.61)
    for mat,h,t,ext in [('iron',-.452,.222,.23),('bronze',-.324,.057,.289),('timber',-.192,.184,.253)]:
        for x in (-ext,w+ext):m.box('封边',(x,d/2,h),(.17,d+.64,t),mat)
        for y in (-ext,d+ext):m.box('封边',(w/2,y,h),(w+.58,.17,t),mat)
    def wood(x,y,a,b):
        n=max(1,round((b-y)/(.64 if stone else .288)))
        dy=(b-y)/n
        for j in range(n):
            l=x
            while l<a-.014:
                width=rng.uniform(.85,1.37) if stone else rng.uniform(2.1,4.91)
                if l==x:width*=rng.uniform(.5,1)
                step=min(a-l,width)
                if a-l-step<.34:step=a-l
                mat=rng.choice(['stone','stone','greyblock','stone','block']) if stone else rng.choice({
                    'T2':['fine','floor2','floor1','floor3'],'T5':['floor4','clove','floor0'],
                    'A1':['warmfloor','floor1','floor3','clove'],'T6':['floor0','floor1','clove','floor3'],
                    'A2':['floor2','ashfloor','floor1']}.get(code,['floor0','floor1','floor2','floor3']))
                m.box('磨蚀木板' if not stone else '铺石',(l+step/2,y+(j+.5)*dy,-.049),(step-.013,dy-.012,.098),mat)
                if step>1.6 and not stone and rng.random()<.37:
                    for i in (-1,1):m.cyl('齐头钉',(l+.092,y+(j+.5)*dy+i*.067,.004),.014,.011,'iron',6)
                l+=step
    if level==1:wood(0,0,w,d)
    else:wood(0,0,w-1.85,4.61);wood(0,4.61,w,d)
    if not stairs:return
    m.part='楼梯与井栏'
    def B(x,y,z,u,v,t,c):m.box('梯部',(x,y,z),(u,v,t),c)
    if level>1:
        B(w-.993,.47,-1.702,1.788,.784,.217,'timber')
        B(w-.994,2.37,-1.887,1.775,4.61,.292,'shadow')
        if level==len(SHOPS[code][-1]):B(w-1.43,2.35,-.074,.86,4.51,.141,'oak')
    for side in range(2):
        if (side==0 and level==len(SHOPS[code][-1])) or (side==1 and level==1):continue
        x=w-(1.412 if side==0 else .545)
        bottom=0 if side==0 else -1.68
        if side==0:
            B(w-.974,.468,1.634,1.81,.807,.167,'oak')
        for j in range(10):
            y=4.419-j*.373
            z=(.168*(j+1) if not side else -.168*(j+1))
            B(x,y,z-.078,.844,.388,.158,'chestnut')
            B(x,y+.167,z-.002,.843,.051,.052,'trim')
            if side==0:B(x,y,z/2-.07,.71,.352,z,'timber')
        if side==0:
            for xx in [x-.423,x+.43]:
                for j in range(0,11,2):
                    y=4.575-j*.373
                    B(xx,y,.461+j*.168,.079,.079,.936,'timber')
                m.beam('斜扶手',(xx,4.69,.95),(xx,.711,2.672),.101,'beamlight')
            if level==1:
                for j in range(10):
                    B(w-.546,.998+j*.373,1.743+j*.168,.84,.384,.157,'chestnut')
                m.beam('回梯侧梁',(w-.94,.81,1.66),(w-.94,4.63,3.30),.16,'timber')
                m.beam('回梯侧梁',(w-.145,.81,1.66),(w-.145,4.63,3.30),.16,'timber')
                for j in range(5):B(w-.93,1.12+j*.766,2.20+j*.345,.072,.073,.88,'timber')
                m.beam('上层手扶',(w-.93,1.,2.6),(w-.93,4.42,4.17),.088,'beamlight')
    if level>1:
        for i in range(6):B(w-.99,.51+i*.794,.445,.073,.075,.91,'timber')
        B(w-.99,2.41,.926,.108,4.55,.109,'beamlight')
def glasshouse(m,w,d):
    m.part='花房 · 露顶与拱肋'
    # 后跨完整玻璃顶，仅保留最外两道完整弧肋以便观察植栽。
    def rib(y):
        return [(w/2+(w/2+.109)*cos(pi*i/18),y,1.92+3.46*sin(pi*i/18)) for i in range(19)]
    for j in range(1,8):
        y=(j-1)*d/7
        line=rib(y)
        for i,(a,b) in enumerate(zip(line,line[1:])):
            if j<3 or i<2 or i>=16:m.beam('拱肋',a,b,.114,'patina')
        for x in (-.053,w+.053):
            m.box('铜柱',(x,y,1.01),(.137,.154,2.02),'patina')
            m.beam('斜撑',(x,y,1.38),(x,y+.52,1.93),.074,'bronze')
    for x in (0,w):
        m.box('花架低墙',(x,d/2,.32),(.242,d,.64),'castle')
        m.box('沿',(x,d/2,1.908),(.106,d,.145),'patina')
    for p,q in zip(rib(0),rib(0)[1:]):
        m.mesh('背窗',[(p[0],-.074,.11),(q[0],-.074,.11),(q[0],-.074,q[2]),(p[0],-.074,p[2])],[(0,1,2,3)],'glassgreen')
        m.beam('玻璃铅框',p,(p[0],0,.064),.07,'bronze')
    for z in (1.34,2.54):m.box('长框',(w/2,0,z),(w,.097,.109),'patina')
def build(m,code,level):
    title,w,d,finish,wood,shutter,labels=SHOPS[code]
    rng=Random('入巷'+code+str(level))
    floor(m,w,d,code,level,rng,len(labels)>1)
    if level==3 and code=='T4':
        glasshouse(m,w,d);return
    m.part='承重墙、旧梁与窗'
    def panel(p,q,height,count,main=False):
        dx=q[0]-p[0];dy=q[1]-p[1]
        a=atan2(dy,dx);L=hypot(dx,dy)
        def loc(t,off,z):return p[0]+cos(a)*t-sin(a)*off,p[1]+sin(a)*t+cos(a)*off,z
        def bar(t,off,z,width,b,h,mat):m.box('壁面',loc(t,off,z),(width,b,h),mat,a)
        bar(L*.5,-.156,height*.5,L+.11,.31,height,finish if height>1 else wood)
        bar(L*.5,-.187,-.045,L+.118,.325,.27,'stone')
        bar(L*.5,-.137,height,L+.266,.46,.17,wood)
        bar(L*.5,-.129,height+.106,L+.28,.47,.04,'trim' if main else 'beamlight')
        if height<=1:return
        for z in [.22,.835]:bar(L*.5,-.046,z,L+.02,.184,.123,wood)
        for i in range(count+1):
            t=L*i/count
            bar(t,-.008,height/2,.213,.283,height+.097,wood)
            for sign in (-1,1):
                if 0<=i+sign<=count and height>2.7:m.beam('膝撑',loc(t,.063,height-.77),loc(t+sign*.76,.063,height-.054),.15,'beamlight')
        if not main:return
        for k in range(count):
            t=(k+.5)*L/count
            if k in (0,count-1) or (code=='T3' and k==1):continue
            shade='window2' if k%3 else 'seafoam'
            span=min(L/count*.63,1.78)
            bar(t,.02,2.22,span,.066,1.49,shade)
            for j in [-1,0,1]:bar(t+j*span*.5,.077,2.22,.086,.12,1.61,wood)
            for z in [1.45,2.37,2.98]:bar(t,.08,z,span+.21,.143,.101,wood)
            bar(t,.104,1.41,span+.28,.305,.12,'mortar')
            for s in (-1,1):
                bar(t+s*(.191+span*.5),.042,2.22,.26,.136,1.531,shutter)
                for z in [1.74,2.65]:bar(t+s*(.191+span*.5),.127,z,.28,.069,.06,'bronze')
    panel((0,0),(w,0),3.55,max(4,round(w/2.83)),True)
    for x in (0,w):
        def side(a,b,h,n):
            panel((x,b),(x,a),h,n) if x==0 else panel((x,a),(x,b),h,n)
        side(0,d*.316,3.11,2)
        side(d*.316,d*.67,1.27,2)
        side(d*.67,d,.55,2)
    if level==1:
        panel((w,d),(w/2+.99,d),.39,2);panel((w/2-.99,d),(0,d),.39,2)
        for xx in (w/2-1.025,w/2+1.025):
            m.box('门柱',(xx,d,.808),(.263,.358,1.706),wood)
            m.box('包铜',(xx,d,1.674),(.314,.396,.145),'bronze')
        for j in range(2):m.box('出檐石阶',(w/2,d+.18+j*.385,-.143-j*.174),(2.31+.134*j,.43,.24),'mortar')
    else:panel((w,d),(0,d),.4,3)
