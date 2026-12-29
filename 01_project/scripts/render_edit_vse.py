# -*- coding: utf-8 -*-
"""render_edit_vse.py — render the VSE edit (3 shot sequences + title alpha overlays) to 8-bit PNG frames
for final H.264 muxing with ffmpeg.  Writes work/edit_render/frame_0001.png ... frame_0432.png."""
import bpy, os, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "work", "edit_render")
LOG = os.path.join(ROOT, "work", "edit_render.log")
os.makedirs(OUT, exist_ok=True)


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(line, flush=True)


def main():
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("=== VSE edit render ===\n")
    sc = bpy.context.scene
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.render.fps_base = 1.0
    sc.frame_start = 1
    sc.frame_end = 432
    sc.render.use_sequencer = True
    sc.render.use_compositing = False
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "None"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.media_type = "IMAGE"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.compression = 15
    sc.render.filepath = os.path.join(OUT, "frame_")
    log("render %dx%d fps=%s frames %d-%d -> %s" % (sc.render.resolution_x, sc.render.resolution_y,
                                                   sc.render.fps, sc.frame_start, sc.frame_end, sc.render.filepath))
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    log("DONE %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("ERROR:\n" + traceback.format_exc() + "\n")
        raise