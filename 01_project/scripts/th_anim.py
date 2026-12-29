# -*- coding: utf-8 -*-
"""th_anim.py — camera, kettle, water, steam and lid animation (18 s / 432 f timeline)."""
import bpy, math
from mathutils import Vector
import th_util as U
from th_models import kettle_root_pose, CUP_MOUTH_Z, CUP_H
import th_fx as FX

FPS = 24


def _interp_fcurve(fc, mode, handle="AUTO_CLAMPED"):
    for kp in fc.keyframe_points:
        kp.interpolation = mode
        if mode == "BEZIER":
            kp.handle_left_type = handle
            kp.handle_right_type = handle
    fc.update()


def animate_cameras(cams):
    sc = bpy.context.scene
    # --- S01: slow hero push-in f1-120 (closer framing, no soft-box card in the backdrop)
    c1, t1 = cams["S01"], bpy.data.objects["CAM_S01_Target"]
    for f, loc, tgt in (
        (1, (-0.415, -0.620, 0.248), (0.0, 0.0, 0.086)),
        (120, (-0.270, -0.505, 0.210), (0.0, 0.0, 0.104)),
    ):
        c1.location = loc; t1.location = tgt
        c1.keyframe_insert("location", frame=f); t1.keyframe_insert("location", frame=f)
    U.smooth_action(c1); U.smooth_action(t1)

    # --- S02: high-angle 3/4 slow push-in (blocking window f121-192)
    c2, t2 = cams["S02"], cams["S02_target"]
    for f, loc, tgt, fst in (
        (121, (0.320, -0.740, 0.600), (-0.020, -0.020, 0.145), 3.8),
        (192, (0.250, -0.660, 0.550), (-0.020, -0.010, 0.150), 3.25),
        (288, (0.220, -0.620, 0.520), (-0.020, 0.000, 0.155), 3.0),
    ):
        c2.location = loc; t2.location = tgt
        c2.keyframe_insert("location", frame=f); t2.keyframe_insert("location", frame=f)
        c2.data.dof.aperture_fstop = fst
        c2.data.keyframe_insert("dof.aperture_fstop", frame=f)
    U.smooth_action(c2); U.smooth_action(t2)
    try:
        U.smooth_action(c2.data)
    except Exception:
        pass

    # --- S03: macro push-in on lid twist (raised ~28 deg so the lid-top brand mark and rotation read)
    c3, t3 = cams["S03"], cams["S03_target"]
    for f, loc, tgt, fst in (
        (289, (0.225, -0.365, 0.425), (0.0, 0.0, 0.199), 2.9),
        (432, (0.140, -0.280, 0.368), (0.0, 0.0, 0.196), 3.4),
    ):
        c3.location = loc; t3.location = tgt
        c3.keyframe_insert("location", frame=f); t3.keyframe_insert("location", frame=f)
        c3.data.dof.aperture_fstop = fst
        c3.data.keyframe_insert("dof.aperture_fstop", frame=f)
    U.smooth_action(c3); U.smooth_action(t3)
    try:
        U.smooth_action(c3.data)
    except Exception:
        pass


F_KETTLE_ARRIVE = 144       # spout reaches the fixed pour position (local 0.96 s)
F_POUR_END = 228            # last moment of full pour (local 4.46 s, matches foley)
F_LIFT_END = 252            # kettle lifted clear, stream gone (local 5.46 s)
LIFT_TIP = Vector((-0.045, 0.012, 0.252))


def _vis_keys(objs, schedule):
    """Key hide_render on a list of objects; schedule = [(frame, hidden_bool), ...]."""
    for ob in objs:
        for f, hidden in schedule:
            ob.hide_render = bool(hidden)
            ob.keyframe_insert("hide_render", frame=f)
        for fc in U.all_fcurves(ob):
            if "hide_" in fc.data_path:
                _interp_fcurve(fc, "CONSTANT")


def animate_kettle(root, f0=121, f_end=288):
    """Kettle sweeps in -> pour hold -> straighten and lift away; hidden outside S02."""
    root.rotation_mode = "XYZ"
    pour = Vector(FX.STREAM_TOP)
    tip0 = Vector((-0.250, -0.075, 0.340))
    frames = sorted(set(list(range(f0, f_end + 1, 2)) +
                        [f0, F_KETTLE_ARRIVE, F_POUR_END, 238, 246, F_LIFT_END, f_end]))
    for f in frames:
        if f <= F_KETTLE_ARRIVE:
            u = U.smootherstep((f - f0) / float(F_KETTLE_ARRIVE - f0))
            tip = tip0.lerp(pour, u)
            tip.z += 0.028 * math.sin(math.pi * u)     # gentle arc in
            tilt = U.lerp(-12.0, 15.0, u)
        elif f <= F_POUR_END:
            v = U.smoothstep((f - F_KETTLE_ARRIVE) / float(F_POUR_END - F_KETTLE_ARRIVE))
            tip = pour
            tilt = 15.0 + 3.0 * v
        elif f <= 246:
            # straighten up while the spout stays over the cup: stream pinches off
            w = U.smoothstep((f - F_POUR_END) / 18.0)
            tip = pour
            tilt = U.lerp(18.0, 4.0, w)
        elif f <= F_LIFT_END:
            w = U.smoothstep((f - 246.0) / float(F_LIFT_END - 246))
            tip = pour.lerp(LIFT_TIP, w)
            tilt = U.lerp(4.0, 0.0, w)
        else:
            tip = LIFT_TIP
            tilt = 0.0
        loc, th = kettle_root_pose(tip, tilt)
        root.location = loc
        root.rotation_euler = (0.0, th, 0.0)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
    U.smooth_action(root)

    # visible in S02 only (enters after the hero shot, gone before the lid macro)
    targets = [root] + list(root.children_recursive)
    _vis_keys(targets, ((1, True), (120, True), (121, False),
                        (288, False), (289, True), (432, True)))


def animate_stream(stream):
    cu = stream.data
    cu.bevel_depth = 0.0026
    cu.bevel_factor_end = 0.0
    # stream leaves the spout at f144 and lands in the cup on f152 (local 1.29 s = start of foley)
    for f, val in ((121, 0.0), (141, 0.0), (144, 0.16), (147, 0.42), (149, 0.66),
                   (152, 1.0), (F_POUR_END, 1.0), (240, 0.86), (244, 0.62),
                   (248, 0.30), (251, 0.0), (288, 0.0)):
        cu.bevel_factor_end = val
        cu.keyframe_insert("bevel_factor_end", frame=f)
    for f, val in ((121, 0.0026), (F_POUR_END, 0.0026), (240, 0.0019),
                   (246, 0.0014), (251, 0.0008), (288, 0.0008)):
        cu.bevel_depth = val
        cu.keyframe_insert("bevel_depth", frame=f)
    for fc in U.all_fcurves(cu):
        if "bevel_factor_end" in fc.data_path or "bevel_depth" in fc.data_path:
            _interp_fcurve(fc, "BEZIER", "AUTO_CLAMPED")
    _vis_keys([stream], ((1, True), (141, True), (142, False),
                         (252, False), (253, True), (432, True)))


def animate_last_drops(fx):
    """Three residual droplets fall from the lifted spout, ~local 5.8–6.3 s (f260–271)."""
    drops = fx.get("last_drops") or []
    if not drops:
        return
    tip = Vector((LIFT_TIP.x + 0.002, LIFT_TIP.y - 0.001, LIFT_TIP.z - 0.002))
    for ob, f0 in zip(drops, (260, 264, 267)):
        for i in range(0, 5):
            f = f0 + i
            t = i / 24.0
            u = min(1.0, i / 4.0)
            x = U.lerp(tip.x, -0.014, u)
            y = U.lerp(tip.y, 0.002, u)
            z = tip.z - 0.5 * 9.81 * t * t
            if i == 4:
                z = FX.WATER_END_Z + 0.002
            ob.location = (x, y, z)
            ob.keyframe_insert("location", frame=f)
        U.smooth_action(ob, mode="LINEAR")
        _vis_keys([ob], ((1, True), (f0 - 1, True), (f0, False),
                         (f0 + 4, True), (432, True)))


def animate_water(fx):
    level = fx["level"]
    # water starts rising when the stream lands (f152) and reaches its final level as the pour ends (~f232)
    keys = ((121, FX.WATER_START_Z), (151, FX.WATER_START_Z), (158, 0.110),
            (166, 0.123), (176, 0.136), (188, 0.146), (204, 0.152),
            (220, 0.155), (232, FX.WATER_END_Z), (288, FX.WATER_END_Z), (432, FX.WATER_END_Z))
    for f, z in keys:
        level.location = (0.0, 0.0, z)
        level.keyframe_insert("location", frame=f)
    U.smooth_action(level)

    # closed water volume: animate its WaterLevel shape key (Basis 0.100 -> 0.156 m)
    body = fx.get("body")
    if body is not None and body.data.shape_keys is not None:
        kb = body.data.shape_keys.key_blocks["WaterLevel"]
        for f, z in keys:
            kb.value = (z - FX.WATER_START_Z) / (FX.WATER_END_Z - FX.WATER_START_Z)
            kb.keyframe_insert("value", frame=f)
        U.smooth_action(body.data.shape_keys)

    # legacy ripple rings (hidden in Cycles) are still keyed for fallback
    r0, r1 = fx["ripples"]
    def key_ring(ob, keys):
        for f, s in keys:
            ob.scale = (s, s, 1.0)
            ob.keyframe_insert("scale", frame=f)
        U.smooth_action(ob, mode="LINEAR")
    key_ring(r0, ((152, 0.10), (171, 1.18), (180, 0.10), (198, 1.18), (210, 0.10), (226, 1.18)))
    key_ring(r1, ((158, 0.10), (177, 1.18), (186, 0.10), (204, 1.18), (218, 0.10), (236, 1.18)))


def animate_condensation(fx):
    """Inner-wall condensation beads appear once hot water is in the cup (from f158)."""
    cond = fx.get("condensation")
    if cond is None:
        return
    for f, hidden in ((1, True), (157, True), (158, False), (432, False)):
        cond.hide_render = hidden
        cond.keyframe_insert("hide_render", frame=f)
    for fc in U.all_fcurves(cond):
        if "hide_" in fc.data_path:
            _interp_fcurve(fc, "CONSTANT")


def animate_steam(mats, steam_ob=None):
    mat = mats["steam"]
    nt = mat.node_tree
    # density ramp: rises from the landing moment, builds into a plume, keeps going while the
    # cup is open, then dies as the lid comes down in S03 (local f289–300), before the seal closes
    for f, v in ((121, 0.0), (151, 0.0), (156, 5.0), (163, 32.0), (176, 82.0),
                 (192, 142.0), (F_POUR_END, 172.0), (248, 190.0), (264, 182.0),
                 (288, 162.0), (289, 162.0), (300, 0.0), (432, 0.0)):
        nt.nodes["DensityScale"].outputs[0].default_value = v
        nt.keyframe_insert(data_path='nodes["DensityScale"].outputs[0].default_value', frame=f)
    # upward drift: decreasing Location.z makes the noise advect UPWARD (+Z) = steam rises from cup
    drift = nt.nodes["SteamDrift"]
    fine = nt.nodes["SteamDriftFine"]
    for f, z in ((121, 0.0), (151, 0.0), (F_POUR_END, -0.95), (288, -1.95), (304, -2.08), (432, -2.80)):
        drift.inputs["Location"].default_value[2] = z
        nt.keyframe_insert(data_path='nodes["SteamDrift"].inputs[1].default_value', frame=f, index=2)
    for f, z in ((121, 0.0), (151, 0.0), (F_POUR_END, -2.00), (288, -4.00), (304, -4.20), (432, -5.50)):
        fine.inputs["Location"].default_value[2] = z
        nt.keyframe_insert(data_path='nodes["SteamDriftFine"].inputs[1].default_value', frame=f, index=2)
    for f in list(range(151, 433, 6)):
        ph = (f - 151) * 0.22
        drift.inputs["Location"].default_value[0] = 0.040 * math.sin(ph * 1.05)
        drift.inputs["Location"].default_value[1] = 0.022 * math.sin(ph * 0.68 + 1.1)
        nt.keyframe_insert(data_path='nodes["SteamDrift"].inputs[1].default_value', frame=f, index=0)
        nt.keyframe_insert(data_path='nodes["SteamDrift"].inputs[1].default_value', frame=f, index=1)
        fine.inputs["Location"].default_value[0] = 0.060 * math.sin(ph * 1.45 + 0.7)
        fine.inputs["Location"].default_value[1] = 0.032 * math.sin(ph * 1.10 + 2.0)
        nt.keyframe_insert(data_path='nodes["SteamDriftFine"].inputs[1].default_value', frame=f, index=0)
        nt.keyframe_insert(data_path='nodes["SteamDriftFine"].inputs[1].default_value', frame=f, index=1)
    for fc in U.all_fcurves(nt):
        _interp_fcurve(fc, "LINEAR")
    if steam_ob is not None:
        _vis_keys([steam_ob], ((1, True), (151, True), (152, False),
                               (303, False), (304, True), (432, True)))


def animate_lid_and_reveal(lid_root):
    """Lid on cup in S01; removed during S02 pour; descends and twists 1080 deg (3 full turns) in S03.
    Ending at a multiple of 360 deg keeps the lid-top brand mark upright in the final hero frame."""
    # hide/show keys on root AND all lid children (hide_render is per-object in Blender)
    targets = [lid_root] + list(lid_root.children_recursive)
    for ob in targets:
        for f, hidden in ((1, False), (120, False), (121, True), (288, True), (289, False), (432, False)):
            ob.hide_render = hidden
            ob.keyframe_insert("hide_render", frame=f)
        if ob is lid_root:
            for f, hidden in ((1, False), (120, False), (121, True), (288, True), (289, False), (432, False)):
                ob.hide_viewport = hidden
                ob.keyframe_insert("hide_viewport", frame=f)
        for fc in U.all_fcurves(ob):
            if "hide_" in fc.data_path:
                _interp_fcurve(fc, "CONSTANT")
    # placement and twist
    lid_root.rotation_mode = "XYZ"
    keys = [
        (1, (0.0, 0.0, CUP_MOUTH_Z), 0.0),
        (120, (0.0, 0.0, CUP_MOUTH_Z), 0.0),
        (289, (0.0, 0.0, 0.292), 0.0),
        (303, (0.0, 0.0, 0.208), 0.0),
        (311, (0.0, 0.0, CUP_MOUTH_Z), 0.0),
        (328, (0.0, 0.0, CUP_MOUTH_Z), math.radians(252.0)),
        (348, (0.0, 0.0, CUP_MOUTH_Z), math.radians(540.0)),
        (366, (0.0, 0.0, CUP_MOUTH_Z), math.radians(840.0)),
        (385, (0.0, 0.0, CUP_MOUTH_Z), math.radians(1080.0)),
        (432, (0.0, 0.0, CUP_MOUTH_Z), math.radians(1080.0)),
    ]
    for f, loc, rz in keys:
        lid_root.location = loc
        lid_root.rotation_euler = (0.0, 0.0, rz)
        lid_root.keyframe_insert("location", frame=f)
        lid_root.keyframe_insert("rotation_euler", frame=f)
    U.smooth_action(lid_root)


def animate_water_materials(mats):
    mat = mats.get("water_surface")
    if mat is None:
        return
    nt = mat.node_tree
    nz = nt.nodes.get("WaterRippleNoise")
    if nz is not None:
        for f, w in ((121, 0.0), (192, 1.7), (288, 3.2)):
            nz.inputs["W"].default_value = w
            nt.keyframe_insert(data_path='nodes["WaterRippleNoise"].inputs["W"].default_value', frame=f)
    wv = nt.nodes.get("WaterRippleWave")
    if wv is not None:
        for f, ph in ((121, 0.0), (148, 0.0), (192, -7.0), (288, -14.0)):
            wv.inputs["Phase Offset"].default_value = ph
            nt.keyframe_insert(data_path='nodes["WaterRippleWave"].inputs["Phase Offset"].default_value', frame=f)
    for fc in U.all_fcurves(nt):
        _interp_fcurve(fc, "LINEAR")


def animate_softboxes():
    """Reflection soft-box cards are hidden during the S01 hero shot so no white card shows in the
    glossy backdrop; they stay on for S02/S03 where the camera never sees them directly."""
    obs = [o for o in bpy.data.objects if o.name.startswith("LGT_Softbox_")]
    _vis_keys(obs, ((1, True), (120, True), (121, False), (432, False)))


def animate_all(cams, kettle_root, fx, mats, lid_root):
    animate_softboxes()
    animate_cameras(cams)
    animate_kettle(kettle_root)
    animate_stream(fx["stream"])
    animate_last_drops(fx)
    animate_water(fx)
    animate_condensation(fx)
    animate_water_materials(mats)
    animate_steam(mats, fx.get("steam"))
    animate_lid_and_reveal(lid_root)
    sc = bpy.context.scene
    sc.frame_start = 1
    sc.frame_end = 432
    sc.render.fps = 24
    sc.frame_set(1)
    sc.camera = cams["S01"]