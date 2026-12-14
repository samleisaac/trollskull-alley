"""用 Blender 后台运行。先生成可编辑街区，再导出查看器与可选渲染。"""
import sys,json,math,struct,base64
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
from blocks import *
from lots import GROUPS
import district,courts,north,south
from streets import terrain,props
import manor

def build():
    prepare()
    road=collection('01　街巷与地台')
    m=Builder(road);terrain(m);m.finish()
    m=Builder(collection('07　街道尺度参照'));props(m);m.finish()
    groups={key:collection(name) for key,name in GROUPS.items()}
    hero=collection('T1　巨魔颅骨庄园',groups['E'])
    m=Builder(hero,(96,31),1.524,True)
    manor.build(m);m.finish()
    m.axis['尺寸依据']='既有庄园蓝图每格五尺，1F与街面齐平'
    pins=[dict(name='巨魔颅骨庄园',x=10.57,y=24.43,z=23.57)]
    first,a=district.inner(groups)
    second,b=courts.build(groups)
    pins.extend(a+b)
    bpy.context.scene['建筑组']=first+second+north.build(groups)+south.build(groups)+1
    return pins

def setup():
    scene=bpy.context.scene
    scene.name='巨魔颅骨巷 · 街区白模'
    scene.unit_settings.system='METRIC'
    scene['规模']='180 × 120 米，北向为 +Y，街面标高 0 m'
    scene['注记']='街巷与相邻关系参考本地巷图，地块按扩建后庄园调整。商户位置为提案。'
    scene.render.engine='CYCLES';scene.cycles.samples=10
    scene.cycles.use_denoising=True;scene.cycles.max_bounces=3
    scene.render.resolution_x=2160;scene.render.resolution_y=1440
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.filepath='//街区鸟瞰.png'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('漫射天光');scene.world.color=(.58,.66,.76)
    scene.view_settings.exposure=.24
    pack=collection('08　相机与摄影台')
    for i,(vec,power) in enumerate([((-68,46,90),3.34),((50,-28,74),.58)]):
        data=bpy.data.lights.new('天光','SUN')
        data.energy=power;data.angle=.125 if not i else .34
        data.color=(1,.917,.794) if not i else (.72,.86,1.)
        o=bpy.data.objects.new('暖光' if not i else '轮廓光',data);pack.objects.link(o)
        o.location=vec;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
    bg=Builder(pack)
    bg.part='摄影背景';bg.box('摄影台',(90,60,-3.21),(1200,1200,1.15),'back')
    bg.finish()
    cams=[]
    for name,focus,offset,scale_ in [('街区鸟瞰',(0,0,4.1),(-74,212,209),233),
                                   ('正俯总图',(0,0,0),(0,0,280),191),
                                   ('庄园街角',(14,17.8,7),(-44,88,56),79),
                                   ('内巷',(0,1,5),(-74,-86,73),97),
                                   ('南望北街',(0,0,4),(61,-185,144),229)]:
        data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale_
        data.clip_end=900
        o=bpy.data.objects.new(name,data);pack.objects.link(o);o.location=Vector(focus)+Vector(offset)
        o.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler() if offset[0] or offset[1] else (0,0,0)
        cams.append(o)
    # 从街面看八角塔、两侧檐口与前门的比例，竖线保持垂直。
    data=bpy.data.cameras.new('从北街看庄园')
    data.type='PERSP';data.lens=20.7;data.shift_y=.213
    o=bpy.data.objects.new('从北街看庄园',data);pack.objects.link(o)
    o.location=Vector(point((76.6,24.45,1.69)))
    o.rotation_euler=(Vector(point((105.,35.3,1.69)))-o.location).to_track_quat('-Z','Y').to_euler()
    cams.append(o)
    scene.camera=cams[0]
    for ob in pack.objects:ob.hide_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion()
                sp.region_3d.view_distance=181;sp.region_3d.view_perspective='ORTHO'
                sp.region_3d.view_location=(0,0,5)
                sp.shading.color_type='MATERIAL';sp.shading.show_shadows=True;sp.shading.show_cavity=True
                sp.shading.cavity_type='BOTH';sp.overlay.show_overlays=False
                sp.clip_end=2000
    return cams

def export(pins):
    buf=bytearray();norm=struct.Struct('<3f4B')
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.name.startswith('08　'):continue
        me=o.data
        xyz=[tuple(o.matrix_world@v.co) for v in me.vertices]
        palette=[COLORS[m['色号']] for m in me.materials]
        for tri in me.loop_triangles:
            if tri.area<1e-7:continue
            color=palette[tri.material_index]
            for j in tri.vertices:buf.extend(norm.pack(*xyz[j],*color,255))
    print('Buildings',bpy.context.scene['建筑组'],'Objects',len(bpy.data.objects),'Triangles',len(buf)//48,'Size',len(buf),flush=True)
    payload=dict(data=base64.b64encode(buf).decode(),pins=pins)
    (ROOT/'web'/'model.js').write_text('window.ALLEY='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')

def main():
    assert bpy.app.background
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pins=build()
    cams=setup()
    bpy.context.view_layer.update()
    export(pins)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'base.blend'),compress=True)
    if 'render' in sys.argv or 'street' in sys.argv:
        for cam in (reversed(cams) if 'render' in sys.argv else cams[-1:]):
            sc=bpy.context.scene;sc.camera=cam;sc.render.filepath=str(ROOT/(cam.name+'.png'))
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
