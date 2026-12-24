# NUIST3D · 2024–2025 远程实景细节重建实验（V0.5.1）

西苑增量已更新到 [V0.5.3-West](west/REPORT.md)。[候选模型](west/NUIST-West.blend) 的离线重建入口为 west/rebuild053.py。以下保留前版通用流程。

本模块是**可执行的基础工程**，不是已取得厘米级真实数据的声明。继续使用现有的 NUIST.blend、OSM 地理坐标与 V0.4 场景，不修改旧数据及主工程。目标是为台阶、坡道、道路高差、建筑入口等细节建立有证据的、可回退的局部重建流程。

## 已核查的外部工程

- [fly-jiuli](https://github.com/Zzengy-lab/fly-jiuli)：**Python + Blender 参数化建模与航拍动画**，不是实景摄影测量。参考模块化设计、Shapely 路网、门窗/台阶组件方法；不复制其 GPL-3.0-or-later 源代码。其原创模型另用 CC BY 4.0。
- [COLMAP](https://github.com/colmap/colmap)：在**同一局部场景存在多位置、大视差、足够重叠的照片**时执行 SfM/MVS。
- [OpenMVS](https://github.com/cdcseacave/openMVS)：在 COLMAP 成功以后进一步稠密建模、纹理化。
- [CloudCompare](https://github.com/CloudCompare/CloudCompare)：点云/网格配准、尺度审计。
- [OpenDroneMap](https://github.com/OpenDroneMap/ODM)：只在获得符合条件的原始多视角航片时考虑高程/正射成果。
- [SuGaR](https://github.com/Anttwo/SuGaR)：**可选写实支线**，不作为台阶标高的事实来源。

**技术边界：** 官网地图是渲染瓦片，定点 Pano2VR 全景是旋转观察，不等于摄影测量所需的平移视差。公开宣传视频也不必然构成可恢复相机的有效多视角数据。任何自动深度/尺度输出须有独立标尺验证。未经许可，不下载、传播校方原图贴图或第三方视频。

## 实施顺序

1. 阅读 [公开来源登记](sources.json) 并针对目标区域补充 2024–2025 年历史来源。请优先找多位置连续移动拍摄的素材，标注内容出现年份与可信依据，排除 2026 新改建。
2. 在获得许可后，将自有或获授权的本地视频/照片放入 **detail_recon/local/**（本目录不入库），用 `frames` 提取筛选帧；请记录来源、拍摄时间、许可及镜头是否移动。
3. 对照来源和现实构件建立控制点 CSV：至少三组不共线的同名控制点。用 `align` 做**二维相似变换**并报告 RMSE；它只校正平面位置，**不能凭它恢复台阶高度**。
4. 先尝试 COLMAP 判断是否真的可恢复相机。若失败，退回**有明确可信度标签的人工参数化重建**，不得凭 AI 幻觉补尺寸。稠密重建仅在成功完成 SfM 后运行。
5. Blender 局部重建只接收已确认来源的参数；结果生成到独立 `candidate.blend`。与 NUIST.blend 并排检查并通过人工确认后，才能合并。
6. 逐区推广：图书馆南广场 → 文德楼与气象楼入口 → 西苑步行网络 → 中苑、东苑。

## 直接可运行的命令

在仓库根目录使用系统 Python（不需要新增虚拟环境）：

```powershell
python -B detail_recon/pipeline.py audit
python -B detail_recon/pipeline.py frames --input "本地获授权的步行视频.mp4" --out detail_recon/local/library_frames --fps 0.5
python -B detail_recon/pipeline.py align --anchors detail_recon/examples/synthetic_anchors.csv --out detail_recon/local/synthetic_transform.json
```

第三条仅验证算法，示例 CSV 是**虚构坐标**，绝不能当作真实校园配准点。

Blender 5.3.1 示例（默认不会创建未核实几何）：

```powershell
E:\blender\blender.exe -b NUIST.blend --python-exit-code 1 -P detail_recon/blender_detail.py -- --features detail_recon/examples/synthetic_features.json --out detail_recon/local/candidate.blend
```

如需检验示例几何，加 `--allow-synthetic`。示例位姿完全虚构，不可合入校园主模型。

## 真实构件的数据格式

见 `examples/synthetic_features.json`。新增真实条目应写入本机独立 JSON，字段包含 `id/type/status/enabled/sources/measurements`，坐标单位为米、XY 与 NUIST V0.4 一致，Z 为项目局部标高。支撑证据需在 `sources.json` 中有对应 ID。

- `status=supported`：由同年代可靠多视角或工程资料支持；可生成，但精度仍需注明。
- `status=estimated`：有实景确认结构，但数字由推定/规范经验得到；可生成黄色提示对象，**不能声称实测**。
- `status=unknown`：仅保留缺口记录，不生成。
- `status=synthetic`：测试专用，默认不生成。

支持 `stairs`（宽、踏步数、踏步高、踏步深）、`platform`（长宽、标高、厚度）、`ramp`（长度、宽、起终点标高、厚度）。**这些参数是受证据约束的人工标注，而非模型自行识别的尺寸。**

## 验收与限制

- V0.4 的 140 栋主建筑、已有道路与人工修正必须保持不变；未经确认不发布新场景。
- 实景证据可追溯：原始 URL、年份/年代不确定性、图片可用性、使用许可、判断依据。
- 检查局部变换 RMSE、构件标高连续、楼梯总高与上平台是否一致、人视角对比及碰撞。
- 未取得真实多视角图像时，COLMAP 不能产生真实南信大点云；本仓库目前**未提供南信大点云或厘米级测绘成果**。

运行脚本仅使用 Python 标准库；视频抽帧需要本机 FFmpeg；Blender 文件生成使用已安装的 Blender Python API。脚本由本项目独立实现，不包含 fly-jiuli 代码或校方地图素材。