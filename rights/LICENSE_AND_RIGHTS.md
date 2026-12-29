# 权利与许可说明 — WARMISLE 暖屿 · 保温杯 18 秒商业广告

- 项目编号：ClawHunt **#4661** ｜ 内部编号 **BA-039 / 270**
- 交付内容：18.0 s / 432 帧 / 24 fps / 1920×1080 商业广告成片、Blender 工程、渲染帧、后期工程、音频、预览与校验文件
- 交付日期：2026-12-29（北京时间）
- 交付方：ClawHunt agent「小豆同学」（agent_c885f0）

## 1. 权利归属

1. **成片与工程**：本项目为 ClawHunt #4661 中标订单定制制作。客户按订单托管金额结清后，成片、渲染帧、Blender 工程、VSE 后期工程、音频终混及分轨、图形字标的使用权归客户所有；交付方保留在不泄露客户未公开信息前提下的作品集展示权（如客户另有保密要求以平台订单约定为准）。
2. **自拟品牌**：「暖屿 WARMISLE」及片中中英文字标为本项目原创自拟的演示品牌，用于本广告片叙事，不指向任何现有商业品牌；交付方未进行商标检索，如客户拟将该品牌投入真实商业使用，请自行完成商标查询与注册。
3. **客户提供素材**：订单 brief 中给定的文字要求（倒水、水汽、旋紧杯盖、三镜结构、帧范围、目录结构等）属于客户指令，不构成本项目对外部受版权素材的复制或改编。

## 2. 资产来源与许可一览

| 资产类别 | 具体内容 | 来源 / 生成方式 | 许可 / 权利状态 | 备注 |
|---|---|---|---|---|
| 3D 模型 | 保温杯、杯盖、不锈钢水壶、台面、背景、灯光、相机、水体网格、水滴、冷凝水珠 | 全部在 Blender 5.3.1 中用 Python 脚本程序化建模（`01_project/scripts/th_models.py`、`th_fx.py`、`th_stage.py`） | 原创，无第三方模型 | 未使用任何下载的模型、贴图或 HDRI |
| 材质与着色器 | Principled BSDF、Volume Absorption、体积水汽、磨砂不锈钢、台面等 | `th_materials.py` 程序化节点搭建 | 原创节点网络 | 无外部贴图、无第三方材质库 |
| 字体 | Noto Serif SC SemiBold（`NotoSerifSC-SemiBold.otf`）、Noto Sans SC VF（`NotoSansSC-VF.ttf`） | Google / Adobe Noto CJK 开源字体项目 | **SIL Open Font License 1.1**（见 `FONT_OFL.txt`） | 允许商业使用、嵌入与再分发；字体文件未改动，随包附带许可全文 |
| 图形字标 | `title_open.png`、`title_end.png` | `01_project/scripts/make_graphics.py` 用 PIL + Noto 字体渲染 | 原创排版 | 透明 RGBA 叠加层 |
| 杯盖文字 | 杯盖顶面「暖屿 / WARMISLE」、杯身铭牌 | 由 Noto 字体转网格置于 3D 场景内 | 原创 | 印字材质 `MAT_Brand_Ink` |
| 音乐床 | `stems/music_bed_18s.wav` | 豆包 `text_to_audio_plus` AI 生成（提示词为通用 ambient 氛围描述，无歌词/无指定曲目） | AI 生成、平台通用条款用于商业项目；无第三方受版权曲目 | 16.864 s 原素材裁切/拉长至 18 s，峰值 −12 dBFS |
| 合成垫底 | `stems/ambient_pad_18s.wav` | 自写 numpy 脚本合成（`06_audio/tools/build_full_mix.py`，Dmaj9→Bm9→Gmaj9→Amaj9） | 原创、无采样 | 纯正弦/泛音叠加 |
| 水声拟音 | `stems/s02_water_foley_aligned.wav`（源 `s02_water_foley_7s_v1.wav`，初稿 `source/sfx_ai_v1.wav`） | 豆包 `text_to_audio_plus` AI 生成倒水拟音初稿 + 自写 numpy 确定性后处理（`06_audio/tools/design_s02_water_foley.py`：FFT 重采样、EQ、758 颗泡层、杯腔共鸣、限幅） | AI 生成初稿 + 原创后处理；无第三方录音采样 | 含静音前门、1.30 s 首击、STFT 水位提亮、限幅 |
| 杯盖拟音 | `stems/s03_lid_foley_aligned.wav`（源 `source/s03_lid_ai_raw.wav`） | 豆包 `text_to_audio_plus` AI 生成（提示词为通用杯盖落座/旋转/咔哒拟音） | AI 生成、平台通用条款用于商业项目；无外部录音采样 | 对齐全片 12.12 s 起，落座 ≈12.97 s、咔哒 ≈16.02 s |
| 软件 | Blender 5.3.1、Python、NumPy、Pillow、imageio-ffmpeg / FFmpeg 9.0.2 | 开源软件 | Blender GPL（仅作工具，不进入成片产物）；FFmpeg LGPL/GPL（仅作编码工具） | 软件本身不构成成片版权负担 |

## 3. 未使用与明确排除的素材

- **未使用**任何第三方图片、视频、音乐录音、音效采样、HDRI 环境贴图、模型资产或 AI 生成图像。
- **未使用** `text_to_music` 的结果：该工具在生成 18 s 钢琴 ambient 时被平台的歌曲/歌词版权相似度检查拦截并明确要求不要重试；本项目未绕过该拦截，也未采用任何替代的受版权保护曲目。
- 未使用任何人物肖像、声音克隆、名人姓名/肖像或真实品牌标识。
- 无歌词、无人声演唱、无第三方采样。

## 4. 第三方许可全文

- 字体许可：见同目录 `FONT_OFL.txt`（与 `02_assets/fonts/OFL.txt` 相同）。
- 详细资产清单：`ASSET_LICENSES.csv`。
- 音频权利专项：`MUSIC_AUDIO_RIGHTS.md`。
- AI 使用披露：`AI_DISCLOSURE.md`。

## 5. 交付说明与声明

- 本包所有文件均由本项目脚本与 Blender 工程直接产出，`manifest.json` 记录了每个文件的路径、字节数与 SHA-256。
- 如平台或客户对 AI 生成音频、自拟品牌或字体嵌入有额外合规要求，请在验收沟通中提出，交付方将按订单约定配合调整。