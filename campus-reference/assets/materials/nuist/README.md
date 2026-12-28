# 南京本部材质库

[library.json](library.json) 按 NUIST_ 前缀登记 27 项。20 套无缝米制贴图使用 color、normal、orm 三张 PNG。玻璃、金属、水与两种牌面共 7 项使用参数。只有西苑样板中用到的 16 项进入当前 GLB。未绑定的配方保留在主工程中，不代表现场已经确认材料。

- 根目录运行 `python scripts/material_bake/nuist.py`，从确定性周期噪声、分缝高度场与原工程 CC0 沥青图生成资源。256 或 512 像素，纹理源见[登记](../../third_party/README.md)。没有把校园参考照的像素烘入纹理。
- 颜色贴图用 sRGB。切线法线采用 +Y，线性 ORM 按 R 遮蔽、G 粗糙度、B 金属度存放。通过 Separate Color、Normal Map 和 glTF Material Output 连至标准 PBR。遮蔽主要描述接缝，平整区域为 1。法线来自程序高度差分。
- `scripts/material_bake/blender_pbr.py` 将图像打包，按 metres 除以真实面坐标。立面横向沿墙、竖向沿 Z，顶面按 XY。浅色瓷砖的 2.4 m 周期含 4 × 8 块，缝宽 6 mm。以上模数、表面粗糙度、色值均为 D 级参数。源照阴影区只用于判断色相和相对明暗。
- 新材质标记 gltf_ready。导出检查颜色、法线与 ORM 三种图像相互独立，遮蔽和金属粗糙度共享 ORM。其他区域旧版 finish.py 程序节点仍有简化，导出器有历史回退逻辑。未进行全校材质替换。
