"""仅供相机射线的程序星空；原 World 环境照明分支原样保留。

不创建图像、灯光、物体或外部文件。所有程序节点直接随 .blend 保存。
"""
from math import pi


def install(scene):
    import bpy

    world = scene.world
    if world is None:
        world = bpy.data.worlds.new('巨魔颅骨巷 · 夜穹')
        scene.world = world
    if world.use_nodes and world.node_tree.nodes.get('ALLEY_CAMERA_SKY_MIX'):
        return world.node_tree.nodes['ALLEY_CAMERA_SKY_MIX']

    had_nodes = world.use_nodes
    old_color = tuple(world.color)
    world.use_nodes = True
    nt = world.node_tree
    outputs = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputWorld']
    output = next((n for n in outputs if n.is_active_output), outputs[0] if outputs else None)
    if output is None:
        output = nt.nodes.new('ShaderNodeOutputWorld')
    incoming = next(iter(output.inputs['Surface'].links), None)
    if incoming:
        original_surface = incoming.from_socket
    else:
        original = nt.nodes.new('ShaderNodeBackground')
        original.name = 'ALLEY_ORIGINAL_EMPTY_ENVIRONMENT'
        original.label = '原无接线环境 · 保持黑色'
        original.inputs['Color'].default_value = (0, 0, 0, 1)
        original.inputs['Strength'].default_value = 0
        original_surface = original.outputs['Background']
    if not had_nodes:
        # 无节点世界原有的是 world.color；转换时恢复该原始环境。
        owner = original_surface.node
        if owner.bl_idname == 'ShaderNodeBackground':
            owner.inputs['Color'].default_value = (*old_color, 1)
            owner.inputs['Strength'].default_value = 1

    frame = nt.nodes.new('NodeFrame')
    frame.name = 'ALLEY_CAMERA_SKY'
    frame.label = '相机夜穹 · 原照明不变 · 全程序无外部图像'
    frame.location = (-1160, -720)
    counter = 0

    def node(kind, label):
        nonlocal counter
        n = nt.nodes.new(kind)
        n.label = label
        n.name = '夜穹｜' + label
        n.parent = frame
        n.location = ((counter % 6) * 205, -(counter // 6) * 180)
        counter += 1
        return n

    def math(operation, a, b=None, label=None):
        n = node('ShaderNodeMath', label or operation)
        n.operation = operation
        for i, value in enumerate((a, b)):
            if value is None:
                continue
            if isinstance(value, (int, float)):
                n.inputs[i].default_value = value
            else:
                nt.links.new(value, n.inputs[i])
        return n.outputs[0]

    def fade(value, lo, hi, label):
        n = node('ShaderNodeMapRange', label)
        n.interpolation_type = 'SMOOTHERSTEP'
        n.clamp = True
        nt.links.new(value, n.inputs['Value'])
        for key, number in (('From Min', lo), ('From Max', hi), ('To Min', 1), ('To Max', 0)):
            n.inputs[key].default_value = number
        return n.outputs[0]

    def tinted(value, color, label):
        n = node('ShaderNodeMixRGB', label)
        n.blend_type = 'MULTIPLY'
        n.inputs[0].default_value = 1
        nt.links.new(value, n.inputs[1])
        n.inputs[2].default_value = (*color, 1)
        return n.outputs[0]

    def add_colors(a, b, label):
        n = node('ShaderNodeMixRGB', label)
        n.blend_type = 'ADD'
        n.inputs[0].default_value = 1
        nt.links.new(a, n.inputs[1])
        nt.links.new(b, n.inputs[2])
        return n.outputs[0]

    tex = node('ShaderNodeTexCoord', '观察者世界方向')
    direction = tex.outputs['Normal']
    separate = node('ShaderNodeSeparateXYZ', '方向分量')
    nt.links.new(direction, separate.inputs[0])
    longitude = math('ARCTAN2', separate.outputs['Y'], separate.outputs['X'], '赤经')
    longitude = math('MULTIPLY', longitude, 1 / (2 * pi), '经度归一')
    # ADD 的常数偏置不影响周期星场；避免经度映射依赖相机旋转。
    latitude = math('ARCSINE', separate.outputs['Z'], label='赤纬')
    latitude = math('MULTIPLY', latitude, 1 / pi, '纬度归一')
    uv = node('ShaderNodeCombineXYZ', '球面星点坐标')
    nt.links.new(longitude, uv.inputs['X'])
    nt.links.new(latitude, uv.inputs['Y'])

    gradient = node('ShaderNodeValToRGB', '深蓝天顶与远方薄蓝')
    nt.links.new(math('MAXIMUM', separate.outputs['Z'], 0, '地平线以上'), gradient.inputs[0])
    ramp = gradient.color_ramp
    ramp.elements[0].position = 0
    ramp.elements[0].color = (.014, .028, .060, 1)
    ramp.elements[1].position = .92
    ramp.elements[1].color = (.0020, .0050, .017, 1)
    middle = ramp.elements.new(.27)
    middle.color = (.0060, .0130, .034, 1)

    axis = node('ShaderNodeVectorMath', '银河倾斜大圆')
    axis.operation = 'DOT_PRODUCT'
    nt.links.new(direction, axis.inputs[0])
    axis.inputs[1].default_value = (-.17, .64, .77)
    band = fade(math('ABSOLUTE', axis.outputs['Value'], label='银河带距'), .015, .21, '宽缓薄银河')
    clouds = node('ShaderNodeTexNoise', '银河低频薄雾')
    clouds.noise_dimensions = '3D'
    nt.links.new(direction, clouds.inputs['Vector'])
    clouds.inputs['Scale'].default_value = 3.1
    clouds.inputs['Detail'].default_value = 2
    clouds.inputs['Roughness'].default_value = .52
    clouds.inputs['Distortion'].default_value = .16
    mist = math('MULTIPLY', band, clouds.outputs['Fac'], '银河云带遮罩')
    mist = math('MULTIPLY', mist, .091, '银河克制亮度')
    sky = add_colors(gradient.outputs['Color'], tinted(mist, (.30, .61, .78), '冷青银河'), '天穹与薄银河')

    def stars(label, density, gate, core, halo, strength):
        vor = node('ShaderNodeTexVoronoi', label + '固定星位')
        vor.voronoi_dimensions = '2D'
        vor.distance = 'EUCLIDEAN'
        vor.feature = 'F1'
        nt.links.new(uv.outputs[0], vor.inputs['Vector'])
        vor.inputs['Scale'].default_value = density
        rgb = node('ShaderNodeSeparateColor', label + '稀疏选择')
        rgb.mode = 'RGB'
        nt.links.new(vor.outputs['Color'], rgb.inputs['Color'])
        selected = math('GREATER_THAN', rgb.outputs['Red'], gate, label + '概率门')
        star = fade(vor.outputs['Distance'], core * .15, core, label + '细小星芯')
        halo_value = fade(vor.outputs['Distance'], core, halo, label + '柔和微晕')
        halo_value = math('POWER', halo_value, 4, label + '微晕衰减')
        star = math('ADD', math('MULTIPLY', star, strength, label + '星芯亮度'),
                    math('MULTIPLY', halo_value, strength * .045, label + '微晕亮度'), label + '星芯合晕')
        star = math('MULTIPLY', star, selected, label + '稀疏星点')
        return tinted(star, (.77, .88, 1), label + '冷白')

    sky = add_colors(sky, stars('远处细星', 252, .857, .037, .075, 2.45), '叠入细星')
    sky = add_colors(sky, stars('少量亮星', 111, .947, .024, .094, 3.8), '叠入亮星')
    camera_bg = node('ShaderNodeBackground', '仅相机可见星空')
    nt.links.new(sky, camera_bg.inputs['Color'])
    camera_bg.inputs['Strength'].default_value = 1
    path = nt.nodes.new('ShaderNodeLightPath')
    path.name = 'ALLEY_CAMERA_SKY_RAY'
    path.label = '仅相机射线；不改漫反射、太阳或环境强度'
    path.location = (output.location.x - 460, output.location.y - 180)
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.name = 'ALLEY_CAMERA_SKY_MIX'
    mix.label = '原环境 / 相机星空'
    mix.location = (output.location.x - 220, output.location.y)
    nt.links.new(path.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(original_surface, mix.inputs[1])
    nt.links.new(camera_bg.outputs['Background'], mix.inputs[2])
    nt.links.new(mix.outputs[0], output.inputs['Surface'])
    world['相机星空'] = '程序球面星场、低频银河；原环境分支完整保留，无外部图像。'
    return mix
