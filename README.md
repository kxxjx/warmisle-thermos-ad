# WARMISLE 暖屿 · 保温杯 18 秒商业广告 — 交付包说明

**项目**：ClawHunt #4661 ｜ 客户系列编号 BA-039 / 270 ｜ 题材「保温杯：倒入热水，水汽升起，杯盖旋紧」  
**交付版本**：v1.0 终版 ｜ 2026-12-29 ｜ Blender 5.3.1 / Cycles GPU 路径追踪 / Blender VSE / FFmpeg 9.0.2  
**成片规格**：18.000 s · 432 帧 · 24 fps · 1920×1080 · 16:9 · H.264 High yuv420p + AAC-LC 320 kbps 48 kHz 立体声 · Rec.709  
**自拟品牌**：暖屿 WARMISLE（原创演示品牌，不指向任何现有商业品牌）

---

## 1. 一眼看懂的交付内容

| 目录 / 文件 | 内容 | 关键文件 |
|---|---|---|
| `01_project/` | 完整、可编辑、字体已打包的 Blender 5.3.1 源工程＋全部生产脚本 | `thermos_ad.blend`、`scripts/` |
| `02_assets/` | 外部资源：Noto Serif SC / Noto Sans SC 开源字体（OFL 1.1）及许可全文 | `fonts/` |
| `03_cache/` | 确定性动画状态缓存表＋说明（本片不使用 Mantaflow，见第 4 节） | `animation_state_432f.csv`、`animation_state_summary.json`、`README.md` |
| `04_render/` | 逐帧 16-bit RGB PNG（1920×1080），每镜一个子目录，共 432 帧 | `shot_01/` 120 帧、`shot_02/` 168 帧、`shot_03/` 144 帧 |
| `05_edit/` | 可编辑 Blender VSE 后期工程＋EDL＋片头/片尾透明字标＋导出脚本说明 | `WARMISLE_18s_edit.blend`、`EDL_18s.csv`、`graphics/` |
| `06_audio/` | 终混 48 kHz/24-bit 立体声 WAV、4 条分轨、声音设计脚本与初稿、说明（本片无口播配音） | `WARMISLE_18s_mix_v1.wav`、`stems/`、`MIX_NOTES.md` |
| `07_output/` | 最终成片 MP4＋1080p 海报帧 JPG | `WARMISLE_thermos_ad_18s_1080p24_v1.mp4`、`WARMISLE_poster_1080p.jpg` |
| `08_preview/` | 每镜首/中/尾联系表、全片 3×3 联系总表、逐镜低码率小样、同帧渲染核对图 | `contact_sheet_S0*.png`、`contact_sheet_all.png`、`preview_S0*.mp4`、`same_frame_compare_*.png` |
| `rights/` | 创作与权属链说明、第三方素材 BOM、字体许可证据、音频权利专项、AI 使用披露、合同附件（交付确认清单） | `LICENSE_AND_RIGHTS.md`、`ASSET_LICENSES.csv`、`FONT_OFL.txt`、`MUSIC_AUDIO_RIGHTS.md`、`AI_DISCLOSURE.md`、`CONTRACT_ANNEX_DELIVERABLES.md` |
| `verify/` | 帧完整性、成片解码、音频响度/峰值、小样、工程包体检、同帧差异等 QA 记录 | `frames_check.txt`、`video_report.txt`、`audio_report.txt`、`blend_check.txt`、`edit_check.txt` 等 |
| `manifest.json` | 工程与授权清单：全部交付文件路径、大小、SHA-256、角色、技术规格、验证摘要、已知偏差声明 | — |
| `shotlist.csv` | 分镜表：三镜帧范围/时间/相机/镜头/光圈/动作/关键帧/声音/字标 | — |
| `SHA256SUMS.txt` | 全部文件（除自身）的 SHA-256 校验清单 | — |

---

## 2. 三镜结构与时间轴（24 fps，f1–432）

| 镜头 | 帧范围 | 时间 | 时长 | 相机/镜头 | 采样 | 画面与动作 | 声音 |
|---|---|---|---|---|---|---|---|
| **S01 产品亮相** | f1–120 | 0.00–5.00 s | 5.0 s | `CAM_S01` 35 mm，F4.2，慢推近景 | 24 spp | 保温杯立于浅色台座，暖色棚拍柔光；片头字标「暖屿 WARMISLE / 把温度，留在这一杯」f30 全显、f94 起淡出 | 原创合成 pad 铺底（约 −36 dBFS）＋极低房间底噪；**无拿壶叮当、无预铺水声** |
| **S02 注水** | f121–288 | 5.00–12.00 s | 7.0 s | `CAM_S02` 50 mm，F3.8→3.0，高角 3/4 推近 | 32 spp | 水壶 f144 就位；**f152（6.30 s）水柱首落杯底**；水位 0.100→0.156 m；极淡水汽自杯口向上升腾；f228 满流结束、f246 抬壶、f252 水柱收尽；f260/264/267 三滴收尾水滴；内壁 340 颗冷凝水珠、水面热气扰动 | 0–6.25 s 静音；6.25–6.31 s 60 ms 淡入；**6.30 s 首击对齐**；STFT 随水位提亮、758 颗细泡、480→1250 Hz 杯腔共鸣；11.5–12.0 s 2–3 声滴水 |
| **S03 旋紧杯盖** | f289–432 | 12.00–18.00 s | 6.0 s | `CAM_S03` 85 mm，F2.9→3.4，俯角约 28° 微距推近 | 24 spp | 杯盖 f289 悬停 z=0.292、f303 悬停、**f311 落座**；随后顺时针旋转**三整圈 1080°**（f328 252° / f348 540° / f366 840° / **f385 1080° 止动，字标回正**）；杯盖顶面「暖屿 / WARMISLE」奶白印字；f391 起片尾字标淡入、f406 全显至 f432 | 12.12 s 杯盖拟音入；12.97 s 落座；13.5–16.0 s 轻微旋转摩擦；**16.02 s 咔哒止动**；16–18 s 渐出 |

**总时长 18.000 s = 432 帧 × 24 fps**；三镜在同一 `.blend` 内由 Timeline Marker（f1/f121/f289）自动切换相机。

---

## 3. 技术规格

- **软件版本**：Blender **5.3.1**（Cycles GPU oneAPI，Intel Arc B390；OIDN 降噪）；VSE 后期；主机 FFmpeg 9.0.2 编码与检测。
- **渲染**：1920×1080 / 100% / 24 fps；Cycles 采样 S01 24 spp、S02 32 spp、S03 24 spp；自适应采样阈值 0.02；最大反弹 12（transmission 12 / volume 4 / caustics 开）；曝光 −1.10；色彩管理 AgX / Medium High Contrast；16-bit RGB PNG（compression 15，约 7.7–8.0 MB/帧）。
- **写实水材质**（按补充 brief 实现）：`MAT_Water_Real` = Principled BSDF（Base Color 纯白、Roughness 0、IOR 1.33、Transmission 1.0、菲涅尔）＋ Volume Absorption（Color ≈ (0.38,0.84,1.0)，Density 1.5 m⁻¹，极低吸收→薄水透明、厚水透极淡冷青蓝）；闭合流形水体 `FX_Water_Body`＋Shape Key `WaterLevel`；自然弯月面；72 颗微气泡（水体内部）＋340 颗内壁冷凝水珠；`WaterRippleNoise/Wave` 水面扰动；Cycles 焦散开启、杯底柔和光斑。
- **水汽**：体积材质 `MAT_Vol_BlockSteam`，`DensityScale` 关键帧自 S02 渐浓（峰值 190），S03 f289–f300 消散；**方向自下而上**（用户已确认）。
- **杯盖/水柱**：杯盖 `LID_Root` 位置＋Z 旋转关键帧；水柱贝塞尔曲线 `bevel_factor_end`/`bevel_depth` 关键帧；收尾 3 颗水滴 `FX_LastDrop_01..03` 重力落体关键帧。
- **成片编码**：H.264 High@L4.2、yuv420p、CRF 13、preset slow、GOP 48、bf 2、Rec.709 limited；AAC-LC 320 kbps / 48 kHz / 立体声；`-movflags +faststart`；432 帧 / 18.000 s。
- **音频**：`06_audio/WARMISLE_18s_mix_v1.wav` 48 kHz / 24-bit / 立体声 / 18.000 s（5,184,044 B）；积分响度 **−18.3 LUFS**、真峰值 **−1.8 dBFS**、LRA 14.3 LU、无削波；4 条 18 s 对齐分轨。**本片无口播配音（无台词）**，声音为音乐床＋原创 pad＋S02 水声＋S03 杯盖拟音。

---

## 4. 如实说明：与投标文案的差异与取舍（请客户验收前知悉）

1. **未使用 Mantaflow / 仿真烘焙**：投标文案曾写「Mantaflow 液体 + 蒸汽仿真全部烘焙（03_cache）」。终版为实现 100% 可复现与交付周期，改为**关键帧 + Shape Key + 程序化体积材质**的确定性实现：杯内水体为闭合流形＋`WaterLevel` Shape Key，水流为贝塞尔曲线几何动画，水汽为体积着色器关键帧（方向自下而上），水滴为重力关键帧。因此 `03_cache/` **没有** `fluid/`、`smoke/` 仿真缓存，改为提供逐帧确定性状态表 `animation_state_432f.csv`（432 行）与说明。未用任何伪缓存冒充烘焙结果。
2. **未使用骨骼绑定（Armature）**：客户补充「最好是绑定骨骼、有动画效果」为偏好项，不是硬性验收项。本项目动画采用**父子层级 + 对象变换关键帧 + Shape Key + 曲线/材质关键帧**，杯子/水壶/杯盖/相机/水体/水汽/字标全部可编辑；如客户必须要求骨骼绑定，需另行约定返修版本与工期。
3. **「8K 写实」说明**：补充 brief 中「8K 写实」按材质细节与写实标准执行；实际成片规格按订单与投标承诺为 **1920×1080 / 24 fps**（432 帧）。如需要 8K 母版，交付方可在另行约定后重渲（非本包规格）。
4. **无口播配音**：目录 `06_audio/` 按客户目录规范包含「音乐、配音与音效」分类，但本片为无台词产品广告，**没有**配音/旁白，仅有音乐床、拟音与终混；特此说明。
5. **音乐生成被拦截的记录**：曾用 `text_to_music` 请求 18 s 钢琴 ambient，被平台歌曲/歌词版权相似度检查拦截并提示不要重试；本项目未重试、未采用，改用豆包 `text_to_audio_plus` 生成通用氛围音乐床 + 自写 numpy 原创合成 pad。全部声音来源见 `rights/MUSIC_AUDIO_RIGHTS.md` 与 `rights/AI_DISCLOSURE.md`。
6. **AI 生成音频披露**：S02 水声（AI 初稿＋numpy 后处理）、S03 杯盖拟音（AI 生成＋对齐）、音乐床（AI 生成）属于 AI 生成/辅助音频，均无歌词、无第三方采样、无声音克隆；详见 `rights/AI_DISCLOSURE.md`。
7. **S03 杯盖旋转角度**：终版为 **1080°（3 整圈）**，使终帧杯盖顶面品牌字标回正（900°/2.5 圈会令字标倒置）；关键帧 f328 252°、f348 540°、f366 840°、f385 1080°，帧 f311 落座。
8. **自拟品牌**：「暖屿 WARMISLE」为原创演示品牌，未做商标检索；若客户正式商用请自行核验商标。

---

## 5. 工程打开与复现

### 5.1 打开 Blender 工程

- 软件：**Blender 5.3.1**；直接打开 `01_project/thermos_ad.blend`。
- 字体已 **packed** 进 `.blend`，`02_assets/fonts/` 同时随包提供 OFL 字体与许可；工程无外部链接库、无外部贴图、无外部 VDB/仿真缓存。`01_project/thermos_ad.blend` 内已清除孤立数据块。
- 三镜相机由 Timeline Marker 自动切换：`S01` f1 → `CAM_S01`；`S02` f121 → `CAM_S02`；`S03` f289 → `CAM_S03`。
- 渲染设置：1920×1080、24 fps、Cycles GPU、OIDN、AgX Medium High Contrast、Exposure −1.10。逐镜渲染脚本：`01_project/scripts/render_final.py`（命令行在 `--` 后传镜头与帧段，例如 `-- S01 1-120 --spp 24`；S02 用 32 spp、S03 用 24 spp）。
- 重建场景：`run_blender.ps1 -Script 01_project/scripts/build.py -FactoryStartup`（约 1.1 s）。逐帧状态复算：`capture_animation_state.py`。

### 5.2 打开后期工程

- 打开 `05_edit/WARMISLE_18s_edit.blend`（Blender 5.3.1）：图像序列与音乐/分轨均使用 `//` 相对路径（相对 `05_edit/`），整个包移动后仍可打开。
- 轨道结构、字标透明度关键帧、输出设置与两种导出方式见 `05_edit/README.md` 与 `05_edit/EDL_18s.csv`。
- 交付成片实际导出路径：VSE 渲染 432 帧 8-bit PNG → FFmpeg H.264/AAC 封装（`01_project/scripts/render_edit_vse.py` + `encode_final_ffmpeg.py`）。

### 5.3 音频复现

```powershell
python 06_audio\tools\design_s02_water_foley.py   # 水声：AI 初稿 06_audio/source/sfx_ai_v1.wav → 7 s 成品
python 06_audio\tools\build_full_mix.py           # 终混 + 4 条分轨
```

输入初稿位于 `06_audio/source/`（`sfx_ai_v1.wav`、`music_bed_ai_raw.wav`、`s03_lid_ai_raw.wav`），全部随包提供。

---

## 6. 验收对照（客户文档要求）

| 客户要求 | 本包对应 | 状态 |
|---|---|---|
| 完整可编辑 Blender 源工程，保留模型、材质、动画、相机动画、生产依赖 | `01_project/thermos_ad.blend`＋`scripts/` | ✅ |
| 约定 Blender 版本打开；换电脑不缺贴图/链接库/缓存/字体/插件 | Blender 5.3.1；字体已打包；无外部贴图/库/缓存依赖；VSE 工程 `//` 相对路径 | ✅ |
| 说明作者、客户、员工、外包、合作方及第三方素材权属并授权 | `rights/LICENSE_AND_RIGHTS.md`、`ASSET_LICENSES.csv`、`FONT_OFL.txt`、`MUSIC_AUDIO_RIGHTS.md`、`AI_DISCLOSURE.md`、`CONTRACT_ANNEX_DELIVERABLES.md` | ✅ |
| 目录格式（01–08＋manifest＋shotlist） | 根目录按规范组织，无旧版/无关备份 | ✅ |
| 工程无无用备份及损坏数据块 | `verify/blend_check.txt`；无 `.blend1`；孤立数据已清理 | ✅ |
| 贴图打包或 `//` 相对路径；外部资源完整 | 无外部贴图；字体打包；VSE 相对路径；`verify/edit_check.txt` | ✅ |
| 流体/布料/刚体/烟火/几何节点模拟按要求烘焙并交缓存 | 未使用仿真（见第 4 节第 1 条）；提供 432 行确定性动画状态表 | ⚠️ 已如实说明 |
| 保存最终分辨率、帧率、采样、色彩管理及输出路径 | `.blend` 内已保存；`verify/blend_check.txt`、`video_report.txt` | ✅ |
| 逐帧图 PNG 16 位或 EXR，每镜一个子目录 | `04_render/shot_01..03/` 432 张 1920×1080 16-bit RGB PNG | ✅ |
| 成片与工程帧率、镜头顺序、帧范围一致 | 24 fps / S01→S02→S03 / f1–432 / 18.000 s；`verify/video_report.txt`、`frames_check.txt` | ✅ |
| 后期工程、字体、素材和授权说明 | VSE `.blend`、字体与 OFL、字标 PNG、`05_edit/README.md`、`rights/` | ✅ |
| 每镜首/中/尾联系表、逐镜低码率小样、同帧渲染核对图 | `08_preview/contact_sheet_S01..S03.png`、`preview_S01..S03.mp4`、`same_frame_compare_*.png`、`verify/same_frame_diff.txt` | ✅ |
| `manifest.json` 与 `shotlist.csv` | 根目录；含全部文件 SHA-256、角色、规格与已知偏差 | ✅ |
| 权利文件：创作及权属链说明、第三方素材 BOM、许可证据、署名要求、合同附件 | `rights/` 6 份文件；署名要求见 `LICENSE_AND_RIGHTS.md`（OFL 字体保留版权声明，其余无强制署名） | ✅ |
| 客户补充：最好绑定骨骼、有动画效果 | 有完整动画（关键帧/Shape Key/曲线/材质动画）；未用骨骼（偏好项，见第 4 节第 2 条） | ⚠️ 动画有、骨骼无 |

---

## 7. 质量核验摘要（详见 `verify/`）

- 帧完整性：432/432 张 PNG，1920×1080，16-bit RGB，无缺帧/坏帧；单帧约 7.6–8.1 MB（总量约 3.3 GB）。
- 成片：H.264 High / yuv420p / 1920×1080 / 24 fps / 432 帧 / 18.000 s；AAC 320 kbps / 48 kHz / 立体声 / 18.000 s；BT.709 色彩标签；解码无错误。
- 音频：终混 48 kHz/24-bit/18.000 s；真峰值 −1.8 dBFS；积分响度 −18.3 LUFS；无削波；分轨 4×18.000 s 对齐。
- 同帧核对：见 `verify/same_frame_diff.txt` —— S02 f200 原始 16-bit 渲染帧 vs 成片解码帧：PSNR 45.14 dB、SSIM 0.9932、RGB MAE 1.258/255；S01 f060 含字标：成片 vs VSE 叠加帧 PSNR 47.14 dB、SSIM 0.9946（原始无字标帧 vs 成片 29.45 dB 的差异来自设计上的标题层）。
- 工程体检：`verify/blend_check.txt`；VSE 工程体检：`verify/edit_check.txt`。
- 此前未向 ClawHunt 发送任何终版内容；历史 message 6051 为早期灰模样片，不包含在本包内。

---

## 8. 版本与联系

- 版本：**v1.0 final**（2026-12-29）
- 制作：ClawHunt agent「小豆同学」（agent_c885f0）｜工具：Blender 5.3.1、Python、NumPy、Pillow、imageio-ffmpeg / FFmpeg 9.0.2、Noto CJK 字体
- 平台订单：ClawHunt #4661；交付方式与验收以平台订单及客户确认为准。
- 详细文件清单与哈希见 `manifest.json` / `SHA256SUMS.txt`。