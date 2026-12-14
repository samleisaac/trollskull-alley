"""第二阶段独立工程。只读引用上一阶段的体块生成源码，不加载或覆盖白模。"""
import sys,math,json,time
from pathlib import Path
from mathutils import Vector
import bpy
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BASE=ROOT.parent/'base'/'scripts'
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(BASE)]
import blocks,eaves,surfaces,fronts,streetlife,approach,chips,nightsky
eaves.install()
chips.install()
fronts.install()
import build
build.prepare=surfaces.make
build.props=streetlife.build
build.courts.tree=build.district.tree=streetlife.tree
def lighting(cams):
    s=bpy.context.scene
    s.name='巨魔颅骨巷 · 初灯'
    s['用途']='待审街区外观，未建室内。+Y 为北。'
    s['规模']='180 × 120 米'
    if not s.world.node_tree:s.world.use_nodes=True
    nt=s.world.node_tree
    bg=nt.nodes.get('Background')
    bg.inputs['Strength'].default_value=.39
    cam=nt.nodes.new('ShaderNodeLightPath')
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-380,220)
    mix.inputs[1].default_value=(.33,.42,.62,1)
    mix.inputs[2].default_value=(.19,.296,.47,1)
    cam.location=(-640,300)
    nt.links.new(cam.outputs['Is Camera Ray'],mix.inputs[0])
    nt.links.new(mix.outputs[0],bg.inputs[0])
    for o in s.objects:
        if o.type!='LIGHT':continue
        if o.name=='暖光':
            o.location=(-79,53,72);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
            o.data.energy=1.08;o.data.color=(.65,.74,1.);o.data.angle=.124
        else:
            o.data.energy=.36;o.data.color=(.35,.53,.92)
    lights=blocks.collection('09　街灯与檐下灯火')
    def lamp(name,loc,energy,size=.61,tone=(1.,.416,.124)):
        data=bpy.data.lights.new(name,'POINT');data.energy=energy;data.color=tone;data.shadow_soft_size=size
        obj=bpy.data.objects.new(name,data);lights.objects.link(obj)
        obj.location=blocks.point(loc)
    for x,y,z in streetlife.LAMPS:lamp('北区灯柱',(x,y,z-.55),122,.44)
    for x,y in ((111.24,31.48),(86.34,61.15),(43.71,57.98),(53.1,66.05),(153.8,55.85),(137.4,31.43),(13.89,58.83),(97.62,75.96)):
        lamp('店铺灯影',(x,y,2.82),112,.53)
    lamp('摊灯',(12.7,59.59,1.91),86,.35)
    lamp('炉火',(54.09,66.45,1.66),209,.9,(1,.246,.04))
    lamp('药铺侧光',(96.56,77.75,10.4),182,1.41,(.31,1.,.73))
    s.view_settings.exposure=.36
    nightsky.install(s)
    # 鸟瞰时背景板上用离散的微光保持同一星空，台缘仍保留模型投影。
    import random
    rng=random.Random(704)
    sky=blocks.Builder(bpy.data.collections['08　相机与摄影台']);sky.part='群星底幕'
    for j in range(2450):
        x=rng.uniform(-105,285);y=rng.uniform(-112,232)
        if -.29<x<180.29 and -.29<y<120.29:continue
        radius=rng.uniform(.048,.124) if j%15 else rng.uniform(.124,.192)
        sky.mesh('星幕',[(u,v,-2.626) for u,v in blocks.ring(x,y,radius,7)],[tuple(range(7))],'coldstar' if j%13 else 'star')
    sky.finish()
    s.cycles.samples=10;s.cycles.max_bounces=3
    s.cycles.use_denoising=True
    s.render.filepath='//街区鸟瞰.png'
    for name,eye,aim,shift,lens in [('书廊与街角',(95.54,72,1.87),(80.67,59.08,1.87),.167,19.8),
                   ('木匠铺与工坊',(64.61,61.65,1.82),(43.8,60.19,1.82),.138,22.7),
                   ('庄园门前',(103.41,24.6,2.57),(111.81,33.99,2.57),.205,22.6)]:
        data=bpy.data.cameras.new(name);data.type='PERSP';data.lens=lens;data.shift_y=shift
        obj=bpy.data.objects.new(name,data);bpy.data.collections['08　相机与摄影台'].objects.link(obj)
        obj.location=Vector(blocks.point(eye))
        obj.rotation_euler=(Vector(blocks.point(aim))-obj.location).to_track_quat('-Z','Y').to_euler();obj.hide_set(True)
        cams.append(obj)
    s.camera=cams[0]
def render(cams,args):
    sc=bpy.context.scene
    quick='draft' in args
    sc.render.resolution_percentage=49 if quick else 100
    sc.cycles.samples=4 if quick else 10
    for name in args:
        obj=bpy.data.objects.get(name)
        if not obj or obj.type!='CAMERA':continue
        sc.camera=obj
        bpy.data.collections['10　街景远处屋脊'].hide_render=obj.data.type!='PERSP'
        sc.render.filepath=str((ROOT/'checks' if quick else ROOT)/(name+'.png'))
        bpy.ops.render.render(write_still=True)
def main():
    assert bpy.app.background
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if 'surfaces' in args:surfaces.textures()
    pins=build.build()
    cams=build.setup()
    approach.build()
    lighting(cams)
    bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        if ob.type=='MESH':surfaces.project(ob)
    print('建筑组/对象/三角面',bpy.context.scene['建筑组'],len(bpy.data.objects),sum(len(m.loop_triangles) for m in bpy.data.meshes),flush=True)
    bpy.context.scene['地点']=json.dumps(pins,ensure_ascii=False)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'exterior.blend'),compress=True)
    if 'web' in args:
        import publish
        publish.write(pins)
    render(cams,args)
if __name__=='__main__':main()
