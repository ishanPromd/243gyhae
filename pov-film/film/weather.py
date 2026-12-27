"""Sky, fog, rain, splashes and wind-blown leaves. Everything is a pure function of
environment time, so freezing that clock freezes every drop exactly where it hangs."""
import math
import numpy as np
import bpy
from . import geo, config as C, materials as M
from .nodes import Tree, material


def sky(scene):
    """Blue-hour overcast: layered stratocumulus drifting on environment time."""
    w = bpy.data.worlds.new("BlueHour")
    scene.world = w
    t = Tree(w.node_tree)
    v = t.node("ShaderNodeTexCoord").outputs["Generated"]
    x, y, z = t.sep(v)
    zz = t.math("MAXIMUM", z, 0.0)
    # project direction on a cloud deck so features compress toward the horizon
    k = t.math("DIVIDE", 1.0, t.add(zz, 0.16))
    time = t.value("env_time", 0.0)
    p = t.xyz(t.add(t.mul(x, k), t.mul(time, 0.006)), t.add(t.mul(y, k), t.mul(time, 0.010)), t.mul(time, 0.004))
    a = t.noise(t.scale(p, (1.0, 0.62, 1.0)), 0.85, 7, 0.56, 0.35, dims="2D")
    b = t.noise(t.scale(p, (0.8, 1.3, 1.0)), 2.7, 5, 0.60, 0.5, dims="2D")
    d = t.add(t.mul(a, 0.72), t.mul(b, 0.28))
    base = t.ramp(d, [(0.30, (0.020, 0.043, 0.098)), (0.44, (0.045, 0.092, 0.190)), (0.55, (0.120, 0.215, 0.370)),
                      (0.66, (0.265, 0.405, 0.580)), (0.80, (0.400, 0.540, 0.690))])
    # last light on the horizon beyond the crossing (+Y): cold, not yellow
    glow = t.mul(t.math("EXPONENT", t.mul(zz, -5.5)), t.rng(y, -0.6, 1.0, 0.25, 1.0))
    col = t.mix(t.mul(glow, 0.75), base, (0.36, 0.52, 0.70))
    col = t.mix(t.rng(z, 0.02, -0.12), col, (0.020, 0.032, 0.050))
    bg = t.node("ShaderNodeBackground", {"Color": col, "Strength": t.value("sky_strength", 1.15)}, name="Background")
    # Rays that only gather light get an analytic average of the same sky: identical exposure,
    # but none of the cloud noise is evaluated for them (about 12 % faster overall).
    lp = t.node("ShaderNodeLightPath")
    seen = t.math("MAXIMUM", lp.outputs["Is Camera Ray"], t.math("MAXIMUM", lp.outputs["Is Glossy Ray"], lp.outputs["Is Transmission Ray"]))
    soft = t.mix(t.mul(glow, 0.75), (0.100, 0.178, 0.305), (0.36, 0.52, 0.70))
    soft = t.mix(t.rng(z, 0.02, -0.12), soft, (0.020, 0.032, 0.050))
    amb = t.node("ShaderNodeBackground", {"Color": soft, "Strength": 1.15}, name="Ambient")
    o = t.node("ShaderNodeOutputWorld")
    t.link(t.node("ShaderNodeMixShader", {0: seen, 1: amb.outputs[0], 2: bg.outputs[0]}).outputs[0], o.inputs["Surface"])
    w.cycles.sampling_method = "MANUAL"
    w.cycles.sample_map_resolution = 512
    return w


def fog(col):
    me = geo.Builder()
    me.box((230, 210, 34), (0, 0, 0))
    o = geo.add("FX_fog", me.build("FX_fog"), col, (0, 0, 16.0))
    m, t = material("FogVolume")
    if t:
        t.out(volume=t.node("ShaderNodeVolumeScatter", {"Color": (0.80, 0.88, 1.0, 1), "Density": t.value("density", 0.0115), "Anisotropy": 0.45}).outputs[0])
    o.data.materials.clear()
    o.data.materials.append(m)
    o.visible_shadow = False
    o.display_type = "WIRE"
    return o


# ---------------------------------------------------------------- geometry nodes
def _group(name, sockets):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ids = {}
    for nm, ty in sockets:
        ids[nm] = ng.interface.new_socket(nm, in_out="INPUT", socket_type=ty).identifier
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    return ng, ids


class GN:
    """Thin geometry-node expression helper."""

    def __init__(self, ng):
        self.ng, self.N, self.L = ng, ng.nodes, ng.links

    def put(self, s, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.L.new(v, s)
        elif v is not None:
            s.default_value = v

    def m(self, op, a, b=None, c=None):
        n = self.N.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b, c)):
            self.put(n.inputs[i], v)
        return n.outputs[0]

    def v(self, op, a, b=None, scale=None):
        n = self.N.new("ShaderNodeVectorMath")
        n.operation = op
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        if scale is not None:
            self.put(n.inputs["Scale"], scale)
        return n.outputs["Value"] if op in ("LENGTH", "DOT_PRODUCT") else n.outputs[0]

    def xyz(self, x, y, z):
        n = self.N.new("ShaderNodeCombineXYZ")
        for i, q in enumerate((x, y, z)):
            self.put(n.inputs[i], q)
        return n.outputs[0]

    def sep(self, v):
        n = self.N.new("ShaderNodeSeparateXYZ")
        self.L.new(v, n.inputs[0])
        return n.outputs

    def attr(self, nm, ty="FLOAT_VECTOR"):
        n = self.N.new("GeometryNodeInputNamedAttribute")
        n.data_type = ty
        n.inputs["Name"].default_value = nm
        return n.outputs[0]

    def rng(self, v, a, b, c=0.0, d=1.0):
        n = self.N.new("ShaderNodeMapRange")
        for i, q in enumerate((v, a, b, c, d)):
            self.put(n.inputs[i], q)
        return n.outputs[0]


def _points(name, P, attrs, col):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    for k, v in attrs.items():
        v = np.asarray(v, np.float32)
        if v.ndim == 1:
            a = me.attributes.new(k, "FLOAT", "POINT")
            a.data.foreach_set("value", v)
        else:
            a = me.attributes.new(k, "FLOAT_VECTOR", "POINT")
            a.data.foreach_set("vector", v.ravel())
    return geo.add(name, me, col)


def _instancer(g, gi, inst, pos, rot, scale, sel=None, pick=None):
    sp = g.N.new("GeometryNodeSetPosition")
    m2p = g.N.new("GeometryNodeMeshToPoints")
    g.L.new(gi.outputs["Geometry"], m2p.inputs["Mesh"])
    g.L.new(m2p.outputs[0], sp.inputs["Geometry"])
    g.L.new(pos, sp.inputs["Position"])
    iop = g.N.new("GeometryNodeInstanceOnPoints")
    g.L.new(sp.outputs[0], iop.inputs["Points"])
    g.L.new(inst, iop.inputs["Instance"])
    if pick is not None:
        iop.inputs["Pick Instance"].default_value = True
        g.L.new(pick, iop.inputs["Instance Index"])
    if sel is not None:
        g.L.new(sel, iop.inputs["Selection"])
    if rot is not None:
        g.L.new(rot, iop.inputs["Rotation"])
    g.L.new(scale, iop.inputs["Scale"])
    out = g.N.new("NodeGroupOutput")
    g.L.new(iop.outputs[0], out.inputs[0])


def water_mat(name="RainWater", catch=0.05):
    m, t = material(name)
    if t:
        lw = t.node("ShaderNodeLayerWeight", {"Blend": 0.35}).outputs["Facing"]
        gl = t.node("ShaderNodeBsdfRefraction", {"Color": (0.97, 0.99, 1.0, 1), "Roughness": 0.0, "IOR": 1.33}).outputs[0]
        rf = t.node("ShaderNodeBsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": 0.03}).outputs[0]
        w = t.node("ShaderNodeMixShader", {0: t.rng(lw, 0.35, 1.0, 0.06, 0.8), 1: gl, 2: rf}).outputs[0]
        # a thin streak integrates light from the whole sky during the exposure; this restores that energy
        sky = t.node("ShaderNodeEmission", {"Color": (0.62, 0.76, 1.0), "Strength": t.value("sky_catch", catch)}).outputs[0]
        body = t.node("ShaderNodeAddShader", {0: w, 1: sky}).outputs[0]
        # a drop crossing the frame covers each pixel for only part of the exposure
        t.out(t.node("ShaderNodeMixShader", {0: t.value("coverage", 1.0), 1: t.node("ShaderNodeBsdfTransparent").outputs[0], 2: body}).outputs[0])
    return m


RAIN_BOX = (13.0, 13.0, 7.5)
FALL = (-0.55, -0.35, -7.6)


def rain(col, count=24000):
    """Drops live in a box that wraps round the camera, but their positions are world-fixed.
    Geometry is elongated by speed x shutter x time-rate: streaks in motion, long hanging beads when frozen."""
    rng = np.random.default_rng(99)
    P = rng.uniform(0, 1, (count, 3)) * RAIN_BOX
    size = 0.0030 + 0.0036 * rng.random(count) ** 2.0
    o = _points("FX_rain", P, {"size": size, "vj": rng.uniform(0.88, 1.12, count), "seed_pos": P}, col)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    me = bpy.data.meshes.new("raindrop")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(water_mat())
    me.shade_smooth()
    lib = geo.collection("SOURCES")
    drop = geo.add("raindrop", me, lib)
    ng, ids = _group("RainField", [("Time", "NodeSocketFloat"), ("Rate", "NodeSocketFloat"), ("Centre", "NodeSocketVector"), ("Eye", "NodeSocketVector")])
    g = GN(ng)
    gi = g.N.new("NodeGroupInput")
    p0 = g.attr("seed_pos")        # not Position: scale is evaluated after the points have been moved
    vel = g.v("SCALE", FALL, scale=g.attr("vj", "FLOAT"))
    w = g.v("ADD", p0, g.v("SCALE", vel, scale=gi.outputs["Time"]))
    lo = g.v("SUBTRACT", gi.outputs["Centre"], tuple(b / 2 for b in RAIN_BOX))
    n = g.N.new("ShaderNodeVectorMath")
    n.operation = "WRAP"
    g.L.new(w, n.inputs[0])
    g.L.new(g.v("ADD", lo, RAIN_BOX), n.inputs[1])
    g.L.new(lo, n.inputs[2])
    pos = n.outputs[0]
    # fade at the faces of the wrap box and keep drops out of the lens and the ground
    d = g.v("ABSOLUTE", g.v("DIVIDE", g.v("SUBTRACT", pos, gi.outputs["Centre"]), tuple(b / 2 for b in RAIN_BOX)))
    q = g.sep(d)
    edge = g.rng(g.m("MAXIMUM", g.m("MAXIMUM", q[0], q[1]), q[2]), 1.0, 0.92)
    dist = g.v("LENGTH", g.v("SUBTRACT", pos, gi.outputs["Eye"]))
    # frozen drops may hang right in front of the lens; falling ones that close would smear into pillars
    near = g.rng(dist, g.m("ADD", 0.30, g.m("MULTIPLY", gi.outputs["Rate"], 0.75)), g.m("ADD", 0.50, g.m("MULTIPLY", gi.outputs["Rate"], 1.25)))
    above = g.rng(g.sep(pos)[2], 0.0, 0.03)
    s = g.m("MULTIPLY", g.attr("size", "FLOAT"), g.m("MULTIPLY", g.m("MULTIPLY", edge, near), above))
    stretch = g.m("ADD", 2.4, g.m("MULTIPLY", gi.outputs["Rate"], 10.6))      # 7.6 m/s x 1/60 s = 13 cm for a mean drop
    thin = g.rng(gi.outputs["Rate"], 0.0, 1.0, 0.80, 0.42)
    # a falling drop close to the lens is a blur, not a rod: thin the nearest streaks while time runs
    slim = g.m("SUBTRACT", 1.0, g.m("MULTIPLY", gi.outputs["Rate"], g.rng(dist, 0.5, 3.5, 0.45, 0.0)))
    sxy = g.m("MULTIPLY", s, g.m("MULTIPLY", thin, slim))
    scale = g.xyz(sxy, sxy, g.m("MULTIPLY", s, stretch))
    al = g.N.new("FunctionNodeAlignRotationToVector")
    al.axis = "Z"
    g.L.new(vel, al.inputs["Vector"])
    oi = g.N.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = drop
    _instancer(g, gi, oi.outputs["Geometry"], pos, al.outputs[0], scale)
    o.modifiers.new("rain", "NODES").node_group = ng
    o.cycles.use_motion_blur = False
    o.visible_shadow = False
    o.visible_diffuse = False
    return o, ids


def splashes(col, count=900):
    """Crown splashes on the road: five growth stages chosen by a per-point phase clock."""
    rng = np.random.default_rng(77)
    stages = []
    lib = bpy.data.collections.new("splash_lib")
    geo.collection("SOURCES").children.link(lib)
    for k in range(5):
        u = (k + 0.5) / 5
        b = geo.Builder()
        r, h = 0.004 + 0.016 * u, 0.014 * math.sin(math.pi * min(1, u * 1.15)) + 0.0015
        n = 22
        V, F = [], []
        for j in range(n):
            a = 2 * math.pi * j / n
            tip = 1 + 0.55 * (j % 3 == 0) * u + rng.uniform(-0.08, 0.08)
            for rr, zz in ((r * 0.82, 0), (r * 0.95, h * 0.55), (r * 1.18, h * tip), (r * 1.14, h * tip * 0.98), (r * 0.88, h * 0.5), (r * 0.74, 0)):
                V.append((rr * math.cos(a), rr * math.sin(a), zz))
        for j in range(n):
            for q in range(5):
                F.append((j * 6 + q, ((j + 1) % n) * 6 + q, ((j + 1) % n) * 6 + q + 1, j * 6 + q + 1))
        b.raw(V, F, water_mat("SplashWater", 0.03))
        for j in range(int(3 + 9 * u)):                     # ejected droplets
            a, rr = rng.uniform(0, 6.283), r * rng.uniform(1.2, 2.3)
            b.lathe([(0, -1), (0.7, -0.7), (1, 0), (0.7, 0.7), (0, 1)], 8, (rr * math.cos(a), rr * math.sin(a), h * rng.uniform(1.1, 3.2)), mat=water_mat("SplashWater", 0.03),
                    scale=(0.0011 * rng.uniform(0.7, 1.5),) * 3)
        geo.add(f"splash_{k}", b.build(f"splash_{k}", autosmooth=0), lib)
    P = np.column_stack([rng.uniform(-3.1, 3.1, count), rng.uniform(0, 1, count) * 11.0, np.zeros(count)])
    o = _points("FX_splashes", P, {"ph": rng.random(count), "sz": rng.uniform(0.55, 1.35, count), "yaw": rng.uniform(0, 6.28, count)}, col)
    ng, ids = _group("SplashField", [("Time", "NodeSocketFloat"), ("CentreY", "NodeSocketFloat")])
    g = GN(ng)
    gi = g.N.new("NodeGroupInput")
    p = g.sep(g.N.new("GeometryNodeInputPosition").outputs[0])
    clock = g.m("ADD", g.m("MULTIPLY", gi.outputs["Time"], 6.0), g.m("MULTIPLY", g.attr("ph", "FLOAT"), 17.0))
    cyc, fr = g.m("FLOOR", clock), g.m("FRACT", clock)
    # every new cycle the splash lands somewhere else (hash of point and cycle)
    hsh = lambda k: g.m("FRACT", g.m("MULTIPLY", g.m("SINE", g.m("ADD", g.m("MULTIPLY", cyc, 12.9898 + k), g.m("MULTIPLY", g.attr("ph", "FLOAT"), 78.233 * (k + 1)))), 43758.5))
    x = g.m("ADD", -3.05, g.m("MULTIPLY", hsh(0), 6.1))
    yy = g.m("WRAP", g.m("ADD", p[1], g.m("MULTIPLY", hsh(1), 11.0)), g.m("ADD", gi.outputs["CentreY"], 8.5), g.m("SUBTRACT", gi.outputs["CentreY"], 2.5))
    pos = g.xyz(x, yy, g.m("MULTIPLY", g.m("ABSOLUTE", x), -0.012))
    life = g.m("LESS_THAN", fr, 0.62)
    idx = g.m("FLOOR", g.m("MULTIPLY", g.m("MINIMUM", g.m("DIVIDE", fr, 0.62), 0.999), 5.0))
    f2i = g.N.new("FunctionNodeFloatToInt")
    g.L.new(idx, f2i.inputs[0])
    e2r = g.N.new("FunctionNodeEulerToRotation")
    g.L.new(g.xyz(0.0, 0.0, g.attr("yaw", "FLOAT")), e2r.inputs[0])
    ci = g.N.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = lib
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    s = g.attr("sz", "FLOAT")
    _instancer(g, gi, ci.outputs[0], pos, e2r.outputs[0], g.xyz(s, s, s), life, f2i.outputs[0])
    o.modifiers.new("splash", "NODES").node_group = ng
    o.cycles.use_motion_blur = False
    o.visible_shadow = o.visible_diffuse = False
    return o, ids


def set_gn(o, ids, name, values, index=0):
    """Key a geometry-node modifier input from a per-frame array."""
    md = o.modifiers[0]
    if hasattr(md, "properties"):                        # Blender 5.x typed modifier interface
        path = f'modifiers["{md.name}"].properties.inputs.{ids[name]}.value'
    else:                                                # Blender 4.x custom-property interface
        path = f'modifiers["{md.name}"]["{ids[name]}"]'
    o.path_resolve(path)                                 # fail loudly rather than animate nothing
    geo.key_array(o, path, values, index)
