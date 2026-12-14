"""檐口的实体缺角瓦舌。安装在 eaves 之后，不修改原屋顶函数。"""
from functools import wraps
from math import hypot
from random import Random

# 主瓦、少量修补瓦、掉角露出的旧垫层；可由总装统一调整配色。
EDGE_MATERIALS = {
    'roof': ('roof','smoke','ash'), 'mainroof': ('mainroof','roof','ash'),
    'slate': ('slate','steel','ash'), 'smoke': ('smoke','slate','ash'),
    'night': ('night','slate','ash'), 'searoof': ('searoof','peak','ash'),
    'steel': ('steel','roofedge','ash'), 'peak': ('peak','searoof','ash'),
    'brownroof': ('brownroof','barkroof','oldwood'),
    'redroof': ('redroof','clay','oldwood'), 'clay': ('clay','brownroof','oldwood'),
    'barkroof': ('barkroof','brownroof','oldwood'), 'port': ('port','brownroof','oldwood'),
}


def _clip(poly,axis,limit,sign):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        a,b=sign*(p[axis]-limit),sign*(q[axis]-limit)
        if a>=0:out.append(p)
        if a*b<0:
            t=a/(a-b)
            out.append(tuple(x+(y-x)*t for x,y in zip(p,q)))
    return out


def _piece(m,name,poly,material,thickness=.035):
    for axis,limit,sign in ((0,.04,1),(0,179.96,-1),(1,.04,1),(1,119.96,-1)):
        if poly:poly=_clip(poly,axis,limit,sign)
    if len(poly)<3:return
    n=len(poly)
    vertices=[(x,y,z-thickness) for x,y,z in poly]+poly
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    m.mesh(name,vertices,faces,material)


def _band(m,start,end,z,slope,rng,colors,count,center):
    dx,dy=end[0]-start[0],end[1]-start[1]
    length=hypot(dx,dy)
    if length<1.5:return
    tx,ty=dx/length,dy/length
    nx,ny=dy/length,-dx/length
    pitch=min(.48,(length-.35)/(count+1))
    width=pitch*.96
    lo=max(.18,min(length-count*pitch-.18,center*length-count*pitch/2))
    def point(u,v,lift=0):
        return (start[0]+tx*u-nx*v,start[1]+ty*u-ny*v,
                z+.04+v*slope+.025+lift*max(0,1-v/.46))
    for j in range(count):
        u=lo+(j+.5)*pitch
        broken=(j==count//2) or rng.random()<.39
        vtail=-rng.uniform(.08,.19)
        # 瓦舌断面有短斜口与不规则齿，不是整齐一排复制矩形。
        if broken:
            outline=[(-.5,.47),(.5,.47),(.49,.15),(.15,.055),
                     (.06,vtail*.62),(-.32,vtail),(-.5,vtail*.35)]
        else:
            outline=[(-.5,.46),(.5,.46),(.48,vtail*.3),
                     (.22,vtail),(-.23,vtail*.96),(-.5,vtail*.32)]
        lift=.065 if rng.random()<.12 else rng.uniform(0,.013)
        material=colors[1] if rng.random()<.10 else colors[0]
        _piece(m,'错齿碎瓦舌',[point(u+a*width,b,lift) for a,b in outline],material)
        if broken and j==count//2:
            # 三角修补碎片贴在同一坡面较内侧，底部与原坡相交。
            _piece(m,'贴坡破瓦片',[point(u-.04,.54),point(u+.17,.58,.015),
                                  point(u+.10,.74)],colors[1],.025)
    # 缺一小块瓦后可见的暗衬，藏在相邻瓦舌的上端，不遮盖整片屋面。
    u=lo+pitch*(count//2+.5)
    under=[point(u+width*.12,.005),point(u+width*.50,.045),
           point(u+width*.45,.20),point(u+width*.05,.12)]
    _piece(m,'掉角露暗垫',[(x,y,h-.012) for x,y,h in under],colors[2],.019)


def _decorate(m,p,z,h,axis,lip):
    from fronts import style
    code=m.col.name.split('　')[0]
    roof=style(code)[1]
    colors=EDGE_MATERIALS.get(roof,(roof,roof,'ash'))
    a,b,c,d=p if axis=='y' else [p[1],p[2],p[3],p[0]]
    cx,cy=(a[0]+b[0]+c[0]+d[0])/4,(a[1]+b[1]+c[1]+d[1])/4
    dist=lambda u,v:hypot(v[0]-u[0],v[1]-u[1])
    sx=1+lip*2/(dist(a,b) if axis=='y' else dist(a,d))
    sy=1+lip*2/(dist(a,d) if axis=='y' else dist(a,b))
    e=[(cx+(x-cx)*sx,cy+(y-cy)*sy) for x,y in (a,b,c,d)]
    # 每翼选择连续的 5—8 块一段，最长屋面再补一段；不满铺屋面。
    rng=Random(code+'-chips-'+str(tuple(round(v,2) for point in p for v in point)))
    width=(dist(e[0],e[1])+dist(e[2],e[3]))/2
    slope=(h-.04)/max(.5,width/2)
    edges=((e[3],e[0]),(e[1],e[2]))
    side=rng.randrange(2)
    _band(m,*edges[side],z,slope,rng,colors,5+rng.randrange(4),rng.uniform(.26,.74))
    if dist(*edges[1-side])>7:
        _band(m,*edges[1-side],z,slope,rng,colors,4+rng.randrange(3),rng.uniform(.30,.70))


def install():
    """先 eaves.install()，再调用本函数，最后导入白模构建模块。"""
    import blocks
    if getattr(blocks,'_edge_chips_installed',False):return
    original=blocks.ridge
    @wraps(original)
    def ridge(m,p,z,h,axis='y',hip=0.,mat='roof',lip=.29):
        result=original(m,p,z,h,axis,hip,mat,lip)
        if m.unit!=1 or not m.anchor or m.col.name.startswith('T1') or h<.65:
            return result
        part=m.part
        try:
            m.part='檐瓦缺损'
            _decorate(m,p,z,h,axis,lip)
        finally:
            m.part=part
        return result
    blocks.ridge=ridge
    blocks._edge_chips_installed=True
