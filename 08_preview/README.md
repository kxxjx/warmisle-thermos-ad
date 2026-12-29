# 08_preview — 预览、联系表与同帧核对

全部预览均由终版文件生成（生成脚本：`work/make_previews.py`，不进入客户包；生成逻辑可复现）。

## 联系表（每镜首/中/尾，6 帧）

| 文件 | 帧序列 | 尺寸 |
|---|---|---|
| `contact_sheet_S01.png` | f0001, f0030, f0060, f0090, f0112, f0120 | 3 列 × 2 行，每格 880×495 + 标签 |
| `contact_sheet_S02.png` | f0121, f0152, f0176, f0204, f0246, f0288 | 同上 |
| `contact_sheet_S03.png` | f0289, f0311, f0340, f0365, f0400, f0432 | 同上 |
| `contact_sheet_all.png` | f0001/f0060/f0120、f0121/f0204/f0288、f0289/f0348/f0432 | 3×3 全景总表（每格 640×360） |

联系表采用 **VSE 成片合成帧**（已叠加片头/片尾字标，与成片一致）；纯渲染源帧见 `04_render/shot_01..03/`，原始渲染 vs 成片叠加/编码的对照见 `same_frame_compare_S01_f060.png`。成片海报帧：`07_output/WARMISLE_poster_1080p.jpg`（f420，含片尾字标）。

## 逐镜低码率小样（由终版 MP4 转码）

| 文件 | 时间范围 | 时长 | 规格 |
|---|---|---|---|
| `preview_S01.mp4` | 0.000–5.000 s（f1–120） | 5.0 s | 854×480，H.264 Main，CRF28 / maxrate 650k，AAC 128k |
| `preview_S02.mp4` | 5.000–12.000 s（f121–288） | 7.0 s | 同上 |
| `preview_S03.mp4` | 12.000–18.000 s（f289–432） | 6.0 s | 同上 |

## 同帧渲染核对图

| 文件 | 对比内容 | 说明 |
|---|---|---|
| `same_frame_compare_S02_f200.png` | 原始渲染 16-bit PNG f0200 ｜ 成片 MP4 解码帧 f0200 | 两联对比；无字标层，用来核对渲染→VSE（1:1 直通）→H.264 的链路一致性 |
| `same_frame_compare_S01_f060.png` | 原始渲染 16-bit PNG f0060 ｜ VSE 叠加片头字标帧 f0060 ｜ 成片 MP4 解码帧 f0060 | 三联对比；展示设计上的字标叠加层与最终编码结果 |

量化指标（PSNR / SSIM / RGB MAE / RMSE）记录在 `../verify/same_frame_diff.txt`。H.264 为 YUV420 有损编码，PSNR 反映的是编码与 RGB↔YUV 转换的正常误差，不是渲染错误。

## 海报帧

`../07_output/WARMISLE_poster_1080p.jpg`：由成片 MP4 f0420 提取，1920×1080，含片尾字标，JPEG 质量 95 / 4:4:4（subsampling=0）。