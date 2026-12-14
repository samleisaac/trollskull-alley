"""打包离线模型，保留朝向 UV、风化贴图、发光分类与街景专用的远景层。"""
import bpy,numpy as np,base64,json,zlib,sys
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(ROOT.parent/'base'/'scripts')]
from surfaces import PALETTE,NAMES

def geometry(o):
    me=o.data
    def get(src,k,size,typ):
        a=np.empty(size*len(src),dtype=typ)
        src.foreach_get(k,a)
        return a.reshape((-1,size))
    p=get(me.vertices,'co',3,'f')+np.asarray(o.matrix_world.translation,dtype='f')
    uv=get(me.uv_layers['Stone'].data,'uv',2,'f')
    tris=me.loop_triangles
    j=get(tris,'vertices',3,'i').ravel()
    loops=get(tris,'loops',3,'i').ravel()
    ix=get(tris,'material_index',1,'i').ravel()
    palette=[]
    for m in me.materials:
        k=m['色号']
        layer,c,_=PALETTE[k]
        group=1 if k in ('street','pave') else 2 if layer in (0,3,7) else 3 if layer in (2,5,10) else 4 if layer==8 else 0
        palette.append([*bytes.fromhex(c),layer+1,round(m['发光']*60),group])
    b=np.empty((len(j),16),'u1')
    f=b.view('<i2')
    distance_layer=o.name.startswith('10　')
    quant=64 if distance_layer else 250
    assert np.max(np.abs(p))*quant<32767,o.name
    f[:,:3]=np.round(p[j]*quant)
    f[:,3:5]=np.round(uv[loops]*256)
    b[:,10:]=np.repeat(np.asarray(palette,'u1')[ix],3,axis=0)
    if distance_layer:b[:,15]+=64
    return b.tobytes()
def write(pins=None):
    scene=bpy.context.scene
    if pins is not None:scene['地点']=json.dumps(pins,ensure_ascii=False)
    else:pins=json.loads(scene['地点'])
    textures=[]
    for i,n in enumerate(NAMES):
        im=bpy.data.images[n+'.png']
        data=np.empty(4*im.size[0]*im.size[1],'f')
        im.pixels.foreach_get(data)
        a=data.reshape((im.size[1],im.size[0],4))
        if i==11:a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])*.25
        textures.append(np.clip(a[:,:,:3 if i==11 else 2]*255,0,255).astype('u1').tobytes())
    base=[];far=[];lamps=[]
    for o in scene.objects:
        if o.type=='MESH' and not o.name.startswith('08　'):
            (far if o.name.startswith('10　') else base).append(geometry(o))
        if o.type=='LIGHT' and o.data.type=='POINT':
            lamps.extend([round(k,3) for k in o.location])
    def encode(items):
        blob=b''.join(items)
        return base64.b64encode(zlib.compress(blob,5)).decode()
    data=dict(data=encode(base+far),surface=encode(textures),count=sum(map(len,base))//48,pins=pins,lamps=lamps)
    (ROOT/'web'/'model.js').write_text('window.ALLEY='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    print('几何',data['count'],'街景扩展',sum(map(len,far))//48,'压缩长度',len(data['data']),len(data['surface']),flush=True)
if __name__=='__main__':write()
