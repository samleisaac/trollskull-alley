"""把家具在木板与石地上的局部投影烘入网页，侧面仍由实时着色器处理。"""
import numpy as np
from mathutils.bvhtree import BVHTree
import zlib,base64
def bake(s,lights,w,d):
    vs=[];ts=[]
    for o in s.objects:
        if o.type!='MESH' or o.users_collection[0].hide_render:continue
        i=len(vs)
        vs.extend([tuple(o.matrix_world@v.co) for v in o.data.vertices])
        ts.extend([tuple(i+j for j in t.vertices) for t in o.data.loop_triangles])
    tree=BVHTree.FromPolygons(vs,ts,all_triangles=True)
    n=160
    gy,gx=np.meshgrid((np.arange(n)+.5)*(d/n)-d*.5,(np.arange(n)+.5)*(w/n)-w*.5,indexing='ij')
    pos=np.stack([gx,gy,gx*0+.063],axis=-1)
    light=np.ones_like(pos)*np.array([.075,.085,.115])
    depth=np.array([tree.ray_cast(tuple(p),(0,0,1),1.61)[3] or 5 for p in pos.reshape(-1,3)]).reshape((n,n))
    def soften(a,count):
        for j in range(count):a=(a*3+sum(np.roll(a,s,axis=t) for s in (-1,1) for t in (0,1)))/7
        return a
    ao=.99-.58*soften(np.exp(-depth*2.5),2)-.25*soften(np.exp(-depth*.881),12)
    for i,src in enumerate([lights['key']]+lights['points']):
        v=np.asarray(src[:3])-pos
        length=np.linalg.norm(v,axis=2)
        direction=v/length[:,:,None]
        vis=np.array([1. if tree.ray_cast(tuple(p),tuple(u),max(.01,t-.35))[0] is None else .24 for p,u,t in zip(pos.reshape(-1,3),direction.reshape(-1,3),length.ravel())]).reshape(n,n)
        vis=soften(vis,18 if i==0 else 5)
        watt=(19 if not i else 2.1)*np.maximum(direction[:,:,2],.12)/(.74+length**2)
        light+=np.array(src[3:])*watt[:,:,None]*vis[:,:,None]
    colors=np.clip(np.sqrt(light*ao[:,:,None])*.69,0,1)
    return base64.b64encode(zlib.compress((colors*255).astype('u1').tobytes(),6)).decode()
