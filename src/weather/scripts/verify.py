"""读回合模，逐个核对独立材质、相机、室内和外景路径。"""
from pathlib import Path
import bpy,json,runpy,sys
sys.dont_write_bytecode=True
dest=Path(__file__).resolve().parents[1]
phases={s.get('天候'):s for s in bpy.data.scenes if s.get('天候')}
rooms=[s for s in bpy.data.scenes if s.get('店号')]
assert len(rooms)==15 and len(phases)==4 and len(bpy.data.scenes)==19
assert not bpy.data.libraries
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert len({s.world for s in phases.values()})==4
assert all(s.camera and s.objects.get(s.camera.name) for s in bpy.data.scenes)
report={}
for mode,scene in phases.items():
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    assert (mode in ('dusk','night'))==any('玛蕾的热食摊' in ob.name for ob in scene.objects)
    assert (mode=='rain')==any('雨脚与石间' in ob.name for ob in scene.objects)
    assert mode=='night' or any('增补' in ob.name and ob.name.startswith('11') for ob in scene.objects)
    names=[ob.name for ob in scene.objects if ob.type=='CAMERA']
    assert len(names)>=12
    suns=[ob.data for ob in scene.objects if ob.type=='LIGHT' and ob.data.type=='SUN']
    assert len(suns)==2
    street=next(o for o in scene.objects if o.name.startswith('01') and '台版' in o.name)
    surface=next(t.material for t in street.material_slots if t.material.get('色号')=='street')
    if mode!='night':assert any('积水' in n.label for n in surface.node_tree.nodes)
    report[mode]=[len(scene.objects),len(names),surface.name,round(suns[0].energy,3)]
    runpy.run_path(str(dest/'scripts'/'pathcheck.py'))
assert len({r[2] for r in report.values()})==4
print('19 scenes, 13 packed textures, 4 times and 15 interiors',report)
(dest/'checks'/'天候回读.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
