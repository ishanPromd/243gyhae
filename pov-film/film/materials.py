"""PBR material library. All shaders are procedural - no image textures, nothing to stretch."""
from .nodes import material, simple

# palette: cobalt dusk / raspberry coat / single ember lantern
RASPBERRY = (0.32, 0.013, 0.058)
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


def frame_paint():
    """A bicycle that lives outdoors: enamel with chips to primer and rust, hairline scratches, road spray and rain."""
    m, t = material("BikePaint")
    if t:
        v = t.coord("Object")
        x, y, z = t.sep(v)
        n = t.noise(v, 9, 5, 0.6)
        chipn = t.noise(v, 46, 5, 0.66)
        chip = t.rng(chipn, 0.690, 0.705)
        rim = t.mul(t.rng(chipn, 0.655, 0.695), t.inv(chip))
        scr = t.rng(t.noise(t.scale(v, (240, 26, 60)), 1, 3, 0.7), 0.655, 0.70)
        # spray thrown up by the wheels: denser low down and near the tyres
        low = t.rng(z, 0.78, 0.22)
        spat = t.rng(t.noise(v, 170, 4, 0.72), t.fmix(low, 0.74, 0.50), t.fmix(low, 0.80, 0.62))
        film = t.mul(t.rng(n, 0.42, 0.70), t.mul(low, 0.75))
        c = t.mix(t.rng(n, 0.3, 0.8), ICE, tuple(q * 0.72 for q in ICE))
        c = t.mix(t.mul(scr, 0.45), c, (0.30, 0.36, 0.37))
        c = t.mix(rim, c, (0.24, 0.27, 0.27))
        c = t.mix(chip, c, t.mix(t.noise(v, 260, 3), (0.050, 0.020, 0.010), (0.20, 0.075, 0.030)))
        c = t.mix(film, c, (0.120, 0.098, 0.076))
        c = t.mix(spat, c, (0.052, 0.040, 0.029))
        dirt = t.math("MAXIMUM", spat, film)
        nrm = t.bump(t.sub(t.mul(spat, 0.6), t.mul(chip, 0.8)), 0.5, 0.0008)
        nrm = t.bump(droplets(t, v, 250, 0.42), 0.45, 0.0016, nrm)
        t.out(t.bsdf(color=c, rough=t.fmix(dirt, t.fmix(chip, 0.24, 0.75), 0.66), normal=nrm, coat=t.mul(0.9, t.inv(t.math("MAXIMUM", dirt, chip))), coat_rough=0.05))
    return m


def lining(name="PinStripe", color=(0.030, 0.050, 0.060)): return wet_coat(name, color, 0.30, coat=0.8, drop=0.3)
def chain_steel(): return wet_coat("ChainSteel", (0.20, 0.185, 0.165), 0.38, 1.0, coat=0.0, drop=0.15, grime=0.75)
def chrome(): return wet_coat("Chrome", (0.62, 0.64, 0.66), 0.14, 1.0, coat=0.0, drop=0.35, grime=0.18)
def alloy(): return wet_coat("Alloy", (0.42, 0.43, 0.45), 0.34, 1.0, coat=0.0, drop=0.3)
def black_plastic(): return wet_coat("BlackPlastic", (0.012, 0.012, 0.014), 0.42, coat=0.15, drop=0.45)


def rubber(name="Rubber", mud=0.55):
    """Weathered rubber: grey bloom, dried mud in the pattern, wet where it touches the road."""
    m, t = material(name)
    if t:
        v = t.coord("Object")
        n = t.noise(v, 70, 4)
        d = t.mul(t.rng(t.noise(v, 34, 5, 0.7), 0.50, 0.66), mud)
        c = t.mix(n, (0.009, 0.009, 0.010), (0.030, 0.029, 0.028))
        c = t.mix(d, c, (0.070, 0.054, 0.039))
        t.out(t.bsdf(color=c, rough=t.fmix(d, 0.46, 0.78), coat=0.18, coat_rough=0.2,
                     normal=t.bump(t.add(n, d), 0.30, 0.0016)))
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
        h = droplets(t, v, 230, 0.12)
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


def raincoat(name="Raincoat", color=RASPBERRY, band=(1.085, 0.012)):
    """Old waxed-cotton coat: matte woven cloth, wax cracked pale along the folds, soaked dark where rain lands and runs."""
    m, t = material(name)
    if not t:
        return m
    v = t.rest()
    bx, by, bz = t.sep(v)
    ax = t.absn(bx)
    big = t.noise(v, 4.5, 5, 0.62)
    run = t.noise(t.scale(v, (24, 24, 2.6)), 1.0, 5, 0.62)                               # rain runs down in tongues
    top = t.rng(bz, 1.12, 1.38)
    soak = t.rng(t.add(t.mul(top, 0.42), t.add(t.mul(run, 0.45), t.mul(big, 0.52))), 0.50, 0.70)
    # woven cloth: uneven yarns in both directions
    slub = t.add(t.noise(t.scale(v, (900, 900, 45)), 1.0, 2, 0.5), t.noise(t.scale(v, (60, 60, 1100)), 1.0, 2, 0.5))
    yarn = t.mul(t.math("SINE", t.mul(t.add(bx, by), 4300)), t.math("SINE", t.mul(bz, 4300)))
    rub = t.noise(v, 150, 5, 0.70)
    crack = t.rng(t.voronoi(t.vmath("ADD", v, t.scale(t.noise(v, 20, 3, color=True), 0.09)), 27, "DISTANCE_TO_EDGE"), 0.045, 0.0)
    crack = t.mul(crack, t.rng(t.noise(v, 13, 3), 0.42, 0.62))                            # creases ironed in by years of folding
    pucker = t.noise(t.scale(v, (1, 1, 0.6)), 58, 3, 0.55, 0.6)
    n1 = t.bump(t.add(t.mul(pucker, 0.8), t.mul(t.inv(crack), 0.5)), 0.42, 0.0032)
    n1 = t.bump(t.add(t.mul(yarn, 0.22), t.add(t.mul(slub, 0.55), t.mul(rub, 0.40))), 0.55, 0.0008, n1)
    beads = droplets(t, v, 420, 0.32)
    nrm = t.bump(beads, 0.45, 0.0011, n1)
    lum = lambda c, k, g: tuple(k * (q * (1 - g) + g * (0.3 * c[0] + 0.6 * c[1] + 0.1 * c[2])) for q in c)
    dry = t.mix(t.rng(t.add(t.mul(slub, 0.5), t.mul(rub, 0.5)), 0.35, 0.68), lum(color, 0.70, 0.10), lum(color, 1.12, 0.18))
    dry = t.mix(t.mul(t.rng(big, 0.45, 0.72), 0.45), dry, lum(color, 0.78, 0.38))          # sun-faded, uneven
    dry = t.mix(t.mul(crack, 0.42), dry, lum(color, 1.45, 0.42))
    wetc = t.mix(1.0, dry, (0.34, 0.31, 0.33), "MULTIPLY")
    col = t.mix(t.mul(soak, 0.88), dry, wetc)
    dirt = t.mul(t.rng(bz, 0.92, 0.70), t.rng(t.noise(v, 55, 5, 0.72), 0.46, 0.64))
    col = t.mix(t.mul(dirt, 0.80), col, (0.040, 0.031, 0.024))
    r = t.add(t.fmix(soak, 0.86, 0.50), t.mul(t.sub(rub, 0.5), 0.22))
    k = t.mul(t.math("LESS_THAN", t.absn(t.sub(bz, band[0])), band[1]), t.math("LESS_THAN", ax, 0.215))
    grid = t.math("LESS_THAN", t.math("FRACT", t.mul(t.add(bx, by), 260)), 0.16)
    tape = t.mix(grid, (0.40, 0.42, 0.43), (0.24, 0.26, 0.27))
    col = t.mix(k, col, t.mix(t.rng(rub, 0.45, 0.65), tape, (0.17, 0.165, 0.155)))         # sewn reflective tape, scuffed
    r = t.fmix(k, r, 0.45)
    s = t.bsdf(color=col, rough=r, sheen=t.fmix(soak, 0.28, 0.06), normal=nrm, spec=t.fmix(soak, 0.22, 0.40), coat=t.mul(t.rng(beads, 0.2, 0.6), 0.35), coat_rough=0.10)
    tl = t.node("ShaderNodeBsdfTranslucent", {"Color": color}).outputs[0]
    t.out(t.node("ShaderNodeMixShader", {0: 0.03, 1: s, 2: tl}).outputs[0])
    return m


def denim():
    """Wet work denim: twill, faded thighs and knees, soaked fronts, whisker creases."""
    m, t = material("Trousers")
    if t:
        v = t.rest()
        x, y, z = t.sep(v)
        big = t.noise(v, 7, 5, 0.6)
        slub = t.noise(t.scale(v, (260, 260, 38)), 1.0, 3, 0.6)
        twill = t.math("SINE", t.mul(t.add(t.add(x, y), t.mul(z, 1.6)), 2600))
        fade = t.mul(t.rng(y, -0.02, 0.09), t.math("MAXIMUM", t.rng(t.absn(t.sub(z, 0.47)), 0.13, 0.02), t.rng(t.absn(t.sub(z, 0.68)), 0.17, 0.03)))
        wet = t.rng(t.add(t.mul(big, 0.8), t.mul(t.rng(y, -0.08, 0.08), 0.32)), 0.46, 0.72)
        c = t.mix(slub, (0.022, 0.034, 0.066), (0.060, 0.084, 0.135))
        c = t.mix(t.mul(fade, 0.55), c, (0.135, 0.170, 0.225))
        c = t.mix(t.mul(wet, 0.80), c, (0.010, 0.014, 0.027))
        mud = t.mul(t.rng(z, 0.32, 0.10), t.rng(t.noise(v, 75, 4, 0.7), 0.50, 0.64))
        c = t.mix(t.mul(mud, 0.7), c, (0.050, 0.037, 0.026))
        crease = t.noise(t.scale(v, (1, 1, 1.7)), 26, 4, 0.55, 0.6)
        nrm = t.bump(crease, 0.35, 0.006)
        nrm = t.bump(t.add(t.mul(twill, 0.25), slub), 0.35, 0.0008, nrm)
        t.out(t.bsdf(color=c, rough=t.fmix(wet, 0.86, 0.42), sheen=0.12, normal=nrm, spec=0.35))
    return m


def knit(name="GloveKnit", color=(0.060, 0.064, 0.072), rib=0.0):
    """Wool knit: interlocking stitch columns, fuzz and trapped rain."""
    m, t = material(name)
    if t:
        v = t.rest()
        x, y, z = t.sep(v)
        u, w = t.mul(t.add(y, t.mul(z, 0.7)), 1750), t.mul(x, 1500)
        st = t.mul(t.absn(t.math("SINE", u)), t.add(0.55, t.mul(0.45, t.math("SINE", t.add(w, t.mul(t.absn(t.math("SINE", u)), 2.2))))))
        n = t.noise(v, 60, 4)
        fuzz = t.noise(v, 700, 3, 0.7)
        c = t.mix(st, tuple(q * 0.30 for q in color), tuple(q * 1.9 for q in color))
        c = t.mix(t.rng(n, 0.5, 0.75), c, tuple(q * 0.45 for q in color))
        nrm = t.bump(t.add(st, t.mul(fuzz, 0.30)), 0.85, 0.0011)
        nrm = t.bump(droplets(t, v, 420, 0.20), 0.5, 0.0012, nrm)
        t.out(t.bsdf(color=c, rough=0.86, sheen=0.55, normal=nrm, spec=0.25))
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
