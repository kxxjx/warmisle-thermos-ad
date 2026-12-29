# -*- coding: utf-8 -*-
"""build.py — rebuild the WARMISLE thermos ad scene (18.0 s / 432 f / 3 shots, Blender 5.3.1).

Run via the local Blender launcher wrapper, e.g.:
  powershell -File %USERPROFILE%\\.clawhunt\\run_blender.ps1 -Script 01_project/scripts/build.py -FactoryStartup
Options after --:
  --render-stills 124,146,158,176,192   render blocking stills (PNG) into --outdir
  --res 960x540  --samples 20  --outdir work/look  --clay   --save-blend path
"""
import bpy
import sys
import os
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE))
LOG = os.path.join(ROOT, "work", "build.log")

import th_util as U
import th_materials as MAT
import th_models as MOD
import th_fx as FX
import th_stage as STG
import th_anim as ANIM
import th_blocking as BLK


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    opts = {"stills": [], "res": None, "samples": None, "outdir": os.path.join(ROOT, "work", "look"),
            "clay": False, "blend": os.path.join(ROOT, "01_project", "thermos_ad.blend")}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--render-stills":
            opts["stills"] = [int(x) for x in argv[i + 1].split(",") if x.strip()]; i += 2
        elif a == "--res":
            w, h = argv[i + 1].lower().split("x"); opts["res"] = (int(w), int(h)); i += 2
        elif a == "--samples":
            opts["samples"] = int(argv[i + 1]); i += 2
        elif a == "--outdir":
            opts["outdir"] = argv[i + 1]; i += 2
        elif a == "--clay":
            opts["clay"] = True; i += 1
        elif a == "--save-blend":
            opts["blend"] = argv[i + 1]; i += 2
        else:
            i += 1
    return opts


def main():
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("=== WARMISLE thermos ad build log ===\n")
    opts = parse_args()
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "ThermosAd_Warmisle"
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.render.fps = 24
    sc.render.fps_base = 1.0
    sc.frame_start = 1
    sc.frame_end = 432

    c_cup = U.get_coll("01_CUP")
    c_kettle = U.get_coll("02_KETTLE")
    c_lid = U.get_coll("03_LID")
    c_set = U.get_coll("04_SET")
    c_light = U.get_coll("05_LIGHTS")
    c_cam = U.get_coll("06_CAMERAS")
    c_water = U.get_coll("07_FX_WATER")
    c_steam = U.get_coll("08_FX_STEAM")
    c_help = U.get_coll("09_HELPERS")

    mats = MAT.build_all()
    log("materials:", len(mats))

    cup = MOD.build_cup(c_cup, mats)
    lid_root = MOD.build_lid(c_lid, mats)
    kettle_root = MOD.build_kettle(c_kettle, mats)
    set_objs = MOD.build_set(c_set, mats)
    log("models: cup, lid, kettle, set", list(set_objs))

    fx = FX.build_all(c_water, c_steam, c_help, mats)
    log("fx: water level + surface + 2 ripples + stream + steam")

    STG.build_world()
    lights = STG.build_lights(c_light, mats)
    cams = STG.build_cameras(c_cam, mats)
    STG.setup_render(1920, 1080, 64)

    ANIM.animate_all(cams, kettle_root, fx, mats, lid_root)
    log("animation done at %.1fs" % (time.time() - t0))

    sc.frame_set(1)
    sc.camera = cams["S01"]
    blend_path = os.path.abspath(opts["blend"])
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, relative_remap=True)
    log("saved blend:", blend_path, "size MB:", round(os.path.getsize(blend_path) / 1e6, 2))

    if opts["stills"]:
        if opts["clay"]:
            BLK.apply_blocking_look()
            BLK.setup_blocking_render(sc, samples=opts["samples"] or 20,
                                      width=(opts["res"] or (960, 540))[0],
                                      height=(opts["res"] or (960, 540))[1])
        else:
            if opts["res"]:
                sc.render.resolution_x, sc.render.resolution_y = opts["res"]
            if opts["samples"]:
                if sc.render.engine == "CYCLES":
                    sc.cycles.samples = opts["samples"]
                else:
                    sc.eevee.taa_render_samples = opts["samples"]
            sc.render.image_settings.color_depth = "8"
        outdir = os.path.abspath(opts["outdir"])
        os.makedirs(outdir, exist_ok=True)
        sc.camera = cams["S02"]
        for f in opts["stills"]:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(outdir, f"still_{f:04d}.png")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            log("still", f, "->", sc.render.filepath, "%.2fs" % (time.time() - t1),
                "size", os.path.getsize(sc.render.filepath))
    log("done in %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        msg = traceback.format_exc()
        print(msg)
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("ERROR:\n" + msg + "\n")
        raise