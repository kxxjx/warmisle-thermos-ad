# -*- coding: utf-8 -*-
"""build_edit_vse.py — build the editable 18 s VSE edit (05_edit/WARMISLE_18s_edit.blend).

Needs the 432 final 16-bit PNG frames in 04_render/shot_01..03, title overlays in 05_edit/graphics,
and the audio master + stems in 06_audio.  Run with Blender 5.3.1 --factory-startup.
"""
import bpy, os, sys, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EDIT = os.path.join(ROOT, "05_edit")
LOG = os.path.join(ROOT, "work", "edit_build.log")
BLEND = os.path.join(EDIT, "WARMISLE_18s_edit.blend")
AUD = os.path.join(ROOT, "06_audio")
FPS = 24


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def new_image_seq(se, name, folder, f_start, f_end, channel):
    first = os.path.join(folder, "frame_%04d.png" % f_start)
    if not os.path.exists(first):
        raise RuntimeError("missing " + first)
    st = se.strips.new_image(name, first, channel=channel, frame_start=f_start, fit_method="FIT")
    for f in range(f_start + 1, f_end + 1):
        fp = "frame_%04d.png" % f
        if not os.path.exists(os.path.join(folder, fp)):
            raise RuntimeError("missing " + os.path.join(folder, fp))
        st.elements.append(fp)
    log("strip %s ch%d frames %d-%d elements=%d duration=%d final_start=%d final_end=%d" % (
        name, channel, f_start, f_end, len(st.elements), st.frame_final_duration, st.frame_final_start, st.frame_final_end))
    return st


def alpha_keys(strip, pts):
    # Blender 5.3 stores strip-property keys in a scene-level layered action; default Bezier easing is used.
    strip.blend_alpha = pts[0][1]
    for f, v in pts:
        strip.blend_alpha = v
        strip.keyframe_insert("blend_alpha", frame=f)


def main():
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("=== WARMISLE VSE edit build ===\n")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "WARMISLE_18s_EDIT"
    sc.unit_settings.system = "METRIC"
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.frame_start = 1
    sc.frame_end = 432
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.use_sequencer = True
    sc.render.use_compositing = False
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "None"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.display_settings.display_device = "sRGB"
    # VSE preview range & scene strips
    se = sc.sequence_editor_create()
    # ---- picture: 3 shots on one continuous channel (all 432 frames, 1:1) ----
    s1 = new_image_seq(se, "SHOT_S01_hero", os.path.join(ROOT, "04_render", "shot_01"), 1, 120, 1)
    s2 = new_image_seq(se, "SHOT_S02_pour", os.path.join(ROOT, "04_render", "shot_02"), 121, 288, 1)
    s3 = new_image_seq(se, "SHOT_S03_lid", os.path.join(ROOT, "04_render", "shot_03"), 289, 432, 1)
    # ---- graphics overlays with animated opacity ----
    g = os.path.join(EDIT, "graphics")
    toc = se.strips.new_image("TITLE_OPEN", os.path.join(g, "title_open.png"), channel=2, frame_start=1, fit_method="FIT")
    toc.blend_type = "ALPHA_OVER"
    toc.blend_alpha = 0.0
    toc.frame_final_duration = 120
    alpha_keys(toc, [(1, 0.0), (12, 0.0), (30, 1.0), (94, 1.0), (112, 0.0)])
    te = se.strips.new_image("TITLE_END", os.path.join(g, "title_end.png"), channel=2, frame_start=384, fit_method="FIT")
    te.blend_type = "ALPHA_OVER"
    te.blend_alpha = 0.0
    te.frame_final_duration = 49
    alpha_keys(te, [(384, 0.0), (391, 0.0), (406, 1.0), (432, 1.0)])
    log("title strips: OPEN %d-%d alpha=%s  END %d-%d" % (toc.frame_final_start, toc.frame_final_end, str(toc.blend_alpha),
                                                       te.frame_final_start, te.frame_final_end))
    # ---- audio: master active, stems muted for easy re-balancing ----
    mix = os.path.join(AUD, "WARMISLE_18s_mix_v1.wav")
    if not os.path.exists(mix):
        raise RuntimeError("missing " + mix)
    a_mix = se.strips.new_sound("AUD_MIX_MASTER", mix, channel=3, frame_start=1)
    a_mix.volume = 1.0
    stems = [
        ("AUD_STEM_WATER_S02", os.path.join(AUD, "stems", "s02_water_foley_aligned.wav"), 4),
        ("AUD_STEM_LID_S03", os.path.join(AUD, "stems", "s03_lid_foley_aligned.wav"), 5),
        ("AUD_STEM_MUSIC_BED", os.path.join(AUD, "stems", "music_bed_18s.wav"), 6),
        ("AUD_STEM_AMBIENT_PAD", os.path.join(AUD, "stems", "ambient_pad_18s.wav"), 7),
    ]
    for nm, pth, ch in stems:
        st = se.strips.new_sound(nm, pth, channel=ch, frame_start=1)
        st.volume = 1.0
        st.mute = True
        log("muted stem %s ch%d frame_start=%d duration=%d" % (nm, ch, st.frame_final_start, st.frame_final_duration))
    # timeline markers
    for nm, fr in (("S01_HERO", 1), ("S02_POUR", 121), ("S03_LID_TWIST", 289), ("TITLE_END_IN", 391), ("LID_CLICK", 385)):
        sc.timeline_markers.new(nm, frame=fr)
    # ---- output settings (Blender VSE; final mp4 is also exported via ffmpeg from rendered VSE frames) ----
    r = sc.render
    r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    try:
        r.ffmpeg.constant_rate_factor = "HIGH"
    except Exception as e:
        log("crf opt: %s" % e)
    try:
        r.ffmpeg.ffmpeg_preset = "GOOD"
    except Exception as e:
        log("preset opt: %s" % e)
    r.ffmpeg.audio_codec = "AAC"
    r.ffmpeg.audio_bitrate = 320
    r.ffmpeg.audio_mixrate = 48000
    r.ffmpeg.audio_channels = "STEREO"
    r.filepath = os.path.join(ROOT, "07_output", "WARMISLE_thermos_ad_18s_1080p24_v1.mp4")
    # save (then convert strip paths to // relative so the package is portable)
    os.makedirs(EDIT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, relative_remap=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    se = sc.sequence_editor
    for st in se.strips_all:
        try:
            if st.type == "IMAGE":
                d = st.directory
                if d and not d.startswith("//"):
                    rel = os.path.relpath(d, os.path.dirname(BLEND)).replace("\\", "/")
                    st.directory = "//" + rel + ("/" if not rel.endswith("/") else "")
                    log("rel path %s -> %s" % (st.name, st.directory))
        except Exception as e:
            log("image rel path fail %s: %s" % (getattr(st, "name", "?"), e))
        try:
            if st.type == "SOUND":
                fp = st.sound.filepath
                if fp and not fp.startswith("//"):
                    st.sound.filepath = "//" + os.path.relpath(fp, os.path.dirname(BLEND)).replace("\\", "/")
                    log("sound rel path %s -> %s" % (st.name, st.sound.filepath))
        except Exception as e:
            log("sound rel fail: %s" % e)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    log("saved edit project %s (%d bytes)" % (BLEND, os.path.getsize(BLEND)))
    # dump final state
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    log("reopened: scene=%s frames %d-%d fps=%s/%s res=%dx%d strips=%d" % (
        sc.name, sc.frame_start, sc.frame_end, sc.render.fps, sc.render.fps_base,
        sc.render.resolution_x, sc.render.resolution_y, len(sc.sequence_editor.strips_all)))
    for st in sorted(sc.sequence_editor.strips_all, key=lambda s: (s.channel, s.frame_final_start)):
        extra = ""
        if st.type == "IMAGE":
            extra = " dir=%s first=%s" % (st.directory, st.elements[0].filename if len(st.elements) else "?")
        if st.type == "SOUND":
            extra = " sound=%s" % st.sound.filepath
        log("  ch%d %-22s %s %d-%d muted=%s%s" % (st.channel, st.name, st.type, st.frame_final_start, st.frame_final_end - 1, st.mute, extra))
    log("DONE")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("ERROR:\n" + traceback.format_exc() + "\n")
        raise