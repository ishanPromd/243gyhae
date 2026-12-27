"""Render settings, colour management and the compositor."""
import bpy
from . import config as C
from .nodes import Tree
from .timeline import PASS_A


def render_settings(scene, profile="preview"):
    p = C.PROFILES[profile]
    r, cy = scene.render, scene.cycles
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = p["res"]
    r.resolution_percentage = 100
    r.fps, r.fps_base = C.FPS, 1.0
    scene.frame_start, scene.frame_end = 1, C.FRAMES
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "16" if profile in ("final", "master") else "8"
    cy.samples = p["samples"]
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = p["adaptive"]
    cy.adaptive_min_samples = max(8, p["samples"] // 8)
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    cy.denoising_prefilter = "ACCURATE" if profile in ("social", "final", "master") else "FAST"
    hi = profile in ("final", "master")
    cy.max_bounces = 8 if hi else 5
    cy.diffuse_bounces = 3 if hi else 1
    cy.glossy_bounces = 4 if hi else 3
    cy.transmission_bounces = 6 if hi else 4
    cy.volume_bounces = 1 if hi else 0
    cy.transparent_max_bounces = 16 if hi else 10
    cy.sample_clamp_direct = 0.0
    cy.sample_clamp_indirect = 8.0 if hi else 3.0
    cy.blur_glossy = 0.5
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.use_light_tree = hi                         # the tree costs ~30 % on CPU and only pays off at high sample counts
    cy.seed = 0
    cy.use_animated_seed = True
    r.use_motion_blur = p["mb"]
    r.motion_blur_shutter = 0.5                     # 180-degree shutter
    r.motion_blur_position = "CENTER"
    # a wall of windows crosses the picture in four frames. At a half-open shutter they would stand as separate pictures and
    # seem to hop; fully open, each frame begins where the last one ended and the train flows
    for f, v in ((C.t2f(PASS_A), 0.5), (C.t2f(PASS_A + 0.35), 1.0), (C.t2f(28.05), 1.0), (C.t2f(28.50), 0.5)):
        r.motion_blur_shutter = v
        r.keyframe_insert("motion_blur_shutter", frame=f)
    r.compositor_device = "CPU"                     # the GPU compositor needs EGL, which headless servers lack
    r.compositor_precision = "FULL"
    ng = scene.compositing_node_group
    if ng and "VignetteBlur" in ng.nodes:           # keep the vignette the same shape at every resolution
        ng.nodes["VignetteBlur"].inputs["Size"].default_value = (r.resolution_x * 0.30,) * 2
    fog = bpy.data.objects.get("FX_fog")
    if fog:
        fog.hide_render = not p["volume"]
    vs = scene.view_settings
    scene.display_settings.display_device = "sRGB"
    vs.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            vs.look = look
            break
        except TypeError:
            continue


def compositor(scene, ev, tunnel=None):
    """Exposure ride, restrained halation, cool split-tone, vignette, slight lens aberration."""
    ng = bpy.data.node_groups.new("Grade", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    rl.scene = scene
    ex = N.new("CompositorNodeExposure")
    ex.name = "Iris"
    L.new(rl.outputs["Image"], ex.inputs["Image"])
    gl = N.new("CompositorNodeGlare")
    for k, v in (("Type", "Bloom"), ("Quality", "Medium"), ("Threshold", 1.6), ("Smoothness", 0.4), ("Strength", 0.22), ("Size", 0.55), ("Saturation", 0.9)):
        if k in gl.inputs:
            try:
                gl.inputs[k].default_value = v
            except TypeError:
                pass
    L.new(ex.outputs[0], gl.inputs["Image"])
    ld = N.new("CompositorNodeLensdist")
    for k, v in (("Distortion", 0.025), ("Dispersion", 0.010)):
        if k in ld.inputs:
            ld.inputs[k].default_value = v
    if "Fit" in ld.inputs:
        ld.inputs["Fit"].default_value = True
    L.new(gl.outputs[0], ld.inputs[0])
    # vignette from an ellipse mask
    em = N.new("CompositorNodeEllipseMask")
    if "Size" in em.inputs:
        em.inputs["Size"].default_value = (0.98, 0.98)
    bl = N.new("CompositorNodeBlur")
    bl.name = "VignetteBlur"
    if "Size" in bl.inputs:
        bl.inputs["Size"].default_value = (scene.render.resolution_x * 0.30,) * 2
    L.new(em.outputs[0], bl.inputs[0])
    mr = N.new("ShaderNodeMapRange")
    mr.name = "TunnelVision"
    mr.inputs[3].default_value, mr.inputs[4].default_value = 0.60, 1.0
    L.new(bl.outputs[0], mr.inputs[0])
    mx = N.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    L.new(ld.outputs[0], mx.inputs[6])
    L.new(mr.outputs[0], mx.inputs[7])
    go = N.new("NodeGroupOutput")
    L.new(mx.outputs[2], go.inputs[0])
    from . import geo
    sock = "Exposure"
    geo.key_array(ng, f'nodes["Iris"].inputs["{sock}"].default_value', ev)
    if tunnel is not None:                                   # the edges of sight close in with every heartbeat
        geo.key_array(ng, 'nodes["TunnelVision"].inputs[3].default_value', 0.60 - 0.62 * tunnel)
        geo.key_array(ng, 'nodes["TunnelVision"].inputs[4].default_value', 1.0 - 0.10 * tunnel)
    scene.render.use_compositing = True
    return ng
