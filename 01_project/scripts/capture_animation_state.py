# -*- coding: utf-8 -*-
"""capture_animation_state.py — evaluate the final .blend at all 432 frames and export a deterministic
FX/animation state cache (03_cache/animation_state_432f.csv + json) for QA and reproducibility.
No simulation is used in this project (keyframed shape keys + procedural shaders), so this state table is
the project's cache manifest."""
import bpy, os, csv, json, math, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(ROOT, "03_cache")
os.makedirs(CACHE, exist_ok=True)
sc = bpy.context.scene


def shot_of(f):
    return "S01" if f <= 120 else ("S02" if f <= 288 else "S03")


cams = {"S01": bpy.data.objects["CAM_S01"], "S02": bpy.data.objects["CAM_S02"], "S03": bpy.data.objects["CAM_S03"]}
body = bpy.data.objects["FX_Water_Body"]
kb = body.data.shape_keys.key_blocks["WaterLevel"]
kettle = bpy.data.objects["KETTLE_Root"]
stream = bpy.data.objects["FX_Water_Stream"]
steam = bpy.data.objects["FX_Steam_Plume"]
lid = bpy.data.objects["LID_Root"]
cond = bpy.data.objects["FX_Condensation_Drops"]
steam_mat = bpy.data.materials["MAT_Vol_BlockSteam"]
drops = [bpy.data.objects.get("FX_LastDrop_%02d" % i) for i in (1, 2, 3)]
steam_loc = None

rows = []
for f in range(1, 433):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    s = shot_of(f)
    ev_cam = cams[s].evaluated_get(dg)
    ev_body = body.evaluated_get(dg)
    ev_kb = ev_body.data.shape_keys.key_blocks["WaterLevel"]
    ev_stream = stream.evaluated_get(dg)
    ev_kettle = kettle.evaluated_get(dg)
    ev_steam = steam.evaluated_get(dg)
    ev_dens_node = steam_mat.evaluated_get(dg).node_tree.nodes["DensityScale"]
    ev_drift_node = steam_mat.evaluated_get(dg).node_tree.nodes["SteamDrift"]
    dens = ev_dens_node.outputs[0].default_value
    drift = ev_drift_node.inputs["Location"].default_value[2]
    ev_lid = lid.evaluated_get(dg)
    ev_cond = cond.evaluated_get(dg)
    ev_drops = [d.evaluated_get(dg) for d in drops if d is not None]
    rows.append({
        "frame": f,
        "time_s": round((f - 1) / 24.0, 4),
        "shot": s,
        "camera": cams[s].name,
        "camera_loc_x": round(ev_cam.matrix_world.translation.x, 5),
        "camera_loc_y": round(ev_cam.matrix_world.translation.y, 5),
        "camera_loc_z": round(ev_cam.matrix_world.translation.z, 5),
        "water_level_m": round(0.100 + 0.056 * ev_kb.value, 5),
        "water_shapekey": round(ev_kb.value, 5),
        "stream_visible": 0 if ev_stream.hide_render else 1,
        "stream_factor": round(ev_stream.data.bevel_factor_end, 4),
        "stream_bevel_depth_m": round(ev_stream.data.bevel_depth, 5),
        "kettle_visible": 0 if ev_kettle.hide_render else 1,
        "kettle_tilt_deg": round(math.degrees(ev_kettle.matrix_world.to_euler().y), 2),
        "kettle_z_m": round(ev_kettle.matrix_world.translation.z, 4),
        "steam_visible": 0 if ev_steam.hide_render else 1,
        "steam_density": round(float(dens), 2),
        "steam_drift_z": round(float(drift), 4),
        "condensation_visible": 0 if ev_cond.hide_render else 1,
        "lid_visible": 0 if ev_lid.hide_render else 1,
        "lid_z_m": round(ev_lid.matrix_world.translation.z, 4),
        "lid_rotation_deg": round(math.degrees(ev_lid.rotation_euler.z), 2),
        "last_drops_visible": sum(0 if d.hide_render else 1 for d in ev_drops),
        "last_drop_z_m": round(ev_drops[0].matrix_world.translation.z, 4) if ev_drops else 0.0,
    })

csv_path = os.path.join(CACHE, "animation_state_432f.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

summary = {
    "project": "WARMISLE 暖屿 保温杯 18s 商业广告 BA-039 / ClawHunt #4661",
    "frame_range": [1, 432],
    "fps": 24,
    "duration_s": 18.0,
    "cache_type": "none_required_deterministic_procedural",
    "explanation": "液体（闭合流形水体 + WaterLevel shape key）、水流（贝塞尔曲线 bevel_factor_end/bevel_depth）、水滴（关键帧小球）、水汽（体积材质 DensityScale/Drift 关键帧）均为关键帧/程序化节点驱动，可逐帧确定性复算；未使用 Mantaflow/粒子/刚体/布料等外部仿真缓存。",
    "per_shot": {},
    "key_events": {
        "S02_stream_lands_frame": 152, "S02_stream_lands_time_s": round(151 / 24.0, 4),
        "S02_pour_end_frame": 228, "S02_stream_off_frame": 253,
        "S02_last_drops": [260, 264, 267], "S02_end_frame": 288,
        "S03_lid_seat_frame": 311, "S03_twist_start_frame": 311, "S03_twist_end_frame": 385,
        "S03_lid_click_time_s": 16.02, "S03_end_frame": 432,
    },
}
for s, lo, hi in (("S01", 1, 120), ("S02", 121, 288), ("S03", 289, 432)):
    sub = [r for r in rows if r["shot"] == s]
    summary["per_shot"][s] = {
        "frames": [lo, hi], "count": len(sub),
        "water_level_range_m": [min(r["water_level_m"] for r in sub), max(r["water_level_m"] for r in sub)],
        "lid_rotation_range_deg": [min(r["lid_rotation_deg"] for r in sub), max(r["lid_rotation_deg"] for r in sub)],
    }
with open(os.path.join(CACHE, "animation_state_summary.json"), "w", encoding="utf-8") as fh:
    json.dump(summary, fh, ensure_ascii=False, indent=2)
print("wrote", csv_path, len(rows), "rows")