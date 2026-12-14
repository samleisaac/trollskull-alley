"""书龙宝藏与虎眼侦探社的实体内装。尺寸及楼层各自以米为单位。"""
from math import cos, pi, sin
from random import Random


BOOK_COVERS = ('claret', 'olive', 'sea', 'chestnut', 'violet', 'paint', 'linen', 'adobe')


class Frame:
    """家具的局部平面，正面沿局部 y 正向。"""

    def __init__(self, m, x, y, angle=0, z=0):
        self.m, self.x, self.y, self.z, self.angle = m, x, y, z, angle
        self.c, self.s = cos(angle), sin(angle)

    def at(self, x, y, z=0):
        return self.x + x * self.c - y * self.s, self.y + x * self.s + y * self.c, self.z + z

    def box(self, name, x, y, z, w, d, h, mat, angle=0):
        self.m.box(name, self.at(x, y, z), (w, d, h), mat, self.angle + angle)

    def beam(self, name, p, q, w, mat):
        self.m.beam(name, self.at(*p), self.at(*q), w, mat)

    def slab(self, name, outline, low, high, mat):
        self.m.prism(name, [self.at(x, y)[:2] for x, y in outline], self.z + low, self.z + high, mat)


def ellipse(a, b, count=22):
    return [(a * cos(i * 2 * pi / count), b * sin(i * 2 * pi / count)) for i in range(count)]


def shelf(m, x, y, width, angle, height, seed, finish='chestnut'):
    rng = Random(seed)
    rack = Frame(m, x, y, angle)
    half = width / 2
    rack.box('高架后板', 0, -.197, height / 2, width, .092, height, 'oldwood')
    for u in (-half, half):
        rack.box('座地架柱', u, 0, height / 2, .115, .50, height, finish)
        rack.box('架柱嵌线', u, .256, height * .54, .032, .025, height * .81, 'trim')
        rack.box('柱脚', u, .015, .077, .162, .56, .154, 'timber')
    rack.box('楣下横档', 0, .055, height - .085, width + .225, .495, .164, finish)
    peak = height + .075
    rack.beam('挑出的架顶', (-half - .097, .24, peak - .15), (0, .254, peak), .11, 'trim')
    rack.beam('挑出的架顶', (0, .254, peak), (half + .097, .24, peak - .15), .11, 'trim')
    for row in range(4):
        z = .22 + row * (height - .54) / 4
        rack.box('装书木板', 0, .005, z, width, .49, .057, finish)
        rack.box('层板正边', 0, .25, z, width + .024, .050, .073, 'beamlight')
        u = -half + .118 + rng.uniform(0, .16)
        while u < half - .21:
            w = rng.uniform(.05, .133)
            next_u = u + w + rng.uniform(.009, .027)
            if rng.random() < .22:
                u = next_u + rng.uniform(.045, .15)
                continue
            upper = min(.389, (height - .54) / 4 - .06)
            top = rng.uniform(min(.22, upper * .77), upper)
            v = rng.uniform(.083, .143)
            cover = rng.choice(BOOK_COVERS)
            rack.box('皮封书脊', u + w / 2, v, z + .030 + top / 2, w, .183, top, cover, rng.uniform(-.12, .12))
            if rng.random() < .46:
                rack.box('书脊压线', u + w / 2, v + .094, z + .030 + top * .72, w * .81, .013, .015, 'trim')
            u = next_u
        if rng.random() < .60:
            for j in range(rng.randrange(2, 4)):
                rack.box('叠放的小画册', half - .22, .125, z + .055 + j * .045, .235 - j * .024, .225,
                         .044, rng.choice(BOOK_COVERS), -.12 + j * .10)


def round_table(m, x, y, radius, height=.77, finish='oak', base_radius=None):
    top = Frame(m, x, y)
    top.slab('桌面倒角', ellipse(radius, radius), height - .087, height - .055, 'timber')
    top.slab('手磨圆桌面', ellipse(radius - .01, radius - .01), height - .056, height, finish)
    m.cyl('圆桌车木柱', (x, y, (height - .1) / 2), .103, height - .116, 'timber', n=9)
    m.cyl('圆桌落地座', (x, y, .069), base_radius or radius * .43, .138, 'oldwood', n=10)
    m.cyl('圆桌柱圈', (x, y, .25), .139, .14, 'chestnut', n=10)


def work_table(m, x, y, width, depth, angle=0, finish='oak', height=.83, drawers=False):
    table = Frame(m, x, y, angle)
    a, b = width / 2, depth / 2
    clipped = [(-a, -b + .09), (-a + .10, -b), (a - .12, -b), (a, -b + .13),
               (a, b - .12), (a - .09, b), (-a + .10, b), (-a, b - .08)]
    table.slab('磨圆的桌沿', clipped, height - .115, height - .073, 'timber')
    table.slab('拼板桌面', clipped, height - .075, height, finish)
    for u in (-a + .13, a - .13):
        for v in (-b + .12, b - .12):
            table.beam('向外撑开的桌腿', (u * 1.065, v * 1.075, .018), (u, v, height - .072), .090, 'timber')
    for v in (-b + .13, b - .13):
        table.beam('席下长撑', (-a + .15, v, .23), (a - .15, v, .23), .07, 'chestnut')
    if drawers:
        for side in (-1, 1):
            table.box('桌侧抽屉', side * a * .65, -.081, height - .21, width * .22, depth * .80, .235, 'chestnut')
            table.box('抽屉铜手钮', side * a * .65, -depth * .43, height - .208, .108, .044, .035, 'bronze')
    return table


def seat(m, x, y, angle=0, colour='tealfabric', broad=False):
    chair = Frame(m, x, y, angle)
    a, b = (.326, .295) if broad else (.246, .237)
    feet = [(-a + .036, -b + .031), (a - .038, -b + .031), (a - .038, b - .042), (-a + .036, b - .042)]
    deck = .428
    for u, v in feet:
        chair.beam('椅足', (u * 1.13, v * 1.11, .005), (u, v, deck), .058, 'timber')
    chair.slab('椅座框', ellipse(a, b, 14), deck - .052, deck, 'chestnut')
    chair.slab('松绒坐垫', ellipse(a * .90, b * .91, 14), deck - .012, deck + .069, colour)
    for u in (-a + .04, a - .04):
        chair.beam('椅背立柱', (u, b - .046, deck - .035), (u, b + .072, .959), .058, 'timber')
        if broad:
            chair.beam('向内收的扶手', (u, -b + .039, .655), (u, b + .014, .696), .064, 'chestnut')
            chair.beam('扶手竖承', (u, -b + .050, deck), (u, -b + .039, .655), .047, 'timber')
    chair.beam('弓背椅上缘', (-a + .035, b + .066, .936), (0, b + .091, 1.04), .071, 'timber')
    chair.beam('弓背椅上缘', (0, b + .091, 1.04), (a - .035, b + .066, .936), .071, 'timber')
    for u in (-a * .47, 0, a * .47):
        chair.beam('靠背木条', (u, b + .014, .577), (u, b + .074, .943 + (.035 if u == 0 else 0)), .035, 'oak')


def open_book(m, x, y, z, scale=1, angle=0, cover='claret'):
    book = Frame(m, x, y, angle, z)
    a, b = .215 * scale, .164 * scale
    book.box('翻开书的皮封', 0, 0, .019 * scale, a * 2.13, b * 2.12, .038 * scale, cover)
    for side in (-1, 1):
        p = [(side * u, v, h) for u, v, h in ((.008 * scale, -b, .057 * scale), (a, -b, .081 * scale),
             (a, b, .071 * scale), (.008 * scale, b, .052 * scale))]
        vertices = [book.at(u, v, h + dz) for dz in (-.030 * scale, 0) for u, v, h in p]
        m.mesh('弯起的书页', vertices, [(0, 3, 2, 1), (4, 5, 6), (4, 6, 7), (0, 1, 5, 4),
               (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'ivory' if side == 1 else 'linen')
    book.beam('书的中缝', (0, -b * .95, .064 * scale), (0, b * .95, .061 * scale), .018 * scale, 'oldwood')
    return book


def paper(m, x, y, z, angle=0, folded=False, cover='linen'):
    s = Frame(m, x, y, angle, z)
    outline = [(-.14, -.10), (.135, -.10), (.138, .091), (-.113, .095), (-.145, .061)]
    s.slab('折角纸页', outline, .003, .017, cover)
    if folded:
        s.beam('封口折痕', (-.115, .075, .019), (.013, -.010, .019), .016, 'trim')
        s.beam('封口折痕', (.113, .074, .019), (.013, -.010, .019), .016, 'trim')
        m.cyl('合上的无字蜡封', s.at(.012, -.01, .025), .028, .021, 'claret', n=9)


def writing_set(m, x, y, z):
    m.cyl('墨瓶', (x, y, z + .049), .050, .098, 'sea', n=10)
    m.cyl('墨瓶唇', (x, y, z + .109), .033, .025, 'bronze', n=10)
    m.beam('鹅翎笔杆', (x + .012, y, z + .085), (x + .084, y - .11, z + .34), .015, 'oldwood')
    m.mesh('片形鹅翎', [(x + .038, y - .036, z + .184), (x + .126, y - .067, z + .293),
            (x + .084, y - .11, z + .34), (x + .034, y - .125, z + .235), (x + .074, y - .093, z + .246)],
           [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)], 'ivory')


def desk_lamp(m, x, y, z):
    m.cyl('油灯铜座', (x, y, z + .023), .101, .045, 'bronze', n=12)
    m.cyl('油箱', (x, y, z + .087), .065, .090, 'patina', n=12)
    m.cyl('暖亮罩', (x, y, z + .178), .054, .122, 'lamp', n=12)
    m.cyl('灯帽', (x, y, z + .244), .084, .025, 'iron', n=12)
    for ang in (0, 2 * pi / 3, 4 * pi / 3):
        u, v = .066 * cos(ang), .066 * sin(ang)
        m.beam('油灯支杆', (x + u, y + v, z + .106), (x + u, y + v, z + .235), .012, 'bronze')


def ladder(m, x, y, angle=0):
    guide = Frame(m, x, y, angle)
    for u in (-.205, .205):
        guide.beam('书梯通长侧梁', (u, .30, .032), (u, -.19, 2.31), .062, 'oak')
        guide.beam('黄铜书梯钩', (u, -.19, 2.31), (u, -.337, 2.37), .051, 'bronze')
    for z in (.26, .60, .94, 1.28, 1.62, 1.96):
        v = .30 - z * .215
        guide.box('各级梯踏', 0, v, z, .411, .111, .047, 'beamlight')
    guide.beam('架前滑轨', (-.72, -.323, 2.37), (.72, -.323, 2.37), .051, 'bronze')


def cookbook(m):
    x, y, z = 3.06, 6.72, .92
    round_table(m, x, y, .69, z, 'oldwood', .29)
    book = open_book(m, x, y, z, 1.94, .17, 'paint')
    # 汤锅和小厨子只在右手书页上留下凸起的图像。没有实际心智或活动机制。
    cx, cy, cz = book.at(.255, .044, .143)
    m.cyl('插图里的汤锅', (cx, cy, cz + .051), .103, .102, 'iron', n=12)
    m.cyl('汤锅铜口', (cx, cy, cz + .115), .109, .023, 'bronze', n=12)
    m.cyl('插图里的锅汤', (cx, cy, cz + .131), .088, .011, 'honey', n=12)
    for u in (-.112, .112):
        m.beam('锅耳', (cx + u * .75, cy, cz + .083), (cx + u * 1.32, cy, cz + .087), .023, 'bronze')
    for shift, height in ((-.038, .10), (.04, .127)):
        knots = [(.015 * sin(i * pi / 2), -.018 * (i % 2), .126 + i * height / 4) for i in range(5)]
        for a, b in zip(knots, knots[1:]):
            m.beam('菜谱刻出的蒸汽', (cx + shift + a[0], cy + a[1], cz + a[2]),
                   (cx + shift + b[0], cy + b[1], cz + b[2]), .010, 'chalk')
    dx, dy, dz = book.at(.209, -.151, .16)
    m.cyl('图中的小厨人布衣', (dx, dy, dz + .052), .042, .100, 'claret', n=8)
    m.cyl('图中的小厨人头部', (dx, dy, dz + .128), .029, .047, 'ochre', n=8)
    m.cyl('小帽檐', (dx, dy, dz + .155), .041, .012, 'ivory', n=8)
    m.cyl('小厨帽', (dx, dy, dz + .170), .030, .026, 'ivory', n=8)
    m.beam('插画里的厨勺', (dx + .032, dy + .015, dz + .082), (cx - .03, cy - .02, cz + .164), .013, 'timber')
    for j, width in enumerate((.25, .22, .29, .14)):
        book.beam('食谱短墨痕', (-.355, -.19 + j * .085, .148), (-.355 + width, -.19 + j * .085, .148),
                  .011, 'oldwood')
    desk_lamp(m, 2.63, 6.83, z)


def bookseller_counter(m):
    counter = Frame(m, 9.24, 6.35, -.09)
    silhouette = [(-1.14, -.44), (1.08, -.44), (1.35, -.17), (1.13, .48), (-.83, .48), (-1.14, .21)]
    counter.slab('书商折角柜身', silhouette, .035, 1.01, 'chestnut')
    counter.slab('浅色厚柜台边', [(.055 + x * 1.045, y * 1.12) for x, y in silhouette], .994, 1.103, 'oak')
    for xx, span in ((-.64, .53), (.02, .64), (.694, .54)):
        counter.box('立面框起的木格', xx, .477, .535, span, .056, .667, 'oldwood')
        counter.box('立面细框里的木芯', xx, .513, .536, span - .095, .022, .552, 'olive')
        counter.box('台下抽屉', xx, -.456, .82, span, .039, .19, 'timber')
        counter.box('台下抽屉拉手', xx, -.483, .82, .13, .033, .041, 'bronze')
    seat(m, 9.13, 7.20, -.22, 'olive', True)
    open_book(m, *counter.at(-.37, -.05, 1.104), .93, -.27, 'olive')
    writing_set(m, *counter.at(.21, .01, 1.105))
    desk_lamp(m, *counter.at(.79, .03, 1.105))
    paper(m, *counter.at(-.97, .07, 1.104), -.27, True, 'chalk')


def book_sales(m):
    m.part = '书龙 · 高架与书梯'
    for title in ((1.62, .57, 2.37, 0., 2.79, 116), (4.13, .60, 2.45, .022, 2.70, 127),
                  (6.61, .60, 2.34, -.032, 2.78, 134), (8.92, .66, 1.87, .10, 2.56, 149),
                  (.67, 2.17, 2.05, -1.54, 2.83, 171), (.85, 4.21, 1.76, -1.35, 2.57, 181)):
        shelf(m, *title)
    ladder(m, 4.58, 1.24)
    shelf(m, 8.11, 3.35, 1.48, -.27, 1.48, 13, 'olive')
    m.part = '书龙 · 样书与售卖柜台'
    cookbook(m)
    seat(m, 2.24, 6.12, 2.16, 'violet')
    pamphlets = work_table(m, 3.98, 3.30, 1.13, .67, -.14, 'chestnut', .78)
    open_book(m, *pamphlets.at(.161, .014, .781), 1.18, -.56, 'sea')
    paper(m, *pamphlets.at(-.272, .044, .781), .19)
    seat(m, 4.24, 3.99, -.14, 'olive')
    bookseller_counter(m)


def book_reading(m):
    m.part = '书龙 · 弧形书廊'
    for case in ((1.13, 1.68, 1.87, -1.0, 2.62, 60), (2.57, .76, 1.80, -.27, 2.73, 42),
                 (4.49, .56, 1.88, -.012, 2.79, 71), (6.45, .61, 1.87, .13, 2.75, 73),
                 (8.22, 1.05, 1.65, .44, 2.53, 75), (.69, 3.60, 1.52, -1.53, 2.56, 91)):
        shelf(m, *case, 'oldwood')
    ladder(m, 8.14, 1.69, .42)
    m.part = '书龙 · 阅览长桌与抄录台'
    reading = work_table(m, 5.63, 3.19, 2.64, 1.01, -.06, 'oldwood', .82)
    for xx, yy, heading, tone in ((5.02, 2.29, pi + .1, 'violet'), (6.15, 2.31, pi - .16, 'olive'),
                                  (5.18, 4.04, -.17, 'claret'), (6.40, 4.00, -.03, 'sea')):
        seat(m, xx, yy, heading, tone)
    desk_lamp(m, 5.71, 3.16, .824)
    open_book(m, *reading.at(-.65, -.12, .824), 1.03, -.09, 'sea')
    open_book(m, *reading.at(.60, .14, .824), .94, .24, 'claret')
    paper(m, *reading.at(-.179, .27, .824), -.13)
    paper(m, *reading.at(.96, -.23, .824), -.41, folded=True)
    copy = work_table(m, 8.64, 6.74, 2.11, .79, -.12, 'oak', .87, True)
    for x, y, direction in ((8.02, 7.48, -.18), (9.15, 7.48, -.05)):
        seat(m, x, y, direction, 'canvas')
    desk_lamp(m, *copy.at(.63, -.18, .873))
    writing_set(m, *copy.at(.12, -.15, .873))
    open_book(m, *copy.at(-.49, -.037, .873), 1.18, -.04, 'sea')
    paper(m, *copy.at(.57, .183, .873), .20)
    study = work_table(m, 2.16, 6.95, 1.24, .72, .29, 'chestnut', .79, True)
    seat(m, 2.05, 7.66, .35, 'olive', True)
    writing_set(m, *study.at(.341, .03, .792))
    paper(m, *study.at(-.158, .024, .792), -.23, False, 'chalk')
    desk_lamp(m, *study.at(-.43, -.224, .792))


def reception_partition(m):
    for left, right in ((.17, 5.78), (7.21, 8.81)):
        length = right - left
        center = (left + right) / 2
        m.box('隔开谈话的木板墙', (center, 3.33, 1.01), (length, .163, 2.02), 'oldwood')
        m.box('挡视线的上半墙', (center, 3.332, 1.568), (length - .10, .174, .816), 'sage')
        m.box('腰线压条', (center, 3.337, 1.116), (length, .239, .093), 'chestnut')
        m.box('木隔断上沿', (center, 3.334, 2.015), (length + .076, .247, .129), 'oldwood')
        for f in (0, .24, .49, .74, 1):
            u = left + length * f
            m.box('暗色分格条', (u, 3.426, .569), (.073, .049, 1.01), 'oak')
        for u in (left, right):
            m.box('隔断实木端柱', (u, 3.333, 1.05), (.17, .252, 2.101), 'timber')
    m.box('通往后室的高门楣', (6.495, 3.33, 2.18), (1.47, .272, .155), 'oldwood')
    for u in (5.86, 7.13):
        direction = 1 if u < 6.49 else -1
        m.beam('门楣托角', (u, 3.33, 2.096), (u + direction * .176, 3.33, 2.173), .081, 'trim')


def cabinet(m, x, y, w, angle, high=1.61):
    frame = Frame(m, x, y, angle)
    frame.box('留档木柜', 0, 0, high / 2, w, .46, high, 'oldwood')
    frame.box('档柜顶板', 0, 0, high, w + .15, .56, .094, 'chestnut')
    for y0 in (-.22, .22):
        frame.box('柜脚长板', 0, y0, .069, w + .036, .093, .137, 'timber')
    for i in range(4):
        z = .26 + i * (high - .20) / 4
        for fac in (-.25, .25):
            frame.box('不具名卷宗抽屉', w * fac, .242, z, w / 2 - .072, .067, (high - .33) / 4, 'chestnut')
            frame.box('凹扣铜牌', w * fac, .288, z + .021, .13, .035, .062, 'bronze')
            frame.box('扣下阴影', w * fac, .309, z + .01, .093, .011, .019, 'line')
    return frame


def detective(m):
    m.part = '虎眼 · 接待与候坐'
    reception = work_table(m, 2.25, 4.72, 2.31, .76, -.12, 'oldwood', .94, True)
    reception.box('接待台内收裙板', 0, .347, .64, 1.85, .084, .352, 'chestnut')
    desk_lamp(m, *reception.at(-.72, .027, .943))
    paper(m, *reception.at(.58, .03, .944), .31, True, 'linen')
    open_book(m, *reception.at(-.224, -.012, .943), .93, -.18, 'olive')
    writing_set(m, *reception.at(.14, -.134, .944))
    seat(m, 2.10, 3.91, pi + .06, 'olive', True)
    seat(m, 1.52, 6.12, .68, 'sage', True)
    seat(m, 2.83, 6.62, -.33, 'claret', True)
    round_table(m, 2.13, 6.84, .34, .58, 'oldwood')
    paper(m, 2.15, 6.82, .582, .71, True, 'chalk')
    low = cabinet(m, 7.94, 6.69, 1.35, pi / 2, 1.03)
    paper(m, *low.at(.08, .11, 1.053), .32, True)
    m.part = '虎眼 · 隔断与后办公室'
    reception_partition(m)
    study = work_table(m, 3.48, 1.74, 2.53, .94, -.09, 'oldwood', .87, True)
    seat(m, 3.56, .91, pi + .13, 'claret', True)
    seat(m, 4.24, 2.67, -.08, 'olive', True)
    writing_set(m, *study.at(.48, -.104, .875))
    open_book(m, *study.at(-.094, -.053, .875), 1.17, pi - .26, 'sea')
    desk_lamp(m, *study.at(-.82, -.171, .875))
    for i in range(3):
        paper(m, *study.at(.84 + i * .075, .122 - i * .04, .874 + i * .017), -.52 - i * .23, folded=True)
    for x, y, w, a, h in ((.59, 1.65, 1.94, -pi / 2, 1.92), (6.24, .48, 2.2, 0, 1.62),
                           (8.48, 1.35, 1.24, pi / 2, 1.62)):
        cabinet(m, x, y, w, a, h)


ROOMS = {('T6', 1): book_sales, ('T6', 2): book_reading, ('T5', 1): detective}


def furnish(m, code, level):
    decorate = ROOMS.get((code, level))
    if decorate is None:
        return
    previous = m.part
    try:
        decorate(m)
    finally:
        m.part = previous
