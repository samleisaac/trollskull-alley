"""书店与侦探社的使用痕迹。只提供家具和物件几何。"""
from math import cos, pi, sin
from random import Random

from bookeye import Frame, ellipse, open_book, paper
from upstairs import folio_stack, ring


def occasional_books(frame, x, y, z, seed, count):
    rng = Random(seed)
    for index in range(count):
        size = rng.uniform(.23, .43)
        angle = rng.uniform(-.37, .38)
        h = rng.uniform(.037, .083)
        shade = rng.choice(('oldwood', 'claret', 'sea', 'olive', 'violet', 'adobe', 'pine'))
        x += rng.uniform(-.059, .063)
        y += rng.uniform(-.032, .051)
        frame.box('搁下的旧书', x, y, z + h / 2, size, .77 * size, h, shade, angle)
        frame.box('露出的旧书页', x, y + size * .045, z + h / 2, size * .88, size * .742, h * .62, 'linen', angle)
        if index % 4 == 2:
            frame.box('书里夹着的布条', x - size * .24, y + size * .346, z + h * .83, .033, .144, .013, 'claret', angle)
        z += h * .99


def sideboard(m, x, y, width, angle, height, seed):
    f = Frame(m, x, y, angle)
    f.box('低柜背板', 0, -.267, height / 2, width, .089, height, 'oldwood')
    f.box('低柜盖板', 0, 0, height, width + .13, .654, .082, 'chestnut')
    f.box('低柜踢脚', 0, .00, .095, width + .08, .59, .17, 'timber')
    for u in (-width / 2, .14 * width, width / 2):
        f.box('低柜挡板', u, 0, height * .53, .078, .57, height * .93, 'chestnut')
    f.box('柜的单扇木门', .316 * width, .278, height * .55, width * .31, .059, height * .76, 'oak')
    f.box('收窄的木门芯', .316 * width, .314, height * .55, width * .23, .027, height * .62, 'olive')
    f.box('门扣', .22 * width, .339, height * .68, .073, .045, .058, 'bronze')
    for j, z in enumerate((.207, height * .53)):
        f.box('开格横板', -.184 * width, .0, z, .636 * width, .575, .063, 'oak')
        occasional_books(f, -.245 * width, .072, z + .035, seed + j, 3)
        occasional_books(f, .025 * width, -.033, z + .035, seed + 4 + j, 2)
    return f


def couch(m, x, y, angle, length, colour='pine', cushion='olive'):
    f = Frame(m, x, y, angle)
    # 厚扶手和略有弯度的靠背，外露木条保留受力部位。
    a = length / 2
    silhouette = [(-a, -.238), (-a + .19, -.34), (a - .21, -.34), (a, -.23),
                  (a - .022, .290), (a - .16, .377), (-a + .15, .342), (-a, .24)]
    f.slab('弯座架', silhouette, .218, .359, 'timber')
    pad = [(u * .947, v * .91 + .01) for u, v in silhouette]
    f.slab('按软的整条绿皮座垫', pad, .351, .482, colour)
    shape = [(-a + .05, -.321), (-a + .12, -.409), (-a + .41, -.49), (a - .37, -.486),
             (a - .105, -.409), (a - .054, -.317), (a - .25, -.237), (-a + .20, -.239)]
    f.slab('向后鼓的围椅衬背', shape, .38, .836, cushion)
    for u in (-a + .121, a - .12):
        f.beam('绿皮围椅木扶手', (u, -.362, .76), (u, .239, .652), .134, 'chestnut')
        f.beam('扶手前支', (u, .239, .30), (u, .239, .641), .077, 'timber')
        for v in (-.247, .233):
            f.beam('短弯椅脚', (u * 1.05, v * 1.18, .043), (u, v, .28), .084, 'timber')
    for i in range(1, 6):
        u = -a + length * i / 6
        f.m.cyl('靠背的布扣', f.at(u, -.212, .621 + .045 * (i % 2)), .025, .018, colour, n=9)
    return f


def reading_lamp(m, x, y, z, angle):
    f = Frame(m, x, y, angle, z)
    m.cyl('回读书灯 · 扁铜座', f.at(0, 0, .032), .158, .062, 'bronze', n=19)
    for u in (-.059, 0., .059):
        f.box('回读书灯 · 三条留字细槽', u, .038, .066, .019, .089, .009, 'line')
    joints = ((0, -.057, .052), (.014, -.092, .279), (.092, -.102, .394), (.211, -.068, .432))
    for p, q in zip(joints, joints[1:]):
        f.beam('可屈伸的黄铜读灯臂', p, q, .043, 'bronze')
    for p in joints[1:]:
        m.cyl('读灯臂小轴', f.at(*p), .034, .038, 'bronze', n=10)
    f.slab('承托白石的小罩', [(u + .22, v - .067) for u, v in ellipse(.113, .099, 12)], .405, .441, 'patina')
    m.cyl('可挪动的白石', f.at(.223, -.066, .383), .081, .059, 'chalk', n=12)


def armillary(m):
    f = Frame(m, 4.32, 6.50, .31)
    outline = ellipse(.312, .253, 8)
    f.slab('圆仪石脚盘', outline, .023, .140, 'mortar')
    f.slab('圆仪深木柱础', ellipse(.221, .191, 8), .141, .204, 'oldwood')
    f.slab('八棱圆仪支柱', ellipse(.112, .101, 8), .200, .781, 'chestnut')
    f.slab('环带底托', ellipse(.222, .194, 12), .76, .871, 'timber')
    center = (0, 0, 1.32)
    m.cyl('青铜环仪中心的深海色石', f.at(0, 0, 1.32), .105, .151, 'sea', n=16)
    for axes, r, color, depth in (
        (((1, 0, 0), (0, 0, 1)), .414, 'bronze', .036),
        (((.48, .877, 0), (0, 0, 1)), .368, 'patina', .033),
        (((1, 0, 0), (0, .83, .558)), .325, 'gold', .028),
        (((0, 1, 0), (.848, 0, .530)), .291, 'bronze', .027),
    ):
        ring(f, '相套的圆仪铜环', center, axes, (r, r), depth, color, 32)
    for sign in (-1, 1):
        f.beam('圆仪斜托爪', (sign * .09, .006, .857), (sign * .205, .014, 1.108), .073, 'bronze')
        f.beam('圆仪斜托爪', (sign * .205, .014, 1.108), (sign * .318, .015, 1.199), .052, 'patina')
    f.beam('倾斜的环轴', (-.112, -.295, 1.069), (.122, .224, 1.784), .047, 'iron')
    for angle in range(12):
        q = angle * pi / 6
        f.beam('只有短刻线的圆仪外环', (.397 * cos(q), -.021, 1.32 + .397 * sin(q)),
               (.435 * cos(q), -.021, 1.32 + .435 * sin(q)), .018, 'trim')


def sales(m):
    m.part = '书龙一楼 · 选书斗柜和待收书堆'
    west = sideboard(m, 1.25, 5.65, 1.49, -1.62, .82, 39)
    open_book(m, *west.at(-.43, -.027, .864), 1.17, -1.36, 'claret')
    occasional_books(west, .34, -.045, .863, 28, 4)
    east = sideboard(m, 11.22, 7.59, 1.68, pi / 2, 1.04, 47)
    paper(m, *east.at(-.33, .004, 1.085), pi / 2, folded=True)
    occasional_books(east, .46, -.036, 1.084, 15, 5)
    cart = Frame(m, 7.72, 7.84, -.19)
    cart.box('推车薄木面', 0, 0, .211, .686, .61, .134, 'crate')
    for u in (-.27, .27):
        cart.box('推车车轴撑', u, .139, .116, .12, .105, .183, 'iron')
        for v in (-.20, .21):
            ring(cart, '装书小车车轮', (u, v, .094), ((0, 1, 0), (0, 0, 1)),
                 (.082, .082), .027, 'iron', 12)
    cart.beam('推车短斜手杆', (-.304, -.25, .278), (-.304, -.43, .81), .066, 'timber')
    cart.beam('推车横手柄', (-.303, -.435, .81), (-.07, -.435, .81), .056, 'oldwood')
    occasional_books(cart, -.126, .012, .279, 22, 5)
    occasional_books(cart, .179, .027, .279, 72, 3)
    occasional_books(Frame(m, 2.64, 8.16, .17), 0, 0, .004, 78, 5)


def reading(m):
    m.part = '书龙二楼 · 圆仪与有靠背的阅览角'
    perch = couch(m, .91, 5.94, -1.53, 1.37, 'claret', 'sea')
    occasional_books(perch, -.292, -.013, .482, 76, 2)
    small = Frame(m, 1.91, 5.83, .17)
    small.slab('读灯圆几边', ellipse(.28, .271, 18), .591, .658, 'oldwood')
    m.cyl('读灯几柱', small.at(0, 0, .313), .077, .609, 'oak', n=10)
    m.cyl('读灯几底座', small.at(0, 0, .063), .204, .126, 'timber', n=12)
    reading_lamp(m, *small.at(.02, -.062, .660), .48)
    occasional_books(small, -.09, .12, .659, 29, 2)
    armillary(m)
    folios = sideboard(m, 11.21, 7.43, 1.76, pi / 2, .76, 23)
    occasional_books(folios, -.30, -.05, .804, 92, 4)
    occasional_books(folios, .50, .034, .804, 16, 3)
    stamps = Frame(m, 8.62, 6.74, -.12)
    stamps.box('压平散纸的灰石镇', -.49, -.29, .91, .132, .081, .061, 'mortar', .23)


def dryer(m):
    f = Frame(m, 8.62, 7.39, .14)
    for u in (-1.04, 1.04):
        for v in (-.254, .254):
            f.beam('晾纸架支柱', (u, v, .035), (u, v * .91, 2.064), .093, 'chestnut')
        f.beam('押脚撑', (u, -.348, .139), (u, .354, .139), .112, 'oak')
    f.box('整帖晾平的下托', 0, 0, .425, 2.115, .58, .087, 'oak')
    for v in (-.242, .236):
        for z in (1.06, 1.56, 2.009):
            f.beam('夹页长边木档', (-1.04, v, z), (1.04, v, z), .065, 'timber')
    for u, v, z, length, turn in ((-.78, .16, 1.99, .31, .09), (-.23, .19, 1.99, .40, -.16),
                                 (.43, .185, 1.99, .42, .103), (.81, .16, 1.99, .29, -.12),
                                 (-.54, -.21, 1.53, .45, .07), (.30, -.20, 1.53, .31, -.10),
                                 (.68, .195, 1.02, .41, .038)):
        wav = f.at(u, v, z)
        sheet = Frame(m, wav[0], wav[1], f.angle + turn, z)
        front = [(-.14, .027, 0), (.116, .027, .014), (.133, .067, -length + .019),
                 (.076, .115, -length), (-.142, .080, -length * .941)]
        verts = [sheet.at(a, b + depth, c) for depth in (0., -.012) for a, b, c in front]
        faces = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (5, 9, 6), (6, 9, 7), (7, 9, 8)]
        faces.extend((i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5))
        m.mesh('夹住的无字旧纸页', verts, faces, 'linen' if u > 0 else 'ivory')
        for off in (-.073, .071):
            sheet.box('小木夹', off, .029, -.005, .032, .12, .053, 'oak')
    folio_stack(f, .52, .046, .472, (.61, .51, .43), ('linen', 'sea'))


def repairs(m):
    m.part = '书龙三楼 · 补页晾架与私用小物'
    dryer(m)
    counter = sideboard(m, 11.22, 7.39, 1.31, pi / 2, .73, 83)
    occasional_books(counter, -.23, -.031, .775, 44, 4)
    sett = couch(m, 2.29, 8.19, -.035, 1.10, 'sage', 'olive')
    occasional_books(sett, -.18, .03, .484, 64, 2)
    shavings = Frame(m, 7.39, 3.88, .203)
    shavings.slab('修纸边角小竹篮', ellipse(.279, .24, 12), .015, .255, 'rope')
    shavings.slab('竹篮口内的边角料', ellipse(.227, .193, 12), .255, .267, 'linen')
    paper(m, *shavings.at(-.033, .035, .268), .37)


def stove(m):
    f = Frame(m, .49, 4.55, -pi / 2)
    boundary = [(-.43, -.35), (.43, -.35), (.43, .391), (.348, .497), (-.348, .497), (-.43, .391)]
    f.slab('暖炉下的灰石隔火板', boundary, .014, .079, 'greyblock')
    for a, b in ((-.20, -.17), (.20, -.17), (.20, .17), (-.20, .17)):
        f.beam('暖炉铸铁弯脚', (a * 1.11, b * 1.17, .086), (a, b, .26), .072, 'iron')
    f.slab('暖炉铸体', ellipse(.328, .297, 14), .216, .766, 'iron')
    f.slab('暖炉炉帽', ellipse(.352, .326, 14), .755, .833, 'oldwood')
    f.box('铸铁小拱炉盖', 0., .283, .459, .416, .105, .342, 'iron')
    f.box('低火门内衬的暗片', 0., .341, .483, .305, .033, .194, 'clay')
    for u in (-.106, 0, .106):
        f.box('隔火铜条', u, .360, .482, .029, .027, .208, 'bronze')
    f.box('拉出的炉灰盒', .024, .322, .278, .31, .097, .075, 'iron')
    f.box('火门的铜把', .181, .367, .492, .102, .053, .049, 'patina')
    m.cyl('收烟铁直管', f.at(0, -.144, 1.572), .083, 1.48, 'iron', n=14)
    f.beam('横烟道短管', (0, -.144, 2.316), (0, -.485, 2.316), .163, 'iron')
    f.box('墙上火漆色接口', 0, -.447, 2.317, .259, .082, .245, 'oldbrick')


def track_case(m, x, y, z):
    f = Frame(m, x, y, -.13, z)
    f.box('足迹拓匣 · 浅木匣', 0, 0, .033, .494, .383, .066, 'oak')
    f.box('灰绒内垫', 0, .008, .072, .406, .303, .020, 'smoke')
    for u in (-.237, .237):
        f.box('拓匣窄侧壁', u, 0, .069, .038, .385, .102, 'timber')
    for v in (-.173, .173):
        f.box('拓匣正背缘', 0, v, .069, .448, .039, .101, 'timber')
    f.box('夹起来的第一片薄石', -.119, -.019, .089, .156, .206, .024, 'mortar', -.13)
    f.box('第二片薄石', .112, .034, .087, .164, .211, .024, 'greyblock', .076)
    f.beam('匣盖的铜合页', (-.17, -.177, .116), (.17, -.177, .116), .043, 'bronze')


def investigator(m):
    m.part = '虎眼 · 等候围坐、暖炉与文书'
    couch(m, 8.12, 4.60, pi / 2, 1.51, 'pine', 'olive')
    stove(m)
    mail = sideboard(m, 1.94, .56, 1.60, -.01, 1.12, 41)
    for u in (-.62, -.23, .19, .605):
        mail.box('浅匣竖挡板', u, .022, 1.32, .043, .486, .384, 'oldwood')
    mail.box('待核信的窄格顶板', -.014, .021, 1.51, 1.265, .503, .049, 'chestnut')
    for i, x in enumerate((-.434, -.04, .39)):
        paper(m, *mail.at(x, .102, 1.164), -.16 + i * .17, True, 'chalk')
    paper(m, 2.45, 4.94, .942, .32, True, 'linen')
    track_case(m, 2.63, 1.82, .871)
    p = Frame(m, 4.19, 1.43, -.25, .874)
    p.slab('烟斗搁置的灰陶碟', ellipse(.152, .118, 15), 0, .028, 'greyblock')
    m.cyl('细烟斗斗身', p.at(-.071, -.014, .067), .055, .082, 'chestnut', n=12)
    m.cyl('发黑的烟斗口', p.at(-.071, -.014, .109), .046, .016, 'ash', n=12)
    arc = ((-.037, -.016, .052), (.055, -.018, .046), (.143, .007, .057), (.212, .055, .083))
    for a, b in zip(arc, arc[1:]):
        p.beam('细烟斗弯茎', a, b, .027, 'oldwood')


ROOMS = {('T6', 1): sales, ('T6', 2): reading, ('T6', 3): repairs, ('T5', 1): investigator}


def enrich(m, code, level):
    previous = m.part
    try:
        if (code, level) in ROOMS:
            ROOMS[(code, level)](m)
    finally:
        m.part = previous
