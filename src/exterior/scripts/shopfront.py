"""八家店的门面与无字招牌。坐标使用整街米制图纸。"""
from math import cos, pi, sin


class Relief:
    """在竖直面上挤出木雕、铸件及底板。"""

    def __init__(self, m, x, y, z, angle=0, scale=1):
        self.m = m
        self.x, self.y, self.z = x, y, z
        self.c, self.s = cos(angle) * scale, sin(angle) * scale
        self.scale = scale

    def at(self, x, z, depth):
        return self.x + x * self.c + depth * self.s, self.y + x * self.s - depth * self.c, self.z + z * self.scale

    def cut(self, name, outline, material, depth=.08, thick=.08):
        count = len(outline)
        points = [self.at(x, z, offset) for offset in (depth, depth + thick) for x, z in outline]
        faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
        faces.extend((i, (i + 1) % count, (i + 1) % count + count, i + count) for i in range(count))
        self.m.mesh(name, points, faces, material)

    def oval(self, name, x, z, rx, rz, material, depth=.08, thick=.06, sides=18):
        self.cut(name, [(x + rx * cos(i * 2 * pi / sides), z + rz * sin(i * 2 * pi / sides))
                        for i in range(sides)], material, depth, thick)

    def line(self, name, points, width, material, depth=.19):
        for (x, z), (u, w) in zip(points, points[1:]):
            self.m.beam(name, self.at(x, z, depth), self.at(u, w, depth), width * self.scale, material)


def oval_points(rx, rz, sides=16):
    return [(rx * cos(i * 2 * pi / sides), rz * sin(i * 2 * pi / sides)) for i in range(sides)]


def rim(sign, outline, edge, inset, field, shrink=.88):
    sign.cut('招牌外缘', outline, edge, -.02, .11)
    sign.cut('招牌底面', [(x * shrink, z * shrink) for x, z in outline], field, .088, .028)
    for x, z in inset:
        sign.oval('扣钉', x, z, .035, .035, edge, .112, .023, 8)


def bracket(m, x, wall_y, sign_y, z, material='iron'):
    m.box('挂架墙座', (x, wall_y, z - .23), (.23, .19, .72), material)
    m.beam('挂架横杆', (x, wall_y, z), (x, sign_y, z), .105, material)
    m.beam('挂架斜撑', (x, wall_y, z - .51), (x, wall_y + (sign_y - wall_y) * .67, z), .077, material)
    m.beam('招牌短挂链', (x, sign_y, z), (x, sign_y, z - .37), .070, material)


def lantern(m, x, y, z, wall_y):
    m.box('壁灯墙座', (x, wall_y, z + .16), (.17, .13, .30), 'iron')
    m.beam('壁灯悬臂', (x, wall_y, z + .32), (x, y, z + .32), .057, 'iron')
    m.box('壁灯芯', (x, y, z), (.17, .16, .27), 'lamp')
    for ox in (-.105, .105):
        for oy in (-.098, .098):
            m.beam('灯笼护笼', (x + ox, y + oy, z - .149), (x + ox * .72, y + oy * .72, z + .14), .026, 'iron')
    m.box('灯笼底', (x, y, z - .15), (.247, .23, .050), 'bronze')
    m.prism('灯笼帽', [(x - .113, y - .106), (x + .113, y - .106),
                       (x + .113, y + .106), (x - .113, y + .106)], z + .139, z + .207, 'iron')
    m.beam('灯笼吊钩', (x, y, z + .20), (x, y, z + .33), .054, 'iron')


def foliage(m, x, y, z, spread, height, variant=0):
    for j, (dx, dy, dz) in enumerate(((-.28, .06, .78), (.32, -.23, .58), (.03, .26, .91),
                                     (-.08, -.31, 1), (.38, .16, .71), (-.37, -.14, .51))):
        cx, cy, top = x + spread * dx, y + spread * dy, z + height * dz
        m.beam('草叶枝', (x, y, z), (cx, cy, top), .022, 'bark')
        for handed in (-1, 1):
            width = spread * (.13 if j % 2 else .18)
            a = (cx, cy, top - height * .13)
            b = (cx + handed * width, cy - width * .7, top + height * .15)
            k = (cx + handed * width * .95, cy + width * .48, top - height * .015)
            q = (cx + handed * width * .55, cy - width * .12, top + height * .091)
            m.mesh('草叶', [a, b, k, q], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)],
                   ('leafa', 'leafb', 'leafc')[(j + variant) % 3])


def planter(m, x, y, z=0, size=1., variant=0):
    for radius, low, high in ((.19, .015, .06), (.23, .06, .31), (.265, .31, .39)):
        m.cyl('陶花盆', (x, y, z + (low + high) * size / 2), radius * size,
              (high - low) * size, 'tilepot', 11)
    m.cyl('盆土', (x, y, z + .391 * size), .218 * size, .035 * size, 'ash', 11)
    foliage(m, x, y, z + .41 * size, .82 * size, .47 * size, variant)


def cask(m, x, y, scale=1.):
    for radius, z, h, mat in ((.32, .08, .15, 'timber'), (.39, .47, .64, 'crate'), (.32, .83, .10, 'timber'),
                              (.408, .23, .066, 'band'), (.408, .69, .066, 'band'),
                              (.315, .89, .033, 'beamlight')):
        m.cyl('酒桶', (x, y, z * scale), radius * scale, h * scale, mat, 12)


def skull(sign):
    sign.cut('巨魔颅骨 · 眉脊与长颌',
             [(-.35, .38), (-.48, .22), (-.46, -.02), (-.35, -.17), (-.27, -.15),
              (-.24, -.33), (-.17, -.40), (.20, -.40), (.26, -.31), (.26, -.16),
              (.38, -.16), (.47, .03), (.44, .27), (.32, .40), (.02, .49)], 'ivory', .116, .125)
    for side in (-1, 1):
        sign.cut('陷眼窝',
                 [(side * x, z) for x, z in ((.052, .14), (.18, .21), (.38, .19), (.32, .055), (.18, .01))],
                 'ash', .238, .018)
        sign.line('粗眉骨', [(side * .085, .18), (side * .24, .27), (side * .39, .23)], .064, 'ivory', .256)
        sign.cut('向上弯曲的獠牙',
                 [(side * x, z) for x, z in ((.21, -.37), (.34, -.33), (.45, -.20), (.47, .015),
                                               (.36, -.12), (.30, -.17), (.24, -.22))],
                 'ivory', .236, .084)
    sign.cut('鼻孔', [(-.07, -.105), (-.06, -.028), (.01, .055), (.079, -.04), (.064, -.107)], 'ash', .239, .024)
    sign.cut('牙缝', [(-.19, -.234), (-.085, -.21), (.06, -.224), (.19, -.21), (.18, -.28), (-.18, -.276)], 'ash', .239, .021)
    for x in (-.125, -.045, .055, .128):
        sign.line('上颚短齿', [(x, -.207), (x + .014, -.252)], .034, 'ivory', .271)


def manor(m):
    def grid(x, y, z):
        return (96 + 1.524 * x, 31 + 1.524 * y, 1.524 * z)
    x, y, z = grid(10.36, .735, 2.235)
    badge = Relief(m, x, y, z, scale=1.27)
    oval = [(-.70, -.36), (-.70, .23), (-.52, .43), (0, .56), (.52, .43), (.70, .23), (.70, -.35),
            (.49, -.46), (0, -.55), (-.49, -.46)]
    m.box('悬窗下门楣木座', grid(10.36, .89, 2.29), (2.03, .43, .47), 'timber')
    rim(badge, oval, 'bronze', [(-.55, -.24), (.55, -.24), (-.49, .32), (.49, .32)], 'paint')
    skull(badge)
    for gx in (9.00, 11.00):
        lantern(m, *grid(gx, 1.73, 1.60), grid(0, 1.97, 0)[1])
    # 招牌固定在凸窗下方的旧门梁上，在门前只保留一块。
    for dx in (-.65,.65):
        m.beam('招牌短铜撑',(x+dx,y+.15,z+.18),(x+dx,y+.38,z+.48),.073,'bronze')
    for gx, gy, sc in ((13.42, 1.52, 1.05), (13.86, 1.64, .76)):
        planter(m, *grid(gx, gy, 0), sc, 1)


def carpenter(m):
    x, y, z = 49.64, 58.91, 3.71
    bracket(m, x, 56.69, y, z + .60)
    outline = [(-.83, -.39), (-.72, .39), (.74, .39), (.87, -.23), (.59, -.43), (-.47, -.46)]
    badge = Relief(m, x, y, z, pi, 1.14)
    rim(badge, outline, 'timber', [(-.67, -.28), (.66, -.17)], 'beamlight')
    badge.line('绕弯的黑铁钉', [(-.48, -.18), (.10, -.11), (.39, .07), (.35, .26), (.20, .26)], .12, 'iron')
    badge.line('铆钉头', [(-.52, -.30), (-.52, -.065)], .18, 'iron')
    badge.cut('木榫缺口', [(-.56, .13), (-.13, .13), (-.13, .24), (.05, .24), (.05, .35), (-.56, .35)], 'timber', .118, .053)
    # 罩布下的大棋子是塔利等交付的雕件，沿原雕件座收口。
    wrapped = [(35.12, 55.43), (35.77, 55.29), (36.11, 55.52), (36.14, 56.19),
               (35.88, 56.48), (35.08, 56.38), (34.99, 55.88)]
    upper = [(35.32, 55.40), (35.68, 55.38), (35.99, 55.56), (36.08, 56.08),
             (35.72, 56.34), (35.26, 56.31), (35.10, 55.82)]
    pts = [(*p, 1.20 + .12 * (i % 3)) for i, p in enumerate(wrapped)]
    pts += [(*p, 2.86 + .12 * (i % 3)) for i, p in enumerate(upper)]
    pts += [(35.58, 55.91, 3.34)]
    m.mesh('塔利大棋子罩布', pts,
           [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)]
           + [(7 + i, 7 + (i + 1) % 7, 14) for i in range(7)], 'canvas')
    for xx in (43.27, 44.03):
        m.beam('支架斜腿', (xx, 55.81, .07), (xx, 56.00, .41), .10, 'timber')
        m.beam('支架斜腿', (xx, 56.17, .07), (xx, 56.00, .41), .10, 'timber')
    m.box('支架横档', (43.65, 56.00, .38), (.86, .16, .13), 'timber')
    for j in range(4):
        m.box('待上蜡的拼板', (43.66, 55.98 + .061 * j, .46 + .084 * j),
              (1.17 - j * .13, .42, .085), 'beamlight', -.19)
    lantern(m, 50.91, 57.00, 2.33, 56.72)


def smithy(m):
    for x in (49.39, 52.82, 56.25):
        m.box('炉房门梁', (x, 67.18, 3.27), (3.07, .355, .22), 'iron')
        for d in (-1.44, 1.44):
            m.box('炉房铁护柱', (x + d, 67.28, 1.67), (.173, .30, 2.89), 'timber')
            m.box('门脚包铁', (x + d, 67.08, .43), (.213, .075, .65), 'iron')
    z = 4.18
    bracket(m, 53.41, 67.69, 66.40, z + .79)
    badge = Relief(m, 53.41, 66.40, z, scale=1.32)
    outline = [(-.81, -.34), (-.84, .28), (-.58, .43), (.57, .43), (.84, .26), (.81, -.34),
               (.56, -.46), (-.58, -.46)]
    rim(badge, outline, 'iron', [(-.68, -.23), (.67, -.23), (-.55, .31), (.56, .31)], 'ash')
    badge.cut('铁砧纹章', [(-.59, .13), (.35, .13), (.63, .25), (.61, .09), (.40, -.018),
                           (.19, -.027), (.12, -.15), (.26, -.25), (-.35, -.25),
                           (-.22, -.12), (-.28, -.03), (-.48, .015)], 'bronze', .14, .12)
    for pos, mat in ((-.40, 'tilepot'), (.40, 'patina')):
        badge.cut('火光与水滴', [(pos - .12, .09), (pos - .09, .25), (pos, .35),
                                 (pos + .046, .22), (pos + .11, .143), (pos + .05, .082)], mat, .26, .05)
    m.box('砧墩', (58.30, 66.27, .38), (.78, .64, .76), 'timber', .11)
    m.box('铁砧底', (58.29, 66.27, .80), (.52, .56, .15), 'iron', .11)
    m.box('铁砧台', (58.26, 66.27, 1.07), (.86, .38, .16), 'iron', .11)
    m.prism('铁砧尖角', [(58.64, 66.12), (58.64, 66.45), (59.02, 66.34)], .97, 1.138, 'iron')
    for x, y in ((63.25, 66.74), (66.20, 67.02)):
        m.box('水槽铜边', (x, y - .744, 1.01), (.80, .13, .13), 'patina')
    lantern(m, 57.92, 67.02, 2.36, 67.67)


def greenhouse(m):
    x, y, z = 94.94, 77.42, 5.74
    bracket(m, x, 78.33, y, z + .85, 'patina')
    badge = Relief(m, x, y, z, scale=1.27)
    rim(badge, oval_points(.69, .51), 'patina', (), 'paint')
    badge.cut('柯瑞隆花冠', [(-.49, .03), (-.35, -.28), (.35, -.28), (.49, .03),
                            (.28, -.075), (.23, .18), (.075, .026), (0, .36), (-.13, .025),
                            (-.27, .18), (-.315, -.077)], 'gold', .13, .08)
    for side in (-1, 1):
        for x1, zz in ((.25, -.23), (.41, -.095), (.50, .073)):
            badge.cut('花冠叶片', [(side * x, z) for x, z in ((x1 - .04, zz - .055), (x1 + .12, zz),
                      (x1 + .11, zz + .09), (x1 + .018, zz + .10))], 'leafb', .20, .06)
    # 北檐下沿用原花槽，在客人手边放盆栽；露台花盆使用同一系列材质。
    m.box('槽土', (91.18, 77.77, .976), (3.79, .86, .068), 'ash')
    for i, xx in enumerate((89.68, 90.26, 90.86, 91.51, 92.10, 92.71)):
        foliage(m, xx, 77.74 + .08 * (i % 2), 1.016, .95, .65 + .09 * (i % 3), i)
    for xx, yy, zz, sc in ((100.24, 77.33, 0., 1.04), (99.56, 77.27, 0., .70),
                           (98.51, 77.27, 3.99, .80), (99.62, 77.27, 3.99, .98)):
        planter(m, xx, yy, zz, sc, 2)
    for xx in (91.16, 98.52):
        m.box('温室窗台花箱', (xx, 78.76, 7.94), (1.08, .52, .36), 'patina')
        foliage(m, xx, 78.73, 8.11, 1.32, .70, 1)


def detective(m):
    x, y, z = 154.14, 56.15, 3.29
    badge = Relief(m, x, y, z, scale=1.12)
    outline = [(-.74, -.37), (-.74, .29), (-.52, .41), (.52, .41), (.74, .29), (.74, -.37),
               (.39, -.46), (-.39, -.46)]
    m.box('侦探社深色门额', (x, 56.50, 3.28), (2.2, .75, .25), 'timber')
    rim(badge, outline, 'iron', [(-.60, -.26), (.60, -.26)], 'timber')
    badge.cut('虎眼形黄铜嵌片', [(-.59, 0), (-.36, .17), (0, .235), (.35, .16),
                               (.59, 0), (.32, -.16), (0, -.22), (-.33, -.16)], 'bronze', .124, .067)
    badge.oval('金虹膜', 0, 0, .182, .181, 'gold', .18, .057)
    badge.cut('虎眼瞳', [(0, -.155), (-.055, .006), (0, .152), (.055, .006)], 'ash', .232, .025)
    for s in (-1, 1):
        badge.line('虎纹嵌线', [(s * .38, .25), (s * .31, .16)], .060, 'ash', .208)
    lantern(m, 152.88, 56.47, 2.16, 57.21)
    m.box('窄窗下木凳', (156.40, 56.98, .47), (.89, .43, .11), 'timber')
    for delta in (-.31, .31):
        m.box('凳足', (156.40 + delta, 57.00, .235), (.11, .31, .46), 'timber')


def book(sign):
    sign.cut('张开的书', [(-.58, .18), (-.33, .26), (0, .14), (.33, .26), (.58, .18),
                           (.52, -.19), (.26, -.16), (0, -.29), (-.26, -.16), (-.52, -.19)],
             'ivory', .118, .09)
    sign.line('书脊与书页', [(-.51, -.12), (-.28, -.077), (0, -.212), (.28, -.077), (.51, -.12)],
              .037, 'bronze', .224)
    sign.cut('蜷在书页上的小龙', [(-.34, -.09), (-.11, -.11), (.12, -.06), (.18, .07), (.21, .23),
                                    (.07, .21), (-.05, .31), (-.16, .37), (-.13, .21), (-.32, .18),
                                    (-.16, .095), (-.06, .09), (-.024, .014), (-.14, -.010)],
             'patina', .211, .09)
    sign.cut('抬起的龙首', [(.15, .10), (.19, .27), (.33, .36), (.31, .22), (.45, .19),
                            (.45, .125), (.29, .146), (.24, .073)], 'patina', .217, .077)
    sign.oval('龙眼细钉', .332, .226, .025, .025, 'gold', .291, .023, 8)


def bookseller(m):
    x, y, z = 82.86, 61.02, 3.55
    bracket(m, x, 59.98, y, z + .74, 'bronze')
    badge = Relief(m, x, y, z, pi, 1.22)
    rim(badge, oval_points(.76, .49), 'bronze', (), 'paint')
    book(badge)
    farside = Relief(m, 83.00, 32.29, 3.65, scale=.85)
    m.box('书店背街楣座', (83.00, 32.45, 3.65), (1.08, .32, .22), 'timber')
    rim(farside, oval_points(.76, .49), 'bronze', (), 'paint')
    book(farside)
    m.box('书摊斜案', (79.28, 59.78, .84), (1.24, .60, .12), 'timber', -.062)
    for xx in (78.81, 79.77):
        m.box('书摊桌脚', (xx, 59.78, .41), (.133, .40, .82), 'timber')
    for j, (xx, yy, shade) in enumerate(((78.96, 59.64, 'tealfabric'), (79.30, 59.82, 'redfabric'),
                                         (79.62, 59.64, 'violet'))):
        m.box('书封', (xx, yy, .95), (.25, .28, .096), shade, .15 - .22 * j)
        m.box('书口', (xx, yy + .114, .947), (.205, .047, .055), 'ivory', .15 - .22 * j)
    lantern(m, 84.28, 60.23, 2.32, 58.93)


def barefoot(sign):
    sign.cut('光脚板形木牌', [(-.31, -.40), (-.47, -.31), (-.48, -.14), (-.30, -.02), (-.12, .11),
                              (-.10, .27), (.034, .36), (.18, .33), (.25, .24), (.21, .015), (.1, -.17),
                              (.032, -.28), (-.087, -.39)], 'beamlight', .119, .105)
    for x, z, r in ((.165, .366, .101), (.292, .322, .082), (.378, .258, .066), (.44, .185, .051), (.46, .113, .038)):
        sign.oval('脚趾', x, z, r, r * 1.16, 'beamlight', .125, .115, 12)


def inn(m):
    x, y, z = 17.87, 59.06, 3.76
    m.box('檐下壁挂座', (x, 58.82, z - .14), (1.21, .52, .44), 'timber')
    badge = Relief(m, x, y, z, pi, 1.23)
    rim(badge, oval_points(.70, .50), 'timber', (), 'redfabric')
    barefoot(badge)
    farside = Relief(m, 17.71, 33.59, 3.60, scale=.94)
    m.box('旅馆北面壁挂座', (17.71, 33.73, 3.60), (1.06, .29, .24), 'timber')
    rim(farside, oval_points(.70, .50), 'timber', (), 'redfabric')
    barefoot(farside)
    for xx, yy, sc in ((13.88, 58.68, .80), (14.55, 58.75, .64)):
        cask(m, xx, yy, sc)
    for xx in (13.23, 22.71):
        lantern(m, xx, 58.64, 2.31, 58.37)


def tailor(m):
    x, y, z = 135.39, 31.98, 3.97
    bracket(m, x, 33.74, y, z + .69, 'bronze')
    badge = Relief(m, x, y, z, scale=1.23)
    outline = [(-.83, -.32), (-.86, .29), (-.51, .45), (.52, .45), (.85, .29),
               (.83, -.33), (.42, -.45), (-.43, -.45)]
    rim(badge, outline, 'bronze', [(-.68, -.22), (.67, -.22)], 'violet')
    badge.cut('织梭银身', [(-.64, -.19), (-.38, .04), (.13, .18), (.64, .23), (.35, -.005),
                            (-.15, -.155)], 'ivory', .121, .075)
    badge.cut('织梭空芯', [(-.33, -.105), (-.19, -.016), (.31, .141), (.37, .108), (.17, .026), (-.21, -.097)],
              'ash', .197, .024)
    badge.line('抽出细线', [(.24, .056), (.36, -.06), (.29, -.22), (.11, -.281), (-.126, -.24)], .030, 'gold', .24)
    # 展窗外的窄架只垂三幅布样，正门及长橱窗中央仍可读。
    m.box('垂布样杆', (140.57, 32.87, 2.67), (1.61, .12, .105), 'timber')
    for idx, (xx, h, material) in enumerate(((140.06, .97, 'tealfabric'), (140.58, 1.20, 'redfabric'),
                                             (141.06, .79, 'violet'))):
        zz = 2.66 - h
        verts = [(xx - .21, 32.86, 2.66), (xx + .21, 32.86, 2.66), (xx + .21, 32.80, zz + .047),
                 (xx + .03, 32.72, zz), (xx - .21, 32.81, zz + .022)]
        m.mesh('垂挂布样', verts + [(a, b + .019, c) for a, b, c in verts],
               [(0, 1, 3), (1, 2, 3), (0, 3, 4), (5, 8, 6), (6, 8, 7), (5, 9, 8)]
               + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], material)
        m.beam('布样窄边', verts[2], verts[3], .022, 'gold' if idx != 1 else 'ivory')
    planter(m, 132.68, 32.88, size=.81, variant=1)
    lantern(m, 139.35, 32.92, 2.43, 33.80)


SHOPS = {
    'T1': manor, 'T2': carpenter, 'T3': smithy, 'T4': greenhouse,
    'T5': detective, 'T6': bookseller, 'A1': inn, 'A2': tailor,
}


def dress(m, code):
    decorator = SHOPS.get(code)
    if decorator is None:
        return
    previous_part = m.part
    m.part = '门招与店面陈设'
    try:
        decorator(m)
    finally:
        m.part = previous_part
