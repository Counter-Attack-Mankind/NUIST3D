# NUIST3D V0.3 · 南京信息工程大学南京本部

打开 [NUIST.blend](NUIST.blend) 查看 2025 年 12 月 31 日的校园白模复原。Blender 工程使用米制局部坐标，X 向东、Y 向北。可离线打开，无外链模型或贴图。复原含估算和待核项，不适用于测量、施工或通行判断。

![全校园鸟瞰](v03/renders/Overview.png)

[西苑](v03/renders/West.png) · [中苑](v03/renders/Central.png) · [东苑](v03/renders/East.png) · [图书馆](v03/renders/Library.png) · [东苑步行视角](v03/renders/EastWalk.png) · [临江楼](v03/renders/WestField.png) · [地下通道](v03/renders/Tunnel.png)

## 这版校正了什么

复核 V0.2 的 142 条记录，115 条保留参考外环，22 条重读或拆分，5 条保留档案暂不生成，另增 3 条。场景有 140 个建筑主对象、9 处门区。134 个单元关联官网标签，包含别名、组团和候选关系。仅沁园 41 栋的楼高有高可信工程值。详见[验证报告及资料说明](v03/REPORT.md)。

| 查阅目的 | 文件 |
|---|---|
| 建筑轮廓、内环、经纬度、楼层、高度、工程面积、可信度 | [建筑数据库](v03/data/buildings.json) · [工程资料原表](data/raw/engineering.csv) |
| 官网 ID、旧名称、估读位移及遗漏 | [匹配表](v03/data/match.csv) · [复核清单](v03/data/review.csv) |
| 几何变化 | [相对 V0.2](v03/data/differences.csv) · [模型接地与参考轮廓](v03/data/built.csv) |
| 道路和环境 | [道路轴线及路面](v03/data/roads.json) · [场地水系和出入口](v03/data/environment.json) · [路宽检查](v03/data/road_contacts.csv) |
| Blender 重开与验证 | [场景统计](v03/data/mesh.json) · [地面相交](v03/data/contacts.json) · [配准与连通](v03/data/quality.json) |
| 重点对象对比 | [四向图目录](v03/renders/changes/) · [气象楼](v03/renders/changes/W478390591.png) · [文德楼](v03/renders/changes/W478391045.png) · [图书馆](v03/renders/changes/W862952701.png) · [临江楼](v03/renders/changes/W1245445293.png) |

官网参考只留本机。采集工作区内可打开 [二维叠加](v03/local/PlanOverlay.png)、[东苑](v03/local/CompareEast.png)、[中苑](v03/local/CompareCentral.png)、[西苑](v03/local/CompareWest.png) 和 v03/local/Reference-建筑ID.png。公开仓库不附这些含校方底图的文件。模型侧的相同方向渲染另存为 v03/renders/Map*.png。

## 离线复建与复验

在 Windows、Python 3.12、Blender 5.3.1 上验证。保留 data/processed、pilot/solids.json 和 v03/links.csv 即可使用现有输入，完整工程无需重新抓取地图。Blender 使用自带 Python。系统 Python 安装依赖后，在项目根目录运行以下命令。

```powershell
python -m pip install "shapely>=2.1,<3" numpy pillow
python -B v03/rebuild.py
```

默认调用 E:\blender\blender.exe，可用 --blender 指定其他路径。命令更新 v03/data 和 v03/renders，在 v03/candidate.blend 生成独立候选，重开渲染并复查实际网格。加 --publish 会在检查通过后按文件哈希备份原主文件，再更新根目录工程。若只复验已交付文件，运行以下命令。

```powershell
E:\blender\blender.exe -b NUIST.blend --python-exit-code 1 -P v03/render.py
python -B v03/ground.py
```

生成对照页另需 Chrome 和 Python playwright 包。使用已有截图时全程离线。下列命令中的基线路径可替换为任意独立的 V0.2 原版文件。

```powershell
python -m pip install playwright
E:\blender\blender.exe -b NUIST.blend --python-exit-code 1 -P v03/render.py -- plates local-backup/pre03/tracked/NUIST.blend
python -B v03/compare.py
```

v03/capture.py、views.py 是可选的联网参考采集脚本。网页视口或制图版本变化后应重新核定配准点。link.py 使用当次本机标签重新生成 links.csv，会改动关联输入。历史资料与前期验证见 [V0.2 数据说明](references/2025.md) 和 [官网技术分析](pilot/REPORT.md)。

## 回退

本机 local-backup/pre03/NUIST.blend 是修改前的工作区文件，local-backup/pre03/tracked/NUIST.blend 是 Git 中的 V0.2。两者均已校验。关闭 Blender，保存好当前版本后可将所选文件复制为根目录 NUIST.blend。也可在新目录检出历史提交，连同当时的脚本一起使用。

```powershell
git worktree add --detach ..\NUIST3D-v02 69331ab
```

[旧版 README](README-v02.md) 仅供追溯。当前 scripts/build_campus.py 保留旧建模入口，另存为 NUIST-v02.blend。新版本请使用 v03/rebuild.py。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，OSM 数据及其衍生数据库按 ODbL 1.0 提供。Contains modified Copernicus Sentinel data (2025). 校方素材的公开复用权限未确认。
