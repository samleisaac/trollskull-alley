"""后台构建门内剖面。只读引用相邻两阶段 Builder、纹理和编码器。"""
from pathlib import Path
import sys,json,zlib,base64,math
import bpy
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(ROOT.parent/'exterior'/'scripts'),str(ROOT.parent/'base'/'scripts')]
from blocks import Builder,collection,linear
from rooms import SHOPS,build
import surfaces,publish,bookeye,crafts,gardens,taproom,lodgings,upstairs
import study,greenery,worn,weave,gloom,floorlight,canopy
import stacks,bazaar,showrooms,display
def decorate(m,code,lv):
    if code in ('T6','T5'):
        stacks.furnish(m,code,lv);weave.finish(m,code,lv);return
    if code in ('A2','T4'):
        bazaar.furnish(m,code,lv);weave.finish(m,code,lv);return
    if code in ('T2','T3') and lv==1:
        showrooms.furnish(m,code,lv);return
    if code=='A1' and lv==1:taproom.inn(m)
    elif code in ('A1','T2','T3') and lv==2:lodgings.furnish(m,code,lv)
    elif code in ('T2','T3'):crafts.furnish(m,code,lv)
    elif (code,lv) in upstairs.LAMP_POINTS:upstairs.furnish(m,code,lv)
    elif code in ('T5','T6'):bookeye.furnish(m,code,lv)
    else:gardens.furnish(m,code,lv)
    if code in ('T5','T6'):study.enrich(m,code,lv)
    elif code in ('T4','A2'):greenery.enrich(m,code,lv)
    else:worn.enrich(m,code,lv)
    weave.finish(m,code,lv)

def focus(code,lv):
    k=(code,lv)
    for module in (stacks,bazaar,showrooms):
        if k in module.HIGHLIGHTS:return module.HIGHLIGHTS[k]
    if code in ('T2','T3','A1') and lv==2:return [j[1] for j in lodgings.FOCI[code]]
    if code in ('T2','T3'):return [j[1] for j in crafts.FOCI[code]]
    if k in upstairs.LAMP_POINTS:return upstairs.LAMP_POINTS[k]
    if k in gardens.LIGHT_FOCI:return gardens.LIGHT_FOCI[k]
    return {('T6',1):[(2.63,6.83,1.1),(10.03,6.31,1.28)],('T6',2):[(5.71,3.16,1),(9.24,6.49,1.05)],
      ('T5',1):[(1.54,4.83,1.12),(2.65,1.64,1.05)],('A1',1):[(2.85,1.52,1.19),(3.55,5.96,1.06),(10.56,8.97,1.29),(8.21,3.06,1.6)]}[k]

def setup(scene,code,lv,w,d):
    s=scene;s.unit_settings.system='METRIC'
    s['楼层']=lv;s['店号']=code;s['室宽']=w;s['进深']=d
    s.world=bpy.data.worlds.new('夜色 '+s.name);s.world.color=(.067,.094,.152)
    s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.044,.075,.115,1.)
    s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.max_bounces=3;s.cycles.use_denoising=True
    s.render.resolution_percentage=100;s.render.resolution_x=1620;s.render.resolution_y=1350
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.46
    s.render.image_settings.file_format='PNG';s.render.filepath='//店内预览/'+s.name+'.png'
    c=collection('照明与相机 '+s.name)
    center=Vector((0,0,.92))
    data=bpy.data.cameras.new(s.name);data.type='ORTHO'
    data.ortho_scale=max(w+.265*d+1.25,(d*.813+w*.201+3.1)*1.20)*1.068
    cam=bpy.data.objects.new(s.name,data);c.objects.link(cam)
    vec=Vector((-6.6,-25.4,28.3))
    cam.location=center+vec;cam.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler();s.camera=cam
    def light(n,loc,energy,tint,size,kind='POINT'):
        l=bpy.data.lights.new(n,kind);l.energy=energy;l.color=tint
        ob=bpy.data.objects.new(n,l);c.objects.link(ob);ob.location=loc
        if kind=='POINT':l.shadow_soft_size=size
        else:
            l.shape='DISK';l.size=size
            ob.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        ob.hide_set(True)
    points=gloom.lightset(scene,code,lv,w,d,light,focus)
    cam.hide_set(True)
    return points
def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    old=bpy.context.scene
    for key in ('redfabric','tealfabric','violet','canvas','cloth'):
        _,hexcode,_=surfaces.PALETTE[key]
        surfaces.PALETTE[key]=(6,hexcode,.98)
    surfaces.make()
    gloom.matter()
    data={};saved=[]
    for code,(name,w,d,finish,wd,sh,floors) in SHOPS.items():
        group={'name':name,'w':w,'d':d,'levels':[]};data[code]=group
        for lv,title in enumerate(floors,1):
            k=code+'-'+str(lv)
            s=bpy.data.scenes.new(k+' '+title);saved.append(s)
            bpy.context.window.scene=s
            col=collection(k+'　'+name)
            m=Builder(col,origin=(90-w/2,60-d/2));build(m,code,lv);m.finish()
            f=Builder(collection(k+'　室内陈设'),origin=(90-w/2,60-d/2))
            decorate(f,code,lv)
            if lv==1:display.enrich(f,code)
            f.finish()
            ceiling=collection(k+'　门口视角 · 上壁与屋顶')
            e=Builder(ceiling,origin=(90-w/2,60-d/2))
            canopy.build(e,code,lv,w,d,wd,finish,sh)
            e.finish()
            ceiling.hide_render=True
            for o in ceiling.objects:o.hide_set(True)
            lights=setup(s,code,lv,w,d)
            if lv==1:
                # 入门视线与剖面使用同一组网格，移动拍摄机位，不替换家具。
                camdata=bpy.data.cameras.new(k+' 门内');camdata.lens=16 if code in ('T6','A2') else 19
                entry=bpy.data.objects.new(k+' 门内',camdata);s.collection.objects.link(entry)
                entry.location=(0,-d/2+.09,1.72 if code=='T6' else 1.56)
                heading={'T6':.426,'T2':.30,'T4':.304,'A2':.576,'T3':-.336,'A1':.23,'T5':.39}[code]
                entry.rotation_euler=Vector((-math.sin(heading),math.cos(heading),0)).to_track_quat('-Z','Y').to_euler()
                camdata.shift_y={'T6':.087,'T4':.055,'A2':.006}.get(code,-.027)
                entry.hide_set(True)
            bpy.context.view_layer.update()
            data0=bytearray();envelope=bytearray()
            for o in s.objects:
                if o.type!='MESH':continue
                surfaces.project(o)
                if '楼板' in o.name:
                    uv=o.data.uv_layers['Stone']
                    for loop in uv.data:
                        u,v=loop.uv
                        loop.uv=(v,u)
                # 室内按约 0.33 mm 量化，分开织毯纹样、书页和薄铜嵌线。
                encoded=bytearray(publish.geometry(o))
                arr=np.frombuffer(encoded,'u1').reshape((-1,16))
                xyz=np.empty(len(o.data.vertices)*3,'f')
                o.data.vertices.foreach_get('co',xyz)
                xyz=xyz.reshape((-1,3))+np.asarray(o.matrix_world.translation,dtype='f')
                ind=np.empty(len(arr),'i');o.data.loop_triangles.foreach_get('vertices',ind)
                assert np.max(np.abs(xyz))*3000<32767,o.name
                arr.view('<i2')[:,:3]=np.rint(xyz[ind]*3000)
                arr[:,15]+=128
                (envelope if o.name in ceiling.objects else data0).extend(encoded)
            group['levels'].append(dict(id=k,title=title,light=lights,floor=floorlight.bake(s,lights,w,d),cut=len(data0)//48,data=base64.b64encode(zlib.compress(data0+envelope,6)).decode('ascii')))
            print(s.name,len(data0)//48,flush=True)
    bpy.context.window.scene=next(s for s in saved if s.name.startswith('T6-1'))
    bpy.data.scenes.remove(old)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.overlay.show_overlays=False
                sp.shading.color_type='MATERIAL';sp.shading.show_shadows=True;sp.shading.show_cavity=True
                sp.shading.cavity_type='BOTH'
                sp.region_3d.view_rotation=Vector((6.6,25.4,-28.3)).to_track_quat('-Z','Y')
                sp.region_3d.view_distance=17;sp.region_3d.view_location=(0,0,.84);sp.region_3d.view_perspective='ORTHO'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'shops.blend'),compress=True)
    (ROOT/'web'/'shops.js').write_text('window.SHOPS='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    for s in sorted(saved,key=lambda x: (not x['楼层']==1,x.name)):
        if 'all' not in args and s.name.split(' ')[0] not in args:continue
        bpy.context.window.scene=s
        if 'draft' in args:
            s.render.resolution_percentage=53;s.cycles.samples=4
            s.render.filepath=str(ROOT/'checks'/(s.name.split(' ')[0]+'.png'))
        else:s.render.filepath=str(ROOT/'店内预览'/(s.name+'.png'))
        bpy.ops.render.render(write_still=True)
        if s['楼层']==1 and 'doors' in args:
            k=s.name.split(' ')[0]
            bpy.data.collections[k+'　门口视角 · 上壁与屋顶'].hide_render=False
            s.camera=bpy.data.objects[k+' 门内']
            s.render.resolution_y=1040
            s.render.filepath=str(ROOT/'门口视角'/(k+' '+SHOPS[s['店号']][0]+'.png'))
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':main()
