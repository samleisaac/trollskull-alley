"""书龙宝藏和虎眼侦探社的营业动线、货陈与仓室。"""
from math import atan2, cos, pi, sin
from random import Random

import bookeye
import study
import upstairs
from bookeye import Frame, ellipse, open_book, paper


HIGHLIGHTS = {
    ('T6', 1): [(4.48, 5.74, 2.65), (7.74, 3.62, .96), (9.31, 7.30, 1.01), (2.52, 1.34, 1.25)],
    ('T6', 2): [(5.72, 3.16, 1.04), (8.63, 3.42, .95), (4.32, 6.50, 1.48), (1.91, 5.83, 1.07)],
    ('T6', 3): [(6.42, 2.75, 1.11), (8.65, 7.21, 1.83), (2.35, 2.09, .86)],
    ('T5', 1): [(2.20, 4.89, 1.12), (3.67, 1.74, 1.14), (3.33, .56, 1.96), (.88, 4.55, .47)],
}

FOLIOS = ('chestnut', 'claret', 'olive', 'sea', 'paint', 'violet', 'ochre', 'canvas', 'adobe', 'oldwood')


def book(f, u, v, z, w, d, h, shade, angle=0, gilt=False):
    f.box('货陈 · 挺起的书封', u, v, z + h / 2, w, d, h, shade, angle)
    f.box('货陈 · 书口', u, v - d * .075, z + h / 2, w * .83, d * .895, h * .91, 'linen', angle)
    if gilt:
        f.box('书脊上压出的窄边', u, v + d * .50, z + h * .72, w * .82, .012, .015, 'trim', angle)


def spine_row(f, width, v, z, h, seed, odds=.97):
    rng = Random(seed)
    x = -width / 2 + rng.uniform(.008, .043)
    while x < width / 2 - .054:
        w = min(rng.uniform(.051, .109), width / 2 - x)
        if rng.random() < odds:
            d = rng.uniform(.16, .26)
            book(f, x + w / 2, v + rng.uniform(-.024, .024), z, w, d, rng.uniform(.18, h),
                 rng.choice(FOLIOS), rng.uniform(-.095, .095), rng.random() < .68)
        x += w + rng.uniform(.011, .026)


def dense_case(m, x, y, w, angle, h, seed, finish='oldwood', base=0):
    f = Frame(m, x, y, angle, base)
    d = .475
    f.box('厚实侧架背板', 0, -.217, h * .50, w, .058, h, finish)
    for u in (-w / 2, w / 2):
        f.box('书架端柱', u, .006, h / 2, .102, .49, h, 'chestnut')
        f.box('端柱下的榫座', u, .005, .089, .16, .55, .17, 'timber')
    f.box('书架深色罩楣', 0, -.02, h, w + .17, .56, .123, finish)
    f.box('罩楣的窄线', 0, .26, h + .015, w + .187, .065, .049, 'trim')
    count = max(2, round(h / .48))
    pitch = (h - .26) / count
    for i in range(count):
        z = .155 + i * pitch
        f.box('货架露出半指的层板', 0, .018, z, w, d, .072, 'oak')
        f.box('层板下面的侧影线', 0, .263, z - .014, w, .039, .061, 'oldwood')
        spine_row(f, w - .20, .101, z + .036, min(.35, pitch - .095), seed + 10 * i)
    return f


def tier(m, x, y, w, angle, seed, heights=(.56, .84, 1.12), finish='paint'):
    f = Frame(m, x, y, angle)
    f.box('展书摊踩脚箱', 0, .001, .187, w - .075, .88, .327, 'oldwood')
    for i, h in enumerate(heights):
        y0 = .363 - .353 * i
        local_w = w - i * .077
        outline = [(-local_w / 2, y0 - .149), (-local_w / 2 + .084, y0 - .220),
                   (local_w / 2 - .10, y0 - .220), (local_w / 2, y0 - .143),
                   (local_w / 2 - .015, y0 + .186), (-local_w / 2 + .062, y0 + .20)]
        f.box('逐级升高的陈列箱', 0, y0 - .036, (.338 + h) / 2, local_w - .100, .325, h - .329, finish)
        f.slab('圆边阶梯书摊案板', outline, h - .053, h, 'oak')
        f.box('阶梯案板正前的店色木条', 0, y0 + .198, h - .027, local_w - .142, .042, .048,
              'patina' if i == 2 else 'trim')
        rng = Random(seed + i)
        for j in range(3):
            xx = -.30 * local_w + j * local_w * .29
            if j == (seed + i) % 3:
                open_book(m, *f.at(xx, y0 - .035, h + .005), .69 - .04 * i, angle + rng.uniform(-.33, .21),
                          rng.choice(FOLIOS))
            else:
                study.occasional_books(f, xx, y0 - .026, h + .006, seed * (i + 2) + j, 3 + (seed + i + j) % 3)
    return f


def counter(m):
    f = Frame(m, 9.24, 7.574, .04)
    outline = [(-1.397, .373), (-1.39, -.065), (-1.234, -.325), (-.894, -.512),
               (-.413, -.607), (.166, -.62), (.769, -.549), (1.239, -.394),
               (1.520, -.173), (1.54, .23), (1.327, .276), (.988, .081),
               (.658, -.050), (.199, -.103), (-.318, -.106), (-.715, -.04),
               (-1.017, .111), (-1.08, .396)]
    f.slab('柜台弧形底座', outline, .027, .193, 'oldwood')
    f.slab('半环前台柜身', outline, .167, .906, 'paint')
    f.slab('弧形深橡木台面', [(x * 1.021, y * 1.041) for x, y in outline], .905, 1.023, 'oak')
    for a, b in zip(outline[1:8], outline[2:9]):
        for z, h in ((.258, .065), (.823, .075)):
            f.beam('弧柜的连续弦边', (*a, z), (*b, z), h, 'chestnut')
        f.beam('封板铜边木骨', (*a, .203), (*a, .85), .043, 'trim')
    f.box('前台清点账本的低台', -.828, -.089, .991, .414, .268, .112, 'oldwood', -.14)
    open_book(m, *f.at(-.813, -.139, 1.051), .76, -.168, 'olive')
    bookeye.writing_set(m, *f.at(.105, -.424, 1.026))
    study.reading_lamp(m, *f.at(.628, -.352, 1.024), -.57)
    paper(m, *f.at(-.186, -.343, 1.027), .17, True, 'linen')
    bookeye.seat(m, 9.33, 8.15, .12, 'olive')


def ring_tower(m):
    cx, cy = 4.04, 5.37
    m.cyl('书塔低台厚边', (cx, cy, .131), 1.297, .26, 'oldwood', n=16)
    m.cyl('书塔低台浅金边', (cx, cy, .259), 1.285, .051, 'bronze', n=16)
    m.cyl('书塔内木座', (cx, cy, 1.50), .596, 2.56, 'oldwood', n=12)
    for i in range(6):
        z = .379 + i * .381
        r = 1.22 - i * .057
        m.cyl('环绕书塔的半圆层架', (cx, cy, z), r, .068, 'oak' if i % 2 else 'chestnut', n=20)
        m.cyl('塔的铜层线', (cx, cy, z - .022), r + .025, .024, 'bronze', n=20)
        for j in range(8):
            q = j * pi / 4 + (i % 2) * .08
            f = Frame(m, cx + (r - .12) * cos(q), cy + (r - .12) * sin(q), q - pi / 2)
            spine_row(f, .66 * (r - .10), -.02, z + .035, .298, 100 + i * 13 + j, .91)
    m.cyl('书塔顶的扣圜', (cx, cy, 2.427), .827, .11, 'timber', n=18)
    m.cyl('旧铜龙的承座', (cx, cy, 2.492), .728, .062, 'bronze', n=14)
    dragon(m, cx, cy)


def dragon(m, cx, cy):
    # 旧铜护书龙沿书塔外缘攀上最后一层，靠背翼向上张开。
    rings = 37
    verts = []
    for i in range(rings):
        t = i / (rings - 1)
        q = -3.76 + t * 5.08
        reach = 1.24 - t * .42
        z = .30 + 2.21 * t
        r = .050 + .146 * sin(t * pi * .63) + .037 * t
        for j in range(10):
            angle = j * 2 * pi / 10
            ray = reach + r * cos(angle)
            verts.append((cx + ray * cos(q), cy + ray * sin(q), z + r * sin(angle)))
    faces = [tuple(range(9, -1, -1))]
    for i in range(rings - 1):
        a = i * 10
        faces.extend((a + j, a + (j + 1) % 10, a + 10 + (j + 1) % 10, a + 10 + j) for j in range(10))
    faces.append(tuple(range((rings - 1) * 10, rings * 10)))
    m.mesh('绕塔长身', verts, faces, 'patina')
    for i in range(5, rings - 2, 2):
        a = i * 10
        p, q, s = verts[a + 2], verts[a + 3], verts[a + 23]
        up = ((p[0] + s[0]) * .5, (p[1] + s[1]) * .5, p[2] + .12)
        m.mesh('书塔铜龙背脊鳞', [p, q, s, up], [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)],
               'bronze' if i % 3 else 'sea')
    head = Frame(m, cx + .24, cy + .81, -.02)
    outline = [(-.207, .115, 2.615), (.235, .087, 2.628), (.202, .366, 2.728), (.16, .56, 2.611),
               (-.133, .56, 2.622), (-.193, .333, 2.719), (-.173, .09, 2.889), (.191, .085, 2.877),
               (.101, .537, 2.687), (-.11, .533, 2.689), (0., .617, 2.652), (0., .251, 2.889)]
    m.mesh('龙首雕出眼眉与长吻', [head.at(*p) for p in outline], [(0, 1, 2, 3, 10, 4, 5), (0, 5, 6),
        (6, 5, 9, 11), (9, 4, 10, 8), (5, 4, 9), (11, 9, 8), (11, 8, 2, 7), (8, 10, 3), (2, 8, 3),
        (6, 11, 7), (7, 2, 1), (0, 6, 7, 1)], 'patina')
    for side in (-1, 1):
        head.beam('嵌琥珀的眼线', (side * .195, .236, 2.761), (side * .163, .363, 2.734), .060, 'honey')
        head.beam('斜起的眉', (side * .195, .202, 2.812), (side * .167, .374, 2.758), .069, 'bronze')
        head.beam('细长顶角', (side * .143, .114, 2.856), (side * .288, -.027, 3.093), .069, 'bronze')
        head.beam('角尖', (side * .288, -.027, 3.093), (side * .323, -.16, 3.198), .041, 'trim')
        x = side
        wing = [(x * .08, -.05, 2.59), (x * .424, -.245, 3.16), (x * .919, -.659, 3.31),
                (x * 1.25, -.856, 3.348), (x * 1.17, -.552, 2.993), (x * 1.31, -.238, 2.791),
                (x * .963, -.33, 2.837), (x * .977, .001, 2.637), (x * .612, -.143, 2.712),
                (x * .54, .064, 2.535), (x * .405, -.111, 2.741)]
        points = [head.at(*p) for p in wing]
        vertices = points + [head.at(u, v + .017, z) for u, v, z in wing]
        faces = [(0, 1, 10), (1, 2, 10), (2, 3, 4, 10), (4, 5, 6, 10), (6, 7, 8, 10), (8, 9, 0, 10)]
        back = [tuple(j + 11 for j in reversed(face)) for face in faces]
        edge = [(j, (j + 1) % 10, (j + 1) % 10 + 11, j + 11) for j in range(10)]
        m.mesh('伸展的龙翼铜膜', vertices, faces + back + edge, 'paint' if side < 0 else 'patina')
        for i in (3, 5, 7, 9):
            head.beam('龙翼肋', wing[10], wing[i], .052, 'bronze')
        for a, b in zip(wing[:9], wing[1:10]):
            head.beam('翼膜边铜骨', a, b, .042, 'bronze')
        for j in range(3):
            start = (side * (.27 + j * .056), .028 - .05 * j, 2.51)
            end = (side * (.41 + j * .069), .179 - .075 * j, 2.435)
            head.beam('扳住塔顶的龙爪', start, end, .054, 'bronze')
    head.beam('蜜蜡色长吻下缘', (-.118, .482, 2.581), (.124, .506, 2.578), .053, 'bronze')


def store_room(m):
    for left, right in ((.19, 2.74), (3.91, 4.30)):
        x, w = (left + right) / 2, right - left
        m.box('藏书间下半墙体', (x, 3.10, .655), (w, .166, 1.31), 'wall')
        m.box('藏书间外侧护墙板', (x, 3.20, .487), (w, .041, .956), 'oldwood')
        m.box('可对照存货的上格开窗', (x, 3.105, 1.303), (w + .066, .285, .123), 'chestnut')
        m.box('收住隔墙的顶木', (x, 3.10, 1.81), (w, .23, .156), 'timber')
        for fraction in (0, .25, .50, .75, 1):
            xx = left + w * fraction
            m.box('仓室隔墙直柱', (xx, 3.09, .922), (.097, .253, 1.84), 'chestnut')
    m.box('藏书间东隔墙', (4.303, 1.655, .968), (.167, 2.964, 1.93), 'wall')
    for z in (.14, .901, 1.92):
        m.box('仓室东墙水平压木', (4.302, 1.648, z), (.232, 2.996, .101), 'timber')
    for yy in (.225, 1.55, 3.105):
        m.box('东隔墙端柱', (4.301, yy, .955), (.227, .158, 1.923), 'chestnut')
    for xx in (2.738, 3.906):
        m.box('可锁储藏室门柱', (xx, 3.099, 1.006), (.141, .269, 2.008), 'timber')
    m.box('藏书仓的完整门楣', (3.325, 3.098, 1.963), (1.33, .271, .153), 'timber')
    # 掀开的仓门停在内侧，门楣和门槛仍明确划分顾客区。
    hinge = Frame(m, 3.805, 3.057, pi / 2 - .29)
    hinge.box('打开的库门木板', -.476, 0, .938, .952, .104, 1.85, 'oak')
    for x in (-.73, -.51, -.28):
        hinge.box('库门拼板缝', x, .06, .938, .024, .015, 1.81, 'oldwood')
    for z in (.27, 1.52):
        hinge.box('库门横铁', -.48, .069, z, .884, .035, .086, 'iron')
    hinge.box('仓门把手', -.831, .089, .95, .092, .053, .094, 'bronze')
    m.box('仓门原木门槛', (3.32, 3.095, .031), (1.107, .294, .062), 'chestnut')
    dense_case(m, 1.32, .55, 1.99, 0, 1.94, 71)
    dense_case(m, 3.14, .57, 1.45, .03, 1.79, 83)
    dense_case(m, .54, 1.76, 1.39, -pi / 2, 1.72, 39)
    for i, (x, y, a) in enumerate(((1.65, 1.50, .12), (2.19, 2.12, -.19), (1.22, 2.36, .17))):
        f = upstairs.trunk(m, x, y, .65, a, 'oldwood')
        study.occasional_books(f, .021, .013, .542, 51 + i, 3)


def sales(m):
    m.part = '独立藏书仓 · 隔墙、门与库存'
    store_room(m)
    m.part = '面向来客 · 书塔、台阶书摊与环形前台'
    ring_tower(m)
    counter(m)
    tier(m, 1.39, 4.78, 1.66, -.21, 25)
    tier(m, 7.80, 3.65, 2.19, -.27, 23, (.51, .785, 1.065), 'sea')
    tier(m, 1.66, 7.65, 1.73, .36, 61, (.44, .70, .96), 'olive')
    bookeye.round_table(m, 1.64, 6.52, .448, .837, 'oldwood')
    recipe = open_book(m, 1.65, 6.49, .84, 1.55, -.16, 'tealfabric')
    m.cyl('菜谱页上冒出的小汤锅', recipe.at(.231, .037, .173), .083, .121, 'iron', n=12)
    m.cyl('锅里的汤色', recipe.at(.231, .037, .238), .070, .020, 'honey', n=12)
    m.cyl('插画里的小厨衣身', recipe.at(.181, -.132, .174), .038, .105, 'claret', n=8)
    m.cyl('小厨帽', recipe.at(.181, -.132, .264), .044, .058, 'ivory', n=8)
    recipe.beam('小厨手中的汤勺', (.189, -.098, .208), (.242, .001, .283), .014, 'oak')
    recipe.beam('锅上凸出的白蒸汽', (.239, .039, .248), (.261, .05, .314), .018, 'chalk')
    recipe.beam('锅上凸出的白蒸汽', (.261, .05, .314), (.234, .08, .353), .015, 'chalk')
    bookeye.seat(m, 2.49, 7.09, 1.09, 'violet')
    back = study.sideboard(m, 11.26, 7.88, 1.54, pi / 2, .86, 33)
    study.occasional_books(back, .263, .012, .903, 73, 4)
    m.part = '楼梯前后 · 陈列高书廊与书梯'
    dense_case(m, 5.70, .64, 2.30, -.065, 2.62, 37)
    dense_case(m, 8.29, .64, 2.66, .082, 2.72, 52)
    bookeye.ladder(m, 8.33, 1.29, .082)
    dense_case(m, 6.95, 2.19, 1.86, 1.32, 1.77, 65, 'chestnut')


def reading(m):
    bookeye.furnish(m, 'T6', 2)
    study.enrich(m, 'T6', 2)
    m.part = '阅览 · 别本、折龛和敞面的丛书摊'
    tier(m, 8.74, 3.37, 1.69, .20, 57, (.48, .75, 1.04), 'olive')
    tier(m, 2.55, 3.41, 1.33, -.39, 14, (.42, .66, .87), 'claret')
    case = dense_case(m, 10.77, 6.38, 1.53, .05, 1.29, 27, 'chestnut')
    study.occasional_books(case, .34, .044, 1.355, 33, 3)
    for x, y, angle, shade in ((3.60, 2.58, -.52, 'olive'), (7.68, 7.84, .36, 'sea')):
        bookeye.seat(m, x, y, angle, shade, True)
    extra = Frame(m, 3.18, 6.47, -.24)
    study.occasional_books(extra, .11, .013, .008, 123, 6)
    study.occasional_books(extra, -.23, -.046, .007, 198, 4)


def repairs(m):
    upstairs.furnish(m, 'T6', 3)
    study.enrich(m, 'T6', 3)
    m.part = '修书工间 · 回仓藏本与整摞压页'
    dense_case(m, 4.64, .52, 1.81, -.03, 2.20, 72)
    dense_case(m, 4.22, 2.20, 1.22, .18, 1.48, 74, 'chestnut')
    dense_case(m, 9.32, .51, 1.18, .04, 1.98, 103)
    chest = upstairs.trunk(m, 7.23, 8.08, .96, -.14, 'pine')
    study.occasional_books(chest, -.13, .019, .545, 18, 5)
    cabinet = study.sideboard(m, 4.31, 6.07, 1.05, -.62, .74, 42)
    open_book(m, *cabinet.at(.233, .008, .785), .58, -.765, 'claret')
    frame = Frame(m, 7.86, 4.21, -.19)
    study.occasional_books(frame, .004, .012, .006, 34, 8)


def map_wall(m):
    f = Frame(m, 3.40, .384)
    f.box('挂板的老木背', 0, 0, 1.743, 1.62, .19, 1.21, 'oldwood')
    f.box('下宽上窄的海港街图纸', 0, .105, 1.733, 1.492, .028, 1.074, 'linen')
    f.box('图的左下水面', -.467, .126, 1.436, .549, .018, .416, 'sea')
    f.box('斜岸地带', -.196, .138, 1.61, .504, .018, .141, 'chalk', -.15)
    for a, b in (((-.64, 2.16), (.56, 1.312)), ((-.72, 1.86), (.56, 1.927)), ((.239, 2.22), (.37, 1.23)),
                 ((-.382, 2.147), (-.069, 1.436)), ((-.031, 2.192), (.03, 1.478))):
        f.beam('城市普通街网', (a[0], .142, a[1]), (b[0], .142, b[1]), .026, 'trim')
    for x, z, a in ((-.456, 1.909, -.16), (-.50, 2.04, -.14), (-.284, 2.07, .13), (.041, 1.798, .16),
                     (.18, 1.65, -.07), (.478, 1.51, .30), (.544, 1.75, -.14), (.47, 2.06, .16)):
        frame = Frame(m, f.x + x, f.y + .15)
        frame.box('只标结构的方屋块', 0, 0, z, .124, .016, .068, 'mortar', a)
    for a in (-.696, .697):
        for z in (1.272, 2.191):
            m.cyl('街图压钉', f.at(a, .138, z), .026, .031, 'bronze', n=8)


def office(m):
    bookeye.furnish(m, 'T5', 1)
    study.enrich(m, 'T5', 1)
    m.part = '虎眼 · 不具名的档案库和街图'
    map_wall(m)
    dense_case(m, 6.24, .48, 2.11, 0., .99, 41, 'oldwood', base=1.667)
    dense_case(m, 8.46, 1.35, 1.19, pi / 2, .84, 54, 'oldwood', base=1.667)
    dense_case(m, 1.92, 2.993, 1.57, pi, 1.62, 83, 'chestnut')
    dense_case(m, 7.98, 2.867, 1.23, pi, 1.38, 58, 'oldwood')
    case = upstairs.trunk(m, 5.56, 1.411, .71, -.27, 'oldwood')
    case.box('盖上的方皮文件匣', -.038, .0, .608, .648, .389, .12, 'claret')
    for shift in (-.20, .22):
        case.box('文件匣绑绳', shift, .032, .670, .031, .408, .016, 'rope')
    m.part = '虎眼 · 送信接待、等候与调查用具'
    inlet = study.sideboard(m, 7.03, 7.31, .97, .23, .85, 34)
    for i, x in enumerate((-.281, .023, .315)):
        inlet.box('开门收件木格', x, -.023, 1.011, .293, .30, .28, 'chestnut')
        paper(m, *inlet.at(x, .149, 1.158), -.17 + i * .23, True, 'linen')
    near = Frame(m, .58, 6.86, -.9)
    near.box('裹皮的调查工具箱', 0., .09, .20, .542, .457, .38, 'oldwood')
    near.box('盖上用铜钉固定的旧皮', 0, .085, .415, .589, .48, .065, 'olive')
    for i in range(6):
        upstairs.ring(near, '调查用绳索盘', (.046, .10, .45 + i * .017), ((1, 0, 0), (0, 1, 0)),
                      (.192 - i * .015, .135 - i * .012), .029, 'rope', 18)
    for i in range(7):
        y = -.29 + .092 * i
        near.beam('折挂的量距绳网', (-.26, y, .52), (-.30, y - .041, .066), .023, 'rope')
        near.beam('斜织网线', (-.30, -.321, .096 + i * .058), (-.26, .249, .135 + i * .056), .018, 'rope')


ROOMS = {('T6', 1): sales, ('T6', 2): reading, ('T6', 3): repairs, ('T5', 1): office}


def furnish(m, code, level):
    decorator = ROOMS.get((code, level))
    if decorator is None:
        return
    previous = m.part
    try:
        decorator(m)
    finally:
        m.part = previous
