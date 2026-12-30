"""The cafe: one location, drawn once, used by every shot. World units = 1080x1920 wide frame."""
import math
import cairo
import numpy as np
from ink import INK, at_, mix, rgb, smooth
from cast import P, cup, eye, saucer, steam, vib

E = dict(wall="#E3EDF0", wall2="#D3E0E5", line="#8FA3AE", far="#B9C8CF", far2="#CBD7DD", floor="#CBD7DC", floor2="#BCCAD1", board="#9FB1BB",
         sky="#F2F8FA", city="#C6D4DB", city2="#B4C5CE", tree="#A9C0BE", lamp="#5E7389")
FLOOR = 1190


def lin(p, a, b, w=4, col=None, al=1):
    p.line([a, b], w, col or E["line"], al, taper=(.05, .05), curve=False, wob=.7)


def background(p, lamp_rot=0.0, shelf_jump=0.0, dim=0.0):
    c = p.c
    c.set_source_rgb(*rgb(E["wall"])); c.paint()
    # wainscot
    p.fill([(-300, 930), (1400, 930), (1400, FLOOR), (-300, FLOOR)], E["wall2"], curve=False)
    lin(p, (-300, 930), (1400, 930), 5); lin(p, (-300, 948), (1400, 948), 3, al=.6)
    for x in range(-270, 1400, 118):
        lin(p, (x, 956), (x, FLOOR - 22), 3, al=.55)
    # window with street
    wx0, wx1, wy0, wy1 = 96, 640, 300, 800
    win = [(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)]
    p.fill(win, E["sky"], curve=False)
    c.save(); p.clip(np.array(win, float))
    for x, w, h in ((60, 110, 300), (165, 85, 230), (245, 120, 345), (362, 95, 255), (452, 110, 310), (558, 120, 215)):
        p.fill([(x, wy1 - h), (x + w, wy1 - h), (x + w, wy1), (x, wy1)], E["city"], curve=False)
        p.line([(x, wy1), (x, wy1 - h), (x + w, wy1 - h), (x + w, wy1)], 3, E["city2"], curve=False, taper=(0, 0))
        for i in range(2):
            for j in range(int(h / 62) - 1):
                xx, yy = x + 20 + i * w * .42, wy1 - h + 26 + j * 60
                p.fill([(xx, yy), (xx + 20, yy), (xx + 20, yy + 28), (xx, yy + 28)], E["sky"], curve=False)
    for x, y, r in ((130, 640, 62), (520, 655, 72)):
        lin(p, (x, y + r - 10), (x + 3, wy1), 9, "#8FA8A8")
        p.shape([(x - r, y + 8), (x - r * .7, y - r * .6), (x - 4, y - r), (x + r * .7, y - r * .65), (x + r, y + 10), (x + r * .5, y + r * .8), (x - r * .55, y + r * .75)], E["tree"], 3.5, "#97B1B0", (-10, -12), "#7F9B9C")
    # a cyclist outside: small, quiet life
    for x in (322, 386):
        p.line(p.ellipse(x, 768, 23, 23), 3.6, "#7D93A0", closed=True)
    p.line([(322, 768), (346, 736), (380, 734), (386, 768)], 3.6, "#7D93A0", curve=False); p.line([(346, 736), (356, 768), (380, 734)], 3.4, "#7D93A0", curve=False)
    p.line([(350, 728), (360, 692), (380, 706), (384, 728)], 9, "#7D93A0"); p.fill(p.ellipse(366, 676, 12, 13), "#7D93A0")
    p.fill([(wx0 + 30, wy0), (wx0 + 135, wy0), (wx0 - 60, wy1), (wx0 - 165, wy1)], "#FFFFFF", .4, curve=False)
    p.fill([(wx0 + 330, wy0), (wx0 + 372, wy0), (wx0 + 177, wy1), (wx0 + 135, wy1)], "#FFFFFF", .4, curve=False)
    c.restore()
    for w, col in ((24, E["line"]), (15, "#EEF4F6")):
        c.set_source_rgb(*rgb(col)); c.set_line_width(w); c.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); c.stroke()
        c.set_line_width(w * .7); c.move_to(368, wy0); c.line_to(368, wy1); c.move_to(wx0, 470); c.line_to(wx1, 470); c.stroke()
    p.shape([(70, 806), (666, 806), (680, 832), (56, 832)], "#EEF4F6", 4, E["far2"], (0, -10), E["line"], curve=False)
    # sill plant
    p.shape([(560, 760), (618, 760), (608, 806), (570, 806)], E["far"], 4, E["far"], (0, 0), E["line"], curve=False)
    for a in (-1.1, -.55, 0, .5, 1.05):
        p.line([(589, 762), (589 + 26 * a, 726), (589 + 54 * a, 704 + 16 * abs(a))], 13, "#93AFAB", taper=(.2, .8))
    # shelf with cups
    p.shape([(716, 590), (1130, 590), (1130, 610), (716, 610)], E["far"], 4, E["far"], (0, 0), E["line"], curve=False)
    for x in (742, 1040):
        p.line([(x, 612), (x + 2, 640), (x + 30, 612)], 4.5, E["line"], curve=False)
    for i, x in enumerate((760, 836, 912)):
        jj = shelf_jump * (1, .55, .85)[i]
        with at_(c, x, 590 - 22 * jj, .16 * jj * (1, -1, 1)[i], .56):
            p.line([(48, -74), (80, -74), (84, -46), (62, -28), (42, -30)], 11, E["line"], taper=(0, 0))
            p.shape([(-58, -92), (-55, -52), (-42, -16), (-26, -2), (26, -2), (42, -16), (55, -52), (58, -92)], "#EEF4F6", 7, E["far2"], (-14, -4), E["line"])
        if jj:
            vib(p, x, 565 - 22 * jj, 46, -2.6, -.5, 1, 14, 4, E["line"])
    # menu board with simple marks, no words
    p.shape([(726, 300), (972, 300), (972, 520), (726, 520)], "#6C8090", 5, "#61757F", (-8, -8), "#566B79", curve=False)
    p.line([(752, 372), (800, 370)], 7, "#DCE7EB"); p.line([(752, 408), (860, 407)], 5, "#B9C8CF"); p.line([(752, 440), (840, 439)], 5, "#B9C8CF"); p.line([(752, 472), (868, 471)], 5, "#B9C8CF")
    with at_(c, 920, 500, 0, .55):
        p.line([(-40, -80), (-34, -30), (-14, -6), (14, -6), (34, -30), (40, -80), (-40, -80)], 9, "#DCE7EB", curve=False); p.line([(38, -66), (64, -60), (58, -34), (34, -28)], 9, "#DCE7EB")
        p.line([(-12, -104), (0, -122), (-8, -142)], 7, "#DCE7EB"); p.line([(16, -104), (28, -122), (20, -142)], 7, "#DCE7EB")
    # floor
    p.fill([(-400, FLOOR), (1500, FLOOR), (1500, 2900), (-400, 2900)], E["floor"], curve=False)
    lin(p, (-400, FLOOR), (1500, FLOOR), 5)
    p.fill([(-400, FLOOR - 20), (1500, FLOOR - 20), (1500, FLOOR), (-400, FLOOR)], "#DDE7EB", curve=False); lin(p, (-400, FLOOR - 20), (1500, FLOOR - 20), 3.4)
    vx, vy = 560, 420
    for i, xb in enumerate(range(-1500, 2700, 210)):
        def X(y):
            return vx + (xb - vx) * (y - vy) / (2000 - vy)
        lin(p, (X(FLOOR + 3), FLOOR + 3), (X(2600), 2600), 4.2, E["board"], .85)
        r = np.random.default_rng(i)
        for y in (1190 + r.uniform(40, 200), 1500 + r.uniform(0, 260)):
            p.line([(X(y), y), (vx + (xb + 210 - vx) * (y - vy) / (2000 - vy), y)], 3.4, E["board"], .8, curve=False)
        for k in range(2):
            y = r.uniform(1260, 1850); x = X(y) + r.uniform(30, 100)
            p.line([(x, y), (x + 8, y + 34), (x + 5, y + 70)], 2.6, E["board"], .55)
    # lamps
    for x, y, s in ((560, 250, 1.0), (930, 200, .8), (150, 190, .75)):
        rr = lamp_rot * (1 if x == 560 else -.7)
        with at_(c, x, -60, rr, 1):
            p.line([(0, 0), (0, y)], 5, "#7F95A3", taper=(0, 0), curve=False)
            with at_(c, 0, y, 0, s):
                p.fill([(-90, 62), (90, 62), (210, 330), (-210, 330)], "#FFFFFF", .20, curve=False)
                p.shape([(-16, 0), (16, 0), (30, 18), (74, 40), (92, 64), (-92, 64), (-74, 40), (-30, 18)], E["lamp"], 6, "#4A5E73", (-10, -8), mix(E["lamp"], INK, .5))
                p.fill(p.ellipse(0, 66, 34, 13), "#FFFFFF"); p.line(p.ellipse(0, 66, 34, 13), 4, "#7F95A3", closed=True)


def customer(p, x, y, s=1.0, pose="sit", flip=False):
    """Grey faceless guests with their own small reactions."""
    col, sd, ln = "#C3D0D6", "#B1C0C8", "#8397A3"
    with at_(p.c, x, y, 0, -s if flip else s, s):
        p.line([(74, 60), (80, -40), (86, -104)], 9, ln); p.line([(74, 62), (76, 186)], 8, ln)
        p.shape([(-50, 70), (-44, -20), (-26, -74), (14, -88), (50, -64), (66, 0), (70, 74), (10, 84)], col, 5, sd, (-14, -8), ln)
        hy = -128 if pose != "duck" else -98
        p.shape([(-40, hy + 6), (-34, hy - 32), (0, hy - 48), (34, hy - 30), (40, hy + 8), (22, hy + 40), (-16, hy + 42)], col, 5, sd, (-9, -8), ln)
        p.line([(-32, hy - 26), (0, hy - 40), (34, hy - 20), (40, hy + 6)], 12, "#A3B4BE", taper=(.2, .2))
        if pose == "sit":
            p.limb([(4, -46), (-20, 8), (-66, 20)], [30, 27, 21], col, 5, sd, (-5, -6), line=ln)
        elif pose == "save":      # calmly lifts the cup clear of the table
            p.limb([(4, -46), (-42, -30), (-70, -96)], [30, 27, 21], col, 5, sd, (-5, -6), line=ln)
            with at_(p.c, -80, -104, 0, .42):
                p.shape([(-58, -92), (-52, -40), (-26, -2), (26, -2), (52, -40), (58, -92)], "#EEF4F6", 11, "#D3E0E5", (-14, -4), ln)
        elif pose == "duck":
            for d in (0, 26):
                p.limb([(4 + d, -46), (-30 + d, -90), (-8 + d, -152)], [28, 25, 20], col, 5, sd, (-5, -6), line=ln)
        p.shape([(-150, 24), (-30, 24), (-30, 38), (-150, 38)], "#DCE6EA", 5, "#C3D0D6", (0, -6), ln, curve=False)
        p.line([(-92, 40), (-92, 186)], 11, ln, taper=(0, 0)); p.line([(-130, 192), (-92, 176), (-52, 192)], 8, ln)


def shadow(p, x, y, rx, ry, a=.30):
    p.fill(p.ellipse(x, y, rx, ry), "#5F7888", a)


def table(p, x, top, base, rx=215, tilt=0.0, bolts=False, napkin=False, bk=None, w=9):
    """Round pedestal table. Returns the tabletop y."""
    shadow(p, x + 14, base + 8, rx * .92, 34)
    with at_(p.c, x, base, tilt):
        t = top - base
        for dx, dy, bnd in ((-150, 0, -1), (150, 0, 1), (18, 26, 0)):      # feet
            p.limb([(0, -52), (dx * .45, -40), (dx * .85, -14 + dy), (dx, -4 + dy)], [40, 34, 30, 34], P["wood"], w, P["wood_s"], (-6, -8), round_end=.9)
            if bolts:
                bx, by = dx * .86, -20 + dy
                p.shape(p.ellipse(bx, by, 17, 8), P["steel_l"], 5, P["steel"], (-2, -5))
                p.shape([(bx - 11, by - 3), (bx - 9, by - 17), (bx + 9, by - 17), (bx + 11, by - 3)], P["steel_l"], 5, P["steel"], (-5, 0), curve=False)
                p.line([(bx - 5, by - 13), (bx - 5, by - 6)], 3, "#FFFFFF")
        p.limb([(0, -46), (0, t * .5), (0, t + 30)], [44, 36, 48], P["wood"], w, P["wood_s"], (-9, 0))
        p.line([(-13, t * .85), (-11, t * .4), (-14, -70)], 5, "#DCE6EB")
        p.shape([(-52, t + 44), (52, t + 44), (74, t + 22), (-74, t + 22)], P["wood_s"], w * .8, curve=False)
        # top slab with a thin rim
        q = [(-rx, t), (-rx * .7, t + 22), (0, t + 33), (rx * .7, t + 22), (rx, t), (rx, t + 16), (rx * .7, t + 40), (0, t + 52), (-rx * .7, t + 40), (-rx, t + 16)]
        p.shape(p.ellipse(0, t + 17, rx, 34), P["wood_s"], w)
        p.shape(p.ellipse(0, t, rx, 32), "#DCE7EB", w, "#C3D1D8", (-4, -9))
        p.line([(-rx * .62, t - 12), (-rx * .1, t - 19), (rx * .3, t - 17)], 4, "#FFFFFF")
        p.line([(-rx * .3, t + 12), (rx * .1, t + 16), (rx * .5, t + 9)], 3.2, "#A9BAC3")
        if napkin:
            p.shape([(-196, 2), (-184, -16), (-128, -17), (-118, 0)], "#FFFFFF", 6, "#CFDCE2", (-3, -7), curve=False)
            p.line([(-188, -7), (-122, -8)], 3.4)
            p.line([(-196, 2), (-210, -5)], 5)


def chair(p, x, seat, base, s=1.0, w=9, flip=False):
    with at_(p.c, x, seat, 0, -s if flip else s, s):
        h = (base - seat) / s
        for a, b in ((-74, -92), (66, 92), (40, 58)):
            p.limb([(a, 6), ((a + b) / 2, h * .5), (b, h)], [22, 18, 16], P["wood_s"] if a == 40 else P["wood"], w * .85, P["wood_s"], (-5, 0))
        p.limb([(72, 6), (98, -110), (92, -248)], [22, 20, 18], P["wood"], w * .85, P["wood_s"], (-5, 0))
        p.shape([(-98, -8), (84, -10), (92, 8), (70, 22), (-88, 20)], P["wood"], w * .9, P["wood_s"], (0, -9))


def table_cups(p, x, y, empties=3, full=2, jump=0.0, seed=0):
    r = np.random.default_rng(seed)
    for i in range(empties):
        cup(p, x - 128 + r.uniform(-3, 3) * jump * 3, y - 2 - i * 35 - jump * 9 * i, .05 * jump * (-1) ** i, .62, empty=True, w=6.5, handle=-1)
    for i in range(full):
        cup(p, x + 106 + i * 62, y + 2 - i * 8 - jump * 7 * (1 + i), .08 * jump * (-1) ** i, .6, slosh=6 * jump * (-1) ** i, w=6.5)


def parcel(p, x, y, s=1.0, open_=False, w=8):
    with at_(p.c, x, y, 0, s):
        shadow(p, 8, 2, 120, 18)
        p.shape([(-104, -112), (92, -112), (92, 0), (-104, 0)], "#AEB9C6", w, "#93A1B1", (-14, 0), curve=False)
        p.shape([(-22, -112), (12, -112), (12, 0), (-22, 0)], "#C9D3DC", w * .5, curve=False)
        with at_(p.c, 52, -46, 0, .26):
            p.fill([(-90, -36), (80, -40), (92, 30), (38, 44), (52, 130), (-10, 134), (-20, 42), (-90, 36)], INK, curve=False); p.fill([(-190, -9), (-88, -10), (-88, 10), (-190, 9)], INK, curve=False)
        if open_:
            p.shape([(-104, -112), (-150, -166), (-132, -180), (-84, -114)], "#C2CCD6", w, curve=False); p.shape([(92, -112), (146, -158), (130, -174), (70, -114)], "#C2CCD6", w, curve=False)


def grade(img, vig=.10, grain=3.2, seed=5):
    """Paper grain and a gentle cool window light; neutral-to-cool only."""
    a = np.asarray(img, float)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    g = np.random.default_rng(seed).normal(0, grain, (h // 2 + 1, w // 2 + 1)).repeat(2, 0).repeat(2, 1)[:h, :w]
    d = np.hypot((x / w - .45) * .9, (y / h - .45))
    m = 1 - vig * np.clip((d - .3) / .5, 0, 1) ** 1.6
    a = a * m[..., None] + g[..., None]
    return np.clip(a, 0, 255).astype("uint8")
