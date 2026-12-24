"""3 a.m.: a robot vacuum leaves the flat. Night danchi corridor. Metres, +Y down the corridor, wall face x=0, parapet x=1.62.
   python scene.py OUTDIR START END [--step N] [--w 720] [--spp 40]"""
import bpy, bmesh, sys, os, math, argparse, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as M
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('a', type=int); ap.add_argument('b', type=int)
ap.add_argument('--step', type=int, default=1); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=40)
ap.add_argument('--frames', help='comma list, overrides range'); ap.add_argument('--nolt', action='store_true'); ap.add_argument('--font', default=os.environ.get('JP_FONT', 'biz.ttf')); A = ap.parse_args()
PROPS = os.environ.get('PROPS_DIR'); FULL = bool(os.environ.get('FULL')); PH = os.environ['PH_DIR']; TEX = os.path.join(A.out, 'tex'); os.makedirs(TEX, exist_ok=True); R = random.Random(7); NR = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection
UNIT, NU, W, H = 6.4, 5, 1.62, 2.52
DOOR = (4.90, 5.75); WIN = (2.35, 3.95); PS = (4.02, 4.72); L0, L1 = -4.2, 32.0
OPEN_UNIT = 1

# ---------------------------------------------------------------- materials
def tile_noise(name, beta, lo, n=2048, cells=32, seed=1):
    k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]) * n; amp = np.where(k > 0, np.maximum(k, lo) ** -beta, 0) * np.clip(k / lo, 0, 1) ** 2
    a = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).normal(size=(n, n))) * amp, s=(n, n)); a = (.5 + .105 * a / a.std()).clip(0, 1)
    p = f'{TEX}/{name}.png'; Image.fromarray((a * 65535).astype('uint16')).save(p); return p
def tile_dots(n=1024, c=32):
    g = np.random.default_rng(4); yy, xx = np.mgrid[:n, :n] / n * c; h = np.zeros((n, n))
    for i in range(c):
        for j in range(c):
            dx = abs(xx - i - .5 - g.uniform(-.1, .1)); dy = abs(yy - j - .5 - g.uniform(-.1, .1)); h = np.maximum(h, np.clip((.42 - np.hypot(dx, dy)) / .14, 0, 1))
    p = f'{TEX}/dots.png'; Image.fromarray((h * 65535).astype('uint16')).save(p); return p
NOISE = tile_noise('fbm', 1.75, 26); DOTS = tile_dots()
def img(p):
    i = bpy.data.images.get(os.path.basename(p)) or bpy.data.images.load(os.path.abspath(p)); i.colorspace_settings.name = 'Non-Color'; return i
class G:
    def __init__(s, name, flat=False):
        s.flat = flat
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear()
        s.o = s.n('OutputMaterial'); s.b = s.n('BsdfPrincipled'); s.l(s.b.outputs[0], s.o.inputs[0])
        s.pos = s.n('NewGeometry').outputs['Position']
    def n(s, k, **p):
        x = s.t.nodes.new('ShaderNode' + k); [setattr(x, a, b) for a, b in p.items()]; return x
    def l(s, a, b): s.t.links.new(a, b)
    def put(s, sock, v): s.l(v, sock) if hasattr(v, 'is_output') else setattr(sock, 'default_value', v)
    def plane(s):
        # fold 3D position onto a plane: floors use x,y - anything upright uses (x+y, z)
        if not hasattr(s, 'pl'):
            x = s.xyz(); c = s.n('CombineXYZ')
            if s.flat: s.l(x[0], c.inputs[0]); s.l(x[1], c.inputs[1])
            else: s.l(s.math('ADD', x[0], x[1]), c.inputs[0]); s.l(s.math('ADD', x[2], s.math('MULTIPLY', x[0], .37)), c.inputs[1])
            s.pl = c.outputs[0]
        return s.pl
    def noise(s, scale, detail=4, rough=.55, stretch=(1, 1, 1), src=None, dist=0, im=None):
        mp = s.n('Mapping'); s.l(s.plane(), mp.inputs[0]); k = scale / 32; st = (stretch[0], stretch[1]) if s.flat else (stretch[0], stretch[2])
        mp.inputs['Scale'].default_value = (k * st[0], k * st[1], 1); mp.inputs['Location'].default_value = (scale * .377 % 1, scale * .713 % 1, 0)
        if st == (1, 1): mp.inputs['Rotation'].default_value = (0, 0, (scale * 1.37) % 6.28)
        x = s.n('TexImage'); x.image = img(im or NOISE); s.l(mp.outputs[0], x.inputs[0]); return x.outputs[0]
    def scan(s, name, size, k=1.5, kind='diff'):
        """Photo-scanned surface (Poly Haven, CC0). Two rotated copies cross-faded so the tile never repeats visibly.
        diff -> brightness ratio around 1 (contrast k); rough / disp -> raw value."""
        ext = 'disp_1k.png' if kind == 'disp' else f'{kind}_1k.jpg'; p = os.path.join(PH, f'{name}_{ext}'); q = f'{TEX}/{name}_{kind}_g.png'
        if not os.path.exists(q):
            a = np.asarray(Image.open(p)).astype(float); a = a[..., :3].mean(-1) if a.ndim == 3 else a; a /= 65535 if a.max() > 255 else 255
            if kind == 'diff': a = (a / a.mean()) ** 1 * .5
            Image.fromarray((a.clip(0, 1) * 65535).astype('uint16')).save(q)
        out = []
        for rot, off, sc in ((0., (0, 0), 1.), (1.9, (.37, .61), .83)):
            mp = s.n('Mapping'); s.l(s.plane(), mp.inputs[0]); mp.inputs['Scale'].default_value = (1 / (size * sc),) * 3; mp.inputs['Rotation'].default_value = (0, 0, rot if s.flat else 0); mp.inputs['Location'].default_value = (*off, 0)
            x = s.n('TexImage'); x.image = img(q); s.l(mp.outputs[0], x.inputs[0]); out.append(x.outputs[0])
        v = s.mixf(s.ramp(s.noise(1.3), .42, .58), *out)
        return s.math('POWER', s.math('MULTIPLY', v, 2.), k) if kind == 'diff' else v
    def cheap(s, col):
        """Camera sees the full scan; light bounces see a flat colour (Cycles skips the unused branch)."""
        if FULL: return s.m
        lp = s.n('LightPath'); d = s.n('BsdfDiffuse'); d.inputs[0].default_value = c4(*col); x = s.n('MixShader'); s.l(lp.outputs[0], x.inputs[0]); s.l(d.outputs[0], x.inputs[1]); s.l(s.b.outputs[0], x.inputs[2]); s.l(x.outputs[0], s.o.inputs[0]); return s.m
    def mixf(s, f, a, b):
        x = s.n('Mix', data_type='FLOAT'); s.put(x.inputs[0], f); s.put(x.inputs[2], a); s.put(x.inputs[3], b); return x.outputs[0]
    def tint(s, col, k):
        x = s.n('VectorMath', operation='SCALE'); s.put(x.inputs[0], col); s.put(x.inputs[3], k); return x.outputs[0]
    def ramp(s, v, a, b, c=0., d=1.):
        x = s.n('MapRange'); x.interpolation_type = 'SMOOTHSTEP'; s.l(v, x.inputs[0])
        for i, q in enumerate((a, b, c, d)): x.inputs[i + 1].default_value = q
        return x.outputs[0]
    def math(s, op, a, b=0.):
        x = s.n('Math', operation=op); s.put(x.inputs[0], a); s.put(x.inputs[1], b); return x.outputs[0]
    def mix(s, f, a, b):
        x = s.n('Mix', data_type='RGBA'); s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def xyz(s):
        x = s.n('SeparateXYZ'); s.l(s.pos, x.inputs[0]); return x.outputs
    def bump(s, h, dist, strength=1.):
        x = s.n('Bump'); x.inputs['Strength'].default_value = strength; x.inputs['Distance'].default_value = dist; s.l(h, x.inputs['Height'])
        s.l(x.outputs[0], s.b.inputs['Normal']); return x
    def set(s, **k):
        for a, v in k.items(): s.put(s.b.inputs[a.replace('_', ' ')], v)
        return s.m
c4 = lambda *c: (*c, 1.)

def simple(name, col, rough=.5, metal=0., emit=None, es=0., var=.03, spec=.5):
    g = G(name); f = g.noise(6, 5); a = c4(*[c * (1 - var) for c in col]); b = c4(*[min(1, c * (1 + var)) for c in col])
    g.set(Base_Color=g.mix(g.ramp(f, .3, .7), a, b), Roughness=g.ramp(g.noise(23, 4), .3, .7, max(.03, rough - .04), min(1, rough + .04)), Metallic=metal, Specular_IOR_Level=spec)
    if emit: g.set(Emission_Color=c4(*emit), Emission_Strength=es)
    if True: g.m.cycles.emission_sampling = 'NONE'
    return g.m

def painted(name, col, dirt, grain=170, depth=.0016, streak=.5, low=.35, flat=False, tap=(1.5, 3.4), sc=('white_stucco_02', 1.7, 2.2), sc2=('plastered_wall_04', 2.6, 1.8)):
    """Sprayed exterior paint: blotches, water streaks, grime near the floor, stucco grain."""
    g = G(name, flat); p = g.xyz()
    blot = g.ramp(g.noise(1.1, 6, .62), .36, .70); st = g.ramp(g.noise(5.5, 5, .6, (1, 1, .07)), .50, .74)
    cl = g.ramp(g.noise(1.9, 3, .5, (1, 1, .02)), .50, .66); top = g.math('MULTIPLY', cl, g.ramp(g.math('ADD', p[2], g.math('MULTIPLY', g.noise(7, 3, .5, (1, 1, .05)), 1.6)), *tap)); foot = g.ramp(g.math('ADD', p[2], g.math('MULTIPLY', g.noise(4, 5), .22)), .10, .46, 1., 0.)
    fine = g.ramp(g.noise(38, 4, .7), .60, .78)
    d = g.math('ADD', g.math('MULTIPLY', blot, .22), g.math('MULTIPLY', g.math('MULTIPLY', st, top), streak))
    d = g.math('ADD', d, g.math('MULTIPLY', foot, low)); d = g.math('MINIMUM', g.math('ADD', d, g.math('MULTIPLY', fine, .10)), .92)
    k = g.math('MULTIPLY', g.scan(*sc), g.scan(*sc2)); g.set(Base_Color=g.tint(g.mix(d, c4(*col), c4(*dirt)), k), Roughness=g.math('ADD', g.math('MULTIPLY', g.scan(sc[0], sc[1], 1, 'rough'), .5), .35), Specular_IOR_Level=.3)
    h = g.math('ADD', g.math('MULTIPLY', g.scan(sc[0], sc[1] * .6, 1, 'disp'), 3.2), g.math('ADD', g.math('MULTIPLY', g.noise(grain), .5), g.math('MULTIPLY', g.noise(3.0, 3), 1.6))); g.bump(h, depth); return g.cheap([.86 * a + .14 * b for a, b in zip(col, dirt)])

def floor_mat():
    g = G('floor', True); p = g.xyz()
    path = g.ramp(g.math('ABSOLUTE', g.math('SUBTRACT', p[0], .82)), .18, .72)               # worn walking line
    blot = g.ramp(g.noise(2.6, 7, .65, (1, .16, 1)), .35, .74); edge = g.ramp(p[0], .015, .13, 1, 0); edge2 = g.ramp(p[0], 1.30, 1.45); spots = g.ramp(g.noise(14, 4, .6), .66, .76)
    run = g.ramp(g.noise(2.6, 5, .6, (1, .10, 1)), .46, .72)
    d = g.math('ADD', g.math('MULTIPLY', path, .34), g.math('MULTIPLY', blot, .24)); d = g.math('ADD', d, g.math('ADD', g.math('MULTIPLY', edge, .55), g.math('MULTIPLY', edge2, .25)))
    d = g.math('ADD', d, g.math('ADD', g.math('MULTIPLY', spots, .28), g.math('MULTIPLY', run, .22)))
    # welded seams of the vinyl sheet every 1.82 m
    fr = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('DIVIDE', p[1], 1.82)), .5)); seam = g.ramp(fr, .4965, .4985)
    d = g.math('MINIMUM', g.math('ADD', d, g.math('MULTIPLY', seam, .55)), .95)
    k = g.math('MULTIPLY', g.scan('concrete_floor_worn_001', 1.5, 4.5), g.scan('garage_floor', 2.2, .8)); g.set(Base_Color=g.tint(g.mix(d, c4(.225, .24, .243), c4(.062, .064, .064)), k), Specular_IOR_Level=.42)
    g.set(Roughness=g.math('ADD', g.math('ADD', g.ramp(g.noise(3.1, 6, .66, (1, .2, 1)), .33, .68, .20, .27), g.math('MULTIPLY', g.scan('garage_floor', 2.2, 1, 'rough'), .13)), g.math('MULTIPLY', path, .16)))
    wet = g.ramp(g.math('ADD', g.noise(1.15, 5, .6, (1, .36, 1)), g.math('MULTIPLY', g.noise(9), .16)), .575, .70)                    # standing water
    damp = g.ramp(g.noise(.8, 4, .6, (1, .6, 1)), .38, .58)
    dry = g.math('MULTIPLY', g.ramp(p[0], .55, .72, 1, 0), g.ramp(g.math('ABSOLUTE', g.math('SUBTRACT', p[1], 13.0)), .70, 1.0, 1, 0)); wet = g.math('MULTIPLY', wet, g.math('SUBTRACT', 1., dry)); damp = g.math('MULTIPLY', damp, g.math('SUBTRACT', 1., dry))
    rs = g.math('ADD', g.b.inputs['Roughness'].links[0].from_socket, g.math('MULTIPLY', dry, .35)); cs = g.b.inputs['Base Color'].links[0].from_socket
    g.set(Roughness=g.mixf(wet, g.math('SUBTRACT', rs, g.math('MULTIPLY', damp, .12)), .045), Base_Color=g.mix(g.math('ADD', g.math('MULTIPLY', damp, .35), g.math('MULTIPLY', wet, .30)), cs, c4(.030, .034, .035)))
    # embossed non-slip texture
    h = g.math('ADD', g.math('ADD', g.math('MULTIPLY', g.noise(95, im=DOTS), .45), g.math('MULTIPLY', g.scan('concrete_floor_worn_001', 1.5, 1, 'disp'), 1.8)), g.math('ADD', g.math('MULTIPLY', g.noise(1.4, 4), .12), g.math('MULTIPLY', seam, -1.5)))
    bp = g.bump(h, .0005); g.l(g.math('SUBTRACT', 1., g.math('MULTIPLY', wet, .93)), bp.inputs['Strength']); return g.cheap((.165, .176, .178))

def tex_mat(name, img, rough=.5, emit=0., metal=0.):
    g = G(name); i = g.n('TexImage'); i.image = bpy.data.images.load(os.path.abspath(img)); i.extension = 'EXTEND'
    g.m.cycles.emission_sampling = 'NONE'
    if emit: g.set(Base_Color=c4(0, 0, 0), Emission_Color=i.outputs[0], Emission_Strength=emit, Roughness=rough)
    else: g.set(Base_Color=i.outputs[0], Roughness=rough, Metallic=metal)
    return g.m

mW = painted('wall', (.57, .575, .565), (.165, .165, .16)); mC = painted('ceil', (.61, .615, .605), (.25, .25, .245), 120, .0022, .0, 0, True)
mP = painted('parapet', (.47, .475, .465), (.105, .105, .10), 150, .0018, 1.0, .5, tap=(.75, 2.0), sc2=('concrete_wall_006', 2.3, .75)); mSl = painted('gutter', (.20, .21, .21), (.05, .055, .05), 90, .002, .2, .2, True)
mF = floor_mat(); mSkirt = painted('skirt', (.135, .14, .14), (.045, .045, .042), 110, .002, .3, .6)
def door_mat():
    g = G('door'); p = g.xyz(); sc = g.ramp(g.noise(9, 6, .7, (1, 1, .35)), .58, .72); foot = g.ramp(p[2], .0, .45, 1, 0)
    d = g.math('MINIMUM', g.math('ADD', g.math('MULTIPLY', sc, g.math('ADD', g.math('MULTIPLY', foot, .7), .12)), g.math('MULTIPLY', g.ramp(g.noise(1.6, 5), .4, .7), .2)), .9)
    g.set(Base_Color=g.tint(g.mix(d, c4(.060, .165, .18), c4(.045, .064, .066)), g.scan('green_metal_rust', 1.1, 1.5)), Roughness=g.ramp(g.noise(5, 5), .3, .7, .30, .46)); g.bump(g.scan('green_metal_rust', 1.1, 1, 'disp'), .0012); return g.cheap((.058, .15, .163))

def steel(n, col, k, rough=.42):
    g = G(n); p = g.xyz(); low = g.math('MULTIPLY', g.ramp(p[2], .02, .22, .55, 0), g.ramp(g.noise(12), .42, .62)); rust = g.math('MULTIPLY', g.ramp(g.noise(31), .68, .76), g.math('MAXIMUM', g.ramp(p[2], .06, .30, 1, 0), g.ramp(g.noise(1.7, 3), .60, .72, 0, .8)))
    g.set(Base_Color=g.tint(g.mix(g.math('MULTIPLY', rust, .55), g.mix(low, c4(*col), c4(.09, .085, .08)), c4(.13, .06, .035)), g.scan('green_metal_rust', 1.2, k)), Roughness=g.ramp(g.scan('green_metal_rust', 1.2, 1, 'rough'), .2, .8, rough - .1, rough + .16)); g.bump(g.scan('green_metal_rust', 1.2, 1, 'disp'), .001); return g.cheap(col)
mD = door_mat(); mFr = steel('frame', (.095, .185, .19), 1.4); mPS = steel('ps', (.38, .405, .40), .9)
mAl = simple('alu', (.52, .54, .56), .38, .85); mSt = simple('steel', (.50, .51, .51), .46, 1., var=0);
def inner_door():
    g = G('innerdoor'); p = g.xyz(); sc = g.math('MULTIPLY', g.ramp(g.noise(13, 5, .7, (.16, 1, 1.5)), .66, .70), g.ramp(p[2], .06, .30, .20, 0)); hand = g.math('MULTIPLY', g.ramp(g.math('ABSOLUTE', g.math('SUBTRACT', p[2], 1.0)), .05, .30, .30, 0), g.ramp(p[0], .45, .78))
    return g.set(Base_Color=g.tint(g.mix(g.math('ADD', sc, hand), c4(.39, .40, .385), c4(.12, .11, .10)), g.scan('green_metal_rust', .9, .9)), Roughness=g.ramp(g.scan('green_metal_rust', .9, 1, 'rough'), .2, .8, .32, .55))
mInD = inner_door(); 
def paper(fn, w, h, bg, head, title, rows):
    r = random.Random(fn); im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h * .17), fill=head); d.text((w / 2, h * .085), title, font=font(int(h * .11)), fill=(235, 235, 232), anchor='mm')
    if rows == 7:
        for j, c in enumerate('日月火水木金土'): d.text((w * (.10 + .133 * j), h * .215), c, font=font(int(h * .036)), fill=((176, 60, 52) if j == 0 else (60, 96, 150) if j == 6 else (70, 74, 80)), anchor='mm')
        for k in range(1, 32):
            i, j = divmod(k + 2, 7); x, y = w * (.10 + .133 * j), h * (.285 + .135 * i); d.line((w * .04, y - h * .038, w * .96, y - h * .038), fill=(150, 154, 156), width=2); d.text((x, y), str(k), font=font(int(h * .048)), fill=(176, 60, 52) if j == 0 else (58, 62, 68), anchor='mm')
            t_ = {2: ('可燃', (176, 74, 60)), 5: ('可燃', (176, 74, 60)), 3: ('資源', (66, 122, 86)), 4: ('プラ', (64, 104, 152))}.get(j)
            if t_: d.text((x, y + h * .046), t_[0], font=font(int(h * .026)), fill=t_[1], anchor='mm')
    else:
        for i, l in enumerate(('水漏れ・つまり', 'トイレ 台所 浴室', '24時間 受付中', '見積り無料', 'お気軽にどうぞ')): d.text((w * .5, h * (.27 + .115 * i)), l, font=font(int(h * (.066 if i < 1 else .050))), fill=(150, 48, 44) if i in (0, 3) else (56, 60, 68), anchor='mm')
        d.rectangle((w * .08, h * .84, w * .92, h * .95), fill=(52, 84, 132))
    p = f'{TEX}/{fn}.png'; im.filter(ImageFilter.GaussianBlur(1.2)).save(p); return tex_mat(fn, p, .6)
mBk = simple('black', (.012, .012, .013), .4)
mPl = simple('plastic', (.60, .61, .61), .38); mPipe = simple('pipe', (.27, .285, .285), .5, var=.12); mRed = simple('red', (.50, .015, .012), .33)
mCard = simple('card', (.33, .235, .165), .85); mTape = simple('tape', (.56, .47, .38), .2); mPot = simple('pot', (.27, .115, .075), .8, var=.25); mSoil = simple('soil', (.03, .022, .018), 1.)
mLeaf = simple('leaf', (.035, .095, .035), .4, var=.45); mDry = simple('dry', (.11, .062, .034), .8, var=.4); mGl = G('darkglass').set(Base_Color=c4(.022, .028, .032), Roughness=.24)
mTube = simple('tube', (.8, .8, .8), .4, emit=(.93, 1., .95), es=46, var=0); mTube2 = simple('tube2', (.8, .8, .8), .4, emit=(.86, .97, 1.), es=33, var=0)
mTube.cycles.emission_sampling = mTube2.cycles.emission_sampling = 'NONE'
def emitter(n, col, st):
    g = G(n); e = g.n('Emission'); e.inputs[0].default_value = c4(*col); e.inputs[1].default_value = st; g.l(e.outputs[0], g.o.inputs[0]); return g.m
mEmA = emitter('emA', (.93, 1., .95), 45); mTube3 = simple('tube3', (.8, .8, .8), .4, emit=(1, .95, .86), es=22, var=0); mEmC = emitter('emC', (1, .95, .86), 21); mEmB = emitter('emB', (.86, .97, 1.), 32)
TUBES = {}
def tube_pair(u):
    col, st = {-1: ((.84, 1., .97), 46), 0: ((.80, 1., .96), 46), 1: ((.84, 1., .98), 44), 2: ((.8, 1, 1), 30), 3: ((.74, .96, 1.), 48), 4: ((.80, 1., .92), 36)}[u]
    v = simple(f'tubev{u}', (.5, .5, .5), .4, emit=col, es=st, var=0); e = emitter(f'tubee{u}', col, st)
    TUBES[u] = (next(n for n in v.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'], next(n for n in e.node_tree.nodes if n.type == 'EMISSION').inputs[1], st); return v, e
def light(kind, loc, col, watts, size):
    l = bpy.data.lights.new('l', kind); l.color = col; l.energy = watts; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = loc
    if kind == 'AREA': l.shape = 'DISK'; l.size = size
    else: l.shadow_soft_size = size
    return o
mLampR = simple('lampred', (.3, .01, .01), .3, emit=(1, .035, .02), es=3.2); mLed = simple('led', (.1, .1, .1), .3, emit=(.15, 1, .35), es=6); mLedB = simple('ledb', (.1, .1, .1), .3, emit=(.35, .75, 1), es=.7)
mIn = painted('inwall', (.52, .50, .475), (.30, .28, .26), 240, .0006, .1, .15); mInF = simple('infloor', (.20, .17, .15), .4); mTata = simple('tataki', (.17, .17, .18), .6, var=.05)
mCam = simple('camled', (.1, .1, .1), .3, emit=(.30, .72, 1.), es=.0, var=0); mStat = simple('status', (.1, .1, .1), .3, emit=(.8, .92, 1.), es=4., var=0)
VTC = []
def used(n, col, dust, rough, amt):
    g = G(n, True); tc = g.n('TexCoord'); VTC.append(tc); g.pos = tc.outputs['Object']
    film = g.ramp(g.noise(9), .36, .70, .05, .55); specks = g.ramp(g.noise(150), .66, .72); hair = g.ramp(g.noise(60, 4, .5, (.12, 1, 1)), .70, .73); scr = g.ramp(g.noise(70, 4, .5, (1, .06, 1)), .69, .73)
    d = g.math('MINIMUM', g.math('ADD', g.math('MULTIPLY', film, amt), g.math('MULTIPLY', g.math('MAXIMUM', g.math('MAXIMUM', specks, hair), g.math('MULTIPLY', scr, .7)), .5)), .9)
    return g.set(Base_Color=g.mix(d, c4(*col), c4(*dust)), Roughness=g.math('ADD', g.math('MULTIPLY', d, .45), rough))
mVac = used('vac', (.44, .44, .425), (.20, .19, .175), .28, .45); mVacD = used('vacd', (.016, .017, .019), (.085, .083, .078), .07, .16); mCloth = simple('mat', (.050, .052, .056), .97, var=.5); mUmb = simple('umb', (.02, .035, .10), .45, var=.3)
g = G('blk'); mNight = g.set(Base_Color=c4(.02, .021, .024), Roughness=1.)

# ---------------------------------------------------------------- geometry helpers
def obj(name, me, mat, bevel=0, seg=2, smooth=False):
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    if mat: me.materials.append(mat)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    if smooth: [setattr(p, 'use_smooth', True) for p in me.polygons]
    return o
def box(x0, x1, y0, y1, z0, z1, mat, bevel=.004, name='box'):
    me = bpy.data.meshes.new(name); v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.update(); return obj(name, me, mat, bevel)
def cyl(p, q, r, mat, n=20, r2=None, bevel=0, name='cyl'):
    from mathutils import Vector
    p, q = Vector(p), Vector(q); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=(q - p).length)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = obj(name, me, mat, bevel, smooth=False)
    for f in me.polygons: f.use_smooth = len(f.vertices) == 4
    o.location = (p + q) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (q - p).to_track_quat('Z', 'Y'); return o
def ball(c, r, mat, sc=(1, 1, 1), name='ball'):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = obj(name, me, mat, smooth=True); o.location = c; o.scale = sc; return o
def quad(vs, mat, name='quad'):
    """vs: bottom-left, bottom-right, top-right, top-left as seen by the viewer"""
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    return obj(name, me, mat)
def wallquad(x, y0, y1, z0, z1, mat): return quad([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], mat)   # faces +x
def font(s): return ImageFont.truetype(A.font, s)
def curve(pts, r, mat, name='cable'):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1)
    for a, b in zip(s.points, pts): a.co = (*b, 1)
    s.use_endpoint_u = True; s.order_u = 3; o = bpy.data.objects.new(name, c); COL.objects.link(o); c.materials.append(mat); return o

# ---------------------------------------------------------------- textures (all generated)
def plate(num, name):
    im = Image.new('RGB', (420, 300), (196, 200, 200)); d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 413, 293), outline=(120, 124, 126), width=4); d.text((210, 92), num, font=font(120), fill=(38, 42, 46), anchor='mm'); d.line((30, 175, 390, 175), fill=(120, 124, 126), width=3)
    if name: d.text((210, 232), name, font=font(74), fill=(45, 45, 50), anchor='mm')
    p = f'{TEX}/p{num}.png'; im.filter(ImageFilter.GaussianBlur(1)).save(p); return tex_mat('p' + num, p, .35)
def label(u):
    im = Image.new('RGB', (600, 200), (178, 181, 176)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 592, 192), outline=(70, 74, 78), width=4); d.text((300, 68), '水道・ガス メーター', font=font(54), fill=(48, 52, 58), anchor='mm'); d.text((300, 142), f'{401 + u} 号室', font=font(48), fill=(48, 52, 58), anchor='mm')
    q = random.Random(u + 40); [d.ellipse((x, y, x + w, y + w * .7), fill=(120, 104, 84)) for x, y, w in ((q.uniform(0, 590), q.uniform(0, 190), q.uniform(2, 7)) for _ in range(26))]; p = f'{TEX}/label{u}.png'; im.filter(ImageFilter.GaussianBlur(1.1)).save(p); return tex_mat(f'label{u}', p, .5)
def notice():
    im = Image.new('RGB', (840, 1188), (214, 217, 216)); d = ImageDraw.Draw(im)
    d.rectangle((60, 80, 780, 250), fill=(168, 40, 38)); d.text((420, 165), 'お 願 い', font=font(110), fill=(230, 230, 230), anchor='mm')
    for i, s in enumerate(['廊下は避難通路です。', '自転車・荷物などを', '置かないでください。']): d.text((420, 380 + i * 120), s, font=font(68), fill=(40, 40, 46), anchor='mm')
    for i, s in enumerate(['夜間はお静かに', 'お歩きください。']): d.text((420, 800 + i * 95), s, font=font(56), fill=(50, 50, 56), anchor='mm')
    d.text((770, 1100), '団地管理組合', font=font(44), fill=(50, 50, 56), anchor='rm')
    a = np.asarray(im, float); yy, xx = np.mgrid[:1188, :840]; a *= (1 - .05 * np.sin(xx / 133 + yy / 210))[..., None]; a *= np.where(abs(yy - 594) < 3, .82, 1)[..., None]
    p = f'{TEX}/notice.png'; Image.fromarray(a.clip(0, 255).astype('uint8')).save(p); return tex_mat('notice', p, .6)
def litwindow():
    w, h = 800, 450; yy, xx = np.mgrid[:h, :w]; a = np.exp(-(((xx - 520) / 420) ** 2 + ((yy - 40) / 330) ** 2)); im = np.stack([a * 1., a * .93, a * .84], -1) * 190 + 26
    im = Image.fromarray(im.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    for x, ww, hh, c in ((90, 46, 150, (60, 92, 70)), (150, 40, 120, (120, 70, 66)), (208, 60, 90, (150, 152, 158)), (560, 50, 170, (66, 82, 120)), (640, 90, 70, (120, 120, 122))): d.rectangle((x, h - hh, x + ww, h), fill=c)
    p = f'{TEX}/win.png'; im.filter(ImageFilter.GaussianBlur(13)).save(p); return tex_mat('litwin', p, .5, emit=1.5)
def facade(fn, bays, floors, seed):
    """Opposite block, gallery side. Every flat differs: curtains, dead lamps, AC units, clutter; stair tower and tanks break the outline."""
    r = random.Random(seed); px = 40; bw, fh = int(6.4 * px), int(2.75 * px); sky = 150; w, h = bays * bw, floors * fh + sky; im = np.zeros((h, w, 3)) + [.0030, .0033, .0040]
    def rect(x0, x1, y0, y1, c, k=1.):
        x0, x1, y0, y1 = [int(max(0, v)) for v in (x0, x1, y0, y1)]; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - k) + np.array(c) * k
    rect(0, w, sky - 14, sky, [.007, .0074, .008]); rect(bw * 1.2, bw * 1.75, sky - 74, sky - 10, [.0036, .0039, .0046]); rect(bw * 5.4, bw * 5.8, sky - 58, sky - 10, [.0036, .0039, .0046])
    for x in (2.6, 6.7): rect(bw * x, bw * x + 3, sky - 120, sky - 10, [.006, .006, .007]); [rect(bw * x - 22 + j * 3, bw * x + 24 - j * 3, sky - 112 + j * 12, sky - 110 + j * 12, [.006, .006, .007]) for j in range(4)]
    for f in range(floors):
        top = sky + f * fh; y0, y1 = top + 8, top + fh; yy, xx = np.mgrid[y0:y1, :w]; band = np.full((y1 - y0, w, 3), .0045); lamps = []
        for b in range(bays):
            k = 0 if r.random() < .12 else r.uniform(.55, 1.25); tint = np.array(r.choice([[.95, 1, .93], [.9, .98, 1], [1, .96, .88], [.86, 1, .95]])); cx = (b + .5) * bw + r.uniform(-14, 14)
            band += (k * .050 / (1 + (((xx - cx) / 58)**2 + ((yy - y0) / 40)**2)))[..., None] * tint; lamps.append((cx, k, tint))
        im[y0:y1] = band * np.clip(1.15 - .5 * (yy - y0)[..., None] / fh, .4, 1.1); im[top:top + 8] = [.006, .0064, .0068]
        for b in range(bays):
            x = b * bw; m = b % 2; q = lambda a, c: (x + a * px, x + c * px) if not m else (x + bw - c * px, x + bw - a * px)          # mirrored pairs share a stair
            d0, d1 = q(4.9, 5.75); dc = r.choice([[.35, .5, .5], [.3, .42, .45], [.5, .45, .42]]); im[y0 + 14:y1, int(d0):int(d1)] *= dc
            a0, a1 = q(*((2.35, 3.95) if r.random() < .8 else (2.5, 3.6))); wt, wb = y0 + 17, y0 + 48
            if r.random() < .34:
                c = np.array(r.choice([[1, .80, .60], [1, .88, .74], [.82, .92, 1], [.95, .97, .92], [.9, .62, .45]])) * r.uniform(.05, .34); g2 = np.linspace(1.15, .55, wb - wt)[:, None, None]; ww = int(a1) - int(a0); fold = (1 + .22 * np.sin(np.arange(ww) / r.uniform(1.5, 3) + r.random() * 6))[None, :, None]
                patch = c * g2 * fold; o = r.choice([0, 0, .35, .55]); patch[:, :int(ww * o)] *= .22; im[wt:wb, int(a0):int(a1)] = patch
            else: rect(a0, a1, wt, wb, [.0035, .004, .0046])
            for j in range(9): im[wt:wb, int(a0 + (a1 - a0) * j / 9)] *= .45
            rect((a0 + a1) / 2 - 1, (a0 + a1) / 2 + 1, wt, wb, [.012, .012, .013])
            if r.random() < .5: u0, u1 = q(1.1, 1.95); rect(u0, u1, y0 + 48, y0 + 70, [.028, .029, .029]); rect(u0 + 5, u0 + 21, y0 + 51, y0 + 67, [.008, .008, .009])
            if r.random() < .3: u0, _ = q(4.2, 4.5); rect(u0, u0 + r.uniform(8, 20), y0 + 50, y1, r.choice([[.02, .012, .01], [.01, .016, .022], [.02, .021, .02]]))
            if m: im[y0:y1, x + bw - 3:x + bw + 3] *= .4
            cx, k, tint = lamps[b]; rect(cx - 9, cx + 9, y0 + 3, y0 + 5, tint * 1.5 * k)
    im[:, int(bw * 3.98):int(bw * 4.42)] = [.0085, .0088, .009]                                                              # stair tower
    for f in range(floors): y = sky + f * fh + 30; rect(bw * 4.1, bw * 4.3, y, y + 34, np.array([.05, .054, .052]) * r.choice([1, 1, .3, 1.6]))
    im = np.stack([np.asarray(Image.fromarray(im[..., c].astype('float32')).filter(ImageFilter.GaussianBlur(1.3))) if 0 else cv_blur(im[..., c], 1.2) for c in range(3)], -1) + np.array([.0014, .0015, .0018])
    b = bpy.data.images.new(fn, w, h, float_buffer=True, alpha=True); rgba = np.ones((h, w, 4), 'float32'); rgba[..., :3] = im[::-1]; b.pixels.foreach_set(rgba.ravel()); b.update(); b.pack()
    g = G(fn); i = g.n('TexImage'); i.image = b; i.extension = 'EXTEND'; g.m.cycles.emission_sampling = 'NONE'; return g.set(Base_Color=c4(0, 0, 0), Emission_Color=i.outputs[0], Emission_Strength=1., Roughness=1.), w / px, h / px, fh / px, sky / px
def cv_blur(a, s):
    k = np.exp(-np.arange(-4, 5)**2 / (2 * s * s)); k /= k.sum(); a = np.apply_along_axis(np.convolve, 0, a, k, 'same'); return np.apply_along_axis(np.convolve, 1, a, k, 'same')
def block(fn, bays, floors, seed, p, d, base):
    """p: lower-left corner, d: direction along the facade; gallery parapets stand 1.4 m in front of the wall."""
    m, fw, fh, st, sk = facade(fn, bays, floors, seed); d = np.array(d, float); d /= np.hypot(*d); nrm = np.array([d[1], -d[0]]); p = np.array(p, float); e = p + d * fw; top = base + fh
    quad([(*p, base), (*e, base), (*e, top), (*p, top)], m); g = G(fn + 'p'); n = g.ramp(g.noise(.35, 4, .6, (1, 1, .3)), .3, .7, .6, 1.25); g.m.cycles.emission_sampling = 'NONE'
    mp = g.set(Base_Color=c4(0, 0, 0), Roughness=1., Emission_Color=c4(.0070, .0074, .0080), Emission_Strength=n); f0, f1 = p + nrm * 1.4, e + nrm * 1.4
    for f in range(floors): z = top - sk - (f + 1) * st; quad([(*f0, z - .12), (*f1, z - .12), (*f1, z + 1.12), (*f0, z + 1.12)], mp)
def exitsign():
    im = Image.new('RGB', (600, 300), (12, 150, 84)); d = ImageDraw.Draw(im); wh = (225, 240, 232)
    d.rectangle((40, 40, 250, 262), fill=wh); d.rectangle((84, 78, 206, 262), fill=(12, 150, 84)); d.ellipse((128, 92, 162, 126), fill=wh); d.line((146, 130, 138, 186), fill=wh, width=24)
    d.line((138, 186, 176, 240), fill=wh, width=16); d.line((138, 186, 100, 232), fill=wh, width=16); d.line((146, 140, 184, 168), fill=wh, width=12); d.line((146, 140, 108, 160), fill=wh, width=12)
    d.text((430, 105), '非常口', font=font(84), fill=wh, anchor='mm'); d.line((330, 210, 520, 210), fill=wh, width=22); d.polygon(((290, 210), (360, 165), (360, 255)), fill=wh)
    p = f'{TEX}/exit.png'; im.save(p); return tex_mat('exit', p, .4, emit=1.9)

# ---------------------------------------------------------------- shell
box(-.02, W - .17, L0, L1, -.2, 0, mF, 0, 'floor'); box(W - .17, W, L0, L1, -.2, -.022, mSl, 0, 'gutter'); box(W - .178, W - .165, L0, L1, -.05, .003, mSl, .002)
box(-.2, W + .16, L0, L1, H, H + .2, mC, 0, 'ceiling'); box(W, W + .15, L0, L1, -.25, 1.13, mP, .012, 'parapet'); box(W - .015, W + .165, L0, L1, 1.13, 1.165, mP, .008, 'coping')
box(W + .15, W + .16, L0, L1, H - .12, H + .1, mC, .003)                                      # slab edge
cyl((W + .07, L0, 1.29), (W + .07, L1, 1.29), .021, mAl)
for i in range(int((L1 - L0) / 1.6)): y = L0 + .4 + i * 1.6; cyl((W + .07, y, 1.16), (W + .07, y, 1.28), .011, mAl, 10)
box(-.2, W + .2, L0 - .2, L0, -.2, H + .2, mW, 0)
# end wall with stair door
box(-.2, W + .2, L1, L1 + .2, -.2, H + .2, mW, 0); box(.36, 1.26, L1 - .03, L1 + .01, 0, 2.02, mPS, .004); box(.40, 1.22, L1 - .045, L1 - .02, .02, 1.98, mD, .004); cyl((1.12, L1 - .09, .95), (.99, L1 - .09, .95), .011, mSt)
box(.52, 1.10, L1 - .11, L1 - .01, 2.10, 2.39, mPl, .008); quad([(.535, L1 - .112, 2.115), (1.085, L1 - .112, 2.115), (1.085, L1 - .112, 2.375), (.535, L1 - .112, 2.375)], exitsign())

NAMES = ['佐野', '', '西口', '森川', '', '大場']; WX = -.16
def doorset(y0, unit):
    y0d, y1d = y0 + DOOR[0], y0 + DOOR[1]
    for a, b, c, d in ((y0d - .045, y0d + .004, 0, 2.045), (y1d - .004, y1d + .045, 0, 2.045), (y0d - .045, y1d + .045, 1.996, 2.045)): box(-.183, .014, a, b, c, d, mFr, .003)
    box(-.13, .010, y0d, y1d, 0, .012, mSt, .003)
    parts = []; e = .008
    x0 = -.035; P = lambda o: parts.append(o) or o
    P(box(x0 - .04, x0, y0d + e, y1d - e, .016, 1.99, mD, .003, 'leaf'))
    for (a, b) in ((.18, .92), (1.08, 1.86)):                                              # pressed panel edges
        for q in ((y0d + .10, y0d + .108, a, b), (y1d - .108, y1d - .10, a, b), (y0d + .10, y1d - .10, a, a + .008), (y0d + .10, y1d - .10, b - .008, b)): P(box(x0, x0 + .0035, *q, mD, .0015))
    P(box(x0, x0 + .004, y0d + .045, y0d + .105, .86, 1.10, mSt, .002)); P(cyl((x0, y0d + .075, .94), (x0 + .052, y0d + .075, .94), .011, mSt)); P(cyl((x0 + .05, y0d + .068, .94), (x0 + .05, y0d + .185, .94), .0095, mSt, bevel=.003))
    P(cyl((x0, y0d + .075, 1.045), (x0 + .012, y0d + .075, 1.045), .017, mSt, bevel=.002)); P(box(x0 + .0118, x0 + .0126, y0d + .073, y0d + .077, 1.038, 1.052, mBk, 0))
    P(cyl((x0, (y0d + y1d) / 2, 1.47), (x0 + .005, (y0d + y1d) / 2, 1.47), .011, mSt)); P(box(x0, x0 + .008, y0d + .27, y0d + .58, .985, 1.055, mSt, .003)); P(box(x0 + .008, x0 + .010, y0d + .285, y0d + .565, 1.0, 1.04, mAl, .001))
    if unit == OPEN_UNIT:
        xi = x0 - .04                                                                       # inner face hardware
        P(cyl((xi, y0d + .075, .94), (xi - .052, y0d + .075, .94), .011, mSt)); P(cyl((xi - .05, y0d + .068, .94), (xi - .05, y0d + .185, .94), .0095, mSt)); P(box(xi - .02, xi, y0d + .055, y0d + .095, 1.03, 1.065, mSt, .003))
        ym = (y0d + y1d) / 2
        P(box(xi - .003, xi - .0005, y0d + .03, y1d - .03, .03, 1.975, mInD, .001))
        for q in ((y0d + .012, y0d + .024, .03, 1.975), (y1d - .024, y1d - .012, .03, 1.975), (y0d + .012, y1d - .012, 1.965, 1.977)): P(box(xi - .008, xi, *q, mBk, .002))      # gasket
        P(box(xi - .085, xi, y0d + .24, y0d + .60, .80, 1.07, mPl, .010)); P(box(xi - .090, xi - .084, y0d + .255, y0d + .585, .815, 1.0, mPl, .003))                         # mail receiver, lid, latch, slot
        P(box(xi - .0862, xi - .084, y0d + .25, y0d + .59, 1.004, 1.0075, mBk, 0)); P(box(xi - .097, xi - .089, y0d + .395, y0d + .445, .965, .99, mSt, .002)); P(box(xi - .0915, xi - .0895, y0d + .33, y0d + .51, .875, .893, mVacD, .001))
        P(box(xi - .055, xi - .003, y1d - .34, y1d - .10, 1.885, 1.945, mAl, .006)); P(cyl((xi - .03, y1d - .27, 1.945), (xi - .03, y1d - .27, 1.966), .014, mSt))                 # closer + jointed arm
        P(cyl((xi - .03, y1d - .27, 1.96), (xi - .17, y1d - .20, 1.965), .007, mSt)); P(cyl((xi - .17, y1d - .20, 1.965), (xi - .055, y1d - .02, 1.97), .007, mSt))
        P(box(xi - .012, xi, y0d + .05, y0d + .10, .84, 1.12, mSt, .003)); P(cyl((xi - .012, y0d + .075, 1.05), (xi - .034, y0d + .075, 1.05), .009, mSt)); P(box(xi - .042, xi - .03, y0d + .057, y0d + .093, 1.044, 1.056, mSt, .002))   # lock plate, thumb-turn
        P(box(xi - .016, xi, y0d + .045, y0d + .16, 1.25, 1.275, mSt, .003)); P(cyl((xi - .02, y0d + .15, 1.262), (xi - .02, y0d + .05, 1.262), .005, mSt)); P(cyl((xi - .010, ym, 1.47), (xi, ym, 1.47), .013, mSt))                   # guard bar, peephole
        for (yy, zz, w, h, m) in ((ym - .13, 1.20, .15, .21, paper('gomi', 430, 600, (214, 216, 210), (52, 104, 78), 'ごみ収集日', 7)), (ym + .06, 1.27, .092, .13, paper('chirashi', 420, 594, (205, 208, 212), (150, 52, 48), '水まわり修理', 5))):
            P(quad([(xi - .0045, yy + w, zz), (xi - .016, yy, zz + .006), (xi - .0045, yy, zz + h), (xi - .0045, yy + w, zz + h)], m))                      # curled corner
            P(cyl((xi, yy + w * .5, zz + h - .003), (xi - .009, yy + w * .5, zz + h - .003), .0075, mRed if w > .1 else mBk, 20, bevel=.002))
        for zz in (.22, 1.0, 1.78): P(cyl((x0 + .004, y1d + .002, zz - .05), (x0 + .004, y1d + .002, zz + .05), .009, mSt))
        piv = bpy.data.objects.new('pivot', None); COL.objects.link(piv); piv.location = (x0, y1d - .01, 0)
        bpy.context.view_layer.update()
        for o in parts: o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
        global PIV; PIV = piv; piv.rotation_euler[2] = math.radians(68); return piv

for u in range(-1, NU):
    y0 = u * UNIT; a = max(y0, L0)
    if u >= 0:
        # wall broken by door + window openings
        segs = [(y0, y0 + WIN[0], 0, H), (y0 + WIN[0], y0 + WIN[1], 0, 1.12), (y0 + WIN[0], y0 + WIN[1], 2.03, H), (y0 + WIN[1], y0 + DOOR[0], 0, H), (y0 + DOOR[0], y0 + DOOR[1], 2.0, H), (y0 + DOOR[1], y0 + UNIT, 0, H)]
        for q in segs: box(-.18, 0, *q, mW, 0, 'wall')
        for q0, q1 in ((y0, y0 + PS[0] - .03), (y0 + DOOR[1] + .045, y0 + UNIT)): box(-.01, .007, q0, q1, -.01, .075, mSkirt, .003)
        doorset(y0, u)
        # kitchen window: frame, two sashes, security grille
        w0, w1, z0, z1 = y0 + WIN[0], y0 + WIN[1], 1.12, 2.03; lit = u in (2,)
        for q in ((w0, w0 + .03, z0, z1), (w1 - .03, w1, z0, z1), (w0, w1, z0, z0 + .035), (w0, w1, z1 - .03, z1), ((w0 + w1) / 2 - .02, (w0 + w1) / 2 + .02, z0, z1)): box(-.11, -.03, *q, mAl, .002)
        wallquad(-.08, w0, w1, z0, z1, litwindow() if lit else mGl); box(-.03, .045, w0 - .03, w1 + .03, z0 - .035, z0, mAl, .004)
        k = 16
        for i in range(k + 1): yb = w0 + .02 + i * (w1 - w0 - .04) / k; box(.040, .055, yb - .006, yb + .006, z0 + .03, z1 + .02, mAl, .002)
        for zz in (z0 + .10, z1 - .07): box(.030, .042, w0 - .01, w1 + .01, zz - .011, zz + .011, mAl, .002)
        for yb in (w0 + .05, w1 - .05):
            for zz in (z0 + .10, z1 - .07): box(-.0, .032, yb - .01, yb + .01, zz - .01, zz + .01, mAl, 0)
        # meter cupboard: two louvred doors
        p0, p1 = y0 + PS[0], y0 + PS[1]; box(0, .012, p0 - .03, p1 + .03, .08, 2.06, mFr, .003); box(.010, .026, p0, p1, .11, 2.03, mPS, .003)
        for zz in (.2, 1.78):
            for i in range(7): box(.026, .031, p0 + .14, p1 - .14, zz + i * .022, zz + .010 + i * .022, mPS, .001); box(.0255, .0266, p0 + .142, p1 - .142, zz + i * .022 - .011, zz + i * .022 - .001, mBk, 0)
        box(.026, .034, p0 + .035, p0 + .075, 1.0, 1.11, mSt, .002); wallquad(.0275, p0 + .26, p1 - .26, 1.525, 1.575, label(u))
        # number plate + intercom on far side of door
        yp = y0 + DOOR[1] + .12; box(0, .008, yp, yp + .17, 1.50, 1.622, mPl, .002); wallquad(.0085, yp + .003, yp + .167, 1.503, 1.619, plate(str(401 + u), NAMES[u]))
        box(0, .024, yp + .035, yp + .125, 1.26, 1.39, mPl, .006); box(.024, .027, yp + .06, yp + .10, 1.275, 1.305, mGl, .003); box(.024, .0255, yp + .075, yp + .083, 1.365, 1.370, mLed, 0)
        for i in range(5): box(.0235, .0245, yp + .055, yp + .105, 1.32 + i * .007, 1.323 + i * .007, mBk, 0)
        # high bathroom vent
        cyl((0, y0 + 1.1, 2.2), (.05, y0 + 1.1, 2.2), .075, mAl, 24, bevel=.01); cyl((.03, y0 + 1.1, 2.17), (.075, y0 + 1.1, 2.15), .06, mAl, 24)
    else: box(-.18, 0, a, y0 + UNIT, 0, H, mW, 0, 'wall')
    # beam at unit boundary, drain pipe
    box(0, W + .15, y0 + UNIT - .09, y0 + UNIT + .09, H - .16, H, mC, .008, 'beam')
    yd = y0 + UNIT + .2; cyl((W - .075, yd, -.03), (W - .075, yd, H), .048, mPipe, 28)
    for zz in (.35, 1.45, 2.3): cyl((W - .075, yd, zz), (W - .075, yd, zz + .022), .053, mSt, 28); box(W - .03, W, yd - .012, yd + .012, zz, zz + .022, mSt, 0) if zz < 1.2 else None
    cyl((W - .075, yd, -.03), (W - .075, yd, .10), .056, mPipe, 28); cyl((W - .075, yd, -.03), (W - .075, yd, .012), .075, mSkirt, 28, r2=.060); cyl((W - .075, yd, 1.06), (W - .075, yd, 1.15), .055, mPipe, 28)
    # reflector batten light with a bare tube
    yc = y0 + UNIT / 2 + .2; xc = .82; t, te = tube_pair(u)
    me = bpy.data.meshes.new('refl'); hl = .33; pr = [(-.075, 0), (.075, 0), (.075, -.012), (.022, -.052), (-.022, -.052), (-.075, -.012)]
    me.from_pydata([(xc + x, yc + s * hl, H + z) for s in (-1, 1) for x, z in pr], [], [tuple(range(6)), tuple(range(11, 5, -1))] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)]); me.update(); obj('refl', me, mPl)
    vis = cyl((xc, yc - .295, H - .078), (xc, yc + .295, H - .078), .0155, t, 16, name='tube')      # what the lens sees
    vis.visible_diffuse = vis.visible_shadow = vis.visible_glossy = False
    lamp = cyl((xc, yc - .295, H - .078), (xc, yc + .295, H - .078), .017, te, 5, name='lamp')   # what lights the scene: 5 sides, no caps
    bm = bmesh.new(); bm.from_mesh(lamp.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) == 5], context='FACES_ONLY'); bm.to_mesh(lamp.data); bm.free(); lamp.visible_camera = False
    for s in (-1, 1): box(xc - .014, xc + .014, yc + s * .312 - .012, yc + s * .312 + .012, H - .10, H - .045, mPl, .003); cyl((xc, yc + s * .30, H - .078), (xc, yc + s * .275, H - .078), .0162, mAl, 16)
# conduit run + junction boxes along wall top, and an untidy phone cable
cyl((.022, L0, 2.36), (.022, L1, 2.36), .0125, mPipe, 12); cyl((.018, L0, 2.315), (.018, L1, 2.315), .008, mPipe, 10)
for u in range(-1, NU):
    y = u * UNIT + UNIT / 2 + .2; box(0, .048, y - .05, y + .05, 2.31, 2.41, mPipe, .005); cyl((.03, y, 2.40), (.03, y, H), .0125, mPipe, 12); cyl((.03, y, H - .015), (.75, y, H - .015), .0125, mPipe, 12)
    for k in range(5): yy = u * UNIT + .6 + k * 1.25; box(0, .037, yy - .008, yy + .008, 2.34, 2.38, mSt, .001)
curve([(.012, 6.2 + i * .45, 2.255 - .02 * math.sin(i * 1.7) - (.035 if i % 3 == 1 else 0)) for i in range(22)], .0032, mBk)

# interior of the open flat: genkan
oy = OPEN_UNIT * UNIT + DOOR[0]; a, b = oy - .28, oy + 1.15
box(-1.9, -.12, a, b, -.2, -.004, mTata, 0); box(-3.6, -1.35, a, b, -.004, .012, mInF, .004); box(-3.7, -3.6, a, b, -.2, 2.4, mIn, 0); box(-3.7, -.18, a - .1, a, -.2, 2.4, mIn, 0); box(-3.7, -.18, b, b + .1, -.2, 2.4, mIn, 0); box(-3.7, -.18, a, b, 2.3, 2.4, mIn, 0)
box(-1.35, -.45, b - .32, b, 0, .92, simple('shoebox', (.30, .23, .19), .4), .006); cyl((-.75, oy + .42, 2.3), (-.75, oy + .42, 2.25), .14, simple('dl', (.8, .8, .8), .4, emit=(1, .88, .78), es=16, var=0), 28)
for q in (() if PROPS else ((oy + .60, -.42), (oy + .70, -.44))): ball((q[1], q[0], .035), .04, mBk, (3.0, 1.05, .9))
ball((-.9, b - .17, 1.0), .055, mUmb, (1, 1, 1.5))

dcy = oy - .135; box(0, .020, dcy - .024, dcy + .024, 1.34, 1.47, mPl, .010); cyl((.018, dcy, 1.437), (.0235, dcy, 1.437), .0165, mBk, 32, bevel=.002); cyl((.0235, dcy, 1.437), (.0245, dcy, 1.437), .0075, mGl, 24); cyl((.018, dcy, 1.375), (.0222, dcy, 1.375), .0145, mPl, 32, bevel=.002); cyl((.0205, dcy, 1.375), (.0212, dcy, 1.375), .0165, mCam, 32)
light('AREA', (-.75, oy + .42, 2.24), (1, .87, .76), 9, .20)
yb = b - .004
box(-.62, -.55, yb - .004, yb + .01, 1.12, 1.24, mPl, .003); box(-.60, -.57, yb - .008, yb, 1.15, 1.21, mPl, .002)                          # light switch
box(-3.6, -.19, yb - .010, yb + .01, 0, .07, mInF, .002)
def prop(name, scale, x, y, rot, z=0., lean=0., dim=1.):
    """Scanned GLB, scaled, turned, then rested by its bounding box: centre at x,y, lowest point at z."""
    from mathutils import Matrix, Vector
    old = set(bpy.data.objects); mats = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f'{PROPS}/{name}.glb'); new = [o for o in bpy.data.objects if o not in old]
    for m in set(bpy.data.materials) - mats: m.cycles.emission_sampling = 'NONE'
    X = Matrix.Rotation(lean, 4, 'Y') @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(scale, 4); bpy.context.view_layer.update(); roots = [o for o in new if o.parent is None]
    for o in roots: o.matrix_world = X @ o.matrix_world
    bpy.context.view_layer.update(); P = np.array([o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]); lo, hi = P.min(0), P.max(0)
    T = Matrix.Translation((x - (lo[0] + hi[0]) / 2, y - (lo[1] + hi[1]) / 2, z - lo[2]))
    for o in roots: o.matrix_world = T @ o.matrix_world
    print('PROP', name, (hi - lo).round(2), flush=True)
# fire bell set + extinguisher + notice
fy = 6.95; oyb = 0
box(0, .055, fy, fy + .30, 1.18, 1.98, mRed, .008); cyl((.055, fy + .15, 1.83), (.085, fy + .15, 1.83), .036, mSt, 24); ball((.085, fy + .15, 1.83), .032, mLampR, (.8, 1, 1)); light('POINT', (.15, fy + .15, 1.83), (1, .05, .03), .035, .03); cyl((.055, fy + .15, 1.62), (.088, fy + .15, 1.62), .085, mRed, 32, bevel=.012); cyl((.055, fy + .15, 1.36), (.066, fy + .15, 1.36), .045, mPl, 28); cyl((.066, fy + .15, 1.36), (.069, fy + .15, 1.36), .022, mRed, 24)
ey = 7.45
if PROPS: prop('extinguisher', .01877, .135, ey + .13, 4.3); prop('kids_bike', .92, .30, 3.35, math.pi + .05, lean=-.14)
else:
    cyl((.11, ey + .13, .06), (.11, ey + .13, .42), .066, mRed, 28, bevel=.012); ball((.11, ey + .13, .42), .064, mRed, (1, 1, .55)); cyl((.11, ey + .13, .44), (.11, ey + .13, .50), .018, mSt)
if PROPS: prop('shoes', .95, -.62, oy + .66, 1.9)
wallquad(.003, 5.98 + .42 - .22, 5.98 + .42 - .01, 1.36, 1.657, notice()) if 0 else wallquad(.003, 8.05, 8.26, 1.36, 1.657, notice())
for q in ((8.05, 1.657), (8.26, 1.657), (8.05, 1.36), (8.26, 1.36)): wallquad(.0036, q[0] - .018, q[0] + .018, q[1] - .008, q[1] + .008, mTape)

# lived-in clutter
mDamp = simple('damp', (.055, .056, .054), .4, var=.3)
def plant(x, y, h, n, seed, scale=1.):
    r = random.Random(seed); cyl((x, y, .006), (x, y, .16 * scale), .065 * scale, mPot, 28, r2=.092 * scale, bevel=.004); cyl((x, y, .15 * scale), (x, y, .176 * scale), .099 * scale, mPot, 28, bevel=.004); cyl((x, y, .165 * scale), (x, y, .177 * scale), .086 * scale, mSoil)
    cyl((x, y, 0), (x, y, .012), .088 * scale, mSoil, 32, r2=.098 * scale); cyl((x + .015, y + .01, 0), (x + .015, y + .01, .0008), .135 * scale, mDamp, 40)
    V, F = [], []
    for i in range(n):
        a = r.uniform(0, 6.283); base = r.uniform(.15, 1) * h; ln = r.uniform(.07, .15) * scale * 1.3; wd = ln * .27; el = r.uniform(-.2, 1.1); rr = r.uniform(.01, .07) * scale
        d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], r.uniform(-.4, .4)]); p = np.array([x, y, .17 * scale + base]) + d * rr
        k = len(V); prev = p
        for j in range(6):
            t = j / 5; w = wd * math.sin(math.pi * (t * .9 + .08)); q = prev + (d * math.cos(el - t * 1.5) + np.array([0, 0, math.sin(el - t * 1.5)])) * ln / 5; V += [tuple(q - s * w), tuple(q + np.array([0, 0, -w * .4])), tuple(q + s * w)]; prev = q
            if j: b0 = k + (j - 1) * 3; F += [(b0, b0 + 1, b0 + 4, b0 + 3), (b0 + 1, b0 + 2, b0 + 5, b0 + 4)]
    V = [(max(.02, v[0]), v[1], v[2]) for v in V]
    me = bpy.data.meshes.new('leaves'); me.from_pydata(V, [], F); me.update(); obj('leaves', me, mLeaf, smooth=True)
    for i in range(6): a = r.uniform(0, 6.28); curve([(x, y, .16 * scale), (x + .02 * math.cos(a), y + .02 * math.sin(a), .16 * scale + h * .5), (x + .05 * math.cos(a), y + .05 * math.sin(a), .16 * scale + h)], .0028, mDry)
if PROPS:
    prop('plant2', .0842, .24, 6.15, .8); prop('plant1', .06326, .17, 2.05, 0); prop('plant1', .055, .15, 6.52, 2)
    for x_, y_, r_ in ((.24, 6.15, .14), (.17, 2.05, .12), (.15, 6.52, .11)): cyl((x_ + .015, y_, 0), (x_ + .015, y_, .0008), r_, mDamp, 40)
else: plant(.16, 6.02 + .14, .34, 70, 1); plant(.15, 2.0, .26, 46, 2, .9); plant(.17, 1.72, .5, 80, 3, 1.1)
plant(.16, 13.4, .42, 80, 4); plant(.15, 13.75, .22, 50, 5, .85); plant(.17, 20.2, .5, 80, 6)
def carton(x, y, w, d, h, rot):
    e = bpy.data.objects.new('carton', None); COL.objects.link(e); ps = [box(-w / 2, w / 2, -d / 2, d / 2, 0, h, mCard, .004), box(-w / 2 - .0006, w / 2 + .0006, -.024, .024, h - .07, h + .0008, mTape, 0), box(-.0009 - w / 2, w / 2 + .0009, -d / 2 + .03, -d / 2 + .0305, .02, .05, mBk, 0)]
    ps.append(quad([(-w * .1, -d / 2 + .02, h + .0012), (w * .38, -d / 2 + .02, h + .0012), (w * .38, -.04, h + .0012), (-w * .1, -.04, h + .0012)], mPl))
    for p in ps: p.parent = e
    e.location = (x, y, 0); e.rotation_euler[2] = rot; return e
if PROPS: prop('carton', 1.1173, .20, 4.66, .12)
else: carton(.19, 4.62, .30, .24, .19, .07)
carton(.21, 17.4, .34, .28, .30, -.1)
def umbrella(y, mat, seed=0, lean=.0, bar=1.22):
    """Closed umbrella hanging by its hook over the grille's lower bar: hook, shaft, strapped pleats, ferrule."""
    r = random.Random(seed); n, m, X = 160, 40, .056; V = []; jit = [r.uniform(.6, 1.35) for _ in range(8)]; tw = r.uniform(1.6, 2.6); z0 = bar - .165; L = .60
    for i in range(m):
        t = i / (m - 1); base = np.interp(t, [0, .05, .17, .22, .27, .45, .80, .97, 1], [.026, .032, .029, .0225, .028, .032, .021, .009, .006]); loose = np.interp(t, [0, .17, .22, .27, .6, 1], [.62, .36, .10, .30, .30, .12])
        for j in range(n):
            a = j * 2 * math.pi / n; u = (a * 8 / (2 * math.pi) + t * tw) % 8; k = int(u); f = u - k; pleat = (f ** .55) * (1 - f) ** .18 * 1.5 - .55                       # each panel rolls over the next: soft rise, sharp edge
            q = base * (1 + loose * jit[k] * pleat) + .0006 * math.sin(a * 23 + t * 60); V.append((max(.004, X - .030 * t + q * math.cos(a)), y + lean * t + q * math.sin(a), z0 - L * t - (.012 * jit[k] * f if i == 0 else 0)))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    me = bpy.data.meshes.new('umb'); me.from_pydata(V, [], F); me.update(); obj('umb', me, mat, smooth=True); P = lambda t: (X - .030 * t, y + lean * t, z0 - L * t)
    cyl(P(.985), P(1.075), .0036, mSt, 12, bevel=.001); cyl(P(1.075), P(1.10), .0050, mBk, 12); cyl(P(.03), (X, y, z0 + .075), .0046, mSt, 12); cyl((X, y, z0 + .020), (X, y, z0 + .050), .0085, mBk, 14, bevel=.002)
    cyl(P(.205), P(.240), .0262, mat, 28, bevel=.002); c = P(.222); cyl((c[0] + .024, c[1] - .010, c[2]), (c[0] + .0285, c[1] - .011, c[2]), .006, mSt, 14)                              # strap and snap
    for k in range(8): a = k * .785 + .2; ball((X + .031 * math.cos(a), y + .031 * math.sin(a), z0 + .004), .0030, mSt)                                                              # rib tips
    curve([(X, y, z0 + .065), (X, y, z0 + .115), (X, y, bar + .000), (X - .004, y, bar + .026), (.036, y, bar + .034), (.019, y, bar + .024), (.017, y, bar - .006), (.017, y, bar - .030)], .0078, mBk)
umbrella(9.02, simple('umbA', (.030, .050, .115), .38, var=.25), 3, .010); umbrella(9.17, simple('umbB', (.36, .385, .39), .30, var=.12), 5, -.006)
for u, m in ((0, mCloth), (2, mCloth)): box(.05, .47, u * UNIT + 4.98, u * UNIT + 5.68, 0, .017, m, .006)
# dead leaves + grit collected in the drain
V, F = [], []
for i in range(230):
    x = R.uniform(W - .16, W - .01) if R.random() < .8 else R.uniform(.02, W - .2); y = R.uniform(0, 26); z = -.021 if x > W - .17 else .001; s = R.uniform(.004, .022) if R.random() < .35 else R.uniform(.001, .005); a = R.uniform(0, 6.28); k = len(V)
    for j in range(5): b = a + j * 1.2566; q = s * (1.6 if j == 0 else R.uniform(.5, .9)); V.append((min(W - .003, x + q * math.cos(b)), y + q * math.sin(b), z + R.uniform(0, s * .5)))
    F.append(tuple(range(k, k + 5)))
me = bpy.data.meshes.new('litter'); me.from_pydata(V, [], F); me.update(); obj('litter', me, mDry)
for y in (3.1, 9.5, 15.9, 22.3): cyl((W - .085, y, -.022), (W - .085, y, -.016), .045, steel('drain' + str(int(y)), (.16, .16, .155), 1.6, .6), 24)

# outside: opposite blocks, dark ground, a few street lamps
block('fA', 9, 8, 3, (7, 66), (1, .30), -14.5); block('fB', 12, 6, 5, (-8, 128), (1, .06), -13)
box(2, 160, -20, 200, -12.2, -12, mNight, 0)
wd = bpy.data.worlds.new('w'); S.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .46, .55, 1); bg.inputs[1].default_value = .0045

# ---------------------------------------------------------------- robot vacuum
rb = bpy.data.objects.new('robot', None); COL.objects.link(rb); rb.rotation_mode = 'XYZ'
def arc(r0, r1, z0, z1, a0, a1, mat, n=60, bevel=.002):
    """ring segment"""
    V = [(q * math.cos(a), q * math.sin(a), z) for i in range(n + 1) for a in [a0 + (a1 - a0) * i / n] for q, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
    F = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n) for j in range(4)] + [(3, 2, 1, 0), tuple(n * 4 + k for k in range(4))]
    me = bpy.data.meshes.new('arc'); me.from_pydata(V, [], F); me.update(); o = obj('arc', me, mat, bevel, 3); [setattr(p, 'use_smooth', True) for p in me.polygons]; md = o.modifiers.new('n', 'WEIGHTED_NORMAL'); return o
rp = [cyl((0, 0, .008), (0, 0, .022), .158, mVacD, 72, bevel=.003), cyl((0, 0, .022), (0, 0, .070), .1610, mVacD, 72)]                                        # chassis, dark core seen through the gaps
rp += [arc(.150, .1735, .0225, .0640, -1.50, 1.50, mVac, bevel=.005), arc(.150, .1690, .0205, .0655, 1.535, 2 * math.pi - 1.535, mVac, bevel=.005)]              # sprung front bumper, rear shell
rp += [cyl((0, 0, .0672), (0, 0, .0835), .1690, mVac, 96, bevel=.0065), cyl((0, 0, .0834), (0, 0, .0843), .1495, mVacD, 96, bevel=.0004)]                       # lid with glossy inlay
rp += [cyl((-.050, 0, .084), (-.050, 0, .0905), .0430, mVacD, 56), cyl((-.050, 0, .0905), (-.050, 0, .1010), .0445, mVac, 56, bevel=.0035), cyl((-.050, 0, .1009), (-.050, 0, .1014), .030, mVacD, 40)]    # laser turret
rp += [box(-.050 + .0425 * math.cos(k * .5236) - .0012, -.050 + .0425 * math.cos(k * .5236) + .0012, .0425 * math.sin(k * .5236) - .0012, .0425 * math.sin(k * .5236) + .0012, .084, .0908, mVac, 0) for k in range(12)]
rp += [arc(.1660, .1740, .0370, .0520, -.42, .42, mVacD, 24, .001), arc(.1710, .1742, .0290, .0305, -1.35, 1.35, mVacD, 40, 0), box(-.1705, -.166, -.018, -.006, .034, .046, mSt, .001), box(-.1705, -.166, .006, .018, .034, .046, mSt, .001)]   # sensor window, rubber line, charging contacts
rp += [cyl((.062, 0, .0842), (.062, 0, .0850), .0125, mVac, 32, bevel=.0004), cyl((.062, 0, .0842), (.062, 0, .0847), .0155, mStat, 32), cyl((.058, .034, .0842), (.058, .034, .0849), .0065, mVac, 24), cyl((.058, -.034, .0842), (.058, -.034, .0849), .0065, mVac, 24)]
rp += [cyl((.0, s_ * .118, .022), (.0, s_ * .136, .022), .030, mBk, 28) for s_ in (-1, 1)] + [arc(.1495, .1502, .0834, .0846, -.55, .55, mStat, 24, 0)]
br = bpy.data.objects.new('brush', None); COL.objects.link(br); br.location = (.115, -.105, .010); br.parent = rb
for k in range(3): c = curve([(0, 0, 0), (.05 * math.cos(k * 2.094), .05 * math.sin(k * 2.094), -.003), (.092 * math.cos(k * 2.094 + .25), .092 * math.sin(k * 2.094 + .25), -.007)], .0016, mBk); c.parent = br
for o in rp: o.parent = rb
hl = bpy.data.lights.new('headlight', 'SPOT'); hl.color = (.86, .94, 1.); hl.energy = 1.5; hl.spot_size = math.radians(104); hl.spot_blend = .8; hl.shadow_soft_size = .006      # small LED under the bumper lip
ho_ = bpy.data.objects.new('headlight', hl); COL.objects.link(ho_); ho_.parent = rb; ho_.location = (.178, 0, .058); ho_.rotation_euler = (0, -math.radians(90 - 26), 0)
rg = bpy.data.lights.new('redglow', 'POINT'); rg.color = (1., .035, .02); rg.shadow_soft_size = .02; rgo = bpy.data.objects.new('redglow', rg); COL.objects.link(rgo); rgo.parent = rb; rgo.location = (.10, 0, .125)
led = ball((.1745, 0, .058), .0042, simple('hled', (.8, .8, .8), .3, emit=(.86, .94, 1.), es=16, var=0), (.4, 2.2, 1.)); led.parent = rb
for tc in VTC: tc.object = rb

# ---------------------------------------------------------------- the figure
fg = bpy.data.objects.new('figure', None); COL.objects.link(fg); head = bpy.data.objects.new('head', None); COL.objects.link(head); head.parent = fg; head.location = (0, 0, 1.40)
def build_figure():
    # local space: faces -y (towards the camera), 1.58 m tall, hem never reaches the floor
    r = random.Random(11); g = G('gown'); st = g.ramp(g.noise(5, 5, .6, (1, 1, .4)), .42, .72); lo_ = g.ramp(g.xyz()[2], .12, .50, .42, 0)
    g.set(Base_Color=g.mix(g.math('MINIMUM', g.math('ADD', g.math('MULTIPLY', st, .25), lo_), .9), c4(.72, .73, .72), c4(.12, .115, .105)), Roughness=.9); g.bump(g.noise(260), .0006); gown = g.m
    skin = simple('skin', (.47, .49, .48), .45, var=.08); hairm = simple('hair', (.006, .006, .007), .33); V, F = [], []; n, m = 120, 46
    zs = np.linspace(1.385, .13, m); wx = np.interp(zs, [.13, .5, .95, 1.12, 1.28, 1.34, 1.385], [.196, .172, .143, .138, .170, .163, .058]); wy = np.interp(zs, [.13, .5, .95, 1.12, 1.28, 1.385], [.170, .145, .105, .100, .105, .055])
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    for i, z in enumerate(zs):
        d = np.clip((1.12 - z) / 1.0, 0, 1)
        for j in range(n):
            a = j / n * 2 * math.pi; f = d * (.13 * math.sin(a * 7 + ph[0] + z * 1.2) + .05 * math.sin(a * 2 + 1.1) + .08 * math.sin(a * 12 + ph[1] - z * 2) + .04 * math.sin(a * 19 + ph[2])) + .012 * math.sin(a * 5 + z * 23 + ph[3])
            hem = (.022 * math.sin(a * 2 + ph[4]) + .012 * math.sin(a * 5 + ph[5]) + .006 * math.sin(a * 7 + ph[0] + .8) + .0025 * math.sin(a * 13 + ph[1])) * (i / (m - 1)) ** 5; V.append((wx[i] * (1 + f) * math.cos(a), wy[i] * (1 + f * 1.3) * math.sin(a), z + hem))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    me = bpy.data.meshes.new('gown'); me.from_pydata(V, [], F); me.update(); out = [obj('gown', me, gown, smooth=True)]
    for sd in (-1, 1):                                                                       # sleeves, wrists, long hands
        V, n2, m2 = [], 28, 26
        for i in range(m2):
            q = i / (m2 - 1); qo = q * .54; cx = sd * (.150 + .055 * math.sin(qo * 1.9)); cy = -.012 - .055 * qo * qo; z = 1.315 - .60 * qo; rad = np.interp(q, [0, .2, .65, 1], [.045, .056, .055, .062])
            for j in range(n2): a = j / n2 * 2 * math.pi; w = rad * (1 + .10 * math.sin(a * 5 + q * 9 + sd) * q + .07 * math.sin(q * 34 + a * 2) * (.3 < q < .75)); fl = max(0, (q - .72) / .28) ** 1.5; V.append((cx + w * math.cos(a) * .85 - sd * .012 * fl, cy + w * math.sin(a), z - fl * (.010 + .016 * math.sin(a + 1.1 * sd) + .012 * math.sin(a * 3 + sd * 2.1) + .008 * math.sin(a * 7 + 1))))
        F = [(i * n2 + j, i * n2 + (j + 1) % n2, (i + 1) * n2 + (j + 1) % n2, (i + 1) * n2 + j) for i in range(m2 - 1) for j in range(n2)]
        me = bpy.data.meshes.new('sleeve'); me.from_pydata(V, [], F); me.update(); out.append(obj('sleeve', me, gown, smooth=True)); hx, hy = sd * .202, -.068
        out.append(cyl((sd * .1935, -.024, 1.04), (hx, hy, .70), .032, skin, 18, r2=.0205)); out.append(cyl((hx, hy, .702), (hx, hy - .004, .655), .0205, skin, 16, r2=.020)); out.append(ball((hx, hy - .006, .635), .036, skin, (.52, .9, 1.15)))
        for k in range(4):
            fx = hy - .036 + k * .020; ln = (.070, .082, .078, .060)[k]; out.append(curve([(hx, fx, .61), (hx - sd * .004, fx - .002, .61 - ln * .5), (hx - sd * .014, fx - .004, .61 - ln)], .0066, skin))
        out.append(curve([(hx - sd * .008, hy - .034, .645), (hx - sd * .016, hy - .050, .612), (hx - sd * .018, hy - .050, .585)], .0072, skin))
    for o in out: o.parent = fg
    hs = [ball((0, 0, .075), .088, skin, (.80, .96, 1.22)), cyl((0, .012, -.07), (0, .008, .02), .044, skin, 20), ball((0, -.080, .055), .014, skin, (.8, 1, 1.5))]
    for sx in (-1, 1): hs.append(ball((sx * .030, -.071, .088), .0165, mBk, (1.1, .55, .75)))
    hs.append(ball((0, -.076, .012), .012, mBk, (1.5, .5, .55)))
    c = bpy.data.curves.new('hair', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0026; c.bevel_resolution = 0; c.resolution_u = 5
    for i in range(3000):
        a = r.uniform(0, 2 * math.pi); e = r.uniform(.15, 1.0); front = -math.sin(a)                       # roots over the scalp, parting on top
        if front > .86 and r.random() < .75: continue                                                       # thin gap down the face
        rt = np.array([.074 * math.cos(a) * math.sin(e * 1.45), .088 * math.sin(a) * math.sin(e * 1.45), .078 + .110 * math.cos(e * 1.45)]); ln = (r.uniform(.40, .64) + .10 * math.sin(a * 5 + 1.3) * math.sin(a * 11)) * r.choice((1, 1, 1, 1, 1, 1.14, 1.24, .8, .62)); out_ = np.array([math.cos(a), math.sin(a), 0]); cl = round(a * 9) / 9 - a
        w1 = .083 + r.uniform(0, .012); fz = r.random() < .06; k_ = 1.22 if fz else 1.; sg_ = .030 if fz else .009; a_ = a - .42 * math.sin(2 * a); pts = [rt, rt * 1.02 + out_ * .012 + [0, 0, -.01], np.array([w1 * math.cos(a) * .93, w1 * math.sin(a) * 1.08, .05]), np.array([(w1 - .010) * k_ * math.cos(a + cl * .5), (w1 + .010) * k_ * math.sin(a + cl * .5), -.10]), np.array([.112 * k_ * math.cos(a_ + cl * .8) + r.gauss(0, sg_), .152 * math.sin(a_ + cl * .8) + r.gauss(0, .008), -.10 - ln * .55]), np.array([.098 * k_ * math.cos(a_ + cl) + r.gauss(0, sg_ + .006), .152 * math.sin(a_ + cl) + r.gauss(0, .014), -.10 - ln])]
        pts = [np.array(p_) + [0, min(0, p_[2]) * math.tan(.30), 0] for p_ in pts]                       # head is bowed: hair still hangs plumb
        sp = c.splines.new('NURBS'); sp.points.add(5); sp.use_endpoint_u = True; sp.order_u = 4
        for p_, q_, rr in zip(sp.points, pts, (1, 1, 1, 1, 1, .45)): p_.co = (*q_, 1); p_.radius = rr
    ho = bpy.data.objects.new('hair', c); COL.objects.link(ho); c.materials.append(hairm); hs.append(ho)
    global PLUMB; ho.shape_key_add(name='Basis'); PLUMB = ho.shape_key_add(name='plumb'); i = 0                 # head tilts sideways: the lengths still fall straight down
    for sp in c.splines:
        for p_ in sp.points: x_, y_, z_ = p_.co[:3]; PLUMB.data[i].co = (x_ - min(0., z_ + .06) * math.tan(.39) * .82, y_, z_); i += 1
    for o in hs: o.parent = head
build_figure()
FIG = [o for o in bpy.data.objects if o.parent in (fg, head)]; bsdf = lambda m: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); STAT, CAMLED = bsdf(mStat), bsdf(mCam)
def stage(f):
    """per-frame light levels and figure position (set directly: no in-between motion)"""
    t = f / M.FPS
    for u, (v, e, st) in TUBES.items(): k = M.lamp(t, u); v.default_value = st * k + .004; e.default_value = st * k
    x, y, sw, tilt, on = M.figure(t); fg.location = (x, y, -.045); fg.rotation_euler = (.010 * math.sin(t * 1.7), sw * .35, sw); head.rotation_euler = (.30, tilt, 0); PLUMB.value = min(1., math.tan(max(0., tilt)) / math.tan(.39))
    for o in FIG: o.hide_render = not on
    red, k = M.robot_led(t); e = STAT.inputs; e['Emission Color'].default_value = c4(1., .05, .03) if red else c4(.75, .90, 1.); e['Emission Strength'].default_value = 4.5 * k if red else 5.
    CAMLED.inputs['Emission Strength'].default_value = 5. if t > M.AT['g6'] - 1.0 else 1.2; rg.energy = (.085 if t < M.OUT_A[0] else .048 if t < M.OUT_B[0] + .3 else 3.2) * k if red else 0.; hl.energy = 2.6 * (0. if red else 1.)

# ---------------------------------------------------------------- camera + animation
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); COL.objects.link(co); S.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = 27.5; cam.clip_start = .02; cam.clip_end = 400
cam.dof.use_dof = True; cam.dof.focus_distance = 4.5; cam.dof.aperture_fstop = 11
co.rotation_mode = 'YXZ'
from mathutils import Matrix
co.rotation_mode = 'QUATERNION'; prev = None
for f in range(-1, M.N + 2):
    t = f / M.FPS; x, y, z, p, yw, r = [float(v) for v in M.camera(t)]
    q = (Matrix.Rotation(yw, 3, 'Z') @ Matrix.Rotation(math.pi / 2 + p, 3, 'X') @ Matrix.Rotation(r, 3, 'Z')).to_quaternion()
    if prev and prev.dot(q) < 0: q.negate()
    prev = q; co.location = (x, y, z); co.rotation_quaternion = q; co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f)
    x, y, h, pi = [float(v) for v in M.robot(t)]; rb.location = (x, y, .002 + max(0, abs(pi)) * .25); rb.rotation_euler = (0, -pi, h); rb.keyframe_insert('location', frame=f); rb.keyframe_insert('rotation_euler', frame=f)
    PIV.rotation_euler[2] = math.radians(float(M.door(t))); PIV.keyframe_insert('rotation_euler', frame=f)
    br.rotation_euler[2] = -t * 17; br.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- render
r = S.render; r.engine = 'CYCLES'; r.resolution_x = A.w; r.resolution_y = A.w * 16 // 9; r.resolution_percentage = 100; r.fps = 30; r.use_persistent_data = True
r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; S.view_layers[0].use_pass_z = True; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
r.use_motion_blur = True; r.motion_blur_shutter = .8
c = S.cycles; c.device = 'CPU'; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = 16; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
c.max_bounces = 5; c.diffuse_bounces = 4; c.glossy_bounces = 2; c.transmission_bounces = 1; c.sample_clamp_indirect = 3; c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = not A.nolt; c.rolling_shutter_type = 'TOP'; c.rolling_shutter_duration = .35; c.blur_glossy = .6
if __name__ == '__main__':
    for f in ([int(v) for v in A.frames.split(',')] if A.frames else range(A.a, A.b, A.step)):
        fn = f'{A.out}/{f:04d}.exr'
        if os.path.exists(fn): continue
        S.frame_set(f); stage(f); c.seed = f; r.filepath = fn; bpy.ops.render.render(write_still=True)
