# -*- coding: utf-8 -*-
"""encode_final_ffmpeg.py — final H.264 + AAC mux from the VSE-rendered PNG frames
(work/edit_render/frame_0001..0432.png) and the 24-bit audio master.
Prefers ffmpeg on PATH, falls back to imageio_ffmpeg's bundled binary."""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FF = shutil.which("ffmpeg")
if not FF:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
SEQ = os.path.join(ROOT, "work", "edit_render", "frame_%04d.png")
WAV = os.path.join(ROOT, "06_audio", "WARMISLE_18s_mix_v1.wav")
OUT = os.path.join(ROOT, "07_output", "WARMISLE_thermos_ad_18s_1080p24_v1.mp4")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if not os.path.exists(os.path.join(ROOT, "work", "edit_render", "frame_0001.png")):
    raise SystemExit("Missing work/edit_render/frame_0001.png — run render_edit_vse.py or Blender Render Animation first.")
cmd = [FF, "-y", "-hide_banner", "-framerate", "24", "-start_number", "1", "-i", SEQ, "-i", WAV,
       "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
       "-c:v", "libx264", "-preset", "slow", "-crf", "13", "-profile:v", "high", "-level", "4.2",
       "-g", "48", "-bf", "2", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
       "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
       "-r", "24", "-frames:v", "432", "-t", "18.0", "-movflags", "+faststart", OUT]
print(" ".join(cmd))
r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
print(r.stderr[-4000:])
if r.returncode != 0:
    raise SystemExit("ffmpeg failed: %s" % r.returncode)
print("encoded:", OUT, os.path.getsize(OUT), "bytes")