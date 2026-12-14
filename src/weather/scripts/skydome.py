"""清晨、黄昏、雨夜的方向性程序云天。只指派新的 World，不改灯与物体。"""
from math import pi


FILL = {
    'dawn': (.260, .309, .380),
    'dusk': (.152, .160, .247),
    'rain': (.078, .106, .189),
}
LABELS = {'dawn':'雪纱曙光', 'dusk':'桃云暮紫', 'rain':'藏蓝雨云'}


def setup(scene, mode):
    """创建并返回新 World；FILL 是线性 RGB × Strength 的精确漫射约定值。

    相机云天、柔化反射、固定环境填充是三个独立 Background。没有图像、
    太阳圆盘、体积节点或外部路径，所有数据随 .blend 保存。
    """
    import bpy
    if mode not in FILL:
        raise ValueError('未知天候：' + str(mode))
    world = bpy.data.worlds.new('巷天 · '+LABELS[mode]+' · '+scene.name)
    world.use_nodes = True
    world.color = FILL[mode]
    nt = world.node_tree
    nt.nodes.clear()
    frame = nt.nodes.new('NodeFrame')
    frame.label = LABELS[mode]+'｜低频分层云｜独立相机与反射'
    frame.name = 'SKY_DIRECTIONAL_LAYERS'
    counter = 0

    def node(kind, label):
        nonlocal counter
        n=nt.nodes.new('ShaderNode'+kind)
        n.name='云天｜'+label
        n.label=label
        n.parent=frame
        n.location=((counter%7)*205,-(counter//7)*175)
        counter+=1
        return n

    def connect(value, socket):
        if isinstance(value,(float,int)):
            socket.default_value=value
        elif isinstance(value,(tuple,list)):
            socket.default_value=tuple(value) if len(value)==4 else (*value,1)
        else:
            nt.links.new(value,socket)

    def math(op,a,b=None,label='云层标量'):
        n=node('Math',label);n.operation=op
        connect(a,n.inputs[0])
        if b is not None:connect(b,n.inputs[1])
        return n.outputs[0]

    def mapped(value,lo,hi,outlo=0,outhi=1,label='云层缓变'):
        n=node('MapRange',label)
        n.clamp=True;n.interpolation_type='SMOOTHERSTEP'
        nt.links.new(value,n.inputs['Value'])
        for key,v in (('From Min',lo),('From Max',hi),('To Min',outlo),('To Max',outhi)):
            n.inputs[key].default_value=v
        return n.outputs[0]

    def color_mix(base,tint,factor,label):
        n=node('MixRGB',label);n.blend_type='MIX'
        connect(factor,n.inputs[0]);connect(base,n.inputs[1]);connect(tint,n.inputs[2])
        return n.outputs[0]

    def color_add(a,b,factor,label):
        n=node('MixRGB',label);n.blend_type='ADD'
        connect(factor,n.inputs[0]);connect(a,n.inputs[1]);connect(b,n.inputs[2])
        return n.outputs[0]

    tex=node('TexCoord','世界观察方向')
    unit=node('VectorMath','单位天穹方向');unit.operation='NORMALIZE'
    inv=node('VectorMath','入射法线转换成观察向量');inv.operation='SCALE'
    inv.inputs['Scale'].default_value=-1.
    nt.links.new(tex.outputs['Normal'],inv.inputs[0])
    nt.links.new(inv.outputs[0],unit.inputs[0])
    direction=unit.outputs['Vector']
    xyz=node('SeparateXYZ','天穹方向分量');nt.links.new(direction,xyz.inputs[0])
    elevation=math('MAXIMUM',xyz.outputs['Z'],0,'地平线以上')

    def band(center,width,label):
        distance=math('ABSOLUTE',math('SUBTRACT',elevation,center,label=label+'中心差'),label=label+'绝对带距')
        return mapped(distance,0,width,1,0,label)

    def noise(label,scale,stretch,detail=2,rough=.52,distortion=.20):
        axes=node('VectorMath',label+'横向舒展');axes.operation='MULTIPLY'
        nt.links.new(direction,axes.inputs[0]);axes.inputs[1].default_value=stretch
        n=node('TexNoise',label);n.noise_dimensions='3D'
        nt.links.new(axes.outputs['Vector'],n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=distortion
        return n.outputs['Fac']

    palettes={
        'dawn':[(0,(.280,.251,.205,1)),(.09,(.162,.216,.277,1)),
                (.34,(.077,.139,.228,1)),(1,(.040,.084,.163,1))],
        'dusk':[(0,(.235,.124,.091,1)),(.13,(.124,.067,.109,1)),
                (.43,(.046,.035,.089,1)),(1,(.015,.020,.052,1))],
        'rain':[(0,(.022,.036,.067,1)),(.16,(.014,.025,.054,1)),
                (.53,(.007,.014,.034,1)),(1,(.005,.011,.027,1))],
    }
    gradient=node('ValToRGB','分层天色与地平薄雾')
    nt.links.new(elevation,gradient.inputs[0])
    ramp=gradient.color_ramp;ramp.interpolation='EASE'
    stops=palettes[mode]
    for e,(position,color) in zip(ramp.elements,(stops[0],stops[-1])):
        e.position=position;e.color=color
    for position,color in stops[1:-1]:ramp.elements.new(position).color=color
    sky=gradient.outputs['Color']

    # 曙光/暮光朝东南缓缓展开，整片云带仍包围全视野，不依赖单个相机。
    azimuth=node('VectorMath','东南远方的柔光');azimuth.operation='DOT_PRODUCT'
    nt.links.new(direction,azimuth.inputs[0]);azimuth.inputs[1].default_value=(.62,-.78,0)
    southeast=mapped(azimuth.outputs['Value'],-.5,.95,.08,1,'暖光宽阔方位')

    if mode=='dawn':
        broad=noise('雪纱底层云',2.15,(1.0,1.0,5.0),2,.54,.25)
        strands=noise('舒展的细云丝',4.4,(.72,1.05,5.5),2,.48,.32)
        lower=band(.105,.17,'低空雪纱云带')
        upper=band(.295,.19,'略高的蓝白云层')
        density=mapped(broad,.34,.68,0,.66,'曙云柔边')
        layer=math('MULTIPLY',density,math('MAXIMUM',lower,math('MULTIPLY',upper,.62)),'两层曙云')
        veil=math('MULTIPLY',layer,mapped(strands,.24,.74,.25,1,'云丝通透度'),'稀薄纱云')
        sky=color_mix(sky,(.488,.582,.69),math('MULTIPLY',veil,.78),'冷蓝雪纱云的亮面')
        rim=math('MULTIPLY',math('MULTIPLY',veil,southeast),.47,'曙金云缘遮罩')
        sky=color_mix(sky,(.407,.307,.189),rim,'浅金受光云缘')
        glow=math('MULTIPLY',band(.042,.17,'曙光地平线'),southeast,'曙光方位渐隐')
        sky=color_add(sky,(.068,.043,.018),math('MULTIPLY',glow,.60),'浅金曙光薄雾')

    elif mode=='dusk':
        broad=noise('桃色长云的断续',2.2,(1.1,.83,3.4),2,.55,.28)
        phase=math('ADD',math('MULTIPLY',elevation,33,'多层横贯云线'),
                   math('MULTIPLY',broad,2.4,'云线轻微弯曲'),'云线相位')
        lines=mapped(math('SINE',phase,label='横贯云线起伏'),.30,.94,0,1,'云线软羽边')
        lowband=band(.195,.27,'低空桃云范围')
        broken=mapped(broad,.29,.70,.19,.91,'桃云长短与缺口')
        peach=math('MULTIPLY',math('MULTIPLY',lines,lowband),broken,'桃色云线遮罩')
        sky=color_mix(sky,(.350,.163,.137),math('MULTIPLY',peach,.57),'横贯的低饱和桃色云线')
        high=noise('暮紫高层薄云',2.4,(.84,1.1,4.4),2,.50,.18)
        highmask=math('MULTIPLY',band(.44,.26,'暮紫高云范围'),mapped(high,.46,.72,0,.18,'淡暮云'))
        sky=color_mix(sky,(.105,.083,.154),highmask,'暮紫天顶的层次')
        sky=color_add(sky,(.057,.021,.012),math('MULTIPLY',band(.045,.13,'暮金薄亮带'),southeast),'落日后的余光')
        # 球面二维固定星位：刚入夜的星点细小稀疏，并被云层遮住。
        longitude=math('MULTIPLY',math('ARCTAN2',xyz.outputs['Y'],xyz.outputs['X'],'恒星经度'),1/(2*pi))
        latitude=math('MULTIPLY',math('ARCSINE',xyz.outputs['Z'],label='恒星纬度'),1/pi)
        uv=node('CombineXYZ','球面星位');nt.links.new(longitude,uv.inputs['X']);nt.links.new(latitude,uv.inputs['Y'])
        stars=node('TexVoronoi','初现细星');stars.voronoi_dimensions='2D';stars.feature='F1'
        nt.links.new(uv.outputs[0],stars.inputs['Vector']);stars.inputs['Scale'].default_value=165
        rgb=node('SeparateColor','星点稀疏选择');rgb.mode='RGB';nt.links.new(stars.outputs['Color'],rgb.inputs['Color'])
        gate=math('GREATER_THAN',rgb.outputs['Red'],.982,'少数先现的星辰')
        core=mapped(stars.outputs['Distance'],.004,.031,1,0,'针尖星芯')
        halo=math('POWER',mapped(stars.outputs['Distance'],.025,.095,1,0,'微弱星晕'),4)
        star=math('ADD',math('MULTIPLY',core,2.1),math('MULTIPLY',halo,.045),'星芯与微晕')
        star=math('MULTIPLY',star,math('MULTIPLY',gate,mapped(elevation,.12,.55,0,1,'高处先见星')))
        star=math('MULTIPLY',star,math('SUBTRACT',1,math('MULTIPLY',peach,.91)),'云后隐星')
        sky=color_add(sky,(.79,.87,1.0),star,'暮天初星')

    else:
        broad=noise('雨夜厚重低云',2.0,(1.05,.86,2.7),2,.56,.40)
        middle=noise('错层流动云腹',3.5,(.77,1.0,4.2),2,.49,.28)
        mass=mapped(broad,.28,.70,.12,.83,'雨云深浅与宽缓云缘')
        sky=color_mix(sky,(.006,.012,.027),mass,'藏蓝云团暗面')
        lit=math('MULTIPLY',mapped(middle,.48,.74,0,.56,'厚云中的冷亮缺口'),
                 band(.18,.31,'低空浓云受光层'),'低空微露冷光')
        lit=math('MULTIPLY',lit,mapped(broad,.34,.67,.22,.88,'缺口的层层遮挡'))
        sky=color_mix(sky,(.065,.088,.130),lit,'被浓云遮住的冷光')
        rim=math('MULTIPLY',band(.040,.14,'雨夜远方水气'),mapped(middle,.20,.74,.13,.61))
        sky=color_add(sky,(.010,.018,.030),rim,'远景有层次的冷蓝薄雾')

    camera=node('Background','相机专用分层云天');camera.name='SKY_CAMERA_BACKGROUND'
    nt.links.new(sky,camera.inputs['Color']);camera.inputs['Strength'].default_value=1
    reflect=node('Background','柔化天色反射');reflect.name='SKY_REFLECTION_BACKGROUND'
    nt.links.new(sky,reflect.inputs['Color'])
    reflect.inputs['Strength'].default_value={'dawn':.40,'dusk':.34,'rain':.28}[mode]
    fill=node('Background','约定的固定环境填充');fill.name='SKY_FIXED_FILL'
    fill.inputs['Color'].default_value=(*FILL[mode],1)
    fill.inputs['Strength'].default_value=1
    path=nt.nodes.new('ShaderNodeLightPath');path.name='SKY_RAY_ROUTING'
    path.label='相机 / 反射与透射 / 固定漫射填充'
    path.location=(1520,0)
    reflection_ray=nt.nodes.new('ShaderNodeMath');reflection_ray.operation='MAXIMUM'
    reflection_ray.label='反射与透射按天色';reflection_ray.location=(1730,-140)
    nt.links.new(path.outputs['Is Glossy Ray'],reflection_ray.inputs[0])
    nt.links.new(path.outputs['Is Transmission Ray'],reflection_ray.inputs[1])
    environment=nt.nodes.new('ShaderNodeMixShader');environment.name='SKY_ENVIRONMENT_BRANCH'
    environment.location=(1960,-80)
    nt.links.new(reflection_ray.outputs[0],environment.inputs[0])
    nt.links.new(fill.outputs[0],environment.inputs[1]);nt.links.new(reflect.outputs[0],environment.inputs[2])
    final=nt.nodes.new('ShaderNodeMixShader');final.name='SKY_CAMERA_BRANCH';final.location=(2200,80)
    nt.links.new(path.outputs['Is Camera Ray'],final.inputs[0])
    nt.links.new(environment.outputs[0],final.inputs[1]);nt.links.new(camera.outputs[0],final.inputs[2])
    output=nt.nodes.new('ShaderNodeOutputWorld');output.location=(2450,80)
    nt.links.new(final.outputs[0],output.inputs['Surface'])
    world['天候']=mode;world['固定漫射填充']=list(FILL[mode])
    world['天空数据']='程序节点；无图像、无外部文件；仅World，不调整太阳与物体。'
    scene.world=world
    return world
