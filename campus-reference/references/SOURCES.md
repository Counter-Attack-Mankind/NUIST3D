# 南信大校本部 · 资料与适用范围

整理日期 2026-12-24。公开网页只保留链接和提取说明，不随包分发原图、第三方代码或其他校区资产。

## 平面和建筑证据

- A [学校后勤宿舍入住指南](https://hqzgs.nuist.edu.cn/2024/0906/c9578a271542/page.htm)及[原图](https://hqzgs.nuist.edu.cn/_upload/article/images/74/23/b8c3885d483c8a94b4da190d419c/93a2e464-5f20-445d-9b60-6377b73819bc.jpg)。按 1000 × 519 图面左上原点、右下正向记录像素。人工判读可辨楼群中心、朝向、长宽、空地、水面和道路折点，标签下方楼体按同排邻楼补齐。宿舍、住宅和附楼存在合并或缺漏。形态模板只反映大致围合关系。
- B [2025 年校园开放日路线转载](https://www.zizzs.com/gk/jiangsuxingaokao/201713.html)。用于辨识万家坝路、盘新路、永锦路、龙山北路、宁六路和五处门，核对文德楼、明德楼、雷丁楼等相对顺序。门位取自活动示意，不能据此判断日常通行。
- C [2022 年通知配图](https://jiangsu.eol.cn/jsgd/202206/W020220606832843484215.png)。比对图书馆、食堂、气象楼和西侧教学组团。此图有透视变形，仅参考相对位置。中部另一个跑道状区域与 A、B 不一致，按较新的图面处理。
- D [基建处明德楼照片](https://jjc.nuist.edu.cn/2023/0915/c1604a228488/page.psp)。正面可辨约六层窗带，未确认背部、层高和屋顶。
- [校园 GIS](https://map.nuist.edu.cn/)列出校本部的搜索、实景、出入口和热门建筑，未取得可批量使用的楼面坐标。[学校地图服务](https://nic.nuist.edu.cn/2473/listm.htm)介绍 360 度实景。未从公众号、航拍、步行视频或卫星影像取得可验证尺寸。没有导入未经授权的瓦片或三维模型。
- 数据中的 B/C 表示名称候选的对照资料组，不代表两份图均已确认该单体。区域边界为图面近似分区。地图发布年代不同，校内新建和改建区须实地核对。

## 地理配准

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。经 Mapcarta 读取代表点和 OSM way 编号，保留于 data/raw/controls.csv。未获取 OSM 建筑多边形或道路原线。

| 位置 | 角色 | 残差 m |
|---|---|---:|
| [滨江楼](https://mapcarta.com/W862959375) | 拟合 | 5.23 |
| [揽江楼](https://mapcarta.com/W685183294) | 拟合 | 4.77 |
| [东苑体育馆](https://mapcarta.com/W478388467) | 拟合 | 5.39 |
| [东苑篮球场](https://mapcarta.com/W478389350) | 拟合 | 6.44 |
| [气象楼](https://mapcarta.com/W478390591) | 留出检查 | 2.30 |
| [西苑排球场](https://mapcarta.com/W1245982406) | 留出检查 | 28.89 |

代表点与图心的定义、球场分区和图面变形均会影响残差。这些数值无法证明任意楼角的误差上限。优先补测西苑球场、跨河路和宿舍区。学校图示未确认开放许可，公开分发前核实授权并遵守 OSM 署名与适用的数据库许可。

## 工程参考

| 项目 | 已核对内容 | 使用判断 |
|---|---|---|
| [fly-jiuli](https://github.com/Zzengy-lab/fly-jiuli) | 可见 build_jiuli.py、campus.py、渲染工具和发行说明。脚本 GPL-3.0-or-later，指定内容 CC BY 4.0，字体另计，作者测试 5.3.1 | 借鉴建模与渲染拆分，不下载大工程 |
| [campus-explorer](https://github.com/jamditis/campus-explorer) | MIT 与 CC BY 4.0，第三方资料另核。文档列出 smoke_test.py 和 Blender 4.5 LTS 历史脚本 | 借鉴后台验证与来源记录，未引入网页端 |
| [BlenderGIS](https://github.com/domlysz/BlenderGIS) | 插件源码、LICENSE 和 GIS 导入说明，GPL v3 系列，README 最低 2.83 | 参考局部原点管理。未确认完整插件的 5.3 兼容性 |
| [OSMnx](https://github.com/gboeing/osmnx) | MIT，地理要素和街网分析，数据许可另计 | 当前折线集小，使用 Python 线段距离检查，未引入 GIS 依赖 |
| [Blender API](https://docs.blender.org/api/current/) | 在线页面访问受限 | 以实际执行的 bpy、bmesh、mathutils 和磁盘重开结果为准 |

上述核查基于可访问的公开目录、说明和许可信息，未逐一验证每个仓库外部资产、子模块或历史工作流的完整性。工程脚本独立编写。
