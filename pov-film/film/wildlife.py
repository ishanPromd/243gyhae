"""A handful of crows that burst off the hut roof a second before the train is heard."""
import math
import numpy as np
import bpy
from . import geo, config as C, materials as M


def crow_mesh():
    b = geo.Builder()
    m = M.simple("CrowFeather", (0.007, 0.008, 0.012), 0.38, sheen=0.4, coat=0.2)
    pts = np.array([(0, 0.215, 0.022), (0, 0.185, 0.026), (0, 0.150, 0.034), (0, 0.120, 0.032), (0, 0.06, 0.010), (0, -0.02, 0.0), (0, -0.09, 0.004), (0, -0.14, 0.012), (0, -0.19, 0.016)])
    b.tube(pts, [0.003, 0.011, 0.025, 0.026, 0.040, 0.046, 0.034, 0.018, 0.006], m, 14)
    V, F = [], []
    for i in range(7):                                  # tail fan
        a = math.radians(-20 + 40 * i / 6)
        o = len(V)
        for u, w in ((0, 0.010), (0.7, 0.016), (1.0, 0.004)):
            L = 0.17 * u
            for sg in (-1, 1):
                V.append((math.sin(a) * L + sg * w, -0.14 - math.cos(a) * L, 0.014 + 0.001 * i))
        F += [(o, o + 1, o + 3, o + 2), (o + 2, o + 3, o + 5, o + 4)]
    b.raw(V, F, m)
    for s in (-1, 1):
        V, F = [], []
        n = 13
        for i in range(n):                               # inner vane
            u = i / (n - 1)
            x = s * (0.030 + 0.26 * u)
            lead = 0.075 + 0.055 * math.sin(u * math.pi * 0.8)
            ch = 0.175 * (1 - 0.15 * u)
            for k, (q, z) in enumerate(((0, 0.0), (0.18, 0.012), (0.55, 0.010), (1.0, -0.004))):
                V.append((x, lead - ch * q, 0.028 + z))
        for i in range(n - 1):
            for k in range(3):
                F.append((i * 4 + k, i * 4 + k + 1, (i + 1) * 4 + k + 1, (i + 1) * 4 + k))
        b.raw(V, F, m)
        for i in range(8):                               # slotted primaries
            a = math.radians(-58 + 60 * i / 7)
            L = 0.235 + 0.05 * math.sin(i / 7 * math.pi)
            r0 = np.array([s * 0.275, 0.115 - 0.017 * (7 - i), 0.030])
            d = np.array([s * math.cos(a), math.sin(a), 0.05])
            w = np.array([-d[1], d[0], 0]) * 0.0200
            q = [r0 - w, r0 + w, r0 + d * L * 0.7 + w * 1.05, r0 + d * L + w * 0.1, r0 + d * L * 0.7 - w * 0.9]
            b.raw(q, [(0, 1, 2, 3, 4)], m)
    return b.build("crow", autosmooth=60)


def build(col, tw, env_t):
    """tw: world-time array per frame. Paths are functions of world time, so they freeze."""
    rng = np.random.default_rng(17)
    T0 = C.T["crows"]
    base = crow_mesh()
    hx, hy = C.HUT
    out = []
    for i in range(8):
        me = base.copy() if i else base
        o = geo.add(f"CROW_{i}", me, col)
        o.shape_key_add(name="Basis")
        up, dn = o.shape_key_add(name="up"), o.shape_key_add(name="down")
        for v in me.vertices:
            x, y, z = v.co
            ax = max(0.0, abs(x) - 0.035)
            sg = 1 if x > 0 else -1
            for k, ang in ((up, 0.95), (dn, -0.62)):
                a = ang * (1 - 0.35 * min(1, ax / 0.5)) * (1 if ax > 0 else 0)
                bend = ang * 0.8 * max(0, ax - 0.25)
                k.data[v.index].co = (sg * (0.035 + ax * math.cos(a)) if ax > 0 else x, y - 0.02 * abs(ang) * ax, z + ax * math.sin(a) - bend * 0.5)
        start = np.array([hx + rng.uniform(-0.9, 1.2), hy + rng.uniform(-1.2, 1.3), 2.72])
        vel = np.array([rng.uniform(1.6, 4.4), rng.uniform(-3.4, 3.8), rng.uniform(1.7, 3.0)])
        dly = rng.uniform(0, 0.45)
        u = np.maximum(tw - T0 - dly, 0)
        go = 1 - np.exp(-u * 3.0)
        P = start + vel * (u * go)[:, None] + np.column_stack([np.zeros_like(u), 0.5 * np.sin(u * 2.2 + i), 0.12 * np.sin(u * 9 + i)])
        P[:, 2] -= 0.10 * u ** 2 * 0.5
        head = math.atan2(-vel[0], vel[1])
        bank = 0.35 * np.sin(u * 2.2 + i + 1.2) * go
        geo.key_transform(o, loc=P, rot=np.column_stack([0.25 * go, bank, np.full_like(u, head)]))
        ph = np.sin(2 * math.pi * (5.2 + rng.uniform(-0.5, 0.5)) * u + rng.uniform(0, 6))
        fold = np.clip(u / 0.12, 0, 1)
        geo.key_array(me.shape_keys, 'key_blocks["up"].value', np.clip(ph, 0, 1) * fold)
        geo.key_array(me.shape_keys, 'key_blocks["down"].value', np.clip(-ph, 0, 1) * fold + (1 - fold))
        o.scale = (1.15,) * 3
        out.append(o)
    return out


def serrated_leaf(name, L, mat, seed):
    """A curled, toothed leaf with a raised midrib, side veins and a stalk."""
    rng = np.random.default_rng(seed)
    n, m = 26, 4
    V, F = [], []
    curl, twist = rng.uniform(0.5, 1.1), rng.uniform(-0.5, 0.5)
    for i in range(n + 1):
        u = i / n
        w = 0.36 * L * math.sin(math.pi * u ** 0.72) ** 0.85 * (1 + 0.13 * (i % 2)) + 0.0002
        for k in range(-m, m + 1):
            q = k / m
            x = w * q
            z = 0.10 * L * q * q * (1 + curl) + 0.018 * L * math.cos(u * 40 - abs(q) * 9) * abs(q) - 0.02 * L * (abs(k) == 0)
            y = L * u - 0.10 * L * abs(q) * (1 - u)
            z += -curl * 0.42 * L * (u - 0.35) ** 2 + twist * q * u * 0.10 * L
            V.append((x, y - 0.4 * L, z))
    c = 2 * m + 1
    for i in range(n):
        for k in range(2 * m):
            F.append((i * c + k, i * c + k + 1, (i + 1) * c + k + 1, (i + 1) * c + k))
    o = len(V)
    for i in range(5):                                   # stalk
        yy = -0.4 * L - 0.36 * L * i / 4
        for dx, dz in ((-0.0006, 0), (0.0006, 0), (0, 0.0009)):
            V.append((dx + 0.02 * L * i * 0.3, yy, dz - 0.05 * L * (i / 4) ** 2))
    for i in range(4):
        for k in range(3):
            F.append((o + i * 3 + k, o + i * 3 + (k + 1) % 3, o + (i + 1) * 3 + (k + 1) % 3, o + (i + 1) * 3 + k))
    return geo.quads(name, np.array(V), np.array(F), mat, True)


def blown_leaves(col, tw, wf, count=70, keepout=None):
    """Leaves pushed ahead of the train; positions are defined around the freeze instant."""
    from .vegetation import leaf_mat
    rng = np.random.default_rng(23)
    mats = [leaf_mat(f"Blown{i}", c, tuple(q * 0.6 for q in c), 0.45) for i, c in enumerate(((0.150, 0.050, 0.014), (0.070, 0.066, 0.018), (0.170, 0.080, 0.022)))]
    meshes = [serrated_leaf(f"blown{i}", 0.058 + 0.010 * i, mats[i], i) for i in range(3)]
    for i in range(count):
        o = geo.add(f"FX_leaf_{i:02d}", meshes[i % 3], col)
        p = np.array([rng.uniform(-4.2, 3.4), rng.uniform(-2.6, 2.6), rng.uniform(0.12, 2.6)])
        while keepout is not None and np.min(np.linalg.norm(keepout - p, axis=1)) < 0.80:   # never hang in the lens
            p = np.array([rng.uniform(-4.2, 3.4), rng.uniform(-2.6, 2.6), rng.uniform(0.12, 2.6)])
        v = np.array([rng.uniform(-7.5, -3.0), rng.uniform(-1.4, 1.0), rng.uniform(-0.5, 1.3)])
        w = tw - wf
        wob = rng.uniform(5, 11)
        s = np.where(w < 0, w * 0.75, w)
        P = p + v * s[:, None] + 0.10 * np.column_stack([np.sin(w * wob) , np.cos(w * wob * 0.8) - 1, np.sin(w * wob * 1.3)])
        P[:, 2] = np.maximum(P[:, 2] - 0.6 * np.maximum(w, 0) ** 2, 0.02)
        r0, rv = rng.uniform(0, 6.28, 3), rng.uniform(-9, 9, 3)
        geo.key_transform(o, loc=P, rot=r0 + rv * w[:, None])
        show = (np.abs(P[:, 0]) < 16)
        fr = np.where(show)[0]
        if len(fr):
            geo.key_step(o, "hide_render", [(int(fr[0]) + 1, int(fr[-1]) + 1)], 0.0, 1.0)
