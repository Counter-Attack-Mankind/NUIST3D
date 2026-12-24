# NUIST3D V0.4 · 南京信息工程大学南京本部

**V0.5.1-West 独立候选版**　[Blender 文件](detail_recon/west/NUIST-West.blend) · [西苑鸟瞰](detail_recon/west/renders/West.png) · [六组前后对比、地面视图、验证与复现](detail_recon/west/REPORT.md)。只调整西苑，新增构件尺寸均为估算。根目录仍保留 V0.4。

在 Blender 中打开 [NUIST.blend](NUIST.blend)。本版保留 2025 年末校园白模的 140 个建筑主对象，在三苑增加局部细节。单位为米，X 向东、Y 向北。模型可离线使用，外观、设施年代和尺寸仍有待核项。

![图书馆南广场](v04/renders/Library.png)

[方鼎特写](v04/renders/Ding.png) · [文园场地](v04/renders/Wenyuan.png) · [服务楼](v04/renders/Service.png) · [气象楼](v04/renders/Meteorology.png) · [文德楼](v04/renders/Wende.png) · [涂长望雕像](v04/renders/Tu.png) · [音乐台](v04/renders/Lake.png) · [聚贤桥](v04/renders/Juxian.png) · [群英河](v04/renders/River.png) · [全校](v04/renders/Overview.png)

## 编辑与资料

在 Blender 大纲中搜索 **04 ·**。道路及步行、雕塑与景观、公共设施、建筑附件、场地和桥岸可独立显示。按 detail_id 定位对象，例如 LIB-SOUTH 为鼎，1316148870 为原场地轮廓。25 个细节对象按构件组组织，包含多个可编辑网格部分。

- [现场修正](v04/manual.json)单独保存。V0.4 覆盖西苑场地的篮球用途和图书馆南广场的旗杆，历史快照维持原样。
- [细节数据库](v04/details.json) · [验证与来源](v04/REPORT.md) · [网格统计](v04/quality.json) · [接地检查](v04/contacts.json)
- [原建筑数据库](v03/data/buildings.json) · [道路](v03/data/roads.json) · [官方工程资料](data/raw/engineering.csv) · [V0.3 说明](README-v03.md) · [V0.2 说明](README-v02.md)

## 复建

Windows 环境采用 Blender 5.3.1 和系统 Python 3.12。默认从 V0.3 数据与脚本生成临时底版，再应用 V0.4 模块。普通复建更新细节数据、报告统计和渲染，候选工程写入 v04/local/candidate.blend。以下命令在仓库根目录运行。

```powershell
python -m pip install "shapely>=2.1,<3"
python -B v04/rebuild.py
```

使用 --blender 指定 Blender 路径，默认 E:\blender\blender.exe。使用 --base 指向独立的 V0.3 文件可保留原版局部编辑。加 --publish 会在验证通过、确认主文件未变并校验备份后替换 NUIST.blend。V0.3 的旧复建命令只用于回溯，运行旧版 --publish 会退回旧场景。

```powershell
python -B v04/rebuild.py --base local-backup/pre04/NUIST.blend --publish
```

单独复验主工程并重新渲染可执行以下命令。

```powershell
E:\blender\blender.exe -b NUIST.blend --python-exit-code 1 -P v04/verify.py
python -B v04/contacts.py
```

## 回退与许可

本机旧文件在 local-backup/pre04/NUIST.blend。另可使用 `git worktree add --detach ..\NUIST3D-v03 8c13d44` 在独立目录查看原版。网页截图和视频抽帧仅作本地判读，未嵌入工程。全部新增几何由脚本独立生成。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，OSM 数据及其衍生数据库按 ODbL 1.0 提供。Contains modified Copernicus Sentinel data (2025).
