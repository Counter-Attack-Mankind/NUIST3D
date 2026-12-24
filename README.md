# 南京信息工程大学南京本部 · NUIST3D V0.2

场景时间为北京时间 2025 年 12 月 31 日结束时。打开 [NUIST.blend](NUIST.blend) 即可查看，白模无需外部素材。以米为单位，X 向东、Y 向北，地形简化为平面。本版用于空间研究，楼高、门位和通行条件仍需实测。

![校园鸟瞰](renders/Overview.png)

[西苑](renders/West.png) · [中苑](renders/Central.png) · [东苑](renders/East.png) · [临江楼](renders/WestField.png) · [图书馆](renders/Library.png) · [文德楼](renders/EastWalk.png) · [地下通道](renders/Tunnel.png)

## 数据入口

| 内容 | 文件 |
|---|---|
| 可导入 GIS 的 371 个要素，经度、纬度 | [campus2025.geojson](data/processed/campus2025.geojson) |
| 逐栋记录、局部坐标及字段可信度 | [buildings.json](data/processed/buildings.json) |
| 道路、边界、场地、出入口、桥梁索引 | [道路](data/processed/roads.json) · [环境](data/processed/environment.json) · [索引](data/processed/features.json) |
| 工程项目及日期 | [工程汇总 CSV](data/raw/engineering.csv) · [结构化记录](data/processed/engineering.json) |
| 旧版全部 126 项与新版空间对应 | [尺寸差异](data/processed/differences.csv) · [遗漏与疑点](data/processed/omissions.csv) · [交叠明细](data/processed/conflicts.csv) |
| 交叉检查 | [地图与白模](renders/Overlay.png) · [卫星影像与白模](renders/Satellite.png) · [配准](data/processed/registration.json) |
| 来源、获取故障、建模判断 | [2025 证据记录](references/2025.md) · [历史快照](data/raw/osm2025.json) |
| 验证 | [统计](data/processed/summary.json) · [平面检查](data/processed/audit.json) · [道路网格](data/processed/mesh_audit.json) · [Blender 重开结果](renders/stats.json) |

## 读图和局限

- 142 个建筑对象中，110 个保留历史 OSM 外环，32 个依据校图、航片及组团形态估计。127 项有名称或组团名，共 109 种名称。92 个 OSM 建筑面本身带名称。其余身份包含候选。同一组团名称不能确认楼号。
- 仅沁园 41 栋的 20.85 m 有对应的工程高度证据。楼层数来自工程 3 项、OSM 12 项、校图或人工判读 61 项、类型估算 66 项。信息科技大楼按 19 层主楼和 6 层裙楼分体，77 m 和 24 m 均为建模估值。
- 局部数据库的 footprint_m2 为外环减去估计内院的投影面积。工程记录分别存 total_m2、above_m2、below_m2、unspecified_area_m2。缺值留空，组团数据不分摊。completion 仅收有建成或竣工依据的日期，使用和交付事件另见 official。字段可信度与建筑身份对应可信度应一起阅读。
- 旧 ID 只用于对照。尺寸按最小旋转包围矩形，差值为新版减旧版。匹配依平面交并比排序，超过 0.01 才列候选，低于 0.25 标为低重合。87 条普通空间候选、16 条低重合、6 条多对一、17 条无相交候选。空间对应不代表名称相同。
- 33 处估计路宽接触、8 处轴线穿过补绘建筑、1 处建筑交叠。后者涉及双创街区 4 号楼候选和医务室，交叠约 136 ㎡。保留了来源位置。平面检查另计运动场包含关系及接触，网格检查按路面四边形计数，不能相加。道路带宽相交检查给出 4 组，不能据此推断实际可通行性。
- 复验使用 data/raw/review.json 对照已列出的冲突及连接分组，变化会停止构建。通过仅表示与该记录相符。更新几何时先审阅新旧 audit.json 和 mesh_audit.json 的差异，分别核实后再更新 plan 和 surface。网格检查另行验证实体闭合、正体积、唯一 ID、底面顶点、最大高度及通道断面。

## 本地复建

使用 Python 3.12 和 Blender 5.3.1 验证。准备脚本运行在系统 Python，建模和渲染使用 Blender 内置 Python。下列命令会覆盖生成物和主场景，手工场景请先另存。已有原始数据可离线复建，制图使用 Windows 微软雅黑。

```powershell
Set-Location E:\NUIST3D
python -m pip install "shapely>=2.1,<3" pillow pyproj numpy
python -B scripts/prepare.py
python -B scripts/export_geo.py
python -B scripts/overlay.py
python -B scripts/audit.py
$bl = 'E:\blender\blender.exe'
& $bl -b --factory-startup --python-exit-code 1 -P scripts/build_campus.py
& $bl -b NUIST.blend --python-exit-code 1 -P scripts/render.py
```

可选的联网复取命令为 `python scripts/historical.py` 和 `python scripts/sentinel.py`。前者优先使用临时目录 nuist02 中对应范围的历史响应，后者仅取指定场景的两个压缩块。旧版 blocks.txt、模板和网格只为生成差异表保留。Install_and_Open.cmd 仍可在 Windows 重开、复验并输出到 renders/windows。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，OSM 数据及其衍生数据库按 ODbL 1.0 提供。Contains modified Copernicus Sentinel data (2025). 校方资料仅作核对，未附原图，公开再利用前请核实相关许可。
