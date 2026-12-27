"""Fine folds for garments, solved on top of the coarse cloth simulation ("wrinkle mesh").

A cloth solver at 8 mm resolution can bend a coat but cannot crumple it, and smooth bulging cloth reads as
rubber. Here the simulated surface is refined, given more fabric than it has room for (the ease of a real coat,
per direction: along the sleeve, around the skirt), and position-based dynamics finds the shape in which that
fabric fits close to the simulated coat. The surplus buckles into sharp folds across the direction it was
added in; where there is none the cloth stays flat.
"""
import hashlib
import os
import numpy as np
from . import config as C, geo

try:
    from scipy import sparse
except ImportError:                 # only needed to solve; a solved coat is read from cache/
    sparse = None


def faces_of(me):
    F = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", F)
    if len(F) != 4 * len(me.polygons):
        raise ValueError("wrinkles need an all-quad mesh")
    return F.reshape(-1, 4)


def refine(n, F):
    """One linear split of a quad mesh: returns (S, F2) with new points = S @ old points; old vertices keep their index."""
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1)
    U, inv = np.unique(E, axis=0, return_inverse=True)
    inv = inv.reshape(4, -1)
    m, k = len(U), len(F)
    r = np.concatenate([np.arange(n), n + np.repeat(np.arange(m), 2), n + m + np.repeat(np.arange(k), 4)])
    c = np.concatenate([np.arange(n), U.ravel(), F.ravel()])
    w = np.concatenate([np.ones(n), np.full(2 * m, 0.5), np.full(4 * k, 0.25)])
    S = sparse.csr_matrix((w, (r, c)), shape=(n + m + k, n))
    e = n + inv
    mid = n + m + np.arange(k)
    F2 = np.concatenate([np.column_stack([F[:, i], e[i], mid, e[(i + 3) % 4]]) for i in range(4)])
    return S, F2


def normals(P, F):
    f = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]])
    N = np.column_stack([np.bincount(F.ravel(), np.repeat(f[:, k], 4), len(P)) for k in range(3)])
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def _adjacency(n, E):
    A = sparse.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n))
    return sparse.diags(1 / np.asarray(A.sum(1)).ravel()) @ A


def crumple(rest, base, F, axis, along, across, out_max, in_max, pinned, stiff_bend=0.10, slide=0.007, iters=420, seed=5, relax=3):
    """rest: pattern-space points, base: simulated points, both already refined. axis: per point, unit vector
    in pattern space; along/across: surplus fabric (fraction) in and across that direction. out_max, in_max, pinned: per point. Returns the crumpled points."""
    n = len(rest)
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0)
    D = np.concatenate([F[:, [0, 2]], F[:, [1, 3]]])                              # shear
    bnd = np.bincount(np.concatenate([E[:, 0], E[:, 1]]), minlength=n)
    # bending: straight runs across a vertex, i.e. the two neighbours that share no face
    adj = [[] for _ in range(n)]
    for a, b in E:
        adj[a].append(b); adj[b].append(a)
    share = set(map(tuple, np.sort(D, 1)))
    B = [(p, q, v) for v in range(n) if bnd[v] == 4 for i, p in enumerate(adj[v]) for q in adj[v][i + 1:] if (min(p, q), max(p, q)) not in share]
    B = np.array(B)
    A = _adjacency(n, E)
    b = base.copy()
    for _ in range(relax):                                                        # carrier surface without facets
        b = b + 0.5 * (A @ b - b) * (~pinned[:, None])
    N = normals(b, F)

    def length(C):
        d = rest[C[:, 0]] - rest[C[:, 1]]
        k = (d * axis[C[:, 0]]).sum(1) ** 2 / ((d ** 2).sum(1) + 1e-15)
        g = lambda q: 0.5 * (q[C[:, 0]] + q[C[:, 1]])
        return np.linalg.norm(b[C[:, 0]] - b[C[:, 1]], axis=1) * (1 + g(across) * (1 - k) + g(along) * k)
    le, ld = length(E), length(D)
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(n)
    for _ in range(5):
        z = 0.4 * z + 0.6 * (A @ z)
    X = b + N * (0.0035 * z / z.std())[:, None]
    C2 = np.concatenate([E, D])
    l2 = np.concatenate([le, ld])
    k_long = np.concatenate([np.full(len(E), 1.0), np.full(len(D), 0.35)])        # resists being stretched
    k_short = np.concatenate([np.full(len(E), 0.85), np.full(len(D), 0.10)])      # and, less, being compressed
    m = len(C2)
    J = sparse.csr_matrix((np.r_[np.ones(m), -np.ones(m)], (np.r_[C2[:, 0], C2[:, 1]], np.r_[np.arange(m), np.arange(m)])), shape=(n, m))
    cnt = np.asarray(abs(J).sum(1)).ravel()[:, None]
    Jb = sparse.csr_matrix((np.r_[np.full(len(B), .5), np.full(len(B), .5), -np.ones(len(B))], (np.r_[B[:, 0], B[:, 1], B[:, 2]], np.tile(np.arange(len(B)), 3))), shape=(n, len(B)))
    V = np.zeros_like(X)
    for it in range(iters):
        Y = X + 0.90 * V * (1 - it / iters)
        d = Y[C2[:, 0]] - Y[C2[:, 1]]
        s = np.linalg.norm(d, axis=1) + 1e-12
        c = (s - l2) * np.where(s > l2, k_long, k_short) / s
        Y = Y - 1.5 * (J @ (d * (0.5 * c)[:, None])) / cnt
        h = 0.5 * (Y[B[:, 0]] + Y[B[:, 1]]) - Y[B[:, 2]]
        Y = Y - stiff_bend * (Jb @ h) * 0.5
        o = Y - b
        dn = (o * N).sum(1)
        tan = o - N * dn[:, None]
        tl = np.linalg.norm(tan, axis=1) + 1e-12
        tan *= np.minimum(1, slide / tl)[:, None]
        Y = b + tan + N * np.clip(dn, -in_max, out_max)[:, None]
        Y[pinned] = b[pinned]
        V = np.clip(Y - X, -0.002, 0.002)
        X = Y
    return X


def coat_ease(h, R):
    """Where a rain coat has fabric to spare: sleeves telescope toward the elbow and cuff, the back and waist fold
    over the belt line, the skirt hangs in vertical pleats, the shoulders stay smooth."""
    J, x, z = h.J, np.abs(R[:, 0]), R[:, 2]
    Q = np.column_stack([x, R[:, 1], z])
    q = lambda k: np.array([abs(J[k][0]), J[k][1], J[k][2]])
    sh, el, wr = q("joint-l-shoulder"), q("joint-l-elbow"), q("joint-l-hand")
    hip = J["joint-pelvis"][2]
    bell = lambda d, w: np.exp(-(d / w) ** 2)
    ua, fa = (el - sh) / np.linalg.norm(el - sh), (wr - el) / np.linalg.norm(wr - el)
    s = np.where(((Q - el) @ (ua + fa)) < 0, (Q - el) @ ua, (Q - el) @ fa)            # metres past the elbow, along the arm
    fore = np.clip(((Q - el) @ (ua + fa)) / 0.06 + 0.5, 0, 1)[:, None]
    arm = np.clip((x - 0.165) / 0.05, 0, 1) * (z > 0.80) * np.clip(1.4 - np.maximum(0, hip + 0.25 - z) * np.maximum(0, 0.24 - x) * 200, 0, 1)
    u = ua * (1 - fore) + fa * fore
    u = u / np.linalg.norm(u, axis=1, keepdims=True) * np.column_stack([np.sign(R[:, 0]) + (R[:, 0] == 0), np.ones(len(R)), np.ones(len(R))])
    axis = np.where(arm[:, None] > 0.5, u, np.array([0.0, 0.0, 1.0]))
    sleeve = 0.10 + 0.24 * bell(s, 0.085) + 0.18 * bell(s - np.linalg.norm(wr - el) * 0.86, 0.05)
    pit = bell(np.linalg.norm(Q - (sh + np.array([0.0, 0.0, -0.055])), axis=1), 0.10)
    waist = bell(z - (hip + 0.215), 0.075)
    skirt = np.clip((hip + 0.17 - z) / 0.12, 0, 1)
    yoke = np.clip((z - (sh[2] - 0.05)) / 0.08, 0, 1)
    along = (0.06 + 0.20 * waist + 0.19 * pit) * (1 - 0.75 * yoke) * (1 - 0.7 * skirt)
    across = (0.040 + 0.08 * pit + 0.06 * waist) * (1 - 0.6 * yoke) + 0.085 * skirt
    return axis, along * (1 - arm) + sleeve * arm, across * (1 - arm) + 0.035 * arm


def read_pc2(name, frame):
    """One frame of a baked cloth cache."""
    p = os.path.join(C.CACHE, name + ".pc2")
    n, k = np.fromfile(p, np.int32, 1, offset=16)[0], np.fromfile(p, np.int32, 1, offset=28)[0]
    f = min(int(frame), k - 1)
    return np.fromfile(p, np.float32, n * 3, offset=32 + f * n * 12).reshape(-1, 3).astype(float)


def coat(h, me, cache, frame, tag, **kw):
    """Fold the coat in the pose of one cloth frame. Returns (pattern points, folded points, faces, n of the original points)."""
    n = len(me.vertices)
    rest = np.empty(n * 3, np.float32)
    me.attributes["rest"].data.foreach_get("vector", rest)
    rest, F, base = rest.reshape(-1, 3).astype(float), faces_of(me), read_pc2(cache, frame)
    src = open(__file__, "rb").read()
    key = hashlib.sha1(b"".join([src, rest.tobytes(), base.tobytes(), F.tobytes(), repr(sorted(kw.items())).encode()])).hexdigest()[:12]
    p = os.path.join(C.CACHE, f"folds_{tag}.npz")
    if os.path.exists(p):
        d = np.load(p)
        if str(d["key"]) == key or sparse is None:
            return d["R"].astype(float), d["X"].astype(float), d["F"], n
    if sparse is None:
        raise RuntimeError("folding the coat needs scipy (pip install scipy)")
    S, F2 = refine(n, F)
    R, B = S @ rest, S @ base
    axis, along, across = coat_ease(h, R)
    J = h.J
    wr = J["joint-l-hand"] * np.array([np.sign(J["joint-l-hand"][0]), 1, 1])
    pinned = (R[:, 2] > J["joint-neck"][2] - 0.01) & (np.abs(R[:, 0]) < 0.14)
    pinned |= np.linalg.norm(np.column_stack([np.abs(R[:, 0]), R[:, 1], R[:, 2]]) - wr, axis=1) < 0.055
    X = crumple(R, B, F2, axis, along, across, 0.021, 0.007, pinned, stiff_bend=0.06, **kw)
    np.savez_compressed(p, key=key, R=R.astype(np.float32), X=X.astype(np.float32), F=F2)
    return R, X, F2, n


def to_mesh(name, X, R, F, mats):
    me = geo.quads(name, X, F, mats, True)
    a = me.attributes.get("rest") or me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", R.astype(np.float32).ravel())
    return me


def shape(P, F, UW):
    """Fold a free-standing shell (the hood): surplus cloth gathers toward the nape and sides, the rim stays even."""
    tag = os.path.join(C.CACHE, "folds_hood.npz")
    key = hashlib.sha1(b"".join([open(__file__, "rb").read(), P.tobytes(), F.tobytes()])).hexdigest()[:12]
    if os.path.exists(tag):
        d = np.load(tag)
        if str(d["key"]) == key or sparse is None:
            return d["X"].astype(float), d["F"]
    S, F2 = refine(len(P), F)
    R, Q = S @ P, S @ UW
    back, sidew = np.clip((Q[:, 1] - 0.12) / 0.4, 0, 1), np.clip((np.abs(Q[:, 0]) - 0.15) / 0.4, 0, 1)
    k = 0.025 + 0.085 * back + 0.05 * sidew
    axis = np.tile(np.array([0.0, 1.0, 0.0]), (len(R), 1))
    X = crumple(R, R, F2, axis, k, 0.7 * k, 0.010, 0.005, Q[:, 1] < 0.03, stiff_bend=0.08, iters=300, relax=1)
    os.makedirs(C.CACHE, exist_ok=True)
    np.savez_compressed(tag, key=key, X=X.astype(np.float32), F=F2)
    return X, F2
