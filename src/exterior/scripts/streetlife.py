"""公共街巷生活实体。Builder 坐标：西北原点，x 东、y 南，单位米。

不含人形、店铺招牌、路面或贴图；不 finish Builder，由整合方统一完成。
活动货车独立放进含“比例 ·”的 part，静态通行验收可按既有规则排除。
"""
from math import sin, cos, pi, tau
from random import Random


LAMP_POSTS = [
    (9, 20.51, .9), (37.21, 18.29, 1.4), (54, 30.91, -.7),
    (89.36, 32.87, 0), (106.7, 31.72, -1.6), (114.86, 31.97, -1.5),
    (132, 32, -2), (149.1, 33.33, -.8), (176.32, 31.93, -1.5),
    (89.9, 58.73, .1), (49.1, 59.04, 1.3), (21.47, 65.94, -1),
    (72.45, 69.4, pi), (92.5, 74.45, .5), (119.42, 71.89, 1.1),
    (145, 63.16, pi), (62.5, 93.91, 1.5), (112.82, 95.91, 1.4),
    (143.1, 98.11, 1.4), (29.3, 95.3, 1.4),
]
# 直接提供几何灯心，不在本模块创建任何 Light 数据块。
LAMPS = [(x + .56 * cos(a), y + .56 * sin(a), 3.53)
         for x, y, a in LAMP_POSTS]

# 在既有庭院/退距中收窄冠幅；不是将大球树冠直接塞进建筑缝隙。
TREES = [
    (98.23, 48.94, 7.8, 1.28, 'old'), (102.43, 54.4, 4.4, .91, 'young'),
    (71.93, 54.67, 6.3, 1.30, 'old'), (94.87, 76.92, 4.8, .93, 'young'),
    (42.83, 71.23, 6.6, 1.24, 'old'), (39.62, 71.63, 3.9, .76, 'young'),
    (110.42, 77.03, 5.5, 1.10, 'slender'), (69.13, 9.18, 6.9, 1.18, 'slender'),
    (125.55, 10.21, 6.4, 1.12, 'old'), (137.12, 16.67, 6.0, .94, 'slender'),
    (28.54, 19.23, 4.9, .93, 'young'), (4.02, 66.98, 4.6, .83, 'old'),
    (145.16, 79.81, 5.8, 1.08, 'slender'), (164.31, 78.01, 5.7, 1.01, 'old'),
    (18.38, 96.09, 5.1, .87, 'young'), (50.65, 94.29, 5.9, .96, 'slender'),
    (103.22, 94.84, 5.2, .88, 'young'), (140.63, 97.87, 5.7, .96, 'old'),
]


def _crown(m, x, y, z, radius, height, seed, material):
    rng = Random(seed)
    n = 9
    verts = [(x, y, z - height * .48)]
    for j, (zz, reach) in enumerate(((-.29, .78), (.04, 1.0), (.32, .69))):
        for i in range(n):
            a = (i + j * .29) * tau / n
            r = radius * reach * rng.uniform(.86, 1.04)
            verts.append((x + r * cos(a), y + r * sin(a),
                          z + height * (zz + rng.uniform(-.043, .043))))
    verts.append((x + radius * .12, y - radius * .08, z + height * .51))
    faces = []
    for i in range(n):
        k = (i + 1) % n
        faces.append((0, 1 + k, 1 + i))
        for j in range(2):
            base = 1 + j * n
            faces.extend(((base + i, base + k, base + n + i),
                          (base + k, base + n + k, base + n + i)))
        faces.append((1 + 2 * n + i, 1 + 2 * n + k, len(verts) - 1))
    m.mesh('参差叶团', verts, faces, material)


def _tree(m, x, y, height, radius, kind, seed):
    rng = Random(seed)
    m.part = '旧树与树池 · %02d' % seed
    # 树池仅铺小圈，不在走道放宽大花台。
    m.cyl('树池外缘', (x, y, .035), radius * .49, .10, 'mortar', 10)
    m.cyl('树根暗土', (x, y, .093), radius * .42, .022, 'ash', 10)
    lean = (.14 if kind == 'old' else .05)
    m.beam('倾斜老树干', (x, y, .09), (x + lean, y - lean * .4, height * .67),
           .22 if kind == 'old' else .15, 'bark')
    for i in range(4):
        a = i * 2.19 + seed * .71
        m.beam('地表树根', (x, y, .14),
               (x + cos(a) * radius * .36, y + sin(a) * radius * .36, .08),
               .065, 'bark')
    for j in range(4):
        a = j * 2.37 + seed * .63
        outward = radius * (.31 if j else .05)
        xx, yy = x + cos(a) * outward, y + sin(a) * outward
        zz = height * (.77 if j == 0 else .67 - j * .018)
        m.beam('有节枝杈', (x + lean * .7, y, height * (.40 + .03 * j)),
               (xx, yy, zz), .09 if j else .13, 'bark')
        h = height * (.45 if kind == 'slender' else .35)
        rr = radius * (.69 if j == 0 else .57)
        _crown(m, xx, yy, zz, rr, h, seed * 17 + j,
               ('leafa', 'leafb', 'leafc', 'leafb')[(seed + j) % 4])
    # 少量枯枝、落叶仅在自己的树池中，不沿整巷随机撒点。
    if kind == 'old':
        m.beam('老树短枯梢', (x + .03, y, height * .58),
               (x - radius * .46, y + radius * .22, height * .70), .044, 'bark')
    for i in range(5):
        a, r = rng.random() * tau, rng.uniform(.07, .30) * radius
        m.box('树池残叶', (x + cos(a) * r, y + sin(a) * r, .114),
              (.10, .045, .009), 'sage' if i % 2 else 'leafc', rng.random() * pi)


def tree(m, x, y, height, radius, seed):
    """兼容旧 district/courts 内的 tree 调用，供整合方替换其导入。"""
    _tree(m, x, y, height, min(radius * .63, 1.45),
          ('old', 'young', 'slender')[seed % 3], seed)


def _lamp(m, x, y, angle):
    m.part = '北区铁艺街灯'
    m.cyl('石灯脚', (x, y, .12), .19, .28, 'mortar', 8)
    m.cyl('铸铁脚座', (x, y, .34), .13, .39, 'iron', 8)
    m.cyl('收细灯杆', (x, y, 1.91), .055, 3.20, 'iron', 10)
    for z in (.59, 2.97, 3.29):
        m.cyl('旧铜环箍', (x, y, z), .076, .075, 'bronze', 10)
    # 卷曲支架在头顶以上，给地面保持整洁净空。
    for i in range(8):
        t, u = i / 8, (i + 1) / 8
        def p(v):
            return (x + cos(angle) * .56 * v, y + sin(angle) * .56 * v,
                    3.28 + .31 * sin(v * pi))
        m.beam('弧形铁臂', p(t), p(u), .045, 'iron')
    xx, yy = x + .56 * cos(angle), y + .56 * sin(angle)
    m.beam('灯提环', (xx, yy, 3.29), (xx, yy, 3.79), .027, 'iron')
    m.box('灯底铜盘', (xx, yy, 3.25), (.35, .35, .065), 'bronze')
    m.box('琥珀玻璃灯体', (xx, yy, 3.53), (.255, .255, .47), 'lamp')
    for dx in (-.145, .145):
        for dy in (-.145, .145):
            m.beam('灯笼铁骨', (xx + dx, yy + dy, 3.28),
                   (xx + dx * .84, yy + dy * .84, 3.79), .022, 'iron')
    v = [(xx + dx, yy + dy, 3.82) for dx, dy in ((-.23, -.23), (.23, -.23), (.23, .23), (-.23, .23))]
    m.mesh('灯笼尖帽', v + [(xx, yy, 3.99)], [(0, 3, 2, 1), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'iron')
    m.cyl('灯帽铜钮', (xx, yy, 4.01), .039, .11, 'bronze', 8)


def _barrel(m, x, y, size=1):
    for z, r, h in ((.17, .27, .31), (.47, .32, .30), (.76, .27, .29)):
        m.cyl('木桶箍合桶身', (x, y, z * size), r * size, h * size, 'timber', 12)
    for z, r in ((.13, .285), (.35, .325), (.65, .325), (.84, .285)):
        m.cyl('桶铁箍', (x, y, z * size), r * size, .035 * size, 'band', 12)
    m.cyl('桶顶', (x, y, .915 * size), .26 * size, .025 * size, 'crate', 12)


def _wheel(m, transform, axle_u, side):
    n, r = 14, .48
    verts = [transform(axle_u + rr * cos(i * tau / n), side * v, .34 + rr * sin(i * tau / n))
             for v in (.72, .80) for rr in (r, r - .065) for i in range(n)]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.extend(((i, j, j + 2*n, i + 2*n),
                      (i+n, j+n, j+3*n, i+3*n),
                      (i, i+n, j+n, j),
                      (i+2*n, j+2*n, j+3*n, i+3*n)))
    # 中间留空，辐条可从轮圈内看见。
    m.mesh('推车铁轮圈', verts, faces, 'band')
    for i in range(7):
        a = i * tau / 7
        m.beam('木轮辐条', transform(axle_u, side * .76, .34),
               transform(axle_u + r * cos(a), side * .76, .34 + r * sin(a)), .046, 'beamlight')


def _cart(m, x, y, angle, loaded=True):
    m.part = '比例 · 活动手推货车'
    def p(u, v, z):
        return x + u * cos(angle) - v * sin(angle), y + u * sin(angle) + v * cos(angle), z
    for i in range(7):
        m.box('错缝车板', p(0, (i - 3) * .19, .68),
              (2.36, .178, .105), 'timber' if i % 2 else 'crate', angle)
    for side in (-1, 1):
        m.box('推车侧板', p(-.12, side * .67, .96), (2.12, .06, .48), 'timber', angle)
        for u in (-1.03, .85):
            m.box('车栏立木', p(u, side * .68, .97), (.065, .085, .67), 'beamlight', angle)
        m.beam('手推长柄', p(.58, side * .49, .61), p(2.11, side * .49, .72), .085, 'timber')
        _wheel(m, p, -.39, side)
    m.box('车尾木挡板', p(-1.13, 0, .96), (.08, 1.32, .48), 'crate', angle)
    m.box('轮轴', p(-.39, 0, .34), (.10, 1.73, .10), 'iron', angle)
    if loaded:
        for u, v, h in ((-.56, -.27, .62), (.36, .22, .48)):
            m.box('货箱', p(u, v, .76 + h / 2), (.71, .65, h), 'crate', angle)
            for dx in (-.29, .29):
                m.box('货箱铁带', p(u + dx, v, .78 + h), (.042, .68, .033), 'band', angle)
    else:
        m.beam('随手放的扫帚柄', p(-.82, -.35, .78), p(.72, .28, 1.05), .035, 'beamlight')
        m.box('麻束扫帚头', p(-.82, -.35, .78), (.31, .22, .10), 'rope', angle + .5)


def _stall(m):
    m.part = '玛蕾的热食摊 · 木架与旧布'
    for x, y in ((10.92, 58.8), (14.12, 58.8), (11.05, 60.94), (14.0, 60.94)):
        m.box('摊架立柱', (x, y, 1.29), (.085, .085, 2.58), 'timber')
    m.beam('棚顶高梁', (10.80, 58.8, 2.91), (14.25, 58.8, 2.91), .09, 'beamlight')
    for i in range(6):
        x1, x2 = 10.78 + i * .59, 10.78 + (i + 1) * .59
        m.mesh('旧布棚分幅', [(x1, 58.65, 2.93), (x2, 58.65, 2.93),
                            (x2 - .03, 61.13, 2.46), (x1 + .03, 61.13, 2.46)],
               [(0, 1, 2, 3)], 'canvas' if i % 3 else 'redfabric')
        m.box('参差棚布垂边', ((x1 + x2) / 2, 61.12, 2.37 - (i % 2) * .035),
              (.57, .035, .20), 'canvas' if i % 3 else 'redfabric')
    for x in (10.93, 14.12):
        m.beam('棚绳', (x, 61.0, 2.47), (x + (.20 if x > 12 else -.20), 61.14, .23), .013, 'rope')
    m.box('摊台木架', (12.51, 59.68, .51), (3.0, .75, .92), 'timber')
    for i in range(7):
        m.box('热食案台板', (12.51, 59.34 + i * .113, 1.02), (3.12, .105, .085), 'crate')
    m.box('搭下的麻布', (13.45, 60.075, .72), (.56, .025, .64), 'canvas')
    for x, r in ((11.56, .27), (12.19, .18)):
        m.cyl('陶炖锅', (x, 59.7, 1.21), r, .30, 'tilepot', 14)
        m.cyl('炖锅铜口', (x, 59.7, 1.38), r + .014, .042, 'bronze', 14)
        m.cyl('炖锅热食', (x, 59.7, 1.405), r - .04, .015, 'honey', 14)
    m.beam('汤勺木柄', (11.54, 59.7, 1.32), (11.87, 59.48, 1.60), .028, 'beamlight')
    m.cyl('陶食盘', (12.90, 59.73, 1.09), .24, .042, 'tilepot', 14)
    for x, y in ((12.8, 59.68), (12.97, 59.69), (12.89, 59.83)):
        m.cyl('麦饼', (x, y, 1.14), .077, .055, 'honey', 10)
    for x in (13.45, 13.71):
        m.cyl('案边陶杯', (x, 59.75, 1.17), .068, .21, 'tilepot', 12)
    _barrel(m, 15.09, 60.15, .85)
    _barrel(m, 15.76, 59.95, .66)
    m.box('摊边备货箱', (10.35, 59.86, .28), (.55, .52, .55), 'crate', .12)


def build(m):
    """生成公共外景；LAMPS 是同一原图坐标系的 20 个琥珀灯心。"""
    for i, tree in enumerate(TREES, 1):
        _tree(m, *tree, i)
    for x, y, a in LAMP_POSTS:
        _lamp(m, x, y, a)
    _cart(m, 128.47, 44.6, pi / 2)
    _cart(m, 45.44, 25.78, -.009, loaded=False)
    _cart(m, 137.63, 104.14, pi + .098)
    _stall(m)
    m.part = '公共小件 · 系马桩与饮水槽'
    for x in (42.4, 43.8):
        m.cyl('矮系马桩', (x, 22.8, .40), .085, 1.08, 'timber', 8)
        m.cyl('系马桩铜帽', (x, 22.8, .965), .105, .09, 'bronze', 8)
    m.beam('系马横木', (42.4, 22.8, .85), (43.8, 22.8, .85), .09, 'timber')
    m.box('石饮水槽', (106.0, 22.45, .25), (2.1, .67, .78), 'mortar')
    m.box('水槽暗口', (106.0, 22.45, .647), (1.84, .44, .018), 'water')
    m.box('水槽铜管', (107.04, 22.43, .79), (.08, .08, .40), 'bronze')
    m.box('饮水槽短铜嘴', (107.0, 22.43, .9), (.31, .08, .08), 'bronze')
    m.part = '公共小件 · 候客长凳'
    for x in (53.2, 55.1):
        m.box('凳脚', (x, 22.80, .155), (.13, .42, .59), 'iron')
    for y in (22.65, 22.81, 22.97):
        m.box('磨旧凳面', (54.15, y, .45), (2.31, .145, .075), 'timber')
    m.box('凳背', (54.15, 22.57, .78), (2.25, .07, .40), 'beamlight')
    m.part = '公共小件 · 巷口方向牌'
    # 不与商铺招牌重复，不写具体店名。
    for x, y, a in ((39.9, 23.04, .07), (145.72, 72.40, -.18)):
        m.cyl('方向牌铁柱', (x, y, 1.22), .047, 2.72, 'iron', 8)
        for z, direction in ((2.15, 1), (2.48, -1)):
            m.box('箭形木牌', (x + direction * .25, y, z), (.83, .065, .20), 'timber', a)
            m.box('木牌铜束', (x, y - .045, z), (.06, .035, .24), 'bronze', a)
    m.part = '公共小件 · 街边桶与扫具'
    _barrel(m, 48.8, 60.15, .80)
    m.beam('靠桶扫帚', (49.05, 60.28, .06), (49.2, 60.24, 1.19), .03, 'beamlight')
    m.box('扫帚麻束', (49.05, 60.28, .13), (.28, .13, .23), 'rope', -.1)
