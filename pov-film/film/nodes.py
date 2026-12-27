"""Compact node-tree builder used by every material, world and compositor script."""
import bpy


class Tree:
    def __init__(self, nt, clear=True):
        self.nt = nt
        if clear:
            nt.nodes.clear()

    def node(self, kind, inputs=None, **props):
        n = self.nt.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.set(n, k, v)
        return n

    def set(self, n, key, v):
        s = n.inputs[key]
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, s)
        elif isinstance(v, bpy.types.Node):
            self.nt.links.new(v.outputs[0], s)
        else:
            if hasattr(s.default_value, "__len__") and not isinstance(s.default_value, str):
                if not hasattr(v, "__len__"):
                    v = (v,) * len(s.default_value)
                elif len(v) == 3 and len(s.default_value) == 4:
                    v = (*v, 1.0)
            s.default_value = v

    def link(self, a, b):
        self.nt.links.new(a, b)

    # ---- maths
    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.set(n, i, v)
        return n.outputs[0]

    def add(self, a, b): return self.math("ADD", a, b)
    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def mul(self, a, b): return self.math("MULTIPLY", a, b)
    def absn(self, a): return self.math("ABSOLUTE", a)
    def inv(self, a): return self.math("SUBTRACT", 1.0, a)

    def vmath(self, op, a, b=None, scale=None):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self.set(n, 0, a)
        if b is not None:
            self.set(n, 1, b)
        if scale is not None:
            self.set(n, "Scale", scale)
        return n.outputs["Value"] if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else n.outputs[0]

    def rng(self, v, a, b, c=0.0, d=1.0, smooth=True):
        """Map range with clamping (smoothstep by default)."""
        n = self.node("ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: c, 4: d},
                      interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        return n.outputs[0]

    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ", {0: v})
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def xyz(self, x=0.0, y=0.0, z=0.0):
        return self.node("ShaderNodeCombineXYZ", {0: x, 1: y, 2: z}).outputs[0]

    def mix(self, f, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_factor=True)
        self.set(n, 0, f)
        self.set(n, 6, a)
        self.set(n, 7, b)
        return n.outputs[2]

    def fmix(self, f, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        for i, v in ((0, f), (2, a), (3, b)):
            self.set(n, i, v)
        return n.outputs[0]

    def ramp(self, f, stops, interp="LINEAR"):
        n = self.node("ShaderNodeValToRGB", {0: f})
        cr = n.color_ramp
        cr.interpolation = interp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, sorted(stops, key=lambda s: s[0])):
            e.position = p
            e.color = (*c, 1) if hasattr(c, "__len__") else (c, c, c, 1)
        return n.outputs[0]

    # ---- textures
    def coord(self, kind="Object"):
        return self.node("ShaderNodeTexCoord").outputs[kind]

    def rest(self):
        """Undeformed position stored on skinned / simulated meshes: textures stick to the cloth."""
        n = self.node("ShaderNodeAttribute", attribute_name="rest")
        return n.outputs["Vector"]

    def attr(self, name):
        """Per-vertex number stored on the mesh (0 where the mesh does not carry it)."""
        return self.node("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def pos(self):
        return self.node("ShaderNodeNewGeometry").outputs["Position"]

    def scale(self, v, s):
        return self.node("ShaderNodeVectorMath", {0: v, 1: s if hasattr(s, "__len__") else (s, s, s)},
                         operation="MULTIPLY").outputs[0]

    def noise(self, v, scale=1.0, detail=2.0, rough=0.5, dist=0.0, color=False, dims="3D", w=None, lac=2.0):
        n = self.node("ShaderNodeTexNoise", {"Vector": v, "Scale": scale, "Detail": detail, "Roughness": rough,
                                             "Distortion": dist, "Lacunarity": lac}, noise_dimensions=dims)
        if w is not None:
            self.set(n, "W", w)
        return n.outputs["Color" if color else 0]

    def image(self, path, uv=None, data=False):
        """Picture sampled through a named UV map."""
        img = bpy.data.images.load(path, check_existing=True)
        if not img.packed_file:
            img.pack()                                   # travels inside the .blend
        if data:
            img.colorspace_settings.name = "Non-Color"
        v = self.node("ShaderNodeUVMap", uv_map=uv).outputs[0] if uv else None
        return self.node("ShaderNodeTexImage", {"Vector": v}, image=img, interpolation="Cubic").outputs["Color"]

    def voronoi(self, v, scale=1.0, feature="F1", out="Distance", rnd=1.0, dims="3D"):
        n = self.node("ShaderNodeTexVoronoi", {"Vector": v, "Scale": scale, "Randomness": rnd},
                      feature=feature, voronoi_dimensions=dims)
        return n.outputs[out]

    def bump(self, h, strength=0.3, dist=0.01, normal=None):
        n = self.node("ShaderNodeBump", {"Height": h, "Strength": strength, "Distance": dist})
        if normal is not None:
            self.set(n, "Normal", normal)
        return n.outputs[0]

    # ---- shaders
    def bsdf(self, **kw):
        names = dict(color="Base Color", rough="Roughness", metal="Metallic", normal="Normal", ior="IOR",
                     alpha="Alpha", coat="Coat Weight", coat_rough="Coat Roughness", trans="Transmission Weight",
                     sss="Subsurface Weight", sss_scale="Subsurface Scale", sss_radius="Subsurface Radius", sheen="Sheen Weight", emit="Emission Color",
                     emit_str="Emission Strength", spec="Specular IOR Level", aniso="Anisotropic")
        return self.node("ShaderNodeBsdfPrincipled", {names[k]: v for k, v in kw.items()}).outputs[0]

    def out(self, surface=None, volume=None, disp=None):
        o = self.node("ShaderNodeOutputMaterial")
        for k, v in (("Surface", surface), ("Volume", volume), ("Displacement", disp)):
            if v is not None:
                self.link(v, o.inputs[k])
        return o

    def value(self, name, v=0.0):
        n = self.node("ShaderNodeValue", name=name, label=name)
        n.outputs[0].default_value = v
        return n.outputs[0]


def material(name):
    """Return (material, Tree) with an empty node tree; reuses an existing datablock."""
    m = bpy.data.materials.get(name)
    if m:
        return m, None
    m = bpy.data.materials.new(name)
    return m, Tree(m.node_tree)


def simple(name, color, rough=0.5, metal=0.0, **kw):
    m, t = material(name)
    if t:
        t.out(t.bsdf(color=color, rough=rough, metal=metal, **kw))
    return m
