"""店内专用旧料与光源。透窗、炉口、门廊分别设置色温和入射方向。"""
from surfaces import MATS,PALETTE
from blocks import linear
from math import pi,cos,sin
import bpy
def matter():
    # 使用原有无缝纹理；压低涂层反光，铜饰保留高光层次。
    woods={'floor0':'625041','floor1':'755640','floor2':'765d4a','floor3':'694d3d','floor4':'564337',
           'warmfloor':'805e43','ashfloor':'675e52','clove':'624638','fine':'845f42'}
    for key,col in woods.items():
        PALETTE[key]=(1,col,3.51)
        m=MATS[key]=MATS['chestnut'].copy();m.name='旧料 · '+key;m['色号']=key
        rgb=linear(bytes.fromhex(col))
        m.diffuse_color=rgb
        node=next(n for n in m.node_tree.nodes if n.type=='VECT_MATH' and n.operation=='SCALE')
        node.inputs[0].default_value=tuple(v*1.46 for v in rgb[:3])
    for key,m in MATS.items():
        bs=m.node_tree.nodes.get('Principled BSDF')
        layer=PALETTE[key][0]
        bs.inputs['Roughness'].default_value={6:.65,8:.54}.get(layer,.952)
        bs.inputs['Specular IOR Level'].default_value={6:.12,8:.104}.get(layer,.027)
        if layer==6:bs.inputs['Metallic'].default_value=.24
        if layer==8:bs.inputs['Metallic'].default_value=.033
        if key in ('fire','amber','yellow','glassgreen','seafoam','lamp'):
            gain={'lamp':1.75,'fire':1.21,'yellow':.68,'amber':.56,'glassgreen':.038,'seafoam':.078}[key]
            bs.inputs['Emission Strength'].default_value=gain;m['发光']=gain
        for n in m.node_tree.nodes:
            if n.type=='BUMP' and layer in (1,3,7):n.inputs['Strength'].default_value=.29

# 窗光方向、能量、颜色、宽度，独立于局部发光体。尺寸按各层房间比例换算。
KEYS={
'T2-1':(-.45,.17,5.6,743,(1,.795,.49),2.63),
'T2-2':(.46,-.19,5.7,529,(.58,.65,.92),3.1),
'T3-1':(.45,.23,5.5,362,(.34,.59,1),2.5),
'T3-2':(.43,-.33,6,406,(.49,.68,1),3.9),
'T4-1':(-.18,.36,6.1,482,(.47,.86,.72),4.43),
'T4-2':(.43,.15,5.85,525,(.67,.91,.81),2.71),
'T4-3':(-.31,.22,7.2,765,(.35,.79,.88),5.01),
'T5-1':(.48,-.02,4.62,236,(.42,.63,1),2.38),
'T6-1':(.36,.29,5.2,338,(.43,.58,1),3.13),
'T6-2':(-.38,.35,5.3,439,(.71,.67,.94),2.4),
'T6-3':(.12,.46,5.8,376,(.68,.79,1),2.38),
'A1-1':(.24,-.36,6.1,390,(.89,.59,.36),3.22),
'A1-2':(.29,.33,5.4,366,(.48,.75,1),3.76),
'A2-1':(-.36,-.33,6.3,516,(.95,.73,.69),4.0),
'A2-2':(-.08,.43,5.7,549,(.61,.74,1),3.09)}
def lightset(scene,code,lv,w,d,light,focus):
    k=code+'-'+str(lv)
    a,b,ht,strength,tint,size=KEYS[k]
    sc=w*d/120
    light('侧窗入光',(a*w,b*d,ht),strength*sc**.55,tint,size,'AREA')
    light('微弱天光',(-a*w*.56,-b*d*.87,7.85),(140 if k in ('T5-1','T3-1','A1-1') else 235)*sc**.64,(.56,.65,.83),6.9,'AREA')
    scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.008,.014,.022,1)
    scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.19
    points=[]
    def candle(x,y,z,power,col=(1.,.406,.154),radius=.53):
        p=(x-w*.5,d*.5-y,z)
        light('局部光',p,power,col,radius)
        points.append([*p,*(v*power/100 for v in col)])
    for i,(x,y,z) in enumerate(focus(code,lv)):
        power=84 if i else 108;col=(1.,.477,.21);bias=.46
        if code=='T3':
            if i==1:power=165;col=(.182,.701,1.);bias=.75
            elif i==0:
                y+=.81;power=342 if lv==1 else 145;col=(1.,.235,.042)
        elif k=='T4-3':
            col=[(.58,.93,.45),(.29,.92,1),(.85,.53,.96)][i];power=89;bias=.73
        elif code=='T4' and i==0:col=(1,.651,.245)
        elif code=='A1' and i==0 and lv==1:power=262;col=(1.,.217,.049);y+=.51
        elif code=='T5':power=54;col=(1.,.517,.182);bias=.26
        elif code=='T6':power=78 if lv==1 else 67;col=(1.,.56,.24)
        if k=='T4-1' and i==0:col=(.23,.938,.84);power=147
        if k=='T2-1' and i==0:y+=1.03;power=186
        if k=='T6-1' and i==0:power=137;col=(1,.68,.29)
        if k=='A2-1' and i==0:power=115;col=(1,.691,.54)
        if k=='T3-1' and i==2:power=121;col=(1,.613,.245)
        candle(x,y,z+bias,power,col)
    extra={
    'T2-1':[(10.6,6,2.6,130),(12.5,11.89,2.1,82)],'T2-2':[(3,12,1.3,78),(9,5,1.9,91)],
    'T3-1':[(3.85,9.94,1.99,108),(6.14,3.48,1.77,103,(1,.335,.081))],
    'T3-2':[(3.19,3,1.5,68)],'T5-1':[(.99,6.45,1.16,83,(1.,.266,.059))],
    'T6-1':[(4.84,1.89,2.1,96),(2.63,4,1.85,60)],'T6-2':[(2.25,6.32,1.43,67),(9.21,2,1.37,58)],
    'T6-3':[(7.3,6.01,1.48,66)],'T4-2':[(8,8.69,1.14,78)],'A1-1':[(9.44,1.3,2.2,117),(4.85,9.38,1.58,66)],
    'A1-2':[(2.14,2.33,1.19,68),(9.58,2.34,1.32,67),(2.11,8.52,1.31,55)],
    'A2-2':[(6.67,6.59,2.24,112)],'A2-1':[(8.52,7.62,1.32,67)]}
    extra['T5-1']=[(.86,4.55,.57,83,(1.,.321,.107)),(6.47,1.19,2.27,38,(1.,.62,.28))]
    for point in extra.get(k,[]):candle(*point)
    fill={'T2':[(6.26,12.51,2.38,94,(.73,.79,1.)),(11.43,13.41,1.99,128)],
          'T3':[(8.37,10.71,1.98,113,(1.,.67,.25)),(12.1,7.64,2.02,89,(.29,.83,1.))],
          'T4':[(8.44,8.38,2.43,126,(.52,.86,.65)),(4.04,10.32,1.76,93,(.98,.64,.25))],
          'T5':[(4.42,5.24,1.58,55,(1.,.53,.21))],
          'T6':[(4.77,7.12,1.94,88,(.87,.62,.29)),(6.15,5.55,2.73,70,(.35,.56,1.))],
          'A2':[(2.31,9.09,1.75,96,(.88,.72,.55)),(9.,7.13,1.64,65)],
          'A1':[(3.45,5.94,2.32,76),(10.5,8.9,2.4,82)]}
    if lv==1:
        for point in fill[code]:candle(*point)
    assert len(points)<=8,(k,len(points))
    return dict(key=[a*w,b*d,ht,*(v*strength/510 for v in tint)],points=points)
