"""Six approval keyframes for E001 v2. Usage: python keyframes.py OUTDIR [A B ...]"""
import math
import sys
import cairo
import numpy as np
from PIL import Image
from ink import INK, Pen, at_, mix, smooth
from cast import *
from cafe import *

W, H = 1080, 1920
BASE = 1590
TOP = 1190


def new(seed):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    return s, c, Pen(c, seed)


def save(s, path, **k):
    a = np.ndarray((H, W, 4), np.uint8, s.get_data())[:, :, 2::-1]
    Image.fromarray(grade(a, **k)).save(path)


def wide(c):
    """Master framing shared by the opening and the ending."""
    c.translate(540, 960); c.scale(1.09, 1.09); c.translate(-534, -1090)


def neighbor_seated(p, x=205, shake=False, hands="book", ex=None, head=(0, 0), cupjump=0, arm_target=None):
    """Neighbor sits behind the main table, facing right, at a small side table."""
    chair(p, x - 30, 1300, 1500, .92, flip=True)
    leg(p, (x - 10, 1290), (x + 98, 1300), (x + 92, 1470), (104, 84, 60))
    shoe(p, x + 74, 1500, s=.8, flip=True)
    at = torso(p, [(x - 14, 1330), (x - 22, 1200), (x - 4, 1070), (x + 4, 1012)], [206, 226, 176, 104], P["plum"], P["plum_s"], kind="coat")
    # high collar
    p.shape([(x - 58, 1040), (x - 64, 990), (x - 20, 972), (x + 44, 978), (x + 66, 1000), (x + 58, 1044), (x + 4, 1060)], mix(P["plum"], "#FFFFFF", .12), 8, P["plum_s"], (-8, -9))
    neighbor_head(p, x + 14 + head[0], 906 + head[1], .03, 1.02, ex)

    def reading():
        """Book and hands, drawn after the side table."""
        hand(p, x + 178, 1138, -1.5, "hold", .8, True, skin="nskin", w=7)
        open_book(p, x + 118, 1098, -.10, .74, 8)
        sleeve(p, (x + 24, 1088), (x + 2, 1196), (x + 62, 1168), P["plum"], P["plum_s"], (72, 60, 46))
        hand(p, x + 66, 1164, -.75, "hold", .92, skin="nskin", w=7)
    return reading


def side_table(p, x, y, base):
    shadow(p, x, base, 90, 16)
    p.limb([(x, y + 14), (x, (y + base) / 2), (x, base - 8)], [26, 22, 34], P["wood"], 8, P["wood_s"], (-6, 0))
    p.line([(x - 62, base), (x, base - 22), (x + 62, base)], 12)
    p.shape(p.ellipse(x, y + 10, 118, 20), P["wood_s"], 8); p.shape(p.ellipse(x, y, 118, 19), "#DCE7EB", 8, "#C3D1D8", (-3, -6))


def courier_seated(p, spine, head, hrot, ex, arms, knee_up=0, hsq=(1, 1), hs=1.12, back_arm=True):
    """Side-seated courier facing left. arms = (far, near), each (elbow, wrist, hand_rot, pose, flip)."""
    hip = np.array(spine[0])
    chair(p, 836, 1408, BASE + 8, 1.0)
    # far leg stays planted
    leg(p, (hip[0] - 10, hip[1] + 8), (668, 1368), (706, BASE - 60), (112, 92, 68)); shoe(p, 726, BASE - 4, s=.95)
    far, near = arms
    sh = np.array(spine[-1])
    if far:
        e, wr, r, pose, fl = far
        sleeve(p, sh + (-14, 48), e, wr, mix(P["teal"], INK, .12), P["teal_s"], (64, 54, 44))
        hand(p, *wr, r, pose, 1.0, fl)
    # near leg: the guilty knee
    ky = 1300 - knee_up
    leg(p, (hip[0], hip[1] + 22), (618, ky), (640, BASE - 74 - knee_up * .9)); shoe(p, 664, BASE + 8, bend=.10 + knee_up * .012)
    at = torso(p, spine, [196, 214, 160, 118], P["teal"], P["teal_s"])
    # satchel strap and bag
    p.limb([at(.93, -.5), at(.6, .1), at(.24, .8)], [20, 20, 20], P["strap"], 7)
    b = at(.12, .55)
    p.shape([(b[0] - 62, b[1] - 40), (b[0] + 62, b[1] - 46), (b[0] + 70, b[1] + 52), (b[0] - 56, b[1] + 58)], P["strap"], 8, "#443542", (-12, -10), curve=False)
    p.line([(b[0] - 60, b[1] - 6), (b[0], b[1] + 14), (b[0] + 64, b[1] - 12)], 6); p.fill(p.ellipse(b[0], b[1] + 14, 8, 8), P["steel_l"]); p.line(p.ellipse(b[0], b[1] + 14, 8, 8), 4, closed=True)
    # neck and collar
    n = np.array(head)
    p.limb([sh + (4, 30), (sh + n) / 2 + (8, 24), n + (14, 66)], [62, 54, 56], P["skin"], 8, P["skin_s"], (-9, -6))
    p.shape([sh + (-52, 34), sh + (-46, -8), sh + (4, -20), sh + (52, -4), sh + (56, 40), sh + (4, 26)], mix(P["teal"], "#FFFFFF", .14), 8, P["teal_s"], (-8, -8))
    courier_head(p, *head, hrot, hs, ex, sq=hsq)

    def near_arm():
        if near:
            e, wr, r, pose, fl = near
            sleeve(p, sh + (30, 60), e, wr, P["teal"], P["teal_s"], (78, 64, 50))
            hand(p, *wr, r, pose, 1.12, fl)
    return near_arm


def ghost(p, fn, off, a=.28):
    """Offset transparent echo of a drawing: hand-drawn vibration, not a blur."""
    for dx, dy in off:
        p.c.push_group()
        with at_(p.c, dx, dy):
            fn()
        p.c.pop_group_to_source(); p.c.paint_with_alpha(a)


# ------------------------------------------------------------------ A  opening
def key_A(out):
    s, c, p = new(11)
    wide(c)
    background(p, .0)
    customer(p, 905, 1080, .82, "sit"); 
    nb = neighbor_seated(p, ex=dict(near=dict(look=(-.35, .6), pup=9, up=.5)))
    side_table(p, 316, 1210, 1505); nb()
    shadow(p, 800, BASE + 12, 230, 28)
    spine = [(850, 1392), (872, 1262), (806, 1130), (742, 1068)]
    head = (676, 948)
    ex = dict(mouth="wobble", mouth_at=(-34, 78), near=dict(look=(-.62, .62), pup=8), far=dict(look=(-.4, .66), pup=7), brow=((-14, -86, -14), (-86, -72, -4)), cap=10, cap_rot=.05, wave=5)
    arms = (((640, 1150), (500, 1214), .15, "grip", False), ((806, 1262), (716, 1206), math.pi - .1, "grip", True))
    na = courier_seated(p, spine, head, -.10, ex, arms, knee_up=22)
    table(p, 540, TOP, BASE + 22, tilt=-.022)
    table_cups(p, 540, TOP + 6, 3, 2, 1.0, 2)
    # hero cup, off the saucer on frame 0
    saucer(p, 520, TOP + 12, -.05, .92)
    steam(p, 486, 960, 150, .8, .75, -30)
    cup(p, 512, TOP - 34, -.20, 1.0, slosh=16, w=8.5, splash_h=100)
    vib(p, 512, TOP - 74, 112, -.35, .45, 2)
    p.line([(462, TOP + 30), (446, TOP + 40)], 5); p.line([(574, TOP + 32), (592, TOP + 42)], 5)
    na()
    parcel(p, 930, BASE + 88, .92)
    save(s, out)


# ------------------------------------------------------------------ B  face
def key_B(out):
    s, c, p = new(23)
    with at_(c, 540, 960, 0, 1.75):
        with at_(c, -700, -1010):
            background(p)
            customer(p, 930, 1080, .82, "sit")
    # soft distance: lay a veil so the face dominates
    p.fill([(-10, -10), (1090, -10), (1090, 1930), (-10, 1930)], E["wall"], .55, curve=False)
    # shoulders
    p.shape([(300, 2050), (330, 1630), (470, 1470), (690, 1430), (890, 1520), (1010, 1700), (1060, 2050)], P["teal"], 13, P["teal_s"], (-30, -26))
    p.limb([(700, 1560), (690, 1430), (668, 1290)], [190, 172, 176], P["skin"], 13, P["skin_s"], (-26, -10))
    p.shape([(500, 1590), (530, 1470), (640, 1500), (760, 1490), (880, 1450), (910, 1580), (720, 1660)], mix(P["teal"], "#FFFFFF", .14), 13, P["teal_s"], (-18, -20))
    p.line([(690, 1650), (676, 1760), (690, 1930)], 9)
    p.limb([(880, 1560), (820, 1720), (720, 1930)], [52, 52, 52], P["strap"], 12)
    ex = dict(mouth="grit", mouth_at=(-26, 80), wave=11, near=dict(look=(-.78, .62), pup=6.5, ring=True), far=dict(look=(-.35, .7), pup=5.5, ring=True), brow=((-10, -92, -16), (-88, -78, -8)), cap=20, cap_rot=.09, blush=.7, drop=True)
    # echo lines of the vibrating cheeks and cap
    courier_head(p, 640, 880, -.07, 3.35, ex, w=13, sq=(1.0, 1.0))
    for (x, y, r, a0, a1) in ((895, 1130, 80, -.6, .7), (420, 330, 150, 3.3, 4.2), (905, 330, 110, -1.1, -.1)):
        vib(p, x, y, r, a0, a1, 2, 26, 9)
    # cup in the foreground, mid-hop
    cup(p, 268, 1660, -.24, 2.6, slosh=17, w=13, splash_h=70)
    for a in (0, 1):
        p.line([(96 - a * 34, 1470 + a * 20), (82 - a * 34, 1540), (100 - a * 34, 1610 - a * 16)], 10 - 2 * a, taper=(.35, .35))
        p.line([(330 + a * 60, 1706 + a * 6), (388 + a * 40, 1690 + a * 10), (430 + a * 30, 1652 + a * 16)], 10 - 2 * a, taper=(.35, .35))
    p.fill([(-60, 1800), (300, 1762), (700, 1782), (790, 1816), (812, 1960), (-60, 1960)], "#DCE7EB"); p.line([(-60, 1800), (300, 1762), (700, 1782), (790, 1816), (812, 1960)], 13)
    saucer(p, 272, 1812, -.04, 2.5, 13)
    save(s, out)


# ------------------------------------------------------------------ C  first failed repair
def key_C(out):
    s, c, p = new(37)
    c.translate(540, 960); c.scale(1.27, 1.27); c.translate(-560, -1225)
    background(p)
    customer(p, 905, 1080, .82, "sit")
    nb = neighbor_seated(p, ex=dict(near=dict(look=(-.62, .05), pup=9, up=.42), brow=((-20, -44, 5), (-70, -39, 0))))
    side_table(p, 316, 1210, 1505); nb()
    shadow(p, 800, BASE + 12, 230, 28)
    spine = [(858, 1392), (888, 1258), (866, 1120), (812, 1040)]
    ex = dict(mouth="smile_dead", mouth_at=(-32, 80), near=dict(look=(-.62, .78), pup=10, up=.20, tilt=.06), far=dict(look=(-.45, .8), pup=9, up=.18), brow=((-14, -88, 9), (-86, -86, -6)), cap=6)
    arms = (((672, 1132), (556, 978), -1.05, "ok", False), ((800, 1240), (716, 1200), math.pi - .05, "press", True))
    na = courier_seated(p, spine, (756, 912), .06, ex, arms, knee_up=26)
    table(p, 540, TOP, BASE + 22, tilt=.026, napkin=True)
    table_cups(p, 540, TOP + 4, 4, 1, 1.15, 4)
    saucer(p, 530, TOP + 10, .05, .92)
    cup(p, 540, TOP - 22, .17, 1.0, slosh=-15, w=8.5, splash_h=40)
    vib(p, 540, TOP - 60, 98, 2.7, 3.5, 1); vib(p, 545, TOP - 60, 112, -.35, .3, 1)
    na()
    # little pressure dust where the napkin is squeezed
    for a in (-2.9, -2.5, -2.1):
        x, y = 388 + 40 * math.cos(a), BASE + 6 + 40 * math.sin(a)
        p.line([(x, y), (x + 26 * math.cos(a), y + 26 * math.sin(a))], 5.5)
    save(s, out)


# ------------------------------------------------------------------ D  maximum escalation
def key_D(out):
    s, c, p = new(41)
    # graphic night-blue burst replaces the calm room
    c.set_source_rgb(*rgb("#24344C")); c.paint()
    fx, fy = 560, 760
    r = np.random.default_rng(8)
    for k, a in enumerate(np.linspace(0, 2 * math.pi, 46, endpoint=False)):
        a += r.uniform(-.05, .05); w = r.uniform(.012, .05); R0 = r.uniform(420, 640)
        col = ("#E3EDF0", "#5F86A3", "#0FA3A8", "#E3EDF0")[k % 4]
        p.path(np.array([(fx + R0 * math.cos(a), fy + R0 * math.sin(a)), (fx + 2300 * math.cos(a - w), fy + 2300 * math.sin(a - w)), (fx + 2300 * math.cos(a + w), fy + 2300 * math.sin(a + w))])); p.color(col, .95 if k % 4 else .8); c.fill()
    # jagged halo
    st = []
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 44, endpoint=False)):
        R = (560 if i % 2 else 430) + r.uniform(-30, 45)
        st.append((fx + R * math.cos(a) * .92, fy + R * math.sin(a) * 1.12))
    p.shape(st, "#EAF3F6", 11, "#C6DAE3", (-20, -26), curve=False)
    # swinging lamps seen from below
    for x, rot, s_ in ((170, .5, 1.3), (420, .42, .8)):
        with at_(c, x, -120, rot):
            p.line([(0, 0), (4, 100), (0, 200)], 7, "#0F1828", taper=(0, 0))
            with at_(c, 0, 200, 0, s_):
                p.shape([(-16, 0), (16, 0), (30, 18), (74, 40), (92, 64), (-92, 64), (-74, 40), (-30, 18)], E["lamp"], 8, "#4A5E73", (-10, -8)); p.shape(p.ellipse(0, 70, 34, 14), "#FFFFFF", 6)
    # floorboards rushing toward us
    fl = 1500
    p.fill([(-20, fl + 30), (1100, fl - 10), (1100, 1940), (-20, 1940)], "#B4C5CE", curve=False)
    for x in range(-900, 2100, 170):
        p.line([(560 + (x - 560) * .32, fl + 8), (x, 1940)], 9, "#5F7888", taper=(.5, 0), curve=False)
    p.line([(-20, fl + 30), (1100, fl - 10)], 10)
    # legs in a heroic brace
    leg(p, (600, 1190), (800, 1330), (850, 1545), (170, 140, 104), 12); shoe(p, 862, 1640, s=1.55, flip=True, w=12)
    leg(p, (510, 1200), (290, 1290), (262, 1560), (186, 160, 118), 12); shoe(p, 292, 1690, s=1.85, w=13)
    spine = [(560, 1250), (590, 1080), (570, 900), (536, 800)]
    # satchel flung out by the shockwave
    p.limb([(560, 1130), (720, 1150), (880, 1080)], [24, 24, 24], P["strap"], 10)
    with at_(c, 930, 1068, -.5, 1.55):
        p.shape([(-62, -40), (62, -46), (70, 52), (-56, 58)], P["strap"], 8, "#443542", (-12, -10), curve=False); p.line([(-60, -6), (0, 14), (64, -12)], 6); p.fill(p.ellipse(0, 14, 8, 8), P["steel_l"])
    # far arm: clenched fist
    sleeve(p, (470, 870), (290, 1010), (196, 850), mix(P["teal"], INK, .1), P["teal_s"], (112, 94, 76), 12)
    hand(p, 192, 846, -1.75, "fist", 1.8, w=11)
    at = torso(p, spine, [250, 272, 230, 150], P["teal"], P["teal_s"], 13)
    p.limb([at(.95, .5), at(.6, -.1), at(.2, -.85)], [30, 30, 30], P["strap"], 10)
    p.limb([(540, 860), (532, 790), (520, 740)], [100, 88, 92], P["skin"], 11, P["skin_s"], (-14, -8))
    p.shape([(448, 830), (452, 760), (540, 742), (628, 764), (640, 836), (540, 812)], mix(P["teal"], "#FFFFFF", .14), 12, P["teal_s"], (-12, -12))
    ex = dict(mouth="roar", mouth_at=(-26, 78), near=dict(look=(-.55, .55), pup=8, up=.30, tilt=-.32), far=dict(look=(-.4, .55), pup=7, up=.30, tilt=.34), brow=((-20, -66, -24), (-84, -64, 20)), cap=8, cap_rot=-.04, wave=4)
    courier_head(p, 512, 590, -.05, 1.95, ex, w=12)
    # near arm hoists the driver, foreshortened toward camera
    driver(p, 912, 330, .62, 1.62, 12, spin=True)
    sleeve(p, (668, 890), (900, 850), (868, 574), P["teal"], P["teal_s"], (132, 112, 88), 13)
    hand(p, 866, 556, -1.66, "fist", 2.15, w=11)
    # the table: tiny, trapped, innocent
    with at_(c, 560, 1660, 0, 1.0):
        table(p, 0, -190, 0, 170, .05, w=10, napkin=False)
        cup(p, 6, -238, -.22, .85, slosh=12, w=8, splash_h=70); cup(p, -86, -214, .25, .5, w=7, empty=True); cup(p, 92, -222, -.3, .5, w=7)
        for x, y, q in ((-150, -300, .3), (146, -330, -.4)):
            cup(p, x, y, q, .5, w=7, empty=True)
    # neighbor, reading hands empty, hair blown back: only the witness is calm
    neighbor_head(p, 118, 1478, .04, 1.15, dict(near=dict(look=(-.4, -.55), pup=8, up=.36), hairout=1), w=10)
    p.shape([(-20, 1790), (10, 1600), (70, 1556), (170, 1560), (232, 1640), (250, 1800)], P["plum"], 11, P["plum_s"], (-14, -14))
    sleeve(p, (70, 1660), (90, 1790), (196, 1740), P["plum"], P["plum_s"], (92, 78, 62), 11); hand(p, 200, 1738, -.55, "hold", 1.25, skin="nskin", w=9); hand(p, 330, 1716, -2.2, "hold", 1.1, True, skin="nskin", w=9)
    # flying chips and foreground streaks
    for i in range(18):
        a, R = r.uniform(0, 2 * math.pi), r.uniform(470, 880)
        x, y = fx + R * math.cos(a), fy + 120 + R * math.sin(a)
        z = r.uniform(10, 26)
        if x < 330 and y > 1250 or abs(x - 540) < 280 and abs(y - 560) < 340 or x > 640 and y < 640:
            continue
        with at_(c, x, y, r.uniform(0, 3)):
            p.shape([(-z, -z * .4), (z * .8, -z * .6), (z, z * .3), (-z * .6, z * .5)], P["wood"], 6, P["wood_s"], (-3, -4), curve=False)
    save(s, out, vig=.16)


# ------------------------------------------------------------------ E  the knee
def key_E(out):
    s, c, p = new(53)
    with at_(c, 0, -600):
        background(p)
    p.fill([(-10, -10), (1090, -10), (1090, 700), (-10, 700)], "#CBD9E0", .45, curve=False)
    p.fill([(-10, 400), (1090, 400), (1090, 800), (-10, 690)], "#5F7888", .20, curve=False)    # shade under the top
    gy, px, u = 1540, 372, 430
    # neighbor leans all the way over to look: calm, sideways, already bored
    p.shape([(-80, 760), (10, 742), (74, 770), (96, 850), (84, 950), (20, 1010), (-80, 1010)], P["plum"], 12, P["plum_s"], (-14, -14))
    p.shape([(40, 790), (92, 772), (124, 820), (126, 900), (96, 950), (46, 938)], mix(P["plum"], "#FFFFFF", .12), 11, P["plum_s"], (-8, -10))
    neighbor_head(p, 196, 838, .92, 1.22, dict(near=dict(look=(-.72, -.30), pup=11, up=.26), brow=((-20, -47, 8), (-70, -42, -4))), w=11)
    shadow(p, px, gy + 12, 330, 46, .4)
    book(p, px - 200, gy + 24, -.02, 1.1, 10)
    for dx, dy in ((-250, -20), (250, 0), (34, 66)):
        p.limb([(px, gy - 96), (px + dx * .45, gy - 82), (px + dx * .85, gy - 34 + dy), (px + dx, gy - 14 + dy)], [76, 66, 58, 64], P["wood"], 13, P["wood_s"], (-10, -14))
    p.shape([(px - 60, gy + 100), (px - 38, gy + 74), (px + 104, gy + 74), (px + 122, gy + 100)], "#FFFFFF", 10, "#CFDCE2", (-4, -10), curve=False)
    p.limb([(px, gy - 80), (px, 1000), (px, u)], [84, 70, 92], P["wood"], 13, P["wood_s"], (-18, 0))
    p.line([(px - 24, 560), (px - 20, 900), (px - 26, gy - 160)], 9, "#E6EEF2")
    for dx, dy in ((-206, -16), (206, -4), (32, 34)):
        bx, by = px + dx, gy - 62 + dy
        p.shape(p.ellipse(bx, by, 38, 16), P["steel_l"], 9, P["steel"], (-4, -8)); p.shape([(bx - 24, by - 6), (bx - 21, by - 42), (bx + 21, by - 42), (bx + 24, by - 6)], P["steel_l"], 9, P["steel"], (-10, 0), curve=False)
        p.line([(bx - 10, by - 34), (bx - 10, by - 16)], 6, "#FFFFFF")
        for a in (0, math.pi / 2):
            p.line([(bx - 34 - 24 * math.cos(a), by - 58 - 24 * math.sin(a)), (bx - 34 + 24 * math.cos(a), by - 58 + 24 * math.sin(a))], 9, "#FFFFFF", taper=(.5, .5), curve=False)
    # the innocent leg stays planted
    leg(p, (1150, 700), (900, 760), (968, gy - 110), (190, 156, 116), 12); shoe(p, 1000, gy - 20, s=1.55, w=12)

    # THE KNEE: earlier positions as echoes, final position jammed into the wood
    def L(dx, dy):
        leg(p, (1160, 740), (690 + dx, 566 + dy), (726 + dx * .4, gy - 150 + dy * .7), (230, 206, 138), 14)
    for dx, dy, al in ((-62, 96, .26), (-32, 48, .42)):
        c.push_group(); L(dx, dy); c.pop_group_to_source(); c.paint_with_alpha(al)
    L(0, 0); shoe(p, 772, gy + 36, s=1.85, bend=.55, w=14)
    # tabletop: slab, apron, plate
    p.fill([(-40, u - 116), (1120, u - 116), (1120, u), (-40, u)], P["wood_s"], curve=False)
    p.shape([(px - 130, u), (px + 130, u), (px + 92, u + 40), (px - 92, u + 40)], P["wood"], 12, P["wood_s"], (0, -12), curve=False)
    p.line([(-40, u), (300, u + 3), (700, u - 1), (1120, u + 2)], 15, taper=(0, 0))
    p.fill([(-40, u - 184), (1120, u - 184), (1120, u - 114), (-40, u - 114)], "#DCE7EB", curve=False); p.line([(-40, u - 184), (1120, u - 182)], 13, taper=(0, 0), curve=False); p.line([(-40, u - 114), (1120, u - 116)], 9, taper=(0, 0), curve=False)
    t = u - 188
    saucer(p, 560, t - 2, -.05, 1.15, 11); cup(p, 552, t - 34, -.17, 1.15, slosh=12, w=11, splash_h=32)
    for i in range(3):
        cup(p, 230 + (-1) ** i * 5, t - 6 - i * 44, .08 * (-1) ** i, .74, w=10, empty=True, handle=-1)
    cup(p, 838, t - 16, .13, .86, slosh=8, w=10)
    for x in (128, 344, 446, 672, 760, 924):
        p.line([(x, t - 72), (x + 7, t - 48), (x - 2, t - 24)], 8, taper=(.35, .35))
    # contact burst where knee meets wood
    for sx in (-1, 1):
        for i, (dy, ln) in enumerate(((26, 92), (66, 74), (106, 48))):
            x0 = 690 + sx * (128 + i * 6)
            if sx < 0:
                p.line([(x0, u + dy), (x0 - ln * .8, u + dy + 10 + i * 12)], 14, taper=(.1, .8), curve=False)
    for i in range(3):      # travel arcs beside knee and shin
        p.line([(536 - i * 26, 690 + i * 22), (524 - i * 26, 760 + i * 12), (530 - i * 26, 840 - i * 6)], 12 - 2 * i, taper=(.35, .35))
    for i in range(2):
        p.line([(596 - i * 28, 1150 + i * 18), (586 - i * 28, 1210), (592 - i * 28, 1272 - i * 16)], 10 - 2 * i, taper=(.35, .35))
    save(s, out)


# ------------------------------------------------------------------ F  reversal
def key_F(out):
    s, c, p = new(67)
    wide(c)
    background(p, .07, .42)
    customer(p, 930, 1080, .82, "save")
    # the bolted table is now perfectly calm, far right
    def N():
        neighbor_seated(p, 215, ex=dict(mouth="chatter", mouth_at=(-42, 52), near=dict(look=(-.3, .1), pup=5, ring=True), far=dict(look=(-.2, .1), pup=4.5, ring=True), brow=((-18, -58, 9), (-72, -56, -8)), hairout=1, bun=5), head=(6, -14))
        # stiff arms: hands clamp the small table
        sleeve(p, (244, 1066), (330, 1150), (402, 1182), mix(P["plum"], "#FFFFFF", .05), P["plum_s"], (62, 52, 42)); hand(p, 402, 1182, .35, "grip", .92, skin="nskin")
    ghost(p, N, ((-17, 4), (17, -5)), .30)
    N()
    side_table(p, 348, 1210, 1505)
    sleeve(p, (182, 1080), (196, 1190), (262, 1200), P["plum"], P["plum_s"], (72, 58, 46)); hand(p, 262, 1198, .1, "grip", .98, skin="nskin")
    saucer(p, 372, 1206, .07, .6); cup(p, 380, 1160, .24, .66, slosh=-15, w=7.5, splash_h=70, handle=-1)
    vib(p, 380, 1130, 66, 2.5, 3.5, 2, 14, 4.5); vib(p, 380, 1130, 68, -.5, .5, 2, 14, 4.5)
    vib(p, 215, 890, 132, 2.5, 3.6, 3, 20, 6.5); vib(p, 215, 1130, 132, 2.6, 3.4, 2, 20, 6); vib(p, 235, 890, 128, -1.15, -.3, 3, 20, 6)
    # courier stands between the tables, serene, driver ready to help
    shadow(p, 740, BASE + 26, 190, 28)
    leg(p, (775, 1330), (792, 1460), (782, BASE - 40), (116, 96, 72)); shoe(p, 804, BASE + 14, s=1.0)
    leg(p, (712, 1330), (690, 1450), (684, BASE - 26), (124, 100, 74)); shoe(p, 706, BASE + 30, s=1.05)
    spine = [(748, 1372), (776, 1240), (752, 1110), (704, 1032)]
    sh = np.array(spine[-1])
    at = torso(p, spine, [196, 214, 160, 118], P["teal"], P["teal_s"])
    p.limb([at(.93, -.5), at(.6, .1), at(.24, .8)], [20, 20, 20], P["strap"], 7)
    b = at(.14, .55)
    p.shape([(b[0] - 62, b[1] - 40), (b[0] + 62, b[1] - 46), (b[0] + 70, b[1] + 52), (b[0] - 56, b[1] + 58)], P["strap"], 8, "#443542", (-12, -10), curve=False); p.line([(b[0] - 60, b[1] - 6), (b[0], b[1] + 14), (b[0] + 64, b[1] - 12)], 6); p.fill(p.ellipse(b[0], b[1] + 14, 8, 8), P["steel_l"])
    head = (652, 902)
    p.limb([sh + (4, 30), (sh + np.array(head)) / 2 + (8, 24), np.array(head) + (14, 66)], [62, 54, 56], P["skin"], 8, P["skin_s"], (-9, -6))
    p.shape([sh + (-52, 34), sh + (-46, -8), sh + (4, -20), sh + (52, -4), sh + (56, 40), sh + (4, 26)], mix(P["teal"], "#FFFFFF", .14), 8, P["teal_s"], (-8, -8))
    courier_head(p, *head, .04, 1.14, dict(mouth="bliss", mouth_at=(-30, 78), near=dict(look=(-.55, .35), pup=13, up=.30, lo=.14), far=dict(look=(-.4, .35), pup=11, up=.30, lo=.14), brow=((-14, -86, 5), (-86, -84, -5)), blush=.8))
    # the bolted table: the only thing in the room that never moves again
    table(p, 552, TOP + 8, BASE + 40, tilt=0, bolts=True)
    saucer(p, 520, TOP + 16, 0, .86)
    for x, y, q, h in ((214, BASE + 76, -1.45, -1), (330, BASE + 118, 1.7, 1), (900, BASE + 96, -1.6, 1)):    # empties thrown down by the quake
        shadow(p, x + (30 if q > 0 else -30), y + 24, 52, 10)
        cup(p, x, y, q, .6, empty=True, w=6.5, handle=h)
    # far hand holds a perfectly level coffee
    sleeve(p, sh + (-20, 46), (590, 1172), (560, 1086), mix(P["teal"], INK, .12), P["teal_s"], (64, 54, 44))
    cup(p, 520, 1094, 0, .80, w=8, handle=1)
    hand(p, 566, 1090, -2.25, "hold", .92, True)
    # near hand offers the driver
    driver(p, 742, 1150, .05, .84, 8, spin=True)
    sleeve(p, sh + (40, 60), (880, 1168), (806, 1240), P["teal"], P["teal_s"], (78, 66, 50))
    hand(p, 802, 1238, math.pi + .10, "fist", 1.08, True)
    save(s, out)


if __name__ == "__main__":
    d = sys.argv[1]
    for k in (sys.argv[2:] or "ABCDEF"):
        globals()["key_" + k](f"{d}/E001_v2_key_{k}.png")
        print(k)
