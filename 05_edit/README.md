# 05_edit — 剪辑与合成工程说明

本片使用 **Blender 5.3.1 Video Sequence Editor（VSE）** 完成后期合成（未使用 AE / Premiere / DaVinci Resolve，因此不涉及这些软件的工程、字体或素材授权）。

## 交付文件

| 文件 | 说明 |
|---|---|
| `WARMISLE_18s_edit.blend` | 可编辑 VSE 后期工程；含 3 镜图像序列、片头/片尾透明字标层（透明度关键帧）、终混音轨与 4 条静音分轨；图像/音频均用 `//` 相对路径，整个交付包移动到任意电脑可打开 |
| `EDL_18s.csv` | 剪辑决策表：轨号、通道、类型、素材、入出帧、时间、说明 |
| `graphics/title_open.png` | 片头字标透明图层 1920×1080 RGBA（PIL + Noto 字体生成，源脚本 `01_project/scripts/make_graphics.py`） |
| `graphics/title_end.png` | 片尾字标透明图层 1920×1080 RGBA |
| `README.md` | 本说明 |

## VSE 轨道结构（与 `EDL_18s.csv` 一致）

- **通道 1（V1 PICTURE）**：`SHOT_S01_hero`（f1–120）、`SHOT_S02_pour`（f121–288）、`SHOT_S03_lid`（f289–432），`fit_method='FIT'` 1:1 显示，画面铺满 1920×1080。
- **通道 2（V2 GRAPHICS）**：`TITLE_OPEN`（f1–120，`ALPHA_OVER`，透明度 f12 0→f30 1→f94 1→f112 0）与 `TITLE_END`（f384–432，透明度 f391 0→f406 1→f432 持留 1）。
- **通道 3（A1 AUDIO_MASTER）**：`AUD_MIX_MASTER` = `06_audio/WARMISLE_18s_mix_v1.wav`（48 kHz/24-bit 立体声，18.000 s）。
- **通道 4–7（A2–A5 AUDIO_STEM）**：`s02_water_foley_aligned.wav`、`s03_lid_foley_aligned.wav`、`music_bed_18s.wav`、`ambient_pad_18s.wav`，全部 `mute=True`，供客户需要时静音主轨、单独重混。
- **Timeline Markers**：`S01_HERO` f1、`S02_POUR` f121、`S03_LID_TWIST` f289、`LID_CLICK` f385、`TITLE_END_IN` f391。

## 色彩管理

`Display Device = sRGB`，`View Transform = Standard`，`Look = None`，`Exposure = 0`，`Gamma = 1`。  
原因：逐帧源图已是 Blender Cycles 工程在 `AgX / Medium High Contrast / Exposure −1.10` 下渲染并烧录色彩管理的最终 16-bit PNG，VSE 只做 1:1 像素合成与字标叠加，不再做二次调色。

## 工程设置

- 分辨率 1920×1080 / 100%，24 fps（fps_base=1.0），`frame_start=1`，`frame_end=432`，`use_sequencer=True`，`use_compositing=False`。
- 输出预设：`media_type='VIDEO'`，`file_format='FFMPEG'`，`MPEG4 / H264 / HIGH 质量 / AAC 320k 48 kHz stereo`，默认输出 `//../07_output/WARMISLE_thermos_ad_18s_1080p24_v1.mp4`。

## 复现 / 重新导出

**方式 A（交付成片实际路径）：VSE 渲染 PNG 序列 → FFmpeg 封装（保证 8-bit sRGB 精确与 432 帧硬校验）**

```powershell
# 1) 用 VSE 渲染 432 帧 8-bit PNG 到 work/edit_render/
pwsh -NoProfile -File C:\Users\16049\.clawhunt\run_blender.ps1 `
  -Blend "05_edit\WARMISLE_18s_edit.blend" `
  -Script "01_project\scripts\render_edit_vse.py"
# 2) H.264 High / CRF13 / yuv420p / Rec.709 + AAC 320k 封装
python 01_project\scripts\encode_final_ffmpeg.py
```

`encode_final_ffmpeg.py` 优先用 PATH 中的 `ffmpeg`，找不到时回退到 `imageio_ffmpeg` 自带二进制。

**方式 B：在 Blender 中直接 `Render Animation`**

打开 `WARMISLE_18s_edit.blend`（Blender 5.3.1）→ Render → Render Animation，即按工程内已设置的 H.264/AAC 输出参数渲染；无需任何外部插件、字体或脚本。

## 字标与字体

- 字体：`02_assets/fonts/NotoSerifSC-SemiBold.otf`、`NotoSansSC-VF.ttf`（SIL OFL 1.1，许可全文 `rights/FONT_OFL.txt`）。
- 字标 PNG 已烘焙透明通道并随包交付，VSE 工程不依赖字体文件即可重新合成；同时 `01_project/thermos_ad.blend` 内嵌字体已打包，制作字标所需字体在 `02_assets/fonts/` 随包提供。
- 文字内容：片头/片尾「暖屿 WARMISLE」＋副标「把温度，留在这一杯」。自拟演示品牌，不指向任何现有品牌。

## 一致性

VSE 输出的 432 帧与 `01_project/thermos_ad.blend` 的 f1–432 一一对应，帧率 24 fps、镜头顺序 S01→S02→S03、帧范围 1–432 完全一致；成片时长 18.000 s。同帧核对与量化指标见 `08_preview/same_frame_compare_*.png` 与 `verify/same_frame_diff.txt`。