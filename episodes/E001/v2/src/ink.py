"""Hand-drawn ink primitives: organic outlines, tapered brush strokes, bendable tubes."""
import math
import cairo
import numpy as np
from shapely.geometry import MultiPoint, Point
from shapely.ops import unary_union

INK = "#22262E"


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return "#%02X%02X%02X" % tuple(round(255 * (x + (y - x) * t)) for x, y in zip(a, b))


def smooth(pts, closed=False, step=5.0):
    """Centripetal-like Catmull-Rom curve through the points, evenly resampled."""
    p = np.asarray(pts, float)
    n = len(p)
    if n < 3 and not closed:
        d = np.linalg.norm(p[-1] - p[0])
        k = max(2, int(d / step))
        return p[0] + (p[-1] - p[0]) * np.linspace(0, 1, k)[:, None]
    out = []
    for i in range(n if closed else n - 1):
        if closed:
            a, b, c, d = p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]
        else:
            a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n - 1)]
        L = np.linalg.norm(c - b)
        # limit tangents so tight corners do not loop
        m1, m2 = (c - a) / 2, (d - b) / 2
        for m in (m1, m2):
            q = np.linalg.norm(m)
            if q > L * 1.15 and q > 0:
                m *= L * 1.15 / q
        t = np.linspace(0, 1, max(3, int(L / step) + 1), endpoint=False)[:, None]
        out.append((2 * t**3 - 3 * t**2 + 1) * b + (t**3 - 2 * t**2 + t) * m1
                   + (-2 * t**3 + 3 * t**2) * c + (t**3 - t**2) * m2)
    r = np.vstack(out)
    return r if closed else np.vstack([r, p[-1]])


def normals(q, closed=False):
    if closed:
        t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    else:
        t = np.gradient(q, axis=0)
    ln = np.linalg.norm(t, axis=1, keepdims=True)
    ln[ln == 0] = 1
    t = t / ln
    return np.stack([-t[:, 1], t[:, 0]], 1)


class Pen:
    def __init__(self, ctx, seed=1):
        self.c = ctx
        self.seed = seed
        self.k = 0

    def _rng(self):
        self.k += 1
        return np.random.default_rng(self.seed * 100003 + self.k)

    def noise(self, n, amp, scale=26, closed=False):
        r = self._rng()
        m = max(4, int(n / scale) + 2)
        v = r.uniform(-1, 1, m)
        if closed:
            v[-1] = v[0]
        x = np.linspace(0, m - 1, n)
        i = np.minimum(x.astype(int), m - 2)
        f = x - i
        f = f * f * (3 - 2 * f)
        return amp * (v[i] * (1 - f) + v[i + 1] * f)

    def path(self, q, closed=True):
        self.c.new_path()
        self.c.move_to(*q[0])
        for x, y in q[1:]:
            self.c.line_to(x, y)
        if closed:
            self.c.close_path()

    def color(self, col, a=1.0):
        self.c.set_source_rgba(*rgb(col), a)

    def fill(self, pts, col, a=1.0, curve=True):
        q = smooth(pts, True) if curve else np.asarray(pts, float)
        self.path(q)
        self.color(col, a)
        self.c.fill()

    def line(self, pts, w=6, col=INK, a=1.0, taper=(0.25, 0.25), closed=False, wob=0.9, curve=True, pressure=0.22):
        """Brush stroke drawn as a filled ribbon with pressure variation."""
        q = smooth(pts, closed) if curve else np.asarray(pts, float)
        if len(q) < 2:
            return
        N = normals(q, closed)
        q = q + N * self.noise(len(q), wob, 22, closed)[:, None]
        t = np.linspace(0, 1, len(q))
        h = np.full(len(q), w / 2.0)
        if not closed:
            a0, a1 = taper
            if a0:
                h *= np.clip(t / a0, 0.16, 1) ** 0.7
            if a1:
                h *= np.clip((1 - t) / a1, 0.16, 1) ** 0.7
        h *= 1 + self.noise(len(q), pressure, 40, closed)
        if closed:  # heavier on the lower-right side, like an inked drawing
            h *= 1 + 0.26 * (N[:, 0] * -0.5 + N[:, 1] * -0.8)
        self.color(col, a)
        L, R = q + N * h[:, None], q - N * h[:, None]
        if closed:
            self.c.save()
            self.c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            self.c.new_path()
            for ring in (L, R):
                self.c.move_to(*ring[0])
                for pt in ring[1:]:
                    self.c.line_to(*pt)
                self.c.close_path()
            self.c.fill()
            self.c.set_line_width(max(1.0, w * 0.55))   # core line hides pinholes at tight corners
            self.c.set_line_join(cairo.LINE_JOIN_ROUND)
            self.path(q)
            self.c.stroke()
            self.c.restore()
        else:
            self.path(np.vstack([L, R[::-1]]))
            self.c.fill()

    def shape(self, pts, col, w=7, shade=None, sh=(-12, -14), line=INK, closed_line=True, curve=True, light=None):
        """Flat color, soft-edged cel shadow offset toward the light, then an organic outline."""
        q = smooth(pts, True) if curve else np.asarray(pts, float)
        self.path(q)
        self.color(col)
        self.c.fill()
        if shade:
            self.c.save()
            self.path(q)
            self.c.clip()
            self.c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            self.color(shade)
            self.c.new_path()
            x0, y0 = q.min(0) - 60
            x1, y1 = q.max(0) + 60
            self.c.rectangle(x0, y0, x1 - x0, y1 - y0)
            s = q + np.array(sh)
            self.c.move_to(*s[0])
            for p in s[1:]:
                self.c.line_to(*p)
            self.c.close_path()
            self.c.fill()
            self.c.restore()
        if light:
            self.c.save()
            self.path(q)
            self.c.clip()
            self.path(q)
            self.color(light)
            self.c.set_line_width(w * 2.4)
            self.c.restore()
        if w and closed_line:
            self.line(q, w, line, closed=True, curve=False)
        return q

    def clip(self, q):
        self.path(q)
        self.c.clip()

    def tube(self, pts, widths, step=5.0, round_end=.55):
        """Outline and mapper for a bendable tapered tube. at(t, s): t along, s in [-1, 1] across."""
        q = smooth(pts, False, step)
        N = normals(q)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        t = seg / seg[-1]
        kn = np.linspace(0, 1, len(widths))
        # smooth interpolation of the width profile
        w = np.interp(t, kn, widths)
        k = max(3, len(w) // 8 | 1)
        w = np.convolve(np.pad(w, k // 2, mode="edge"), np.ones(k) / k, "valid") / 2
        L, R = q + N * w[:, None], q - N * w[:, None]

        # union of discs along the centreline: no self-intersections, even on sharp bends
        m = max(3, min(len(q), int(seg[-1] / max(6.0, w.min() * .45)) + 2))
        ix = np.unique(np.linspace(0, len(q) - 1, m).astype(int))
        D = [Point(*q[i]).buffer(max(w[i], .5), 16) for i in ix]
        g = unary_union([a.union(b).convex_hull for a, b in zip(D, D[1:])]).simplify(.25)
        out = np.array(g.exterior.coords)[:-1]
        d = np.linalg.norm(np.diff(np.vstack([out, out[:1]]), axis=0), axis=1)
        cs = np.r_[0, np.cumsum(d)]
        u = np.linspace(0, cs[-1], max(16, int(cs[-1] / step)), endpoint=False)
        ring = np.vstack([out, out[:1]])
        out = np.stack([np.interp(u, cs, ring[:, 0]), np.interp(u, cs, ring[:, 1])], 1)
        for _ in range(3):      # soften the creases slightly, like a brush would
            out = .25 * np.roll(out, 1, 0) + .5 * out + .25 * np.roll(out, -1, 0)

        def at(tt, s=0.0):
            i = np.interp(tt, t, np.arange(len(q)))
            a = int(i)
            b = min(a + 1, len(q) - 1)
            f = i - a
            P = q[a] * (1 - f) + q[b] * f
            n = N[a] * (1 - f) + N[b] * f
            ww = w[a] * (1 - f) + w[b] * f
            return P + n * ww * s
        return out, at

    def limb(self, pts, widths, col, w=7, shade=None, sh=(-9, -12), wrinkles=(), round_end=.55, open_at=None, line=INK):
        """open_at: leave the outline open around the root so the limb grows out of the body."""
        out, at = self.tube(pts, widths, round_end=round_end)
        if open_at is None:
            self.shape(out, col, w, shade, sh, line=line, curve=False)
        else:
            self.shape(out, col, 0, shade, sh, curve=False)
            root = np.asarray(pts[0], float)
            far = np.linalg.norm(out - root, axis=1) > open_at
            if far.any() and not far.all():
                k = int(np.argmax(~far & np.roll(far, 1)))
                o, f = np.roll(out, -k, 0), np.roll(far, -k)
                self.line(o[f], w, taper=(.05, .05), curve=False)
                self.fill(self.ellipse(*root, open_at * .98, open_at * .98), col)
            else:
                self.line(out, w, closed=True, curve=False)
        for t, side, ln in wrinkles:
            self.line([at(t, side), at(t + .03, side * .55), at(t + .015, side * (1 - ln))], w * .62, taper=(.1, .7))
        return at

    def ellipse(self, x, y, rx, ry, rot=0, n=26):
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        c, s = math.cos(rot), math.sin(rot)
        X, Y = rx * np.cos(a), ry * np.sin(a)
        return np.stack([x + X * c - Y * s, y + X * s + Y * c], 1)

    def hatch(self, q, angle, gap, w, col=INK, a=1.0, jitter=3):
        self.c.save()
        self.clip(q)
        c = q.mean(0)
        R = np.linalg.norm(q - c, axis=1).max() + 20
        d = np.array([math.cos(angle), math.sin(angle)])
        n = np.array([-d[1], d[0]])
        r = self._rng()
        for o in np.arange(-R, R, gap):
            p = c + n * (o + r.uniform(-jitter, jitter))
            self.line([p - d * R, p + d * R], w * r.uniform(.6, 1.2), col, a, curve=False)
        self.c.restore()


class at_:
    """Local transform context: with at_(ctx, x, y, rot, sx, sy)."""
    def __init__(self, c, x=0, y=0, rot=0, sx=1, sy=None):
        self.c, self.a = c, (x, y, rot, sx, sx if sy is None else sy)

    def __enter__(self):
        x, y, r, sx, sy = self.a
        self.c.save()
        self.c.translate(x, y)
        self.c.rotate(r)
        self.c.scale(sx, sy)

    def __exit__(self, *e):
        self.c.restore()
