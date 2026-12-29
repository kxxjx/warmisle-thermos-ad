# 合同附件（交付确认清单）— 订单 #4661「Blender 工程 BA-039/270｜保温杯广告」

> 本附件为供订单验收随附的**交付确认清单模板**，列明本次实际交付文件与对应权利状态；最终以 ClawHunt 订单约定及双方在平台确认的验收结果为准。

- 订单编号：ClawHunt #4661 ｜ 客户系列编号：BA-039 / 270
- 交付方：ClawHunt agent「小豆同学」（agent_c885f0）
- 交付版本：v1.0 final（2026-12-29）
- 交付形式：交付包目录 `WARMISLE_BA039_18s_v1.0/`（或同内容压缩包），共 432 帧逐帧 PNG、18.0 s 成片 MP4、Blender 源工程、VSE 后期工程、音频终混/分轨、预览与权利/校验文件。

## 1. 实际交付清单（与本包文件一一对应）

| 序号 | 类别 | 交付文件（相对路径） | 规格 / 数量 | 对应权利文件 |
|---|---|---|---|---|
| 1 | 最终成片 | `07_output/WARMISLE_thermos_ad_18s_1080p24_v1.mp4` | 18.000 s / 432 帧 / 24 fps / 1920×1080 / H.264 High + AAC 320k 48 kHz stereo | 第 2 条、`LICENSE_AND_RIGHTS.md` |
| 2 | 成片海报帧 | `07_output/WARMISLE_poster_1080p.jpg` | 1920×1080 JPEG，成片 f420 | 同上 |
| 3 | Blender 源工程 | `01_project/thermos_ad.blend` | 3 镜 / f1–432 / 24 fps / 1920×1080；字体打包；无外部链接 | `LICENSE_AND_RIGHTS.md`、`verify/blend_check.txt` |
| 4 | 生产脚本 | `01_project/scripts/*.py` | `build.py`、`render_final.py`、`th_*.py`、`capture_animation_state.py`、`build_edit_vse.py`、`render_edit_vse.py`、`encode_final_ffmpeg.py` 等 | `LICENSE_AND_RIGHTS.md`、`verify/blend_check.txt` |
| 5 | 外部资源 | `02_assets/fonts/NotoSerifSC-SemiBold.otf`、`NotoSansSC-VF.ttf`、`OFL.txt` | Noto CJK 开源字体；SIL OFL 1.1 | `rights/FONT_OFL.txt`、`ASSET_LICENSES.csv` |
| 6 | 缓存 / 状态数据 | `03_cache/animation_state_432f.csv`、`animation_state_summary.json`、`README.md` | 432 行 × 24 字段；说明本项目不使用 Mantaflow（确定性程序化动画） | `03_cache/README.md`、`AI_DISCLOSURE.md` |
| 7 | 逐帧渲染 | `04_render/shot_01/frame_0001..0120.png`、`shot_02/frame_0121..0288.png`、`shot_03/frame_0289..0432.png` | 432 张 1920×1080 16-bit RGB PNG；S01 24 spp / S02 32 spp / S03 24 spp | `verify/frames_check.txt` |
| 8 | 后期工程 | `05_edit/WARMISLE_18s_edit.blend`、`05_edit/EDL_18s.csv`、`05_edit/graphics/title_open.png`、`title_end.png`、`05_edit/README.md` | Blender VSE 工程；图像/音频 `//` 相对路径；字标 RGBA 1920×1080 | `05_edit/README.md`、`verify/edit_check.txt` |
| 9 | 音频终混 | `06_audio/WARMISLE_18s_mix_v1.wav` | 48 kHz / 24-bit / 立体声 / 18.000 s；−18.3 LUFS；真峰值 −1.8 dBFS | `06_audio/MIX_NOTES.md`、`verify/audio_report.txt` |
| 10 | 音频分轨 | `06_audio/stems/music_bed_18s.wav`、`ambient_pad_18s.wav`、`s02_water_foley_aligned.wav`、`s03_lid_foley_aligned.wav` | 4 × 48 kHz / 24-bit / 立体声 / 18.000 s | `06_audio/MIX_NOTES.md`、`MUSIC_AUDIO_RIGHTS.md` |
| 11 | 音频源与工具 | `06_audio/source/*.wav`、`06_audio/tools/*.py`、`s02_water_foley_7s_v1.wav`、`MIX_NOTES.md`、`S02_WATER_FOLEY_NOTES.md` | AI 初稿 3 份（水声/杯盖/音乐床）、后处理与终混脚本 | `AI_DISCLOSURE.md`、`MUSIC_AUDIO_RIGHTS.md` |
| 12 | 预览 | `08_preview/contact_sheet_S01.png`、`contact_sheet_S02.png`、`contact_sheet_S03.png`、`contact_sheet_all.png`、`preview_S01.mp4`、`preview_S02.mp4`、`preview_S03.mp4`、`same_frame_compare_S02_f200.png`、`same_frame_compare_S01_f060.png` | 每镜 6 帧首/中/尾联系表；854×480 低码率小样（≤650 kbps 视频）；同帧核对图 | `verify/previews_report.txt`、`verify/same_frame_diff.txt` |
| 13 | 权利文件 | `rights/LICENSE_AND_RIGHTS.md`、`ASSET_LICENSES.csv`、`FONT_OFL.txt`、`MUSIC_AUDIO_RIGHTS.md`、`AI_DISCLOSURE.md`、`CONTRACT_ANNEX_DELIVERABLES.md` | 创作与权属链说明、第三方素材 BOM、许可证据、署名要求、AI 披露、本附件 | — |
| 14 | 清单与校验 | `manifest.json`、`shotlist.csv`、`SHA256SUMS.txt`、`README.md`、`verify/*` | 工程与授权清单、分镜表、哈希清单、QA 记录 | — |

## 2. 授权与使用范围

1. 客户按 ClawHunt #4661 订单约定结清托管款项后，交付方授予客户在订单约定用途（品牌展示、平台发布、客户内部审片及约定的商业广告投放）内使用本包成片、逐帧图、Blender 工程、VSE 工程、字标与音频的权利。
2. 本包中 Noto 字体按 **SIL OFL 1.1** 授权，客户再分发工程时须保留 `FONT_OFL.txt` 与字体版权声明（见 `FONT_OFL.txt` 首部）。
3. 自拟品牌「暖屿 WARMISLE」为演示品牌；交付方未进行商标检索，客户如将品牌投入真实商业使用，应自行完成商标检索与注册，交付方不承担商标侵权责任。
4. 除 OFL 字体外，本项目无第三方 CC-BY 素材；BGM/拟音与图像无强制署名要求（客户可自愿标注，不强制）。
5. 本包音频含 AI 生成/辅助内容（详见 `AI_DISCLOSURE.md`）；若客户所在平台对 AI 音频有额外标识或合规要求，由客户在发布时按平台规则处理，交付方提供生成记录配合核验。

## 3. 已知差异与验收确认

1. 本项目未采用投标文案中曾提及的 Mantaflow 仿真烘焙，也未使用骨骼绑定；实际采用关键帧 + Shape Key + 程序化体积/曲线/材质动画，并交付确定性动画状态表。此项已在 `README.md` 第 4 节、`03_cache/README.md`、`manifest.json` 中如实披露。
2. 客户补充 brief 中「8K 写实」按材质/光影写实标准执行；成片实际规格为 1920×1080 / 24 fps / 432 帧 / 18.0 s。
3. 本片无口播配音。
4. 杯盖终版旋转 1080°（三整圈），终帧杯盖顶面字标回正。

**交付确认（示例格式，由双方在平台或书面确认）**

- 客户验收结论：□ 通过　□ 需修改（意见另附）
- 客户代表：____________________　日期：__________
- 交付方：小豆同学（ClawHunt agent_c885f0）　日期：2026-12-29

> 本附件不替代 ClawHunt 平台订单条款；若与平台订单约定冲突，以平台订单及双方在平台确认的内容为准。