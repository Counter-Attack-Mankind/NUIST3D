# NUIST3D · 南京本部 2024–2025

当前漫游请从 [E12 静态版](campus-lite/README.md) 打开。[参考源码与索引](campus-reference/README.md) · [同机位对照](campus-reference/data/realism/views.md) · [实机性能](campus-reference/data/realism/performance.md)。本版支持第一人称跑跳和开合雨伞、天气变化与湿路倒影，保留 E12 路网和高程基准。

[六处建筑实景、修改前后](references/校园实景/六处建筑外观.html) · [本轮外观修订记录](data/environment/photo26.md)

[实景与模型审核 · 首批 8 项](references/校园实景/打开审核.html) · [审核与导出说明](references/实景审核说明.md)

[第五阶段 · 东苑实景修复和证据等级](data/environment/east-repair.md) · [本机对照页](.work/e5/compare.html) · [东苑漫游](http://localhost:5173/?east=met)（本地 Vite 启动后，用 [ 和 ] 换景）

[环境第三批 · 银杏友谊林、气象楼花池与 29 条飞行回归](data/environment/flora.md)

[环境第二批 · 群英河、聚贤桥与 25 条飞行回归](data/environment/water.md)

[环境第一批 · 东苑道路、实景依据与 19 条飞行回归](data/environment/README.md)

[第四阶段 · 图书馆南广场、碰撞与工作流](STAGE4.md) · [当前审查](data/verification-current.json) · [网页运行](web/README.md)

[全校外围墙平面图](data/perimeter/perimeter.svg) · [最新鸟瞰](renders/campus-edge.png) · [气象谷门岗和运动场](renders/gate-courts.png) · [文德楼西侧银杏](renders/ginkgo.png) · [花坛](renders/flowers.png) · [标线](renders/road-lines.png) · [本轮验收](data/perimeter/REPORT.md)

围墙按中西苑合围、东苑独立处理。参数见 [plan.json](data/perimeter/plan.json)。场地裁剪与标线使用 [perimeter_plan.py](scripts/perimeter_plan.py)，Blender 构件由 [perimeter.py](scripts/perimeter.py) 生成。旧版局部效果图记录对应阶段，新围墙、树木和道路标线以本轮验收图及主工程为准。

[东苑鸟瞰](renders/east-overview.png) · [气象楼雷达与校名](renders/east-radar.png) · [厚善园与北门](renders/east-halls.png) · [信大藕遇](renders/east-street.png) · [东苑篮球场](renders/east-courts.png) · [东苑校正与验收](data/east/REPORT.md)

[文达下穿](renders/wenda.png) · [文达地面视角](renders/wenda-road.png) · [文畅下穿](renders/wenchang.png) · [文畅地面视角](renders/wenchang-road.png) · [两条通道纵断面](data/central/sections.svg)

[南气园与店面](renders/nanqi.png) · [明德楼楼梯](renders/mingde-stairs.png) · [藕舫园](renders/oufang-garden.png) · [长望楼入口](renders/changwang-door.png) · [尚贤楼塔顶](renders/shangxian-roof.png)

中苑为局部标高零点，西苑沿用近似同高基面，东苑按用户判断的下限暂估低 10 米。纵坡控制点、资料依据与平面位置见 [relief.json](data/central/relief.json)。按 `python scripts/campus.py --central` 重建时同时输出剖面和净空检查。

[气象学院老校门](renders/old-gate.png) · [风云剧场](renders/theatre.png) · [理政楼](renders/lizheng.png) · [大学生与教工活动中心](renders/centres.png)

[基嘉楼](renders/jijia.png) · [尚贤楼球罩](renders/shangxian.png) · [长望楼](renders/changwang.png) · [明德楼](renders/mingde.png) · [藕舫楼](renders/oufang.png) · [明远楼](renders/mingyuan.png) · [北辰楼](renders/beichen.png)

中苑公共建筑的尺寸假设和来源见 [landmarks.json](data/central/landmarks.json)，生成逻辑见 [landmarks.py](scripts/landmarks.py)。

[樱花大道](renders/cherry-walk.png) · [图书馆前庭](renders/blossom.png) · [沁园](renders/qinyuan.png) · [沁园东区](renders/qinyuan-east.png) · [人才公寓](renders/talent.png) · [公寓立面](renders/talent-detail.png)

中苑春景使用[六种共享植被和草地贴图](assets/central/LICENSE.md)。请切换到材质预览或 Cycles 查看透明花叶。实体模式会显示叶片面片。楼群分型、树位范围和待核层高见 [spring.json](data/central/spring.json)。

[风云赛场](renders/fengyun.png) · [气象观测与农田](renders/farm.png) · [图书馆](renders/library.png) · [学科楼群](renders/colleges.png) · [自动化学院通道](renders/auto.png) · [逸夫楼钟楼](renders/clock.png)

本地重建中苑楼名使用 Windows 黑体 `C:/Windows/Fonts/simhei.ttf`，生成后保留字形网格。参考截图留在本机，调整参数见 [campus_detail.json](data/central/campus_detail.json)。

[中苑一期验收](data/central/REPORT.md) · [鸟瞰滑动对比](renders/central.html) · [逐栋尺寸及待核项](data/central/buildings.csv) · [标注补查](data/central/places.csv)

通过 `python scripts/campus.py --central` 在 `.work` 重建并验证中苑及东苑，保留西苑效果图。历史重建不会继承手工精修，发布保护与备份见第四阶段说明。东苑增量见 [sites.json](data/east/sites.json)、[建筑脚本](scripts/east.py) 和 [场地脚本](scripts/east_ground.py)。中苑增量以 `data/central` 为准，原始 `data/campus` 保持不变。

[打开主工程](NUIST.blend) · [西苑复核记录](REPORT.md) · [量化验收](data/verification.json) · [人工修正](data/west/corrections.json)

[球场](renders/courts.png) · [临江楼北面](renders/linjiang.png) · [南面](renders/linjiang-south.png) · [运动场旁行道树](renders/canopy.png)

![西苑鸟瞰](renders/West.png)

## 运行

直接用 Blender 5.3.1 打开根目录 NUIST.blend，或在 Windows 双击 Install_and_Open.cmd。模型采用米制局部坐标。使用材质预览或 EEVEE 渲染查看程序化材质。视口近裁剪为 0.5 米，贴近物体检查时可临时缩小。

重建使用系统 Python 3.12、Pillow、Shapely 2.1 以上、Blender 和 Git。验证环境使用 Shapely 2.2。设置 BLENDER 环境变量或传入 --blender 指定可执行文件。以下命令从仓库根目录运行。

```powershell
python scripts/campus.py
python scripts/campus.py --unbranded
E:/blender/blender.exe -b NUIST.blend --python-exit-code 1 -P scripts/check_scene.py
E:/blender/blender.exe -b NUIST.blend --python-exit-code 1 -P scripts/inspect_views.py
```

前两条分别生成本地研究版和省略临江楼校标校名的候选，写入 .work/ready.blend 与 .work/preview。每次运行替换上一次临时结果。历史发布模式需要显式指定待替换哈希，通过重新打开检查后更新根目录主工程，并在 backup 中按 V1、V2 顺序保存改动前的 Blender 文件，相同的最近备份不重复写入。它只操作本地文件。后两条分别复核交付文件和生成微移机位测试帧。

增量重建从 Git 提交 e9b6aff2ffe2cf195adb017356e9acc9dfe2cc50 的 detail_recon/west/NUIST-West.blend 取数，核对 SHA-256 后缓存到 .work。浅克隆和 ZIP 若没有该提交，需通过 --source 指定该版本的原始西苑候选。历史各阶段的完整生成器、试验、旧报告及对比图保留在该提交，可用 git show 查看。当前入口只重建该基线之后的修正。请勿把在根目录手动编辑的内容当作下次构建的输入。

首次带校标构建会请求官网标识，文件哈希变化时停止。离线可用 --unbranded。主工程已嵌入标识与 HDRI，打开时不依赖网络。**未获得学校或其他权利人对标识、雕塑等的公开再分发授权**。发布前请另行确认权限。去除校标选项仅去除临江楼顶部组合标识。本项目为非官方校园复原。

## 目录

- scripts/campus.py 串联 Blender 提取、Shapely 裁剪、建模、渲染与复核。geometry.py 延续原 Mesh、Detail、Kit 构件，west.py 管理西苑特有结构，surfaces.py、foliage.py、finish.py 分管地面、植被与材质。
- data/raw、data/processed 存放原始资料和初期处理记录。data/campus 保留全校建筑 ID、道路及环境基线，data/registration 保存先期配准。data/details 与 data/west 保留证据、手工修正及历次判读。历史记录内的旧路径对应 e9b6aff。重建直接使用 campus/roads.json、west/links.json、west/corrections.json，校验对照 campus/buildings.json。
- assets/west 提供[悬铃木与路面贴图许可](assets/west/LICENSE.md)。assets 保留 [HDRI 许可](assets/HDRI-license.txt)。renders 保留十二张代表图。可用 python scripts/views.py --capture 通过 Playwright 和 Chrome 获取少量公开全景，生成本地 renders/local/review.html。截图、缓存、测试帧及历史备份不入库。python scripts/capture.py sector 可单独复查分区地图。
- 地理数据 © OpenStreetMap contributors，依据 [ODbL](https://www.openstreetmap.org/copyright) 使用。详见[历史来源](references/2025.md)和[原始资料说明](references/SOURCES.md)。
