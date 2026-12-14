"""上层私宅与工间。灯点是家具局部米制坐标，场景照明由外层布置。"""
from math import cos, pi, sin
from random import Random

from bookeye import Frame, desk_lamp, ellipse, open_book


LAMP_POINTS = {
    ('T6', 3): ((6.42, 2.75, 1.11), (2.35, 2.09, .86)),
    ('T4', 2): ((3.92, 8.44, 1.03), (2.22, 2.79, .88)),
    ('A2', 2): ((7.30, 2.20, 1.14), (1.38, 7.49, .71)),
}


def weave(frame, name, width, length, steps, surface, color):
    rows, columns = steps
    vertices = []
    for row in range(rows + 1):
        v = row * length / rows - length / 2
        for col in range(columns + 1):
            u = col * width / columns - width / 2
            x, y, h = surface(u, v)
            vertices.append(frame.at(x, y, h))
    faces = []
    for row in range(rows):
        for col in range(columns):
            a = row * (columns + 1) + col
            b = a + columns + 1
            faces.extend(((a, a + 1, b + 1), (a, b + 1, b)))
    count = len(vertices)
    shell = faces + [tuple(i + count for i in reversed(face)) for face in faces]
    rim = list(range(columns))
    rim.extend(row * (columns + 1) + columns for row in range(rows))
    rim.extend(rows * (columns + 1) + col for col in range(columns, 0, -1))
    rim.extend(row * (columns + 1) for row in range(rows, 0, -1))
    for a, b in zip(rim, rim[1:] + rim[:1]):
        shell.append((a, b, b + count, a + count))
    frame.m.mesh(name, vertices + [(x, y, z - .012) for x, y, z in vertices], shell, color)


def ring(frame, name, position, axes, radii, wire, color, count=24):
    pts = []
    for i in range(count):
        u = radii[0] * cos(i * 2 * pi / count)
        v = radii[1] * sin(i * 2 * pi / count)
        pts.append(tuple(origin + a * u + b * v for origin, a, b in zip(position, *axes)))
    for p, q in zip(pts, pts[1:] + pts[:1]):
        frame.beam(name, p, q, wire, color)


def folding_screen(m, path, height, tint, canvas):
    for first, second in zip(path, path[1:]):
        ax, ay = first
        bx, by = second
        m.beam('折屏下横木', (ax, ay, .23), (bx, by, .23), .058, tint)
        m.beam('折屏上横木', (ax, ay, height), (bx, by, height), .069, tint)
        corners = [(ax, ay, .27), (bx, by, .27), (bx, by, height - .027), (ax, ay, height - .027)]
        thick = corners + [(x + .018, y + .008, z) for x, y, z in corners]
        m.mesh('拉紧的折屏布面', thick, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2),
                                       (2, 6, 7, 3), (3, 7, 4, 0)], canvas)
        for t in (.07, .93):
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            m.beam('屏布压边', (px, py, .31), (px, py, height - .07), .028, 'trim')
    for x, y in path:
        m.beam('屏立柱', (x, y, .07), (x, y, height + .041), .083, tint)
        m.cyl('屏木端', (x, y, height + .058), .044, .061, 'bronze', n=8)


def trunk(m, x, y, w, angle, tone='chestnut'):
    f = Frame(m, x, y, angle)
    f.box('木衣箱箱体', 0, 0, .223, w, .47, .402, tone)
    f.box('木衣箱拱盖下缘', 0, 0, .451, w + .041, .498, .073, 'oak')
    f.box('木衣箱圆拱盖', 0, 0, .504, w - .032, .393, .061, tone)
    for offset in (-w * .29, w * .29):
        f.box('粗铁包边', offset, .242, .261, .071, .027, .411, 'iron')
        f.box('箱盖铁箍', offset, 0, .514, .081, .44, .041, 'iron')
    f.box('旧锁扣', .019, .255, .434, .111, .05, .13, 'bronze')
    return f


def folio_stack(frame, x, y, z, widths, mat):
    for j, width in enumerate(widths):
        centre = x + .027 * (j % 3) - .021, y + .018 * j
        frame.box('旧帖压板或轻皮封', *centre, z + .033, width, .36, .065, mat[j % len(mat)], .06 * j)
        frame.box('露出的帖口', centre[0], centre[1] + .156, z + .034, width * .94, .066, .039, 'linen', .06 * j)
        z += .071


def bookrest(m):
    m.part = '书龙三楼 · 修书钳、藏本与浆台'
    f = Frame(m, 6.69, 2.28, -.12)
    outline = [(-1.41, -.55), (1.24, -.55), (1.38, -.34), (1.32, .44), (.75, .59), (-1.35, .53)]
    f.slab('书修长工作板', outline, .801, .933, 'oak')
    for x in (-1.13, 1.08):
        f.box('工作板承架', x, 0, .434, .157, .839, .811, 'oldwood')
        f.box('承架下脚', x, 0, .091, .212, 1.025, .134, 'timber')
    f.beam('工作台脚踏撑', (-1.14, .326, .205), (1.09, .326, .205), .11, 'chestnut')
    f.box('做旧的皮工垫', .10, .216, .937, .76, .51, .017, 'claret', .13)
    folio_stack(f, .821, -.31, .937, (.62, .54, .50), ('olive', 'chestnut', 'sea'))
    open_book(m, *f.at(.105, .211, .949), 1.18, -.14, 'sea')
    p = Frame(m, *f.at(-.853, -.055)[:2], -.12)
    p.box('压书夹板底', 0, 0, .977, .631, .47, .079, 'chestnut')
    p.box('螺杆压下的书帖', 0, .017, 1.057, .469, .363, .100, 'linen')
    p.box('夹书机上夹板', 0, 0, 1.135, .599, .44, .076, 'oak')
    for u in (-.269, .269):
        p.box('两侧立柱', u, -.017, 1.298, .072, .076, .614, 'oldwood')
    p.box('夹书机顶轭', 0, -.017, 1.576, .669, .122, .11, 'timber')
    m.cyl('压书铁螺柱', p.at(0, -.017, 1.455), .036, .582, 'iron', n=14)
    for j in range(7):
        m.cyl('螺杆螺纹', p.at(0, -.017, 1.261 + j * .046), .053, .017, 'iron', n=10)
    p.beam('压书旋柄', (-.226, -.046, 1.761), (.22, .012, 1.761), .044, 'bronze')
    for u in (-.228, .223):
        m.cyl('手柄端头', p.at(u, -.017, 1.760), .047, .056, 'oak', n=8)
    m.cyl('盛浆铜小盂', f.at(1.08, .257, .969), .094, .077, 'patina', n=14)
    m.cyl('盂里的米浆', f.at(1.08, .257, 1.008), .078, .010, 'ivory', n=14)
    f.beam('涂浆骨刷柄', (1.16, .22, 1.03), (.944, .17, 1.087), .024, 'beamlight')
    f.box('浆刷刷头', 1.158, .214, 1.032, .075, .040, .027, 'rope', -.24)
    desk_lamp(m, 6.42, 2.75, .933)
    crate = Frame(m, 7.39, .6)
    for z in (.30, .93, 1.59):
        crate.box('藏本分层托板', 0, 0, z, 2.73, .54, .082, 'oak')
        for n in range(4):
            folio_stack(crate, -1.0 + .655 * n, .028, z + .04, (.51, .47, .41 - n * .016),
                        ('olive', 'oldwood', 'sea', 'linen'))
    for u in (-1.35, 1.34):
        crate.box('藏本架侧板', u, 0, .88, .092, .57, 1.76, 'timber')
    crate.box('藏本架顶木', 0, 0, 1.784, 2.82, .59, .087, 'oldwood')
    stool = Frame(m, 5.54, 3.64, .22)
    stool.slab('三足矮凳的旧皮座', ellipse(.292, .234, 20), .419, .519, 'claret')
    for i in range(3):
        ang = i * 2 * pi / 3
        stool.beam('凳腿', (.236 * cos(ang), .204 * sin(ang), .027),
                   (.170 * cos(ang), .15 * sin(ang), .438), .072, 'chestnut')


def book_home(m):
    m.part = '书龙三楼 · 私人睡榻'
    f = Frame(m, 1.47, 2.53, -.016)
    f.box('深色弯头床架', 0, 0, .235, 1.40, 2.42, .217, 'oldwood')
    f.box('床面与床单', 0, 0, .433, 1.32, 2.31, .213, 'linen')
    f.box('衣折做枕', .08, -.821, .605, .799, .42, .15, 'canvas', .097)
    for i in (-1, 1):
        f.beam('床头端柱', (.695 * i, -1.18, .11), (.68 * i, -1.18, 1.256), .107, 'chestnut')
        f.beam('床尾角柱', (.695 * i, 1.15, .03), (.695 * i, 1.15, .632), .098, 'timber')
        f.beam('弯床头板顶', (.68 * i, -1.17, 1.174), (0, -1.188, 1.385), .091, 'oak')
    f.box('床头深木面', 0, -1.161, .852, 1.31, .106, .661, 'chestnut')
    blanket = Frame(m, 1.47, 2.84, .033)
    def quilt(u, v):
        fall = max((abs(u) - .61) / .147, 0.)
        return u, v + .055 * cos(u * 8), .57 - fall * .254 + .018 * cos(u * 16 + 1.67 * v)
    weave(blanket, '靛色缝格床毯', 1.51, 1.72, (11, 16), quilt, 'sea')
    for side in (-1, 1):
        across = [.70 * j / 6 for j in range(-6, 7)]
        for a, b in zip(across, across[1:]):
            ax, ay, az = quilt(a, side * .815)
            bx, by, bz = quilt(b, side * .815)
            blanket.beam('床毯织边', (ax, ay, az + .013), (bx, by, bz + .01), .014, 'trim')
    trunk(m, 1.38, 4.13, 1.10, .027, 'oldwood')
    side = trunk(m, 2.23, 2.16, .46, -.11, 'chestnut')
    folio_stack(side, .044, -.016, .547, (.31, .25), ('olive', 'canvas'))
    desk_lamp(m, 2.35, 2.09, .686)
    folding_screen(m, [(3.09, 1.19), (3.47, 2.17), (3.19, 2.97), (3.45, 3.74)],
                   1.65, 'oldwood', 'linen')
    m.part = '书龙三楼 · 梳洗与私存书匣'
    stand = Frame(m, 1.15, 6.88, -.113)
    stand.slab('洗漱台八角木板', ellipse(.57, .39, 8), .669, .759, 'chestnut')
    for u in (-.355, .355):
        stand.beam('梳洗凳两边斜木', (u, -.18, .035), (u, .178, .687), .102, 'timber')
        stand.beam('梳洗凳两边斜木', (u, .18, .035), (u, -.178, .687), .10, 'timber')
    m.cyl('私用旧铜盥盆外缘', stand.at(-.068, -.035, .799), .279, .082, 'patina', n=22)
    m.cyl('盥盆水面', stand.at(-.068, -.035, .848), .234, .017, 'water', n=22)
    for z, radius, height in ((.897, .095, .27), (1.05, .053, .089), (1.104, .063, .032)):
        m.cyl('釉陶水罐', stand.at(.29, -.16, z), radius, height, 'tilepot', n=12)
    trunk(m, 3.81, 7.23, 1.21, -.11, 'oldwood')


def herb_bundle(frame, x, y, z, seed):
    rng = Random(seed)
    frame.m.cyl('悬干草药绳结', frame.at(x, y, z - .085), .045, .057, 'rope', n=8)
    frame.beam('草药悬绳', (x, y, z), (x, y, z - .105), .022, 'rope')
    for j in range(8):
        a = j * 2.4 + rng.uniform(-.7, .7)
        reach = rng.uniform(.086, .197)
        xx, yy, low = x + reach * cos(a), y + reach * sin(a), z - rng.uniform(.376, .57)
        frame.beam('倒挂茎', (x, y, z - .10), (xx, yy, low), .015, 'bark')
        for i in range(2):
            zz = low + (.072 + .097 * i)
            color = ('leafb', 'olive', 'sage', 'gold', 'leafa')[(i + j + seed) % 5]
            sign = 1 if i else -1
            wx, wy = xx + .083 * cos(a) * sign, yy + .091 * sin(a) * sign
            points = [frame.at(*p) for p in ((xx, yy, zz + .035), (wx, wy, zz),
                       (xx + .033, yy + .027, zz - .079), (wx - .024, wy - .02, zz - .019))]
            frame.m.mesh('卷曲的干叶', points, [(0, 1, 3), (0, 3, 2), (0, 2, 1), (1, 2, 3)], color)


def tea_pot(frame, x, y, z, shape, color):
    r = shape * .133
    m = frame.m
    for h, radius, depth in ((.044, .78, .086), (.107, 1., .082), (.154, .91, .028),
                             (.176, .62, .027), (.201, .15, .033)):
        m.cyl('两壶茶 · 壶身与盖', frame.at(x, y, z + h * shape), r * radius, depth * shape, color, n=16)
    frame.beam('翘壶嘴', (x + r * .66, y, z + .101 * shape), (x + r * 1.55, y - .033,
               z + .188 * shape), .061 * shape, color)
    ring(frame, '壶弯把', (x - r * .84, y, z + .114 * shape), ((1, 0, 0), (0, 0, 1)),
         (r * .62, r * .56), .026 * shape, color, 12)


def tea_room(m):
    m.part = '花冠二楼 · 木架晾茶与编篾浅盘'
    drying = Frame(m, 6.62, 2.51, -.13)
    for x in (-1.42, 1.42):
        for y in (-.48, .48):
            drying.beam('晾草架四脚', (x, y, .04), (x, y * .83, 2.546), .115, 'oak')
        drying.beam('晾草架脚撑', (x, -.64, .11), (x, .64, .11), .13, 'oldwood')
        drying.beam('横撑', (x, -.46, 2.481), (x, .46, 2.481), .091, 'chestnut')
    for y in (-.335, .330):
        drying.beam('系绳竹木横杆', (-1.42, y, 2.444), (1.42, y, 2.444), .065, 'beamlight')
    for index, off in enumerate((-1.13, -.77, -.38, .02, .36, .73, 1.11)):
        herb_bundle(drying, off, .330, 2.458, index)
        if index % 3 != 1:
            herb_bundle(drying, off + .05, -.335, 2.454, index + 8)
    drying.box('底层放编盘的架', 0, 0, .642, 2.71, .87, .115, 'oak')
    for i, (x, y) in enumerate(((-.91, .015), (-.239, -.039), (.487, .007), (1.083, .032))):
        drying.m.cyl('晒叶浅编盘', drying.at(x, y, .73), .29, .066, 'rope', n=18)
        drying.m.cyl('铺开的茶叶', drying.at(x, y, .772), .248, .021, ('leafb', 'honey', 'sage', 'leafa')[i], n=15)
        for j in range(-3, 4):
            dx = j * .064
            length = .211 - abs(dx) * .50
            drying.beam('编盘横篾', (x + dx, y - length, .785), (x + dx, y + length, .785), .012, 'rope')
    m.part = '花冠二楼 · 两壶试茶'
    f = Frame(m, 2.99, 8.19, .22)
    work_top = [(-1.64, -.48), (1.252, -.58), (1.64, -.35), (1.59, .41),
                (.82, .52), (-1.27, .55), (-1.64, .39)]
    f.slab('作茶台的旧厚板', work_top, .743, .847, 'oak')
    for u in (-1.32, 1.33):
        f.box('揉茶高台承砖', u, 0, .39, .38, .82, .777, 'oldbrick')
        f.box('灰石台脚伸檐', u, 0, .142, .43, .88, .092, 'block')
    f.box('作茶台中隔板', .02, -.044, .347, 2.62, .61, .069, 'oldwood')
    tea_pot(f, .25, .029, .848, 1.25, 'tilepot')
    tea_pot(f, .73, -.10, .848, .92, 'glassgreen')
    for x, stain in ((.29, 'honey'), (.70, 'olive')):
        m.cyl('分尝的小碟', f.at(x, .34, .866), .109, .036, 'linen', n=16)
        m.cyl('两道浸泡茶色', f.at(x, .34, .890), .072, .013, stain, n=16)
    m.cyl('捣茶玄武钵外缘', f.at(-.92, -.06, .964), .196, .227, 'greyblock', n=18)
    m.cyl('研钵里的干绿碎叶', f.at(-.92, -.06, 1.079), .149, .01, 'olive', n=15)
    f.beam('捣茶棒', (-1.045, -.018, 1.077), (-.841, -.153, 1.312), .071, 'stone')
    desk_lamp(m, 3.92, 8.44, .847)
    for i, (x, y) in enumerate(((1.02, 9.80), (1.56, 9.78), (2.11, 9.85))):
        h = .45 + .12 * (i % 2)
        m.cyl('带软木塞的窄茶罐', (x, y, h / 2), .214, h, ('tilepot', 'clay', 'patina')[i], n=16)
        m.cyl('茶罐木盖', (x, y, h + .027), .187, .052, 'beamlight', n=12)
    m.part = '花冠二楼 · 避开茶火的私榻'
    home = Frame(m, 1.55, 2.20, .23)
    home.slab('柳条窄日榻', ellipse(.671, 1.103, 20), .281, .415, 'beamlight')
    home.slab('软铺', ellipse(.64, 1.053, 20), .397, .531, 'creamblock')
    for u in (-.368, .368):
        for v in (-.58, .62):
            home.beam('矮卧榻腿', (u * 1.15, v * 1.06, .046), (u, v, .33), .082, 'timber')
    home.box('日榻卷枕', .04, -.647, .569, .854, .312, .143, 'sage', -.065)
    weave(Frame(m, 1.48, 2.54, .23), '日榻的手织绿毯', 1.11, 1.35, (8, 12),
          lambda u, v: (u, v, .551 + .016 * cos(u * 16 - v * 3) - .07 * max(v - .48, 0) * 7), 'olive')
    trunk(m, 1.13, 3.68, .79, .18, 'pine')
    home.m.cyl('日榻旁的茶几面', (2.22, 2.79, .649), .263, .109, 'oak', n=12)
    home.m.cyl('日榻旁的茶几柱', (2.22, 2.79, .309), .084, .618, 'oldwood', n=8)
    desk_lamp(m, 2.22, 2.79, .704)
    folding_screen(m, [(2.72, 1.04), (3.21, 2.03), (2.93, 2.89), (3.31, 3.75)], 1.58, 'pine', 'canvas')


def closed_scissors(f, x, y, z):
    for sign in (-1, 1):
        ring(f, '裁布剪环', (x - .16, y + .072 * sign, z), ((1, 0, 0), (0, 1, 0)), (.102, .054),
             .026, 'iron', 14)
        profile = [(x - .068, y + .063 * sign), (x + .265, y + .10 * sign),
                   (x + .31, y + .092 * sign), (x + .066, y - .008 * sign)]
        f.slab('剪刀钢翅', profile, z - .011, z + .02, 'steel')
    f.m.cyl('剪刀铆柱', f.at(x + .052, y, z + .026), .035, .018, 'bronze', n=10)


def roll(m, frame, x, y, z, width, radius, tone):
    points = [frame.at(x + side * width / 2, y + radius * cos(i * 2 * pi / 16), z + radius * sin(i * 2 * pi / 16))
              for side in (-1, 1) for i in range(16)]
    faces = [tuple(reversed(range(16))), tuple(range(16, 32))]
    faces.extend((j, (j + 1) % 16, (j + 1) % 16 + 16, j + 16) for j in range(16))
    m.mesh('布匹卷', points, faces, tone)
    for side in (-1, 1):
        frame.beam('浅色布卷芯', (x + side * width / 2, y, z),
                   (x + side * (width / 2 + .042), y, z), radius * .63, 'canvas')


def dress_form(m):
    f = Frame(m, 8.72, 7.90, -.52)
    for ang in (pi / 2, pi * 7 / 6, pi * 11 / 6):
        f.beam('衣架三爪', (0, 0, .134), (.35 * cos(ang), .31 * sin(ang), .051), .092, 'oldwood')
    m.cyl('量裁人台木柱', f.at(0, 0, .56), .091, 1.025, 'oak', n=10)
    sections = ((1.075, .244, .157), (1.16, .299, .194), (1.28, .204, .146), (1.40, .195, .148),
                (1.56, .319, .18), (1.71, .350, .152), (1.79, .263, .121), (1.854, .086, .076))
    points = [f.at(a * cos(i * pi / 8), b * sin(i * pi / 8), z) for z, a, b in sections for i in range(16)]
    faces = [tuple(reversed(range(16))), tuple(range(112, 128))]
    for row in range(7):
        offset = row * 16
        faces.extend((offset + i, offset + (i + 1) % 16, offset + (i + 1) % 16 + 16, offset + i + 16) for i in range(16))
    m.mesh('没有头手的软布人台', points, faces, 'canvas')
    m.cyl('人台顶的雕木柄', f.at(0, 0, 1.893), .077, .08, 'oldwood', n=10)
    ring(f, '人台腰上临时别住的试带', (0, 0, 1.32), ((1, 0, 0), (0, 1, 0)), (.214, .159), .027, 'sea', 20)


def embroidery(m):
    f = Frame(m, 2.48, 7.53, .33)
    for u in (-.247, .247):
        f.beam('绣架插地腿', (u, .28, .053), (u, -.036, .948), .067, 'timber')
        f.beam('绣架副支条', (u, -.36, .048), (u, .031, .71), .062, 'chestnut')
    f.beam('绣架下撑', (-.25, .172, .305), (.25, .172, .305), .070, 'oak')
    points = [f.at(*p) for p in ((-.395, -.276, 1.072), (.395, -.276, 1.072), (.395, .258, .812), (-.395, .258, .812))]
    m.mesh('框里拉紧的红绢', points + [(x, y, z - .016) for x, y, z in points],
           [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'claret')
    for p, q in zip(points, points[1:] + points[:1]):
        m.beam('绣框四边', p, q, .045, 'oak')
    f.beam('还没绣完的金叶茎', (-.209, .136, .882), (.13, -.16, 1.031), .013, 'gold')
    for i in (-1, 1):
        for j in range(4):
            u, v = -.16 + .089 * j, .112 - .069 * j
            f.beam('两股绣成的细叶', (u, v, .951 - v * .486),
                   (u - .038 * i, v + .083 * i, .951 - (v + .083 * i) * .486), .016, 'gold')
    seat = Frame(m, 2.87, 8.46, -.027)
    seat.slab('绣工宽木凳', ellipse(.345, .225, 14), .429, .528, 'pine')
    for u in (-.217, .218):
        for v in (-.142, .138):
            seat.beam('榫接开脚', (u * 1.17, v * 1.15, .033), (u, v, .451), .067, 'oldwood')
    m.cyl('绣架旁小针篮', (1.77, 7.80, .540), .237, .24, 'rope', n=16)
    m.cyl('篮底攒布', (1.77, 7.80, .648), .204, .025, 'violet', n=14)
    for i, color in enumerate(('redfabric', 'sea', 'gold')):
        m.cyl('篮内丝线团', (1.7 + i * .068, 7.78 + i * .023, .692), .045, .078, color, n=14)
    pedestal = Frame(m, 1.77, 7.80)
    pedestal.box('置针篮的低杉木箱', 0, 0, .212, .49, .46, .43, 'pine')
    m.cyl('针篮旁木灯座脚', (1.38, 7.49, .049), .163, .096, 'oak', n=10)
    m.cyl('针篮旁木灯座柱', (1.38, 7.49, .26), .055, .43, 'oldwood', n=10)
    m.cyl('木灯座托盘', (1.38, 7.49, .503), .15, .050, 'oak', n=10)
    desk_lamp(m, 1.38, 7.49, .528)


def tailor_room(m):
    m.part = '银梭二楼 · 大裁台与织布卷'
    f = Frame(m, 6.53, 2.28, -.142)
    outer = [(-1.75, -.62), (1.71, -.62), (1.73, .54), (1.50, .63), (-1.64, .63), (-1.75, .51)]
    f.slab('成卷铺开的大裁台', outer, .866, .962, 'beamlight')
    for x in (-1.40, 1.42):
        f.box('裁衣台架', x, 0, .465, .176, 1.135, .849, 'oak')
        f.box('门形木脚底枕', x, 0, .088, .325, 1.20, .135, 'oldwood')
    f.beam('裁台长字木承', (-1.37, -.015, .351), (1.37, -.015, .351), .13, 'oak')
    cloth = Frame(m, *f.at(-.50, .11)[:2], -.142 + .075)
    weave(cloth, '从裁台长边垂下的不规则布料', 1.91, 1.34, (10, 16),
          lambda u, v: (u, v, .982 + .020 * sin(u * 14 + v * 4) - min(max(v - .396, 0.), .24) * 2.20),
          'tealfabric')
    f.slab('粗裁好的半边无字样片', [(-.828, -.42), (-.188, -.33), (-.10, -.10), (-.18, .027),
            (.103, .248), (-.305, .454), (-.86, .414), (-.915, .027), (-.763, -.093)], .995, 1.024, 'linen')
    closed_scissors(f, .726, .321, .995)
    f.box('斜搁的划粉', -.22, -.483, 1.00, .14, .073, .045, 'chalk', .39)
    f.box('横放的无刻尺', .653, -.407, .991, .977, .07, .039, 'olive', -.268)
    for idx, color in enumerate(('chalk', 'ochre', 'claret')):
        m.cyl('短裁缝针头', f.at(-.26 + .079 * idx, .208 - .058 * idx, 1.043), .018, .037, color, n=8)
    desk_lamp(m, 7.30, 2.20, .962)
    rack = Frame(m, .73, 2.25, -pi / 2 + .055)
    for j in range(3):
        z = .42 + j * .405
        rack.box('存布卷带边横层板', 0, 0, z, 2.80, .633, .075, 'oak')
        for i in range(4):
            roll(m, rack, -.985 + i * .64, .058, z + .132, .54 + .019 * (i % 2), .096,
                 ('sea', 'claret', 'violet', 'linen', 'sage', 'clay', 'tealfabric')[(j * 3 + i) % 7])
    for x in (-1.44, 1.44):
        rack.box('布库侧板', x, 0, .779, .106, .705, 1.553, 'oldwood')
    m.part = '银梭二楼 · 拉绢刺绣与围屏试衣'
    embroidery(m)
    folding_screen(m, [(7.24, 8.83), (7.06, 7.83), (7.51, 7.02), (8.46, 7.02),
                      (9.17, 6.69)], 1.77, 'chestnut', 'violet')
    dress_form(m)
    trunks = trunk(m, 9.73, 8.70, .875, -.16, 'oak')
    for j, mat in enumerate(('claret', 'linen', 'olive')):
        trunks.box('布箱盖的折叠衣样', .027 + j * .042, .02 + j * .026, .56 + j * .048,
                   .467 - j * .036, .279, .055, mat, .075 * j)


ROOMS = {('T6', 3): (bookrest, book_home), ('T4', 2): (tea_room,), ('A2', 2): (tailor_room,)}


def furnish(m, code, level):
    furnishers = ROOMS.get((code, level), ())
    previous = m.part
    try:
        for furnish_room in furnishers:
            furnish_room(m)
    finally:
        m.part = previous
