# -*- coding: utf-8 -*-
"""render_final.py — final 1920x1080 / 24 fps Cycles GPU render (16-bit PNG, per-shot folders).

Usage (via run_blender.ps1):
  -- S01 1-120
  -- S02 121-288
  -- S03 289-432
  -- any of the above with  --spp 48  --force
Outputs: 04_render/shot_01/frame_0001.png ... (16-bit RGB), log work/render_final.log
"""
import bpy, os, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
ROOT = os.path.dirname(PROJECT)
OUT_ROOT = os.path.join(ROOT, "04_render")
LOG = os.path.join(ROOT, "work", "render_final.log")
SHOTS = {"S01": ("CAM_S01", "shot_01", 1, 120),
         "S02": ("CAM_S02", "shot_02", 121, 288),
         "S03": ("CAM_S03", "shot_03", 289, 432)}


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def parse_frames(spec, lo, hi):
    if not spec:
        return list(range(lo, hi + 1))
    out = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return [f for f in out if lo <= f <= hi]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    shot = argv[0] if argv else "S02"
    frame_spec = argv[1] if len(argv) > 1 and not argv[1].startswith("--") else ""
    spp = 48
    force = False
    depth = "16"
    comp = 20
    persist = True
    for i, a in enumerate(argv):
        if a == "--spp":
            spp = int(argv[i + 1])
        if a == "--force":
            force = True
        if a == "--depth":
            depth = argv[i + 1]
        if a == "--comp":
            comp = int(argv[i + 1])
        if a == "--no-persist":
            persist = False
        if a == "--fmt":
            fmt = argv[i + 1]
    cam_name, sub, lo, hi = SHOTS[shot]
    frames = parse_frames(frame_spec, lo, hi)
    outdir = os.path.join(OUT_ROOT, sub)
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "ONEAPI"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "ONEAPI")
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU"
    sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.render.fps_base = 1.0
    sc.render.use_motion_blur = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = depth
    sc.render.image_settings.compression = comp
    try:
        sc.render.use_persistent_data = persist
    except Exception:
        pass
    cam = bpy.data.objects[cam_name]
    log("=== %s %s frames %s spp=%d res=1920x1080 depth=16bit denoise=OIDN -> %s" % (
        shot, frame_spec or "all", len(frames), spp, sub))
    t_all = time.time()
    done = 0
    for f in frames:
        path = os.path.join(outdir, "frame_%04d.png" % f)
        if (not force) and os.path.exists(path) and os.path.getsize(path) > 200000:
            log("skip %s (exists %d B)" % (os.path.basename(path), os.path.getsize(path)))
            continue
        sc.frame_set(f)
        sc.camera = cam
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        done += 1
        log("frame %04d %s %.2fs size=%d" % (f, os.path.basename(path), dt, os.path.getsize(path) if os.path.exists(path) else -1))
    log("=== %s DONE rendered=%d total=%.1fs (%.2fs/frame avg)" % (
        shot, done, time.time() - t_all, (time.time() - t_all) / max(1, done)))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("ERROR:\n" + traceback.format_exc() + "\n")
        raise