"""近景短雨线、接水处涟漪、微雾和工坊炊烟。摄影层不参与行走检查。"""
import bpy,random,math
from math import sin,cos,pi
from mathutils import Vector
from blocks import point,collection

def veil(name,tint,density):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    tree=mat.node_tree;out=tree.nodes.get('Material Output')
    tree.links.remove(out.inputs['Surface'].links[0])
    node=tree.nodes.new('ShaderNodeVolumeScatter')
    node.inputs['Color'].default_value=(*tint,1)
    node.inputs['Density'].default_value=density
    node.inputs['Anisotropy'].default_value=.18
    tree.links.new(node.outputs[0],out.inputs['Volume'])
    return mat
def obj(c,name,mat,vs,fs):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    me.materials.append(mat);o=bpy.data.objects.new(name,me);c.objects.link(o)
    o.visible_shadow=False
    o.visible_diffuse=False
    o.visible_glossy=False
    return o
def mist(c,mode):
    if mode not in ('rain','dawn','dusk'):return
    mat=veil('远巷湿雾',(.72,.83,1.) if mode!='dusk' else (.87,.66,.59),{'rain':.0046,'dusk':.0019,'dawn':.0048}[mode])
    for i,(k,v) in enumerate([(0,-1),(0,1),(1,-1),(1,1)]):
        vs=[]
        for z in [-.28,21]:
            for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                p=[x*76,y*70,z];p[k]=(90 if k==0 else 60)*v+33*v+p[k]*.51
                vs.append(p)
        o=obj(c,'巷外雾带',mat,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        o.display_type='WIRE'
def shower(c):
    mat=bpy.data.materials.new('细雨 · 斜光');mat.use_nodes=True
    nt=mat.node_tree
    a=nt.nodes.new('ShaderNodeBsdfTransparent');b=nt.nodes.new('ShaderNodeEmission')
    b.inputs[0].default_value=(.24,.39,.57,1);b.inputs[1].default_value=.89
    mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.215
    nt.links.new(a.outputs[0],mix.inputs[1]);nt.links.new(b.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
    rng=random.Random(8223)
    vs=[];fs=[]
    def line(a,b,r):
        i=len(vs)
        for p in [a,b]:
            for j in range(3):
                vs.append((p[0]+r*cos(j*2*pi/3),p[1]+r*sin(j*2*pi/3),p[2]))
        for j in range(3):fs.append((i+j,i+(j+1)%3,i+(j+1)%3+3,i+j+3))
    for bx,by,dx,dy,h,n in [(0,0,90,60,23,14120),(0,34,87,5.4,11,5440),(-17,-3.3,63,5,10,3580),(7,-14,23,4,10,870)]:
        for _ in range(n):
            x=bx+rng.uniform(-dx,dx);y=by+rng.uniform(-dy,dy);z=rng.uniform(.02,h)
            r=rng.uniform(.088,.42)
            line((x,y,z),(x-r*.189,y+r*.088,z+r),rng.uniform(.0014,.0051))
    for _ in range(280):
        x=rng.uniform(-72,79);y=rng.choice([34,-3.35,-42])+rng.uniform(-2.18,2)
        r=rng.uniform(.038,.201)
        for j in range(9):
            a=pi*2*j/9;b=pi*2*(j+1)/9
            i=len(vs)
            vs.extend((x+v*cos(u),y+v*sin(u),-.132) for v,u in [(r,a),(r,b),(r+.009,b),(r+.009,a)])
            fs.append((i,i+1,i+2,i+3))
    o=obj(c,'雨脚与石间落水圈',mat,vs,fs);o.display_type='BOUNDS'

def smoke(c,mode):
    # 烟从双陶管和两座酒馆的烟道起，随风展开渐淡。
    density={'dawn':.245,'dusk':.245,'night':.135,'rain':.14}[mode]
    mat=veil('柴烟 · '+mode,(.72,.742,.78),density)
    tree=mat.node_tree
    scatter=next(n for n in tree.nodes if n.type=='VOLUME_SCATTER')
    tex=tree.nodes.new('ShaderNodeTexCoord')
    sep=tree.nodes.new('ShaderNodeSeparateXYZ');tree.links.new(tex.outputs['Generated'],sep.inputs[0])
    val=tree.nodes.new('ShaderNodeMapRange')
    val.inputs['From Min'].default_value=.07;val.inputs['From Max'].default_value=.98
    val.inputs['To Min'].default_value=density*4.35;val.inputs['To Max'].default_value=.0
    tree.links.new(sep.outputs['Z'],val.inputs[0])
    noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.67
    tree.links.new(tex.outputs['Generated'],noise.inputs[0])
    mul=tree.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY'
    tree.links.new(val.outputs[0],mul.inputs[0]);tree.links.new(noise.outputs[0],mul.inputs[1]);tree.links.new(mul.outputs[0],scatter.inputs['Density'])
    origins=[(60.4,71.7,15.42,5.41),(19.71,53.12,13.27,5.7),(118.3,47.49,21.04,5.6),(62.85,71.85,13.17,3.4)]
    drift={'dawn':-.4,'dusk':.46,'night':.26,'rain':.99}[mode]
    for k,(x,y,z,h) in enumerate(origins):
        vs=[];fs=[]
        for i in range(26):
            t=i/25;r=(.123+.88*t)*(.81+.22*sin(t*16+k))
            px=x+h*drift*t**1.63+.12*sin(t*12+k);py=y-.18*h*t+.19*sin(t*8)
            for j in range(12):
                a=j*pi/6;rr=r*(1+.115*sin(i*.8+j*1.1))
                vs.append(point((px+rr*cos(a),py+rr*sin(a),z+h*t)))
                if i:
                    p=(i-1)*12+j;q=(i-1)*12+(j+1)%12
                    fs.append((p,p+12,q+12,q))
        fs.extend([tuple(range(12)),tuple(range(311,299,-1))])
        plume=obj(c,'炉烟',mat,vs,fs);plume.display_type='WIRE'
