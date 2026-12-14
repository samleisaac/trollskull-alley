"""南侧外围的六组多翼建筑。保持三个既有步道地块与北向主立面。"""
from math import sin, cos, pi
from blocks import Builder, collection, rect, ridge, stack, facade


def build(groups):
    parent = groups['F']
    total = 0

    def begin(name):
        nonlocal total
        total += 1
        return Builder(collection(name, parent), anchor=True)

    def wing(m, name, footprint, height, roof_height, axis='x', hip=0,
             levels=1, front=True, roof='roof'):
        m.part = '多翼主体'
        m.prism(name, footprint, .43, height, 'wall')
        m.prism(name + '石基', footprint, -.15, .44, 'stone')
        m.part = '折脊与退台屋面'
        ridge(m, footprint, height, roof_height, axis, hip, roof, lip=.16)
        m.part = '北向门窗'
        if max(y for x,y in footprint)>118.2:
            facade(m,footprint[2],footprint[3],levels,height / levels)
        if front:
            facade(m, footprint[0], footprint[1], levels, height / levels,
                   front=True, shop=False)

    def arch(m, name, cx, y, width, spring=2.6, rise=1.12, depth=.48):
        # 真实贯通的环形拱券，不以黑色平板冒充门洞。
        m.part = '车门与贯通拱券'
        inner = width / 2
        outer = inner + .31
        for j in range(12):
            a, b = j * pi / 12, (j + 1) * pi / 12
            section = [(cx + inner * cos(a), spring + rise * sin(a)),
                       (cx + inner * cos(b), spring + rise * sin(b)),
                       (cx + outer * cos(b), spring + (rise + .32) * sin(b)),
                       (cx + outer * cos(a), spring + (rise + .32) * sin(a))]
            vs = [(x, yy, z) for yy in (y - depth / 2, y + depth / 2)
                  for x, z in section]
            m.mesh(name, vs, [(0, 1, 2, 3), (7, 6, 5, 4),
                             (0, 4, 5, 1), (1, 5, 6, 2),
                             (2, 6, 7, 3), (3, 7, 4, 0)], 'stone')
        for side in (-1, 1):
            m.box(name + '门墩', (cx + side * (inner + .16), y, spring / 2),
                  (.33, depth + .12, spring), 'stone')

    def barn_door(m, x, y, width=3.4, height=2.85):
        m.part = '厩门与装卸面'
        m.box('宽车厩门', (x, y - .065, height / 2 + .12),
              (width, .13, height), 'door')
        for side in (-1, 1):
            m.box('门框', (x + side * (width / 2 + .13), y - .10, height / 2 + .16),
                  (.23, .29, height + .22), 'edge')
            m.beam('门扇斜撑', (x + side * .10, y - .15, .36),
                   (x + side * (width / 2 - .20), y - .15, height - .12),
                   .105, 'stone')
        m.box('门楣', (x, y - .12, height + .26),
              (width + .5, .34, .20), 'stone')
        m.beam('门扇中缝', (x, y - .145, .16), (x, y - .145, height + .07), .035, 'shadow')

    # 西端地块：高低双翼夹住真实车门，上层横廊连接，后院向南收窄。
    m = begin('F01　西南折院与架空车廊')
    wing(m, '西侧长翼', [(1.0, 110.7), (7.25, 110.25), (7.65, 119.05), (1.15, 119.25)],
         6.55, 2.45, 'y', levels=2)
    wing(m, '东侧矮翼', [(14.2, 110.10), (21.7, 110.70), (22.0, 119.12), (14.0, 119.08)],
         4.35, 1.70, 'y', hip=.17)
    m.part = '架空横廊'
    bridge = [(7.25, 111.15), (14.2, 111.05), (14.0, 114.0), (7.39, 114.25)]
    m.prism('过车横廊', bridge, 3.76, 6.50, 'wall')
    ridge(m, bridge, 6.5, 1.10, 'x', .22, lip=.13)
    arch(m, '车廊前拱', 10.72, 111.00, 6.30, spring=2.55, rise=1.12)
    m.part = '连廊窗与后院'
    for x in (8.65, 11.20, 13.0):
        m.box('横廊小窗', (x, 110.97, 5.0), (.90, .16, 1.10), 'door')
    m.box('折院后矮墙', (10.78, 119.12, .75), (6.40, .23, 1.50), 'stone')
    stack(m, 4.9, 117.1, 6.15, 10.1, .68, .82)
    m.finish()

    # 中部地块的西段：沿街深退台，窄凸翼直插街面，轮廓不是整块矩形。
    m = begin('F02　退台折脊联排')
    wing(m, '后退的横宅', [(32.1, 113.30), (52.4, 112.80), (52.1, 119.18), (32.8, 119.22)],
         6.20, 1.65, 'x', hip=.12, levels=2)
    wing(m, '北向凸楼', [(36.9, 109.70), (43.2, 109.30), (44.0, 116.10), (37.2, 116.25)],
         7.65, 2.30, 'y', levels=2)
    m.part = '街角退台'
    terrace = [(45.4, 109.9), (51.9, 109.65), (52.2, 112.78), (45.45, 112.95)]
    m.prism('低门房', terrace, .04, 3.05, 'stone')
    m.prism('门房平露台', terrace, 3.05, 3.23, 'edge')
    for a, b in ((terrace[0], terrace[1]), (terrace[1], terrace[2])):
        m.beam('露台矮护墙', (*a, 3.67), (*b, 3.67), .23, 'wall')
    barn_door(m, 48.55, 109.76, 2.55, 2.38)
    stack(m, 34.9, 117.1, 5.8, 9.4, .65, .80)
    m.finish()

    # 中段低马厩：低长屋、宽门、北侧开放装卸廊。保持低矮透视缺口。
    m = begin('F03　长脊马厩与卸货棚')
    wing(m, '宽门低马厩', [(55.0, 112.0), (67.7, 110.7), (68.0, 119.2), (54.6, 119.1)],
         3.55, 2.05, 'x', hip=.12, front=False)
    barn_door(m, 59.25, 111.57, 3.4, 2.75)
    barn_door(m, 64.65, 111.02, 2.6, 2.45)
    m.part = '开放卸货雨棚'
    m.mesh('斜卸货棚', [(55.25, 110.2, 3.1), (61.5, 109.62, 3.1),
                      (61.8, 111.45, 3.65), (55.2, 112.05, 3.65)], [(0, 1, 2, 3)], 'roof')
    for x, y in ((55.55, 110.15), (61.2, 109.70)):
        m.box('棚柱', (x, y, 1.52), (.18, .18, 3.04), 'stone')
    m.box('装卸台', (56.3, 113.1, .26), (2.5, 1.0, .52), 'stone')
    m.finish()

    # 同一地块东段：一处三层高宅配二层折翼及低门房，屋脊转过近直角。
    m = begin('F04　斜山墙高宅与折翼')
    wing(m, '斜向三层主楼', [(71.0, 109.0), (81.5, 108.5), (82.5, 118.9), (71.4, 119.1)],
         9.15, 3.05, 'y', levels=3)
    wing(m, '二层横向侧翼', [(82.2, 113.2), (93.6, 112.75), (93.8, 119.1), (82.4, 119.1)],
         5.80, 1.75, 'x', hip=.15, levels=2)
    wing(m, '低矮北向门房', [(92.2, 110.2), (98.9, 110.6), (99.2, 116.8), (93.4, 116.6)],
         3.45, 1.35, 'y', hip=.20)
    m.part = '转角外挑窗'
    bay = [(81.55, 110.5), (84.3, 110.9), (84.5, 113.1), (81.85, 113.3)]
    m.prism('悬挑窗廊', bay, 3.5, 6.4, 'wall')
    ridge(m, bay, 6.4, .9, 'x', .18, lip=.1)
    stack(m, 74.2, 116.9, 8.8, 13.1, .78, 1.0)
    m.finish()

    # 东端地块西部：北侧拱门后有真正的露天小车院，侧翼与后厩不等高。
    m = begin('F05　敞院车栈与矮后厩')
    wing(m, '车栈西翼', [(111.1, 112.0), (118.1, 111.7), (118.5, 119.2), (111.5, 119.2)],
         5.75, 1.65, 'y', hip=.13, levels=2)
    wing(m, '东侧短翼', [(134.0, 113.65), (143.1, 113.9), (143.3, 119.15), (133.8, 119.15)],
         4.25, 1.35, 'x', hip=.18)
    wing(m, '南向后厩', [(118.5, 117.2), (133.8, 117.0), (134.0, 119.15), (118.4, 119.15)],
         2.8, .88, 'x', front=False)
    arch(m, '车栈独立石门', 125.4, 113.0, 4.9, spring=2.3, rise=1.25)
    m.part = '短门廊'
    ridge(m, rect(121.92, 112.65, 128.88, 114.4), 4.02, .8, 'x', .13, lip=.1)
    for x in (119.8, 131.5):
        m.box('车栈门侧矮墙', (x, 113.05, 1.05), (2.5, .29, 2.1), 'stone')
    barn_door(m, 138.3, 113.82, 3.4, 2.75)
    stack(m, 114.2, 116.9, 5.5, 8.7, .63, .8)
    m.finish()

    # 最东端收束为折角仓房：低扁屋脊、北向短凸楼、南缘缺口皆可辨认。
    m = begin('F06　错阶仓房与凸出装卸间')
    wing(m, '西段仓房', [(146.4, 114.7), (157.1, 114.25), (157.4, 119.18), (146.8, 119.18)],
         4.25, 1.75, 'x', hip=.21, front=False)
    wing(m, '北向凸出装卸楼', [(155.0, 113.05), (161.2, 113.45), (161.0, 118.1), (155.2, 118.25)],
         5.8, 1.85, 'y', levels=2)
    wing(m, '退后低仓', [(162.0, 116.15), (170.4, 115.6), (170.7, 119.17), (161.8, 119.17)],
         3.1, 1.05, 'x', hip=.20, front=False)
    wing(m, '东端斜角厩房', [(170.9, 115.0), (178.8, 115.35), (179.15, 119.15), (170.7, 119.17)],
         4.1, 1.10, 'x', hip=.25, front=False)
    barn_door(m, 150.8, 114.52, 3.75, 3.1)
    barn_door(m, 165.9, 115.89, 3.4, 2.4)
    barn_door(m, 174.8, 115.16, 3.7, 2.9)
    m.part = '仓房屋面长气窗'
    m.box('长气窗', (151.8, 116.65, 6.02), (4.9, .80, .40), 'stone')
    m.finish()
    return total
