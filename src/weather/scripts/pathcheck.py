"""回读保存工程并抽样核对体块边界、街道及人车净空。"""
import bpy,math,json
from math import cos,sin,atan2,hypot,pi
from mathutils.bvhtree import BVHTree
from pathlib import Path

s=bpy.context.scene
bpy.context.view_layer.update()
anchors=[o for o in s.objects if o.type=='EMPTY']
assert len(anchors)==s['建筑组']==42
assert all(o.children for o in anchors)
assert len([o for o in s.objects if o.type=='LIGHT' and o.name.startswith('北区灯柱')])==20
assert len([i for i in bpy.data.images if i.packed_file])==13
assert len([o for o in s.objects if o.type=='MESH' and '店面 · 门招与店面陈设' in o.name])==8
def scenic(o):
    return any('雾与降水' in c.name or '烟气' in c.name for c in o.users_collection)
assert all(o.data.uv_layers.get('Stone') is not None for o in s.objects if o.type=='MESH' and not scenic(o))
assert all(any(o.name.startswith(n) for o in anchors) for n in ['T1','T2','T3','T4','T5','T6','A1','A2'])
names=[];verts=[];tri=[]
for o in s.objects:
    if o.type!='MESH' or o.name.startswith(('08　','10　')) or scenic(o):continue
    local=[tuple(o.matrix_world@v.co) for v in o.data.vertices]
    assert len(local)>0 and all(math.isfinite(c) for p in local for c in p)
    if o.parent:
        assert all(abs(x)<=90.1 and abs(y)<=60.1 and z<25 for x,y,z in local),o.name
    if '比例 ·' in o.name:continue
    off=len(verts);verts+=local
    for face in o.data.loop_triangles:
        tri.append(tuple(off+i for i in face.vertices));names.append(o.name)
tree=BVHTree.FromPolygons(verts,tri,all_triangles=True)
def test(name,points,width,h,length=0):
    bad=set();n=0
    for (x,y),(a,b) in zip(points,points[1:]):
        l=hypot(b-y,a-x);u,v=(a-x)/l,(b-y)/l
        steps=math.ceil(l/.29)
        for i in range(steps+1):
            for j in range(-4,5):
                for k in ([-1,0,1] if length else [0]):
                    t=l*i/steps+length*k/2;d=j*width/8
                    px,py=x+t*u-d*v,y+t*v+d*u
                    hit=tree.ray_cast((px-90,60-py,.17),(0,0,1),h-.17)
                    if hit[2]!=None:bad.add(names[hit[2]])
                    n+=1
    print(name,'抽样',n,'碰撞',sorted(bad))
    return dict(路线=name,宽度=width,高度=h,采样数=n,碰撞=sorted(bad))
checks=[
test('北街经转弯至庄园东侧卸货台',[(47,25.6),(122.47,25.6)]+[(122.47+6*sin(i*pi/32),31.6-6*cos(i*pi/32)) for i in range(1,17)]+[(128.47,44.6)],2,2.65,4),
test('庄园正门前',[(111.23,25.6),(111.23,33.03)],1.42,2.1),
test('西侧巷口至庭院门',[(92.72,25.6),(92.65,52.18),(98.44,52.18)],1.39,2.15),
test('内巷西口经庄园后翼至东口',[(.95,63.45),(66,62.61),(74.49,63.36),(87.85,64.06),(94.91,67.87),(99.14,73.21),(103.5,74.7),(119.4,74.38),(130,71.1),(145.93,69.33),(146.39,54.77),(157.89,54.67),(163.09,57.06),(179,57.06)],1.12,2.08),
test('南街经工坊至内巷',[(74.62,100),(74.86,80.93),(74.47,63.28)],1.9,2.26)]
result=dict(建筑组=len(anchors),对象数=len(s.objects),相机=len([o for o in s.objects if o.type=='CAMERA']),检查=checks)
print('共',len(anchors),'组独立建筑')
(Path(__file__).resolve().parents[1]/'checks'/(s['天候']+'-街区通路.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
assert not any(d['碰撞'] for d in checks)
