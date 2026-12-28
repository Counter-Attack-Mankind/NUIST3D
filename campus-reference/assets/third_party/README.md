# 西苑第六阶段外部资源登记

本批复用已有资产。素材原件保持原路径，以下列出依赖与生成位置。浏览器交付的许可文本放在 web/public。原始校园截图仅供本机研究。

|名称、作者与版本|许可与用途|位置|
|---|---|---|
|[Poly Haven Asphalt 01](https://polyhaven.com/a/asphalt_01)，摄影 Charlotte Baglioni，处理 Dario Barresi，1K JPEG|[CC0](https://polyhaven.com/license)，从已有漫反射、粗糙度派生两套沥青，微法线为估算|[西苑原件](../west/LICENSE.md) → [材质库](../materials/nuist/library.json)|
|[Kiln Studio London plane](https://kilnstudio.tools/gallery/holodeck/tree-plane/)，Runtime GLB 与 [Tevy](https://tevy.dev/models.json) v1、原有银杏资产|复用原工程网格与叶图，按原登记 CC0，浏览器只在内存抽稀|[西苑](../west/LICENSE.md)、[共享植被](../central/LICENSE.md)、[银杏记录](../../data/environment/flora.md)|
|[OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，项目 2025 快照|ODbL，中心线及道路标签。未据此确定竖向|data/raw/osm2025.json、data/campus/roads.json|
|[Three.js](https://github.com/mrdoob/three.js) contributors r188，[meshoptimizer](https://github.com/zeux/meshoptimizer) Arseny Kapoulkine 1.1|MIT，Three 附带的 WASM 简化器，未另装运行依赖|web/src/lod、web/public/three-LICENSE.txt、meshoptimizer-LICENSE.txt|
|[three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) Garrett Johnson 0.10.1|MIT，继续在原始几何碰撞|web/src/world.ts、web/public/three-mesh-bvh-LICENSE.txt|
|[OpenCV](https://github.com/opencv/opencv) contributors 4.12.0，[headless wheel](https://pypi.org/project/opencv-python-headless/4.12.0.88/) 4.12.0.88|核心 Apache-2.0，Python 打包及第三方组件见包内 LICENSE.txt 与 LICENSE-3RD-PARTY.txt。仅离线分析|.work/six/packages、scripts/photo_alignment/west.py|
|[Shapely](https://github.com/shapely/shapely) 2.2.0、[NumPy](https://numpy.org/) 2.5.5、[Pillow](https://python-pillow.org/) 13.0.0，各项目贡献者|BSD-3-Clause、BSD-3-Clause、HPND。GEOS 等归各自许可。复用系统 Python 3.12，仅开发|scripts/road_profile、scripts/material_bake|
|[Blender](https://www.blender.org/) Foundation 5.3.1、[Playwright](https://github.com/microsoft/playwright) Microsoft 1.66.1|GPL、Apache-2.0，后台 bpy 与 Chrome 测试，均未打包|web/export.py、web/*.mjs|

## 本轮评估过的候选

- 校园和城市建模查阅 [fly-jiuli](https://github.com/Zzengy-lab/fly-jiuli)、[BuildingNodes](https://github.com/Durman/BuildingNodes)、[building_tools](https://github.com/ranjian0/building_tools)、[BlenderGIS](https://github.com/domlysz/BlenderGIS) 和 [streets-gl](https://github.com/StrandedKitty/streets-gl)。本项目需要留住已有物体标识和局部改动，选用增量 bpy 和已有米制坐标，不导入整套场景。未验证插件在 Blender 5.3.1 的兼容性。
- 对照 [fSpy](https://github.com/perarnia/fSpy) 和 [Blender 导入器](https://github.com/perarnia/fSpy-Blender) 的单视角工作流。可见门框四角时直接用 OpenCV 和固定视场角求位姿。[COLMAP](https://github.com/colmap/colmap) 与 [Meshroom](https://github.com/alicevision/Meshroom) 等待有独立基线的原片。[Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) 和 [SAM 2](https://github.com/facebookresearch/sam2) 未安装，未使用模型权重。
- [glTF Transform](https://github.com/donmccurdy/glTF-Transform) 的离线压缩及 KTX2 待另测加载时间和索引重排。[Khronos Viewer](https://github.com/KhronosGroup/glTF-Sample-Viewer) 未上传或加载校园文件，采用独立的本地 Three.js 原始 GLB 查看器。
- [ambientCG](https://ambientcg.com/license) 与 [BlenderKit](https://www.blenderkit.com/docs/licenses/) 本批未导入。未使用候选项目的代码、模型或音乐。原校标、照片与雕塑等权利边界沿用根目录说明，整个工程没有因此取得统一再分发授权。
