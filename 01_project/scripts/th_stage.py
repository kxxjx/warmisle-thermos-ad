# -*- coding: utf-8 -*-
"""th_stage.py — warm studio world, lights, cameras, markers and render settings."""
import bpy, math
from mathutils import Vector
import th_util as U

D2R = math.pi / 180.0
FPS = 24
F_END = 432


def build_world():
    w = bpy.data.worlds.get("WORLD_WARMISLE") or bpy.data.worlds.new("WORLD_WARMISLE")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (800, 0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (600, 0)
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Strength"].default_value = 1.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-760, 0)
    nor = nt.nodes.new("ShaderNodeVectorMath")
    nor.operation = "NORMALIZE"
    nor.location = (-560, 0)
    nt.links.new(tc.outputs["Generated"], nor.inputs[0])

    def dot_ramp(dir_vec, lo, hi, color, strength, y):
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        d.location = (-360, y)
        d.inputs[1].default_value = Vector(dir_vec).normalized()
        nt.links.new(nor.outputs["Vector"], d.inputs[0])
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.location = (-160, y)
        r.color_ramp.interpolation = "EASE"
        r.color_ramp.elements[0].position = lo
        r.color_ramp.elements[0].color = (0, 0, 0, 1)
        r.color_ramp.elements[1].position = hi
        r.color_ramp.elements[1].color = (color[0], color[1], color[2], 1)
        nt.links.new(d.outputs["Value"], r.inputs["Fac"])
        mm = nt.nodes.new("ShaderNodeMixRGB")
        mm.blend_type = "MULTIPLY"
        mm.location = (60, y)
        mm.inputs[0].default_value = 1.0
        nt.links.new(r.outputs["Color"], mm.inputs[1])
        mm.inputs[2].default_value = (strength, strength, strength, 1)
        return mm

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-360, 260)
    nt.links.new(nor.outputs["Vector"], sep.inputs[0])
    base = nt.nodes.new("ShaderNodeValToRGB")
    base.location = (-160, 260)
    base.color_ramp.elements[0].position = 0.0
    base.color_ramp.elements[0].color = (0.004, 0.0033, 0.0028, 1)
    base.color_ramp.elements[1].position = 1.0
    base.color_ramp.elements[1].color = (0.020, 0.015, 0.011, 1)
    e2 = base.color_ramp.elements.new(0.55)
    e2.color = (0.035, 0.025, 0.017, 1)
    nt.links.new(sep.outputs["Z"], base.inputs["Fac"])

    key = dot_ramp((-0.50, -0.48, 0.72), 0.78, 0.985, (1.0, 0.80, 0.60), 7.0, 40)
    rim = dot_ramp((0.70, 0.36, 0.52), 0.86, 0.99, (0.55, 0.74, 1.0), 4.5, -160)
    strip = dot_ramp((0.24, -0.86, 0.30), 0.91, 0.995, (1.0, 0.88, 0.70), 4.5, -360)

    def add(a, b, loc):
        m = nt.nodes.new("ShaderNodeMixRGB")
        m.blend_type = "ADD"
        m.location = loc
        m.inputs[0].default_value = 1.0
        nt.links.new(a.outputs["Color"], m.inputs[1])
        nt.links.new(b.outputs["Color"], m.inputs[2])
        return m

    s1 = add(base, key, (280, 160))
    s2 = add(s1, rim, (420, 60))
    s3 = add(s2, strip, (520, -40))
    nt.links.new(s3.outputs["Color"], bg.inputs["Color"])
    return w


def _emitter_plane(name, loc, target, width, height, mat, coll):
    verts = [(-width / 2, -height / 2, 0), (width / 2, -height / 2, 0), (width / 2, height / 2, 0), (-width / 2, height / 2, 0)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    coll.objects.link(ob)
    me.materials.append(mat)
    try:
        ob.visible_shadow = False
        # kept for specular/diffuse bounce only: never rendered directly in frame (Cycles)
        ob.visible_camera = False
    except Exception:
        pass
    return ob


def _area(name, loc, target, power, color, size, size_y, coll, spread=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size = size
    ld.size_y = size_y
    ld.energy = power
    ld.color = color
    if spread is not None:
        ld.spread = spread
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    U.look_at(ob, target)
    coll.objects.link(ob)
    return ob


def build_lights(coll, mats=None):
    out = {}
    out["key"] = _area("LGT_Key_Warm", (-0.78, -0.72, 0.92), (0.0, -0.02, 0.15), 11.0,
                       (1.0, 0.83, 0.64), 0.72, 0.52, coll)
    out["rim"] = _area("LGT_Rim_Cool", (0.68, 0.46, 0.72), (0.0, 0.0, 0.17), 12.5,
                       (0.58, 0.77, 1.0), 0.20, 0.86, coll)
    out["fill"] = _area("LGT_Fill_Warm", (0.58, -0.86, 0.42), (0.0, -0.04, 0.12), 2.0,
                        (1.0, 0.90, 0.78), 0.86, 0.64, coll)
    # narrow strip kiss on the stainless cylinder / water stream
    out["strip"] = _area("LGT_Strip_Product", (0.36, -0.50, 0.38), (0.0, 0.0, 0.10), 2.6,
                         (1.0, 0.92, 0.82), 0.055, 0.65, coll)
    # soft warm spot from above-front for the steam plume
    sd = bpy.data.lights.new("LGT_Spot_Steam", "SPOT")
    sd.energy = 1.7
    sd.color = (1.0, 0.88, 0.74)
    sd.spot_size = 34 * D2R
    sd.spot_blend = 0.72
    sd.shadow_soft_size = 0.05
    sp = bpy.data.objects.new("LGT_Spot_Steam", sd)
    sp.location = (0.24, -0.34, 0.58)
    U.look_at(sp, (0.0, 0.0, 0.23))
    coll.objects.link(sp)
    out["spot"] = sp
    # low warm sun accent from back-left (morning side-back light)
    sun_d = bpy.data.lights.new("LGT_Sun_Morning", "SUN")
    sun_d.energy = 0.09
    sun_d.color = (1.0, 0.72, 0.48)
    sun_d.angle = 0.12
    sun = bpy.data.objects.new("LGT_Sun_Morning", sun_d)
    sun.rotation_euler = Vector((0.58, -0.46, -0.67)).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(sun)
    out["sun"] = sun
    # broad frontal softbox light (fills the mirror reflection in the stainless cylinder with a soft sheen)
    out["front"] = _area("LGT_Front_Soft", (0.44, -1.02, 0.78), (0.0, -0.02, 0.13), 15.0,
                         (1.0, 0.88, 0.74), 1.05, 0.72, coll)
    if mats is not None:
        # reflection-only emitter cards, all kept behind/outside the three camera frustums
        out["sb_warm"] = _emitter_plane("LGT_Softbox_Warm", (-1.30, -1.10, 1.10), (0.0, -0.02, 0.16), 1.05, 0.68,
                                        mats["softbox_warm"], coll)
        out["sb_fill"] = _emitter_plane("LGT_Softbox_Fill", (0.44, -1.08, 0.78), (0.0, -0.02, 0.14), 0.78, 0.52,
                                        mats["softbox_fill"], coll)
        out["sb_strip"] = _emitter_plane("LGT_Softbox_Strip", (0.48, -1.16, 0.44), (0.0, -0.02, 0.18), 0.060, 0.88,
                                         mats["softbox_strip"], coll)
        out["sb_cool"] = _emitter_plane("LGT_Softbox_Cool", (0.78, 0.46, 0.56), (0.0, -0.02, 0.19), 0.22, 1.05,
                                        mats["softbox_cool"], coll)
    return out


def _camera(name, lens, coll):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.01
    cd.clip_end = 40.0
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.dof.aperture_ratio = 1.0
    ob = bpy.data.objects.new(name, cd)
    coll.objects.link(ob)
    return ob


def _target(name, loc, coll):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.03
    e.location = loc
    coll.objects.link(e)
    return e


def build_cameras(coll, mats=None):
    cams = {}
    # S01 hero product push-in (35 mm)
    t1 = _target("CAM_S01_Target", (0.0, 0.0, 0.095), coll)
    c1 = _camera("CAM_S01", 35.0, coll)
    c1.location = (-0.52, -0.78, 0.30)
    c1.data.dof.focus_object = t1
    c1.data.dof.aperture_fstop = 4.2
    U.look_at(c1, t1.location)
    cams["S01"] = c1

    # S02 pour (50 mm high-angle 3/4 push-in) — blocking sample camera
    t2 = _target("CAM_S02_Target", (-0.02, -0.02, 0.145), coll)
    c2 = _camera("CAM_S02", 50.0, coll)
    c2.location = (0.320, -0.740, 0.600)
    c2.data.dof.focus_object = t2
    c2.data.dof.aperture_fstop = 3.6
    con = c2.constraints.new("TRACK_TO")
    con.name = "TRACK_S02"
    con.target = t2
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    cams["S02"] = c2
    cams["S02_target"] = t2

    # S03 lid twist macro (85 mm)
    t3 = _target("CAM_S03_Target", (0.0, 0.0, 0.198), coll)
    c3 = _camera("CAM_S03", 85.0, coll)
    c3.location = (0.20, -0.46, 0.33)
    c3.data.dof.focus_object = t3
    c3.data.dof.aperture_fstop = 2.8
    con3 = c3.constraints.new("TRACK_TO")
    con3.name = "TRACK_S03"
    con3.target = t3
    con3.track_axis = "TRACK_NEGATIVE_Z"
    con3.up_axis = "UP_Y"
    cams["S03"] = c3
    cams["S03_target"] = t3

    # timeline markers bind cameras to shots
    sc = bpy.context.scene
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    for name, frame, cam in (("S01", 1, c1), ("S02", 121, c2), ("S03", 289, c3)):
        mk = sc.timeline_markers.new(name, frame=frame)
        mk.camera = cam
    return cams


def setup_render(width=1920, height=1080, samples=64):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.frame_start = 1
    sc.frame_end = F_END
    sc.render.resolution_x = width
    sc.render.resolution_y = height
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "16"
    sc.render.image_settings.compression = 30
    sc.render.film_transparent = False
    sc.render.use_motion_blur = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = -0.25
    sc.view_settings.gamma = 1.0
    sc.display_settings.display_device = "sRGB"
    ee = sc.eevee
    ee.taa_render_samples = samples
    try:
        ee.use_raytracing = True
        ee.ray_tracing_options.resolution_scale = "1"
        ee.ray_tracing_options.trace_max_roughness = 0.55
        ee.ray_tracing_options.screen_trace_quality = 0.80
        ee.ray_tracing_options.use_denoise = True
    except Exception as e:
        print("EEVEE RT opts:", e)
    ee.use_shadows = True
    ee.shadow_ray_count = 2
    ee.shadow_step_count = 8
    try:
        ee.use_volumetric_shadows = True
        ee.volumetric_samples = 64
        ee.volumetric_tile_size = "4"
        ee.volumetric_start = 0.05
        ee.volumetric_end = 3.0
    except Exception as e:
        print("EEVEE VOL opts:", e)
    try:
        ee.use_bokeh_jittered = True
        ee.bokeh_max_size = 80.0
        ee.use_overscan = True
        ee.overscan_size = 6.0
        ee.use_fast_gi = True
    except Exception:
        pass
    # ---- final look: Cycles path tracing (Intel Arc / oneAPI when available, CPU fallback) ----
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "ONEAPI"
        prefs.get_devices()
        has_gpu = False
        for d in prefs.devices:
            d.use = (d.type == "ONEAPI")
            has_gpu = has_gpu or d.use
        if not has_gpu:
            for d in prefs.devices:
                d.use = (d.type == "CPU")
    except Exception as e:
        print("Cycles GPU prefs:", e)
    sc.render.engine = "CYCLES"
    # EEVEE exposure was -0.25; Cycles area-light units render about one stop hotter with our rig
    sc.view_settings.exposure = -1.10
    cy = sc.cycles
    cy.device = "GPU"
    cy.samples = samples
    cy.use_adaptive_sampling = True
    try:
        cy.adaptive_threshold = 0.02
    except Exception:
        pass
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    cy.max_bounces = 12
    cy.transmission_bounces = 12
    cy.glossy_bounces = 4
    cy.diffuse_bounces = 4
    cy.volume_bounces = 4
    cy.transparent_max_bounces = 8
    cy.caustics_reflective = True
    cy.caustics_refractive = True
    cy.blur_glossy = 0.35
    return sc