"""Character and prop drawings for E001. One set of drawing functions is reused in every shot."""
import math
import numpy as np
from ink import INK, at_, mix, smooth

P = dict(skin="#F3D3CB", skin_s="#DDAFAE", blush="#E58F95", nose="#EDB4B0", teal="#008E91", teal_s="#006C78",
         tee="#EAF1F3", trou="#3B4A63", trou_s="#2A354B", shoe="#22262E", sole="#DDE6EA", strap="#5C4A57",
         plum="#93426C", plum_s="#6E2F55", nskin="#B98476", nskin_s="#98655D", hair="#3B2B3D", hair_l="#5B455D",
         cup="#E4473F", cup_s="#B92F36", cof="#4A2B2C", cof_l="#7B4B47", china="#F4F8FA", china_s="#C3D0D8",
         wood="#B4C3CC", wood_s="#8FA2AF", steel="#8796A5", steel_l="#DCE6EC", book="#3E5C8A", book_s="#2C4469")


# ---------------------------------------------------------------- hands
HANDS = {  # finger polylines in local units; wrist at origin, palm toward +x, thumb toward -y
    "open": ([[(40, -20), (66, -36), (88, -46)], [(46, -6), (78, -12), (104, -15)], [(44, 9), (76, 12), (100, 17)], [(36, 21), (62, 32), (80, 42)]], [(14, -20), (24, -46), (40, -64)]),
    "press": ([[(40, -20), (68, -22), (90, -10)], [(46, -6), (78, -8), (100, 5)], [(44, 9), (74, 8), (94, 19)], [(36, 21), (62, 24), (78, 33)]], [(14, -20), (34, -42), (58, -40)]),
    "grip": ([[(38, -18), (62, -14), (68, 10)], [(42, -5), (70, 0), (73, 24)], [(40, 8), (65, 14), (66, 36)], [(32, 20), (54, 27), (54, 45)]], [(10, -20), (34, -38), (62, -34)]),
    "fist": ([[(36, -17), (59, -18), (61, -12)], [(40, -4), (65, -4), (66, 2)], [(38, 9), (62, 10), (62, 15)], [(30, 21), (52, 23), (52, 27)]], [(8, -20), (32, -31), (56, -22)]),
    "point": ([[(40, -18), (74, -24), (112, -28)], [(40, -3), (62, -2), (63, 4)], [(38, 10), (60, 11), (60, 16)], [(30, 21), (50, 23), (50, 27)]], [(8, -20), (32, -33), (58, -24)]),
    "ok": ([[(40, -18), (66, -34), (72, -58), (56, -68)], [(46, -5), (78, -14), (102, -28)], [(44, 9), (78, 8), (106, 2)], [(36, 21), (66, 28), (88, 30)]], [(12, -20), (24, -48), (52, -68)]),
    "hold": ([[(36, -20), (62, -26), (78, -14)], [(42, -6), (68, -8), (82, 4)], [(40, 8), (64, 8), (77, 18)], [(32, 20), (52, 23), (64, 31)]], [(12, -20), (30, -42), (54, -46)]),
}


def hand(p, x, y, rot, pose, s=1.0, flip=False, skin="skin", w=6.0, behind=False):
    f, th = HANDS[pose]
    col, sd = P[skin], P[skin + "_s"]
    with at_(p.c, x, y, rot, s, -s if flip else s):
        lw = w / s
        p.limb(th, [24, 22, 18], col, lw, round_end=1.0)

        for k in (3, 2, 1, 0) if not behind else (0, 1, 2, 3):
            p.limb(f[k], [22, 21, 18], col, lw, round_end=1.0)
        palm = [(-14, -15), (12, -25), (38, -25), (47, -4), (42, 20), (24, 29), (-2, 22), (-16, 14)]
        q = p.shape(palm, col, 0, sd, (-6, -9))
        # palm outline only where it is not a finger root
        p.line([(38, -27), (12, -26), (-14, -16)], lw, taper=(.3, .1))
        p.line([(36, 27), (16, 29), (-4, 22), (-16, 14)], lw, taper=(.3, .1))



# ---------------------------------------------------------------- eyes and mouths
def eye(p, x, y, rx, ry, look=(0, 0), pup=11, up=0.0, lo=0.0, tilt=0.0, skin="skin", w=6, shine=True, ring=False):
    q = smooth(p.ellipse(0, 0, rx, ry), True)
    with at_(p.c, x, y):
        p.shape(q, "#FFFFFF", 0, "#D3E0E8", (-3, -8), curve=False)
        p.c.save(); p.clip(q)
        px, py = look[0] * (rx - pup * .8), look[1] * (ry - pup * .8)
        if ring:
            p.line(p.ellipse(px, py, pup + 7, pup + 7), 3, "#6C8794", closed=True)
        p.fill(p.ellipse(px, py, pup, pup * 1.12), INK)
        if shine and pup > 7:
            p.fill(p.ellipse(px - pup * .32, py - pup * .4, pup * .3, pup * .3), "#FFFFFF")
        if up:
            yy = -ry + 2 * ry * up
            lid = [(-rx - 9, -ry - 12), (rx + 9, -ry - 12), (rx + 9, yy + tilt * rx), (0, yy + 5), (-rx - 9, yy - tilt * rx)]
            p.path(np.array(lid)); p.color(mix(P[skin], P[skin + "_s"], .55)); p.c.fill()
            p.line([lid[4], lid[3], lid[2]], w * .95, taper=(0, 0))
        if lo:
            yy = ry - 2 * ry * lo
            p.path(np.array([(-rx - 9, ry + 12), (rx + 9, ry + 12), (rx + 9, yy + 4), (0, yy - 4), (-rx - 9, yy + 4)]))
            p.color(P[skin]); p.c.fill()
            p.line([(-rx - 9, yy + 4), (0, yy - 4), (rx + 9, yy + 4)], w * .7, taper=(0, 0))
        p.c.restore()
        p.line(q, w, closed=True, curve=False)


def mouth(p, kind, x, y, s=1.0, w=6, skin="skin"):
    with at_(p.c, x, y, 0, s):
        lw = w / s
        if kind == "grit":        # clenched and vibrating
            q = p.shape([(-46, -10), (-20, -19), (18, -17), (46, -8), (50, 8), (22, 21), (-18, 22), (-48, 11)], "#FFFFFF", lw * 1.05, "#CBD8DF", (0, -9))
            p.c.save(); p.clip(q)
            p.line([(-50, 2), (-25, -3), (0, 4), (25, -2), (52, 3)], lw * .7, taper=(0, 0))
            for a in (-30, -13, 4, 21, 36):
                p.line([(a, -22), (a + 1, 24)], lw * .55, taper=(0, 0))
            p.c.restore()
        elif kind == "wobble":    # confused squiggle
            p.line([(-46, 6), (-30, -9), (-13, 7), (4, -8), (20, 8), (36, -5), (48, 4)], lw * 1.25)
            p.line([(52, -4), (57, 4), (54, 12)], lw * .7)
        elif kind == "smile_dead":
            p.line([(-50, -14), (-34, 4), (-4, 12), (26, 5), (46, -16)], lw * 1.3)
            p.line([(-58, -10), (-52, -18), (-44, -18)], lw * .8)
            p.line([(40, -21), (49, -20), (54, -11)], lw * .8)
            p.line([(-14, 26), (-2, 29), (10, 25)], lw * .7)
        elif kind == "bliss":
            p.line([(-42, -10), (-26, 7), (0, 13), (24, 7), (42, -12)], lw * 1.3)
            p.line([(36, -18), (46, -16), (50, -6)], lw * .8)
        elif kind == "roar":
            q = p.shape([(-52, -34), (-14, -46), (32, -42), (56, -18), (50, 34), (22, 62), (-18, 62), (-48, 32)], "#6B2130", lw * 1.15)
            p.c.save(); p.clip(q)
            p.fill([(-60, -52), (62, -56), (60, -14), (24, -23), (-14, -24), (-58, -14)], "#FFFFFF")
            for a in (-34, -14, 7, 28, 44):
                p.line([(a, -50), (a, -20)], lw * .5, "#8FA2AF", taper=(0, 0))
            p.fill([(-38, 48), (-10, 28), (22, 32), (42, 54), (14, 80), (-24, 78)], "#D9626C")
            p.c.restore()
            p.line(q, lw * 1.15, closed=True, curve=False)
        elif kind == "tiny":
            p.line([(-13, 1), (0, -3), (14, 2)], lw * 1.1)
        elif kind == "chatter":   # neighbor trembling
            q = p.shape([(-32, -9), (0, -14), (32, -9), (35, 6), (18, 15), (-16, 15), (-35, 6)], "#FFFFFF", lw)
            p.c.save(); p.clip(q)
            p.line([(-36, 0), (-22, 6), (-9, -4), (5, 6), (19, -4), (36, 2)], lw * .8, taper=(0, 0))
            p.c.restore()


# ---------------------------------------------------------------- courier head (faces left; origin near the jaw centre)
def courier_head(p, x, y, rot=0, s=1.0, ex=None, flip=False, w=8.0, sq=(1, 1), jitter=0):
    e = dict(near=dict(look=(-.4, .3), pup=11, up=0, lo=0, tilt=0), far=None, brow=((-20, -78, -8), (-88, -80, 6)),
             mouth="wobble", mouth_at=(-34, 74), wave=0, blush=0, cap=0, cap_rot=0, sweat=False)
    e.update(ex or {})
    e["far"] = e["far"] or e["near"]
    with at_(p.c, x, y, rot, (-s if flip else s) * sq[0], s * sq[1]):
        lw = w / s
        # hair behind
        p.shape([(46, -52), (84, -40), (112, -30), (92, -16), (116, 2), (90, 8), (100, 30), (70, 26), (52, 0)], P["hair"], lw * .8)
        # ear
        p.shape([(58, -8), (78, -22), (96, -10), (94, 18), (76, 34), (60, 24)], P["skin"], lw, P["skin_s"], (-5, -6))
        p.line([(72, -4), (84, 0), (80, 16)], lw * .6)
        wv = e["wave"]
        face = [(-82, -88), (-92, -34), (-90, 14), (-101 - wv, 44), (-90 - wv * .3, 72), (-72 - wv, 96), (-36, 118 + wv * .4),
                (4, 120), (38, 104), (58 + wv, 74), (66, 36), (74, 0), (76, -62), (50, -108), (-20, -116)]
        p.shape(face, P["skin"], lw * 1.1, P["skin_s"], (-14, -16))
        if e["blush"]:
            for bx, by in ((28, 46), (-86, 52)):
                p.fill(p.ellipse(bx, by, 22, 13), P["blush"], .65 * e["blush"])
        if wv:
            for a in (0, 1):
                p.line([(40 - a * 15, 52 + a * 6), (30 - a * 15, 68), (39 - a * 15, 82), (28 - a * 15, 96)], lw * .55)
        # far eye then near eye
        eye(p, -76, -20, 27, 41, w=lw, **e["far"])
        eye(p, -22, -17, 36, 46, w=lw, **e["near"])
        p.line([(4, 32), (-12, 40), (-34, 38)], lw * .5)
        mouth(p, e["mouth"], *e["mouth_at"], 1.0, lw)
        # big soft nose
        p.shape([(-52, 6), (-78, 4), (-112, 14), (-134, 34), (-128, 56), (-102, 64), (-72, 58), (-52, 42)], P["nose"], 0, "#D98F92", (-6, -10))
        p.line([(-52, 2), (-78, 3), (-112, 13), (-135, 34), (-129, 56), (-102, 65), (-72, 59), (-55, 46)], lw * 1.1, taper=(.18, .18))
        p.fill(p.ellipse(-112, 27, 10, 5, -.4), "#FBE6E2")
        # cap
        cy = -34 - e["cap"]
        with at_(p.c, 0, cy, e["cap_rot"]):
            p.shape([(-92, -56), (-94, -92), (-72, -128), (-22, -146), (36, -138), (74, -108), (86, -62), (58, -50), (-20, -62)], P["teal"], lw * 1.1, P["teal_s"], (-15, -17))
            p.line([(-22, -146), (-38, -118), (-42, -72)], lw * .55)
            p.line([(36, -138), (44, -108), (42, -64)], lw * .55)
            p.fill(p.ellipse(-20, -148, 12, 7), P["teal_s"]); p.line(p.ellipse(-20, -148, 12, 7), lw * .7, closed=True)
            p.shape([(-40, -72), (-92, -78), (-140, -64), (-170, -42), (-150, -36), (-100, -48), (-50, -50), (8, -48), (34, -56), (8, -68)], P["teal_s"], lw * 1.05, mix(P["teal_s"], INK, .4), (0, -9))
        # brows sit over everything, free to leave the face
        for (bx, by, tilt), L, th in zip(e["brow"], (36, 23), (20, 17)):
            p.line([(bx - L, by + tilt), (bx - L * .2, by - 7 - abs(tilt) * .15), (bx + L, by - tilt)], th, P["hair"], taper=(.35, .5), pressure=.12)
        if e.get("drop"):
            p.shape([(48, -36), (62, -8), (52, 8), (38, 2), (38, -14)], "#BFE3EF", lw * .7)


# ---------------------------------------------------------------- neighbor head (drawn facing left; flip to face right)
def neighbor_head(p, x, y, rot=0, s=1.0, ex=None, flip=True, w=8.0, sq=(1, 1)):
    e = dict(near=dict(look=(-.3, .3), pup=9, up=.45, lo=0, tilt=0), far=None, brow=((-20, -40, 0), (-70, -39, 0)), mouth="tiny", mouth_at=(-44, 52), bun=0, hairout=0)
    e.update(ex or {})
    e["far"] = e["far"] or e["near"]
    with at_(p.c, x, y, rot, (-s if flip else s) * sq[0], s * sq[1]):
        lw = w / s
        b = e["bun"]
        p.shape([(6 + b, -128), (34 + b, -142), (62 + b, -128), (66 + b, -100), (44 + b, -82), (12 + b, -90), (0 + b, -110)], P["hair"], lw, mix(P["hair"], "#000000", .3), (-7, -8))
        p.line([(18 + b, -122), (36 + b, -128), (50 + b, -114), (38 + b, -102)], lw * .5, P["hair_l"])
        p.shape([(-92, -28), (-96, 6), (-94, 36), (-78, 62), (-44, 78), (4, 78), (48, 64), (76, 32), (84, -8), (66, -56), (10, -80), (-54, -72)], P["nskin"], lw * 1.1, P["nskin_s"], (-12, -13))
        # hair mass with a swept fringe
        p.shape([(-92, -28), (-84, -64), (-48, -90), (8, -98), (62, -78), (90, -36), (92, 8), (82, 44), (66, 52), (62, 8), (48, -32), (14, -54), (-26, -61), (-66, -50)], P["hair"], lw * 1.05, mix(P["hair"], "#000000", .3), (-10, -10))
        for a in (0, 1, 2):
            p.line([(-58 + a * 36, -62 - a * 3), (-10 + a * 26, -76 + a * 5), (36 + a * 14, -58 + a * 14)], lw * .45, P["hair_l"])
        if e["hairout"]:
            for a in ((-60, -84, -76, -112), (-20, -96, -24, -128), (80, -56, 112, -72), (92, -12, 124, -14), (84, 34, 112, 48)):
                p.line([(a[0], a[1]), ((a[0] + a[2]) / 2 + 6, (a[1] + a[3]) / 2), (a[2], a[3])], lw * .8, P["hair"], taper=(0, .7))
        p.shape([(56, 2), (74, -8), (84, 8), (76, 28), (58, 26)], P["nskin"], lw * .9, P["nskin_s"], (-4, -5))
        eye(p, -70, -2, 20, 27, skin="nskin", w=lw, **e["far"])
        eye(p, -22, 0, 27, 31, skin="nskin", w=lw, **e["near"])
        for (bx, by, t), L in zip(e["brow"], (25, 18)):
            p.line([(bx - L, by + t), (bx, by - 4), (bx + L, by - t)], 9, INK, taper=(.4, .5), pressure=.1)
        mouth(p, e["mouth"], *e["mouth_at"], .85, lw, "nskin")
        p.shape([(-56, 16), (-74, 14), (-90, 24), (-84, 38), (-62, 38), (-50, 30)], P["nskin"], 0, P["nskin_s"], (-3, -6))
        p.line([(-58, 13), (-76, 13), (-91, 24), (-84, 39), (-64, 38)], lw, taper=(.3, .3))


# ---------------------------------------------------------------- bodies
def torso(p, spine, widths, col, shade, w=9, kind="jacket"):
    out, at = p.tube(spine, widths)     # spine runs hip -> neck
    p.shape(out, col, w, shade, (-20, -16), curve=False)
    if kind == "jacket":
        p.line([at(.04, -.42), at(.35, -.5), at(.7, -.5), at(.96, -.45)], w * .6, taper=(0, .1))
        for t in (.22, .45, .68):
            b = at(t, -.28); p.fill(p.ellipse(*b, 6, 6), "#DCEBEE"); p.line(p.ellipse(*b, 6, 6), 3, closed=True)
        p.line([at(.12, 1), at(.15, .5), at(.11, .1), at(.13, -.42)], w * .55, taper=(.1, .3))
        p.line([at(.33, .98), at(.38, .62), at(.36, .4)], w * .55, taper=(.1, .7))
    else:
        p.line([at(.02, -.45), at(.4, -.55), at(.8, -.4)], w * .55, taper=(0, .4))
        for t in (.25, .48):
            b = at(t, -.32); p.fill(p.ellipse(*b, 8, 8), "#D9A9C4"); p.line(p.ellipse(*b, 8, 8), 3.5, closed=True)
        p.line([at(.18, .97), at(.3, .7), at(.26, .5)], w * .55, taper=(.1, .7))
    return at


def sleeve(p, a, b, c, col, shade, W=(66, 56, 44), w=8, bend=.35, cuff=True):
    a, b, c = map(np.asarray, (a, b, c))
    m1, m2 = a + (b - a) * .55, b + (c - b) * .5
    d = b - (a + c) / 2
    L = np.linalg.norm(d) + 1e-6
    b2 = b
    at = p.limb([a, m1 + d / L * 5, b2, m2 + d / L * 3, c], W, col, w, shade, (-9, -12), open_at=W[0] * .56)
    # elbow wrinkles on the inside of the bend
    cr = np.cross(np.append(b - a, 0), np.append(c - b, 0))[2]
    sd = 1 if cr > 0 else -1
    n = at(.5, 0) - at(.5, sd)
    e0 = at(.5, sd * .62)
    p.line([e0, e0 + n * .5 + (3, -4), e0 + n * .85], w * .6, taper=(.05, .7))
    p.line([e0 + (at(.6, 0) - at(.5, 0)) * .5, e0 + (at(.6, 0) - at(.5, 0)) * .5 + n * .45], w * .5, taper=(.05, .7))
    if cuff:
        p.line([at(.93, -.95), at(.945, 0), at(.93, .95)], w * .7, taper=(0, 0))
    return at


def shoe(p, x, y, rot=0, s=1.0, flip=False, w=8, bend=0):
    """Heel at the origin side, toe toward -x. bend lifts the heel while the toe stays planted."""
    with at_(p.c, x, y, 0, -s if flip else s, s):
        r = bend
        # toe pivot at (-70, 0)
        def T(q, k=1):
            q = np.asarray(q, float); out = []
            for a, b in q:
                if a > -62:
                    dx, dy = a + 62, b
                    ca, sa = math.cos(-r), math.sin(-r)
                    a, b = -62 + dx * ca - dy * sa, dx * sa + dy * ca
                out.append((a, b))
            return out
        p.shape(T([(30, -12), (32, -46), (6, -66), (-24, -58), (-50, -42), (-88, -36), (-108, -20), (-106, -8), (-60, -8), (-10, -8)]), P["shoe"], w, "#12151B", (-4, -12))
        p.shape(T([(34, -14), (34, 0), (0, 1), (-60, 1), (-108, 1), (-112, -12), (-60, -13), (0, -14)]), P["sole"], w * .8)
        for a in (0, 1, 2):
            p.line(T([(-34 + a * 13, -52 - a * 4), (-44 + a * 13, -38 - a * 4)]), w * .5, "#C9D5DA")
        return T


def leg(p, hip, knee, ankle, W=(118, 96, 74), w=9):
    hip, knee, ankle = map(np.asarray, (hip, knee, ankle))
    k = p.limb([hip, hip + (knee - hip) * .55, knee, knee + (ankle - knee) * .5, ankle], W, P["trou"], w, P["trou_s"], (-12, -14))
    for t, s0 in ((.47, .1), (.54, .0)):
        p.line([k(t, s0 + .45), k(t + .015, s0), k(t - .01, s0 - .4)], w * .5, "#1A2130", taper=(.4, .7))
    p.line([k(.92, -.95), k(.94, 0), k(.92, .95)], w * .6, "#1A2130", taper=(0, 0))
    return k


# ---------------------------------------------------------------- props
def splash(p, x, y, h, s=1.0, w=6, seed=0):
    """Coffee crown leaping from the cup."""
    if h < 60:      # low slosh: one curling lip and two loose drops
        with at_(p.c, x, y, 0, s):
            p.shape([(-50, 4), (-58, -14), (-70, -h * .8), (-46, -h * .62), (-22, -20), (4, -h * .5), (22, -h * 1.05), (32, -h * .5), (50, -14), (48, 4), (0, 11)], P["cof"], w, mix(P["cof"], "#000000", .35), (-6, -5))
            p.line([(-52, -h * .5), (-42, -12)], w * .6, P["cof_l"])
            for dx, dy, r in ((-58, -h * 1.6, 9), (36, -h * 1.9, 8)):
                p.shape([(dx, dy - r * 1.5), (dx + r, dy + r * .2), (dx, dy + r), (dx - r, dy + r * .2)], P["cof"], w * .7)
        return
    with at_(p.c, x, y, 0, s):
        q = [(-46, 4), (-56, -26), (-78, -h * .55), (-60, -h * .5), (-44, -34), (-30, -h * .8), (-16, -h * 1.02), (-10, -h * .72), (-6, -40),
             (14, -h * .62), (34, -h * .95), (36, -h * .6), (30, -30), (52, -h * .45), (76, -h * .52), (60, -24), (46, 4), (0, 12)]
        p.shape(q, P["cof"], w, mix(P["cof"], "#000000", .35), (-6, -5))
        p.line([(-24, -h * .7), (-22, -h * .4), (-26, -18)], w * .7, P["cof_l"])
        p.line([(30, -h * .74), (27, -h * .42), (18, -16)], w * .7, P["cof_l"])
        for dx, dy, r in ((-88, -h * .86, 8), (-14, -h * 1.24, 10), (48, -h * 1.17, 7), (92, -h * .75, 9), (8, -h * 1.45, 6)):
            p.shape([(dx, dy - r * 1.5), (dx + r, dy + r * .2), (dx, dy + r), (dx - r, dy + r * .2)], P["cof"], w * .7)
            p.fill(p.ellipse(dx - r * .25, dy - r * .1, r * .25, r * .3), "#C9A39E")


def cup(p, x, y, rot=0, s=1.0, level=0.0, slosh=0.0, w=7, splash_h=0, handle=1, empty=False):
    """Origin = bottom centre."""
    with at_(p.c, x, y, rot, s):
        lw = w / s
        hx = handle
        p.line([(48 * hx, -74), (82 * hx, -76), (88 * hx, -46), (66 * hx, -26), (42 * hx, -30)], 19, INK, taper=(0, 0), pressure=.05)
        p.line([(48 * hx, -74), (81 * hx, -75), (86 * hx, -46), (65 * hx, -28), (42 * hx, -31)], 8.5, P["cup"], taper=(0, 0), pressure=.05)
        body = [(-58, -92), (-55, -52), (-42, -16), (-26, -2), (26, -2), (42, -16), (55, -52), (58, -92), (0, -88)]
        p.shape(body, P["cup"], lw, P["cup_s"], (-15, -4))
        p.fill([(-44, -76), (-38, -76), (-33, -34), (-40, -44)], "#F39A92")
        rim = p.ellipse(0, -92, 59, 15)
        p.shape(rim, "#C63A38" if not empty else "#A92B33", lw)
        if not empty:
            p.c.save(); p.clip(smooth(rim, True))
            p.fill([(-64, -90 + slosh), (-20, -93 + slosh * .2), (20, -89 - slosh * .3), (64, -90 - slosh), (64, -70), (-64, -70)], P["cof"])
            p.line([(-38, -86 + slosh * .6), (-6, -83), (30, -85 - slosh * .5)], 3.2, P["cof_l"])
            p.c.restore()
            p.line(rim, lw, closed=True)
        if splash_h:
            splash(p, 0, -92, splash_h, 1.0, lw)
            p.line([(-59, -92), (-40, -80), (0, -76), (40, -80), (59, -92)], lw, taper=(0, 0))


def saucer(p, x, y, rot=0, s=1.0, w=7):
    with at_(p.c, x, y, rot, s):
        p.shape([(-88, -8), (-40, -16), (40, -16), (88, -8), (60, 6), (30, 10), (-30, 10), (-60, 6)], P["china"], w / s, P["china_s"], (-3, -8))
        p.line([(-54, -7), (0, -2), (54, -7)], w * .5 / s, "#8FA2AF")


def steam(p, x, y, h=150, s=1.0, a=.8, lean=0):
    for i, (dx, ph) in enumerate(((-22, 0), (6, 1.4), (30, 2.6))):
        pts = [(x + s * (dx + 15 * math.sin(ph + t * 5) + lean * t * t), y - s * h * (t * (1 - .14 * i) + .05 * i)) for t in np.linspace(0, 1, 7)]
        p.line(pts, 13 * s, "#FFFFFF", a * .8, taper=(.4, .6))
        p.line([(u + 7 * s, v) for u, v in pts], 3.2 * s, "#8FA6B1", a, taper=(.4, .6))


def vib(p, x, y, r, a0, a1, n=2, gap=17, w=5, col=INK, a=1):
    """Vibration brackets around a shaking object."""
    for k in range(n):
        R = r + k * gap
        t = np.linspace(a0 + k * .06, a1 - k * .06, 9)
        p.line([(x + R * math.cos(u), y + R * math.sin(u)) for u in t], w * (1 - .2 * k), col, a, taper=(.35, .35))


def driver(p, x, y, rot=0, s=1.0, w=8, flip=False, spin=False):
    """Cordless power driver; origin at the grip, nose toward -x."""
    with at_(p.c, x, y, rot, s, -s if flip else s):
        lw = w / s
        p.shape([(-22, 44), (30, 40), (52, 118), (-14, 124)], "#4A5C78", lw, "#33425A", (-9, -6))        # grip
        p.shape([(-42, 118), (66, 110), (74, 158), (-38, 166)], "#2C3749", lw, "#1B2230", (-8, -8))       # battery
        p.line([(-22, 136), (52, 130)], 6, P["cup"], taper=(.1, .1))
        p.shape([(-96, -38), (10, -46), (76, -36), (96, 0), (78, 38), (4, 48), (-92, 38)], P["teal"] if False else "#5C7494", lw * 1.1, "#41566F", (-10, -16))
        for a in (30, 46, 62):
            p.line([(a, -20), (a + 3, 18)], lw * .7)
        p.shape([(-134, -26), (-96, -34), (-96, 34), (-134, 26)], P["steel"], lw, "#667583", (0, -12))
        p.shape([(-170, -13), (-134, -19), (-134, 19), (-170, 13)], P["steel_l"], lw * .9, P["steel"], (0, -7))
        p.shape([(-246, -7), (-170, -8), (-170, 8), (-246, 7), (-254, 0)], P["steel_l"], lw * .85, P["steel"], (0, -5), curve=False)
        p.shape([(-38, 48), (-22, 44), (-20, 72), (-34, 70)], P["cup"], lw * .8)                            # trigger
        if spin:
            for a in (0, 1, 2):
                p.line([(-240 + a * 24, -24 - 4 * a), (-228 + a * 24, 0), (-240 + a * 24, 24 + 4 * a)], lw * .6)


def book(p, x, y, rot=0, s=1.0, w=7):
    with at_(p.c, x, y, rot, s):
        p.shape([(-90, -20), (90, -20), (90, 20), (-90, 20)], P["china"], w / s, P["china_s"], (0, -12), curve=False)
        for a in (-8, 2, 11):
            p.line([(-78, a), (84, a)], 2.6, "#8FA2AF")
        p.shape([(-98, -32), (94, -32), (94, -20), (-98, -20)], P["book"], w / s, P["book_s"], (0, -5), curve=False)
        p.shape([(-98, 20), (94, 20), (94, 32), (-98, 32)], P["book"], w / s, P["book_s"], (0, -5), curve=False)
        p.shape([(-104, -30), (-90, -32), (-90, 32), (-104, 30)], P["book_s"], w / s, curve=False)


def open_book(p, x, y, rot=0, s=1.0, w=7):
    with at_(p.c, x, y, rot, s):
        p.shape([(-78, -58), (0, -44), (78, -58), (84, 40), (0, 54), (-84, 40)], P["book"], w / s, P["book_s"], (-8, -10), curve=False)
        p.line([(0, -44), (2, 5), (0, 54)], w * .8 / s, taper=(0, 0))
        p.line([(-56, -22), (-26, -16)], w * .8 / s, "#A9BFD8"); p.line([(-54, -6), (-32, -2)], w * .6 / s, "#A9BFD8")
