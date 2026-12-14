"""在新工程中保留上阶段街区，调整街光，保持室内与室外相同的材质倾向。"""
import sys,bpy,math,hashlib
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
outer=root.parent/'exterior'/'exterior.blend'
oldscene=bpy.context.window.scene
with bpy.data.libraries.load(str(outer),link=False) as (src,dst):
    dst.scenes=[src.scenes[0]]
s=dst.scenes[0]
s.name='00　巨魔颅骨巷 · 入夜'
bpy.context.window.scene=s
seen={}
for im in bpy.data.images:
    if im.packed_file is None:continue
    sig=hashlib.sha256(im.packed_file.data).digest()
    if sig in seen:im.user_remap(seen[sig])
    else:seen[sig]=im
for m in bpy.data.materials:
    if not m.node_tree or '色号' not in m:continue
    bs=m.node_tree.nodes.get('Principled BSDF')
    if not bs:continue
    k=m['色号']
    metal=k in ('bronze','iron','gold','patina','band')
    glass=k in ('window','window2','amber','fire','yellow','glass','glassgreen','seafoam')
    bs.inputs['Roughness'].default_value=.71 if metal else .62 if glass else .953
    bs.inputs['Specular IOR Level'].default_value=.10 if metal else .085 if glass else .028
    if metal:bs.inputs['Metallic'].default_value=.23
    if k in ('amber','yellow','fire','glassgreen','seafoam','lamp') and m.name.endswith('.001'):
        bs.inputs['Emission Strength'].default_value={'amber':.55,'fire':.46,'yellow':.67,'glassgreen':.029,'seafoam':.046,'lamp':2.48}[k]
for ob in s.objects:
    if ob.type!='LIGHT':continue
    l=ob.data
    if l.type=='SUN':
        l.energy*=.71
        l.angle=.19
        l.color=(.50,.70,1.) if l.energy>.5 else (.31,.45,.68)
    elif l.type=='POINT':
        x,y,z=ob.location
        if ob.name.startswith('北区灯柱'):
            l.energy=63+92*(.5+.5*math.sin(x*.34+y*.56))
            if y<0:l.color=(.97,.58,.27)
        if ob.name.startswith('店铺灯影'):
            l.energy=167
            if x<-30:l.color=(1,.484,.16)
            if x>45:l.energy=63
        if ob.name.startswith('炉火'):l.energy=360
        if ob.name.startswith('药铺'):l.energy=317
        l.shadow_soft_size=max(.54,l.shadow_soft_size)
def halo(pos,col,power,radius):
    light=bpy.data.lights.new('门廊余光','POINT')
    light.color=col;light.shadow_soft_size=radius;light.energy=power
    o=bpy.data.objects.new('檐廊余光',light);s.collection.objects.link(o);o.location=pos
for p,c,e,r in [((18.4,28,2.2),(1.,.37,.084),154,1.27),((8.41,25.5,8.5),(1.,.495,.16),94,1.42),
                ((-6.1,-.72,4.1),(1.,.453,.185),126,1.6),((4.81,-17.46,5.64),(.23,.86,.78),227,1.84),
                ((-34.51,-6.25,1.4),(1.,.21,.052),202,1.15),((-72.3,.8,2.56),(1.,.368,.056),167,1.14)]:
    halo(p,c,e,r)
s.view_settings.exposure=.19
s.render.filepath='//街巷夜色.png'
for scene in bpy.data.scenes:
    if scene!=s:scene.render.filepath='//店内预览/'+scene.name+'.png'
bpy.context.window.scene=oldscene
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'district.blend'),relative_remap=False,compress=True)
