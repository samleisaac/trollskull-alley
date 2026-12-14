"""屋脊、山墙木构、排水与陶烟管。先导入 blocks，再调用 install()。

保留原始坡顶/塔尖/烟囱函数；新增部分临时归入「脊檐细部」。
不创建材质，不操作文件；庄园 T1 与五尺单位的模型由主任务处理。
"""
from math import atan2, ceil, cos, hypot, pi, sin
from functools import wraps


def _skip(m):
    return m.unit != 1 or m.col.name.startswith('T1')


def _style(m):
    return sum((j+3)*ord(c) for j,c in enumerate(m.col.name)) % 7


def _mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _lift(p,z):
    return p[0],p[1],z


def _gutter(m,a,b,z,material):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    if length<.4:
        return
    nx,ny=dy/length,-dx/length
    # 实体 U 槽截面，顶面开口，内外壁均有几何厚度。
    profile=[(-.10,.07),(-.10,-.10),(.10,-.10),(.10,.07),
             (.063,.07),(.063,-.06),(-.063,-.06),(-.063,.07)]
    vs=[(p[0]+nx*r,p[1]+ny*r,z+h) for p in (a,b) for r,h in profile]
    fs=[tuple(range(7,-1,-1)),tuple(range(8,16))]
    fs += [(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)]
    m.mesh('开口铜天沟',vs,fs,material)


def _drain(m,p,q,z,style):
    dx,dy=q[0]-p[0],q[1]-p[1]
    length=hypot(dx,dy)
    if length<1 or z<2:
        return
    nx,ny=dy/length,-dx/length
    x,y=p[0]+.36*dx/length,p[1]+.36*dy/length
    top=z-.13
    px,py=x+nx*.16,y+ny*.16
    if not (.36<px<179.64 and .36<py<119.64):
        return
    m.beam('雨管鹅颈',(x,y,top),(px,py,top-.35),.095,'bronze')
    bottom=.31
    m.cyl('落雨管',(px,py,(top-.35+bottom)/2),.052,top-.35-bottom,
          'patina' if style%3==0 else 'iron',8)
    for t in (.26,.70):
        zz=bottom+(top-.35-bottom)*t
        m.box('雨管铁抱箍',(px,py,zz),(.14,.14,.055),'iron')
        m.beam('雨管墙钉',(px,py,zz),(px-nx*.21,py-ny*.21,zz),.025,'iron')
    m.beam('雨管出水弯',(px,py,bottom),(px+nx*.25,py+ny*.25,.18),.10,'bronze')


def _gable_frame(m,a,b,peak,z,h,style):
    # 与原山墙面有 6 cm 间距，木构不会与灰泥闪烁。
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    if length<1.5 or h<.9:
        return
    nx,ny=dy/length*.065,-dx/length*.065
    aa=(a[0]+nx,a[1]+ny,z+.09)
    bb=(b[0]+nx,b[1]+ny,z+.09)
    pp=(peak[0]+nx,peak[1]+ny,z+h-.06)
    width=min(.17,max(.105,length*.018))
    m.beam('山墙封檐木',aa,pp,width,'timber')
    m.beam('山墙封檐木',bb,pp,width,'timber')
    m.beam('山墙底横木',aa,bb,width,'timber')
    m.beam('山墙王柱',_mix(aa,bb,.5),pp,width,'beamlight')
    if style%3==0:
        for t in (.31,.61):
            m.beam('三层山墙横木',_mix(aa,pp,t),_mix(bb,pp,t),width*.73,'timber')
    elif style%3==1:
        m.beam('燕尾山墙斜撑',_mix(aa,bb,.19),_mix(bb,pp,.58),width*.75,'timber')
        m.beam('燕尾山墙斜撑',_mix(aa,bb,.81),_mix(aa,pp,.58),width*.75,'timber')
    else:
        for t in (.27,.73):
            foot=_mix(aa,bb,t)
            end=_mix(aa,pp,t*2) if t<.5 else _mix(bb,pp,(1-t)*2)
            m.beam('山墙短立木',foot,end,width*.70,'timber')
    # 木榫处只有小铜扣，保留木构的总体尺度。
    m.cyl('山墙脊铜钉',(pp[0],pp[1],pp[2]+.035),.065,.05,'bronze',8)


def _ridge_details(m,p,z,h,axis,hip,lip,result):
    style=_style(m)
    a,b,c,d=p if axis=='y' else [p[1],p[2],p[3],p[0]]
    cx,cy=_mix(_mix(a,b,.5),_mix(d,c,.5),.5)
    dist=lambda u,v:hypot(v[0]-u[0],v[1]-u[1])
    sx=1+lip*2/(dist(a,b) if axis=='y' else dist(a,d))
    sy=1+lip*2/(dist(a,d) if axis=='y' else dist(a,b))
    e=[(cx+(x-cx)*sx,cy+(y-cy)*sy) for x,y in (a,b,c,d)]
    ra,rb=result
    metal='patina' if style in (0,4) else 'bronze'
    m.beam('脊铜扣瓦',(*ra,z+h+.055),(*rb,z+h+.055),.105,metal)
    length=dist(ra,rb)
    count=max(1,min(5,ceil(length/3.5)))
    for j in range(count+1):
        q=_mix(ra,rb,j/count)
        m.cyl('屋脊骑缝扣',(q[0],q[1],z+h+.075),.08,.09,'bronze',8)
    for j,t in enumerate((.035,.965)):
        q=_mix(ra,rb,t)
        m.cyl('脊端小座',(q[0],q[1],z+h+.12),.10,.16,metal,8)
        if (style+j)%2:
            m.beam('细脊收头',(q[0],q[1],z+h+.17),
                   (q[0],q[1],z+h+.36),.035,'peak')
        else:
            m.box('卷脊端帽',(q[0],q[1],z+h+.21),(.16,.16,.13),metal,pi/4)
    if hip<.015:
        _gable_frame(m,e[0],e[1],ra,z,h,style)
        _gable_frame(m,e[2],e[3],rb,z,h,style+1)
    else:
        # 四坡屋只有收边与角脊，不强加虚假的木山墙。
        for edge,peak in ((e[0],ra),(e[1],ra),(e[2],rb),(e[3],rb)):
            m.beam('角脊铜条',(*edge,z+.07),(*peak,z+h+.035),.045,metal)
    # 长边下椽：按照长度改变节距，并限制密度。
    edges=((e[3],e[0]),(e[1],e[2]))
    for start,end in edges:
        L=dist(start,end)
        if L<.5:
            continue
        nx,ny=(end[1]-start[1])/L,-(end[0]-start[0])/L
        n=max(2,min(8,round(L/(1.55+.12*(style%3)))))
        for j in range(n):
            t=(j+.5)/n
            q=_mix(start,end,t)
            # 切向短梁承住原檐板，椽尾外露 10 cm。
            m.beam('檐下短椽',(q[0]-nx*.36,q[1]-ny*.36,z+.09),
                   (q[0]+nx*.10,q[1]+ny*.10,z-.12),.095,'beamlight')
        _gutter(m,start,end,z-.055,metal)
    if not getattr(m,'_street_eaves_drain',False):
        _drain(m,*edges[style%2],z,style)
        m._street_eaves_drain=True


def _pot(m,x,y,base,radius,height,n=8):
    # 陶烟管有内外壁和开口，顶部不会被实心圆柱封住。
    vs=[]
    for r,z in ((radius,base),(radius,base+height),
                (radius*.66,base+.08),(radius*.66,base+height)):
        vs.extend((x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n),z) for j in range(n))
    fs=[]
    for j in range(n):
        k=(j+1)%n
        fs.extend(((j,k,n+k,n+j),(2*n+j,3*n+j,3*n+k,2*n+k),
                   (n+j,n+k,3*n+k,3*n+j)))
    m.mesh('开口陶烟管',vs,fs,'tilepot')
    m.cyl('烟管内暗',(x,y,base+.065),radius*.63,.015,'ash',8)
    m.cyl('陶管根箍',(x,y,base+.07),radius*1.08,.10,'mortar',8)


def install():
    """幂等安装；应在 import district/courts/north/south/build 之前调用。"""
    import blocks
    if getattr(blocks,'_street_eaves_installed',False):
        return
    original_ridge,original_cone,original_stack=blocks.ridge,blocks.cone,blocks.stack

    @wraps(original_ridge)
    def ridge(m,p,z,h,axis='y',hip=0.,mat='roof',lip=.29):
        result=original_ridge(m,p,z,h,axis,hip,mat,lip)
        if _skip(m):
            return result
        part=m.part
        try:
            m.part='脊檐细部'
            _ridge_details(m,p,z,h,axis,hip,lip,result)
        finally:
            m.part=part
        return result

    @wraps(original_cone)
    def cone(m,x,y,z,r,h,n=8):
        result=original_cone(m,x,y,z,r,h,n)
        if _skip(m):
            return result
        part=m.part
        try:
            m.part='脊檐细部'
            style=_style(m)
            for height in (.06,min(.55,h*.18)):
                radius=r*(1-height/h)+.025
                m.cyl('塔尖腰带',(x,y,z+height),radius,.085,
                      'patina' if style%2 else 'bronze',n)
            # 斜铜带落在既有锥面之上。
            for j in range(0,n,2):
                a=pi/n+j*2*pi/n
                m.beam('塔角铜带',(x+r*cos(a),y+r*sin(a),z+.08),
                       (x+.12*r*cos(a),y+.12*r*sin(a),z+h*.9),.042,'bronze')
            top=z+h
            m.cyl('塔尖轴箍',(x,y,top+.18),.13,.12,'gold' if style==0 else 'bronze',8)
            m.beam('小风向杆',(x-.28,y,top+.33),(x+.37,y,top+.33),.03,'iron')
            m.mesh('小风旗',[(x+.04,y,top+.48),(x+.46,y,top+.53),
                             (x+.30,y,top+.31),(x+.04,y,top+.30)],[(0,1,2,3)],
                   'gold' if style==0 else 'bronze')
        finally:
            m.part=part
        return result

    @wraps(original_stack)
    def stack(m,x,y,low,top,a=.83,b=1.1):
        result=original_stack(m,x,y,low,top,a,b)
        if _skip(m):
            return result
        part=m.part
        try:
            m.part='脊檐细部'
            style=_style(m)
            count=2 if a>.72 else 1
            radius=min(.16,a*.185)
            for j in range(count):
                dx=(j-(count-1)/2)*a*.42
                _pot(m,x+dx,y,top+.14,radius,.42+.08*((j+style)%3))
            for side in (-1,1):
                m.box('烟囱顶薄压边',(x+side*(a/2+.04),y,top-.15),
                      (.075,b+.15,.09),'trim')
            # 一圈不规则分色的窄灰缝，保留烟道原体量。
            if top-low>3:
                zz=top-.82-.1*(style%3)
                m.box('烟囱旧灰缝',(x,y,zz),(a+.035,b+.035,.045),'mortar')
        finally:
            m.part=part
        return result

    blocks.ridge,blocks.cone,blocks.stack=ridge,cone,stack
    blocks._street_eaves_installed=True
