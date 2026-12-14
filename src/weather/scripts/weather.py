"""第三阶段合模 → 天候方案。保留原星夜，清晨、黄昏、雨夜分别在独立场景。"""
import sys,base64,zlib,math,json,random
from pathlib import Path
from mathutils import Vector
import bpy
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(ROOT.parent/'exterior'/'scripts'),str(ROOT.parent/'base'/'scripts')]
import blocks,surfaces,patina,skydome,air,trades,overgrowth,publish
MODES={'dawn':'清晨','dusk':'黄昏','rain':'雨夜','night':'星夜'}
src=next(s for s in bpy.data.scenes if s.name.startswith('00'))
bpy.context.window.scene=src
mats={m['色号']:m for ob in src.objects if ob.type=='MESH' for m in ob.data.materials if m and '色号' in m}
for m in bpy.data.materials:
    if m.get('色号'):mats.setdefault(m['色号'],m)
for tag,(layer,hexcode,_) in surfaces.PALETTE.items():
    if tag in mats:continue
    m=mats[tag]=bpy.data.materials.new('沿街 · '+tag)
    m['色号']=tag;m['发光']=0.
    m.diffuse_color=blocks.linear(bytes.fromhex(hexcode))
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.94;bs.inputs['Specular IOR Level'].default_value=.034
blocks.MATS.update(mats)
def props(k):
    c=blocks.collection('11　'+dict(MODES,all='巷内常设')[k]+' · 增补')
    for fn in [trades.build,overgrowth.build]:
        b=blocks.Builder(c);fn(b,k);b.finish()
    bpy.context.view_layer.update()
    for o in c.objects:surfaces.project(o)
    return c

def lights(o,k):
    a=o.copy();a.data=o.data.copy();l=a.data
    if l.type=='SUN':
        first=o.name.startswith('暖光')
        direction,strength,tint,spread={
          ('dawn',True):((.79,.68,.62),3.06,(1.,.843,.638),.117),
          ('dawn',False):((-.5,.84,.95),.46,(.514,.71,1.),.45),
          ('dusk',True):((-.87,.245,.404),2.05,(1.,.493,.229),.093),
          ('dusk',False):((.17,-.69,.74),.378,(.57,.62,1.),.40),
          ('rain',True):((-.35,.44,.77),.43,(.37,.587,.97),.52),
          ('rain',False):((.94,-.71,.61),.24,(.48,.61,.944),.61)
        }[(k,first)]
        a.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
        l.color=tint;l.energy=strength;l.angle=spread
    else:
        facade=o.name.startswith(('炉火','药铺','摊灯','檐廊余光','店铺灯影'))
        l.energy*=({'dawn':.41,'dusk':1.12,'rain':1.28} if facade else {'dawn':.011,'dusk':.89,'rain':1.45})[k]
        if o.name.startswith('北区灯柱'):
            x,y,_=a.location
            if k=='dusk' and math.sin(x+y)>.727:l.energy*=.15
            if k=='rain':l.color=(1.,.421,.106)
    return a

def shade(mat,k,mask,memo):
    tag=mat.get('色号')
    if tag not in ('street','pave','amber','fire','yellow','lamp','glassgreen','seafoam','back'):return mat
    if mat in memo:return memo[mat]
    m=mat.copy();m.name=MODES[k]+' · '+tag
    memo[mat]=m
    shader=m.node_tree.nodes.get('Principled BSDF')
    if tag in ('pave','street'):patina.treat(m,k,mask)
    elif tag=='back':
        color={'dawn':(.073,.143,.19),'dusk':(.063,.047,.099),'rain':(.014,.037,.062)}[k]
        shader.inputs['Base Color'].default_value=(*color,1)
        shader.inputs['Emission Color'].default_value=(*color,1);shader.inputs['Emission Strength'].default_value=.38
    elif tag=='lamp':
        shader.inputs['Emission Strength'].default_value={'dawn':.033,'dusk':1.74,'rain':2.75}[k]
    elif tag in ('glassgreen','seafoam'):
        shader.inputs['Emission Strength'].default_value={'dawn':.011,'dusk':.136,'rain':.094}[k]
    else:
        value={'dawn':{'amber':.018,'yellow':.043,'fire':.222},
               'dusk':{'amber':.71,'yellow':.241,'fire':.64},
               'rain':{'amber':.69,'yellow':.92,'fire':.295}}[k][tag]
        shader.inputs['Emission Strength'].default_value=value
        if k=='dawn' and tag!='fire':
            tint=next(n for n in m.node_tree.nodes if n.type=='VECT_MATH' and n.operation=='SCALE')
            tint.inputs[0].default_value=(.171,.253,.297) if tag=='amber' else (.345,.287,.227)
    return m

def alternate(k,extra,mask):
    s=src.copy();s.name='00　街巷 · '+MODES[k];s['天候']=k
    # 复制的场景必须有用户，才能随工程保存并再次打开。
    s.use_fake_user=True
    bpy.context.window.scene=s
    skydome.setup(s,k)
    memo={}
    # 共用网格。仅有环境差异的对象在所在场景拥有独立材质插槽。
    def variant(ob):
        if ob.type=='LIGHT':return lights(ob,k)
        if ob.type!='MESH':return ob
        if '群星底幕' in ob.name:return None
        if k!='dusk' and ('玛蕾的热食摊' in ob.name or '活动手推货车' in ob.name):return None
        new=[shade(m,k,mask,memo) for m in ob.data.materials]
        if all(x==y for x,y in zip(new,ob.data.materials)):return ob
        a=ob.copy()
        for i,m in enumerate(new):
            if ob.data.materials[i]!=m:
                a.material_slots[i].link='OBJECT';a.material_slots[i].material=m
        return a
    def grow(parent,old):
        c=bpy.data.collections.new(MODES[k]+' · '+old.name)
        parent.children.link(c)
        c.hide_render=old.hide_render
        for o in old.objects:
            other=variant(o)
            if other is not None:c.objects.link(other)
        for child in old.children:grow(c,child)
        return c
    for c in list(s.collection.children):s.collection.children.unlink(c)
    for o in list(s.collection.objects):s.collection.objects.unlink(o)
    for o in src.collection.objects:
        other=variant(o)
        if other is not None:s.collection.objects.link(other)
    for c in src.collection.children:grow(s.collection,c)
    grow(s.collection,extra)
    for o in s.objects:
        if o.type in ('LIGHT','CAMERA') or '摄影背景' in o.name or '远巷' in o.name:o.hide_set(True)
    c=blocks.collection(MODES[k]+' · 雾与降水')
    # 清晨的门廊反射天光；黄昏店铺收货台多一小股暖色。
    if k in ('dawn','dusk'):
        for x,y,z,energy,r,tone in ([(61,24.16,3.81,217,2.13,(1,.76,.55)),(40,59,4,122,2.1,(1,.84,.57)),(98,76,4,105,2,(.67,.94,1))]
                                      if k=='dawn' else [(20.06,60.3,2.32,64,.87,(1.,.482,.183)),(116.8,31.7,2.14,61,.89,(1,.33,.087))]):
            l=bpy.data.lights.new('篷下反光','POINT');l.energy=energy;l.color=tone;l.shadow_soft_size=r
            ob=bpy.data.objects.new('门廊补光',l);s.collection.objects.link(ob);ob.location=blocks.point((x,y,z));ob.hide_set(True)
    air.mist(c,k)
    if k=='rain':air.shower(c)
    air.smoke(blocks.collection(MODES[k]+' · 烟气'),k)
    s.view_settings.exposure={'dawn':.32,'dusk':.19,'rain':.31}[k]
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('街区鸟瞰'))
    s.render.filepath='//天候预览/'+MODES[k]+'-街区鸟瞰.png'
    return s

def web_export(extras,pixels):
    basefile=ROOT.parent/'exterior'/'web'/'model.js'
    data=json.loads(basefile.read_text('utf8').split('=',1)[1].strip().rstrip(';'))
    data['wet']=pixels
    raw=bytearray();ranges={}
    def add(k,obs):
        first=len(raw)//48
        for ob in obs:
            if ob.type=='MESH':raw.extend(publish.geometry(ob))
        ranges[k]=[first,len(raw)//48-first]
    ordinary=[];far=[];market=[]
    for o in src.objects:
        if o.type!='MESH' or o.name.startswith(('08　','炉烟')):continue
        if '活动手推货车' in o.name or '玛蕾的热食摊' in o.name:market.append(o)
        elif o.name.startswith('10　'):far.append(o)
        else:ordinary.append(o)
    add('common',ordinary)
    add('far',far)
    add('market',market)
    for key in extras:add(key,extras[key].objects)
    data['data']=base64.b64encode(zlib.compress(raw,5)).decode('ascii')
    data['count']=ranges['common'][1]
    data['ranges']=ranges
    (ROOT/'web'/'model.js').write_text('window.ALLEY='+json.dumps(data,separators=(',',':'),ensure_ascii=False)+';\n','utf8')
    print('Web geometry',ranges,flush=True)

def render(stages,args):
    def snap(s,k,name):
        bpy.context.window.scene=s
        cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(name))
        s.camera=cam
        persp=cam.data.type=='PERSP'
        for c in s.collection.children:
            if '街景远处屋脊' in c.name or '雾与降水' in c.name:c.hide_render=not persp
        s.render.resolution_percentage=43 if 'draft' in args else 92
        s.cycles.samples=(5 if k!='rain' else 7) if 'draft' in args else (12 if k!='rain' else 18)
        s.cycles.volume_bounces=0
        s.render.filepath=str(ROOT/('checks' if 'draft' in args else 'renders')/(MODES[k]+'-'+name+'.png'))
        bpy.ops.render.render(write_still=True)
    for task in args:
        if '/' not in task:continue
        mode,name=task.split('/',1)
        snap(stages[mode],mode,name)
def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'saved' in args:
        stages={s.get('天候'):s for s in bpy.data.scenes if s.get('天候')}
    else:
        mask,pixels=patina.generate()
        for name,loc,look,shift in [('清早送货',(55.8,28.22,1.64),(61.74,22.55,1.62),.105),('热食摊前',(24.42,64.89,1.67),(16.39,59.95,1.67),.093),('药铺檐下',(94.83,65.84,1.69),(96.62,77.88,1.69),.151)]:
            data=bpy.data.cameras.new(name);data.type='PERSP';data.lens=23;data.shift_y=shift;data.clip_end=700
            ob=bpy.data.objects.new(name,data);bpy.data.collections['08　相机与摄影台'].objects.link(ob)
            ob.location=blocks.point(loc);ob.rotation_euler=(Vector(blocks.point(look))-ob.location).to_track_quat('-Z','Y').to_euler();ob.hide_set(True)
        common=props('all')
        extras={k:props(k) for k in ('dawn','dusk','rain')}
        for c in extras.values():src.collection.children.unlink(c)
        stages={'night':src}
        for k in extras:stages[k]=alternate(k,extras[k],mask)
        bpy.context.window.scene=src;src.name='00　街巷 · 星夜';src['天候']='night'
        air.smoke(blocks.collection('星夜 · 烟气'),'night')
        bpy.context.view_layer.update()
        if 'web' in args:web_export(extras,pixels)
        bpy.context.window.scene=stages['dusk']
        bpy.context.preferences.filepaths.save_version=0
        print('街区',[(k,len(s.objects)) for k,s in stages.items()],len(bpy.data.scenes),flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'trollskull-alley.blend'),compress=True,relative_remap=False)
    render(stages,args)
if __name__=='__main__':main()
