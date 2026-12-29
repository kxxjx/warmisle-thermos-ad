# 03_cache — 缓存 / 确定性动画状态说明

**本项目终版不使用 Mantaflow、粒子、刚体、布料等外部烘焙仿真缓存。**

投标阶段曾计划「Mantaflow 液体 + 蒸汽仿真烘焙」；终版为满足交付周期与 100% 可复现，改为**关键帧 + Shape Key + 程序化体积着色器**的确定性实现，因此本目录不包含 `fluid/` 或 `smoke/` 仿真缓存。特此如实说明，避免与投标文案产生歧义。

## 实际动画实现与缓存替代物

| 元素 | 终版实现 | 是否需烘焙 | 复算方式 |
|---|---|---|---|
| 杯内水体 `FX_Water_Body` | 闭合流形网格 + Shape Key `WaterLevel`（0.100 → 0.156 m） | 否 | 打开 `01_project/thermos_ad.blend`，按帧复算 |
| 水柱 `FX_Water_Stream` | 贝塞尔曲线几何 + `bevel_factor_end` / `bevel_depth` 关键帧（f144 出壶嘴、f152 落杯、f228 满流结束、f253 隐藏） | 否 | 同上 |
| 收尾水滴 `FX_LastDrop_01..03` | 3 个球体对象，f260/264/267 各 4 帧重力落体关键帧 | 否 | 同上 |
| 蒸汽 `FX_Steam_Plume` | 体积材质 `MAT_Vol_BlockSteam` 的 `DensityScale` / `SteamDrift` 关键帧（S02 渐浓，S03 开场 12 帧消散） | 否 | 同上 |
| 冷凝水珠 `FX_Condensation_Drops` | 340 颗静态几何体（S02/S03 可见） | 否 | 同上 |
| 杯盖 `LID_Root` | 位置 + Z 轴旋转关键帧（f289 悬停 → f311 落座 → f385 共 1080° 三整圈，终帧字标回正） | 否 | 同上 |
| 镜头切换 | 3 个 Timeline Marker 绑定 `CAM_S01` / `CAM_S02` / `CAM_S03` | 否 | 同上 |

## 本目录文件

- `animation_state_432f.csv` — 用 `01_project/scripts/capture_animation_state.py` 对终版 `.blend` 逐帧评估导出的 432 行状态表（帧、时间码、镜头、相机机位、水位 m、水流可见/收细值、水壶倾角、蒸汽可见/密度/位移、冷凝水珠可见性、杯盖可见/Z/旋转角度、水滴可见性与高度）。
- `animation_state_summary.json` — 帧范围、关键事件帧、逐镜水位与杯盖旋转范围摘要。
- `README.md` — 本说明。

## 复算命令（Blender 5.3.1）

```powershell
pwsh -NoProfile -File C:\Users\16049\.clawhunt\run_blender.ps1 `
  -Blend "01_project\thermos_ad.blend" `
  -Script "01_project\scripts\capture_animation_state.py"
```

> 说明：`render_final.py` 使用固定采样种子；Cycles 采样噪声在 OIDN 降噪后不影响叙事一致性。逐帧状态由 `.blend` 内关键帧唯一确定，无需外部缓存即可重建。