"""PBR material library. All shaders are procedural - no image textures, nothing to stretch."""
from .nodes import material, simple

# palette: cobalt dusk / raspberry coat / single ember lantern
RASPBERRY = (0.42, 0.018, 0.085)
ICE = (0.52, 0.66, 0.70)
GRAPHITE = (0.016, 0.020, 0.028)


def droplets(t, vec, scale=260.0, density=0.55):
    """Height field of beaded rain water: hemispherical drops of random size."""
    n = t.node("ShaderNodeTexVoronoi", {"Vector": vec, "Scale": scale, "Randomness": 1.0})
    d, col = n.outputs["Distance"], n.outputs["Color"]
    r, g, _ = t.sep(col)
    size = t.mul(t.rng(r, 1 - density, 1.0, 0, 0.42, smooth=False), 1.0)
    h = t.math("SUBTRACT", t.mul(size, size), t.mul(d, d))
    return t.math("SQRT", t.math("MAXIMUM", h, 0.0))


def wet_coat(name, color, rough, metal=0.0, coat=0.6, drop_scale=260, density=0.45, drop=0.5, grime=0.25,
             dist=0.0015, **kw):
    """Painted / metallic hard surface with grime, micro scratches and beaded water."""
    m, t = material(name)
    if not t:
        return m
    v = t.coord("Object")
    n1 = t.noise(v, 9, 5, 0.6)
    scr = t.noise(t.scale(v, (260, 18, 18)), 1, 3, 0.7)
    r = t.add(rough, t.mul(t.rng(n1, 0.45, 0.75), grime))
    r = t.add(r, t.mul(t.rng(scr, 0.62, 0.72), 0.08))
    col = t.mix(t.mul(t.rng(n1, 0.52, 0.8), grime), color, tuple(c * 0.35 + 0.01 for c in color))
    nrm = t.bump(droplets(t, v, drop_scale, density), drop, dist) if drop else None
    t.out(t.bsdf(color=col, rough=r, metal=metal, coat=coat, coat_rough=0.06, normal=nrm, **kw))
    return m


def frame_paint(): return wet_coat("BikePaint", ICE, 0.28, coat=0.9, drop=0.35)
def chrome(): return wet_coat("Chrome", (0.62, 0.64, 0.66), 0.14, 1.0, coat=0.0, drop=0.35, grime=0.18)
def alloy(): return wet_coat("Alloy", (0.42, 0.43, 0.45), 0.34, 1.0, coat=0.0, drop=0.3)
def black_plastic(): return wet_coat("BlackPlastic", (0.012, 0.012, 0.014), 0.42, coat=0.15, drop=0.45)


def rubber():
    m, t = material("Rubber")
    if t:
        v = t.coord("Object")
        n = t.noise(v, 70, 4)
        t.out(t.bsdf(color=t.mix(n, (0.008, 0.008, 0.009), (0.028, 0.027, 0.026)), rough=0.55,
                     normal=t.bump(n, 0.25, 0.002)))
    return m


def leather(name="GripLeather", color=(0.055, 0.024, 0.014)):
    m, t = material(name)
    if t:
        v = t.coord("Object")
        cell = t.voronoi(v, 520, "DISTANCE_TO_EDGE")
        n = t.noise(v, 30, 4)
        h = t.add(t.rng(cell, 0, 0.09), t.mul(n, 0.4))
        t.out(t.bsdf(color=t.mix(n, color, tuple(c * 0.4 for c in color)), rough=t.fmix(n, 0.32, 0.6), coat=0.25,
                     coat_rough=0.2, normal=t.bump(h, 0.35, 0.0008)))
    return m


def emitter(name, color, strength):
    m, t = material(name)
    if t:
        s = t.value("Strength", strength)
        t.out(t.node("ShaderNodeEmission", {"Color": color, "Strength": s}).outputs[0])
    return m


def glass(name="Glass", color=(0.9, 0.95, 1.0), rough=0.02):
    m, t = material(name)
    if t:
        fr = t.node("ShaderNodeFresnel", {"IOR": 1.45}).outputs[0]
        tr = t.node("ShaderNodeBsdfTransparent", {"Color": color}).outputs[0]
        gl = t.node("ShaderNodeBsdfGlossy", {"Roughness": rough}).outputs[0]
        t.out(t.node("ShaderNodeMixShader", {0: fr, 1: tr, 2: gl}).outputs[0])
    return m


def mirror_glass():
    m, t = material("MirrorGlass")
    if t:
        v = t.coord("Object")
        h = droplets(t, v, 230, 0.22)
        t.out(t.bsdf(color=(0.86, 0.9, 0.92), metal=1.0, rough=0.015, normal=t.bump(h, 0.25, 0.0012)))
    return m


def waxed_cloth(name, color, weave=900.0, sheen=0.15, rough=0.5, wetness=0.55, drop=0.55, translucent=0.0,
                band=None):
    """Rain-jacket shell: tight weave, dark soaked patches, beaded water, soft crease shading."""
    m, t = material(name)
    if not t:
        return m
    v = t.rest()
    soak = t.rng(t.noise(v, 5.5, 5, 0.62), 0.42, 0.66)
    wv = t.node("ShaderNodeTexWave", {"Vector": v, "Scale": weave / 6, "Distortion": 1.5}).outputs[1]
    crease = t.noise(t.scale(v, (1, 1, 0.45)), 16, 5, 0.58, 0.8)
    h = t.add(t.mul(droplets(t, v, 300, 0.5), 1.0), t.mul(wv, 0.02))
    nrm = t.bump(crease, 0.42, 0.012)
    nrm = t.bump(h, drop, 0.0016, nrm)
    dark = tuple(c * 0.42 for c in color)
    r = t.fmix(t.mul(soak, wetness), rough, 0.2)
    col = t.mix(t.mul(soak, 0.75), color, dark)
    if band:  # retro-reflective piping at a rest-pose height band
        bx, _, z = t.sep(v)
        k = t.mul(t.math("LESS_THAN", t.absn(t.sub(z, band[0])), band[1]), t.math("LESS_THAN", t.absn(bx), 0.215))
        col = t.mix(k, col, (0.62, 0.66, 0.70))
        r = t.fmix(k, r, 0.3)
    s = t.bsdf(color=col, rough=r, sheen=sheen, normal=nrm, coat=0.12, coat_rough=0.3)
    if translucent:
        tl = t.node("ShaderNodeBsdfTranslucent", {"Color": color}).outputs[0]
        s = t.node("ShaderNodeMixShader", {0: translucent, 1: s, 2: tl}).outputs[0]
    t.out(s)
    return m


def denim():
    return waxed_cloth("Trousers", (0.018, 0.024, 0.040), rough=0.75, wetness=0.5, drop=0.12)


def glove():
    m, t = material("GloveKnit")
    if t:
        v = t.rest()
        w = t.node("ShaderNodeTexWave", {"Vector": v, "Scale": 130, "Distortion": 2.0, "Detail": 2}).outputs[1]
        n = t.noise(v, 45, 4)
        h = t.add(t.mul(w, 0.6), n)
        t.out(t.bsdf(color=t.mix(n, (0.150, 0.165, 0.185), (0.300, 0.320, 0.345)), rough=0.72, sheen=0.35,
                     normal=t.bump(h, 0.45, 0.0014)))
    return m


def skin():
    m, t = material("Skin")
    if t:
        v = t.rest()
        n = t.noise(v, 22, 5)
        pores = t.voronoi(v, 900)
        t.out(t.bsdf(color=t.mix(n, (0.36, 0.17, 0.11), (0.50, 0.27, 0.19)), rough=0.42, sss=0.12,
                     normal=t.bump(t.add(t.mul(pores, 0.4), n), 0.15, 0.0008)))
    return m


def steel(name="WornSteel", color=(0.23, 0.22, 0.21), rust=0.5, rough=0.45):
    m, t = material(name)
    if t:
        v = t.coord("Object")
        n = t.noise(v, 6, 7, 0.68)
        fine = t.noise(v, 90, 4)
        k = t.rng(n, 0.62 - rust * 0.22, 0.72 - rust * 0.12)
        col = t.mix(k, color, t.mix(fine, (0.055, 0.019, 0.008), (0.16, 0.055, 0.02)))
        t.out(t.bsdf(color=col, rough=t.fmix(k, rough, 0.85), metal=t.fmix(k, 0.85, 0.05), coat=0.25, coat_rough=0.12,
                     normal=t.bump(t.add(t.mul(k, 0.5), fine), 0.3, 0.003)))
    return m


def painted(name, color, rough=0.45, chip=0.35, streak=0.5, wet=0.35):
    """Weathered paint on steel or timber: chips to rust, vertical run-off streaks, rain film."""
    m, t = material(name)
    if t:
        v = t.coord("Object")
        n = t.noise(v, 5, 8, 0.66)
        st = t.noise(t.scale(v, (16, 16, 0.9)), 1.0, 5, 0.6)
        k = t.rng(n, 0.70 - chip * 0.18, 0.735 - chip * 0.18)
        dirt = t.mul(t.rng(st, 0.42, 0.75), streak)
        col = t.mix(dirt, color, tuple(c * 0.25 + 0.008 for c in color))
        col = t.mix(k, col, (0.05, 0.026, 0.016))
        t.out(t.bsdf(color=col, rough=t.fmix(k, rough, 0.8), coat=wet, coat_rough=0.08,
                     normal=t.bump(t.add(t.mul(k, -0.6), t.mul(n, 0.25)), 0.35, 0.003)))
    return m


def enamel(name, color): return painted(name, color, 0.3, 0.2, 0.35, 0.5)


def dark_window():
    return simple("DarkWindow", (0.004, 0.006, 0.010), 0.05, coat=1.0, coat_rough=0.02)
