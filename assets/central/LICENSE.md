# 校园共享植被素材

下列文件按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 提供。[清单](sources.json)记录源文件链接及本地 SHA-256，经过转码的 GLB 另列原文件 SHA-256。

- [Tevy 模型目录](https://tevy.dev/models.json) v1 的 [Cherry Blossom Tree](https://tevy.dev/models/cherry-blossom-tree) 采用 LOD1。Plane Tree、European Beech、Pruned Garden Pine、Hazel Shrub 和 Juniper Shrub 采用 LOD2。
- [Poly Haven Leafy Grass](https://polyhaven.com/a/leafy_grass) 使用 1K JPG 漫反射图，见[许可说明](https://polyhaven.com/license)。

GLB 内的 KTX2 颜色贴图已通过 Basis Universal 解码并转为保留透明度的 PNG，省略法线与 ORM 贴图。构建直接读本目录中的转换结果，无需联网下载植被。Blender 导入后简化枝干、合并部分叶片三角面并共享网格。以上授权仅适用于这些通用素材，不涉及校园地图、校标及参考图。

[Tevy Ginkgo Tree](https://tevy.dev/models/ginkgo-tree) v1 LOD0，CC0 1.0。源文件及本地转换结果的 SHA-256 见清单。在仓库根目录使用 Node 24 运行 `node scripts/ginkgo.mjs 源文件路径`，通过 web 已安装的 Three.js 附带的 Meshopt 和 Basis 解码器转换。银杏保留原始树冠、枝干与叶片卡片，入场景时舍弃树池格栅，共享一份网格。
