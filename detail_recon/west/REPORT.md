# V0.5.3-West · 西苑从北到南复核

[打开模型](NUIST-West.blend) · [西苑鸟瞰](renders/053/West.png) · [逐区清单](data/053/review.json) · [验收记录](data/053/qa.json) · [上一版](REPORT052.md)

在 V0.5.2 候选基础上只处理西苑。沿用 2024—2025 年目标状态和原局部米制坐标。V0.4 主文件未写入。人工修正记录和 28 个既有西苑建筑 ID 见逐区清单。按 [校方地图](https://map.nuist.edu.cn/) 的放大平面、三维图和全景逐区核对，参照 [上版配准](data/052/alignment.json)。全景时间不明，店名、楼名字体、构件尺寸及楼梯朝向均非实测。

## 从北向南

|区域|处理及核对依据|渲染与本机参考|
|---|---|---|
|北门、文园 17 北|补 [长望西街](https://map.nuist.edu.cn/qj/nxd340/index.html) 北排和西侧转角，按两层估建，区分入口、沿街橱窗、挑檐和招牌。北门侧栏接外墙|[北区](renders/053/North.png) · [街景](renders/053/CW.png) · [对照](../local/053/comparison/CW.jpg)|
|文园北组|复核 11—12、13—14、15—16、16—17 的连接及 18、20、21 栋外沿。按 [航拍](https://map.nuist.edu.cn/qj/DJI0333/index.html) 保留 11—12 折线屋面和两个独立 ID，改为落地入口|[11—12](renders/053/WY1112.png) · [北门](renders/053/GateN.png)|
|食堂与服务楼|依据 [厚真园](https://map.nuist.edu.cn/qj/nxd348/index.html)、[服务楼](https://map.nuist.edu.cn/qj/nxd352/index.html) 与平面图，保持西墙与入口位置，从东侧收回约 6.35 m，重铺纵向通道。[老食堂](https://map.nuist.edu.cn/qj/nxd315/index.html) 补南墙题字和上部招牌|[间距](renders/053/DiningPlan.png) · [通道](renders/053/Dining.png) · [新食堂](renders/053/NEW.png) · [老食堂](renders/053/OLD.png) · [平面对照](../local/053/comparison/DiningPlan.jpg)|
|文园南组|复核 1—2、19—3、3—4、5—6、6—7、8—9、9—10。按人工反馈与 [文园全景](https://map.nuist.edu.cn/qj/nxd396/index.html) 加落地墙体、台阶、平台和门檐，裁去墙边重复铺地|[3—4](renders/053/WY34.png) · [铺地](renders/053/WYPlan.png) · [平面对照](../local/053/comparison/WYPlan.jpg)|
|香樟路与球场|补 [西苑文创街区](https://map.nuist.edu.cn/qj/nxd388/index.html) 的箱式店面、侧翼、独立铺面、坐凳和花箱。保持球场轮廓。文园 1316148870 仍按非篮球场保留|[布局](renders/053/Court.png) · [街景](renders/053/CC.png) · [对照](../local/053/comparison/CC.jpg)|
|教学区与南门|[滨江楼](https://map.nuist.edu.cn/qj/nxd295/index.html) 加横向题字，[揽江楼](https://map.nuist.edu.cn/qj/nxd298/index.html) 加竖排楼名与入口学院字样。阅江楼门廊留用。临江楼北入口加楼名，南端补东侧回折、蓝色玻璃面、底部门厅、平台和两块屋顶绿化|[滨江楼](renders/053/BIN.png) · [揽江楼](renders/053/LAN.png) · [临江楼](renders/053/LIN.png) · [南端](renders/053/SouthD.png) · [近景](renders/053/SouthFront.png) · [对照](../local/053/comparison/SouthD.jpg)|
|校园外缘|沿北、西、南的西苑对外边界设置约 1,516 m 墙基、分段立柱与金属栏杆。西侧弯道沿既有路外缘绕开行车面。留出南北门，湖岸与通往中苑一侧不设隔断|[外墙](renders/053/Wall.png) · [南门](renders/053/GateS.png) · [北门](renders/053/GateN.png)|

[信息科技大楼工程资料](https://xxgk.nuist.edu.cn/_upload/article/files/53/3a/92fb0a114edbb998d34c60630597/287037cd-efd0-4230-a6d8-deabcbf83e52.pdf) 支持主楼 19 层、裙楼 6 层。南端细节依据地图推定，未将工程报告用作局部尺寸来源。14 组 [字牌](data/053/signs.json) 使用本机 Noto Sans SC 转为独立几何，不打包字体文件。商户名按画面判读，无法确认某日营业情况。未辨认的商铺招牌留空。

## 修复结果和限制

- 上版仅检查数据库轮廓，未覆盖窗台、外墙分格等凸出件。本版从保存后网格提取近地面片，检查选取最低点不高于 2.35 m 的面片投影。WY-WALK 与所检构件重叠由 21.37 m² 降至 0，文园 20 栋处另裁去旧路侵入的 1.89 m²，保留道路中心线和 ID。侧铺装与路缘合计投影交叠为 0。新食堂和服务楼近地模型最短间距从 3.59 m 增至 9.94 m，现场净宽仍待测绘。
- 11 处连接都增加了落地段与外部台阶。步级和平台在三条采样线上共测 153 点，原 6 处主入口另测 1,464 点。WY19-3 与 R682188165_0 横交，两端落地，中部保留道路净空，实际穿越方式待核。2 或 3 级踏步、下层开窗和门洞位置是建模估算。未重建室内楼梯间。其余无完整证据的宿舍单元门和附房不作统一复制。
- 34 条道路和步行铺地按 5 mm 缓冲检查组成一个连通分量。可见树干和新通道、墙体的距离检查通过。未穷举每个装饰件的三维碰撞，也未核实围墙全部次门、立柱间距或各商铺营业年代。不能将平面连通等同于全程无障碍。
- 模型约 8.57 MB，3,786 对象，按实例展开 863,728 面。140 个原建筑 ID 保留。3,663 个原对象指纹一致，变更对象见 [清单](data/053/changes.json)。非文字增改网格检查未发现异常边或退化面，独立字牌另按网格生成和渲染核查。

## 复现和回退

在仓库根目录运行，环境沿用 Blender 5.3.1、Python 3.12、Shapely 2.2、NumPy 和 Pillow，另使用 Windows 本机 C:/Windows/Fonts/NotoSansSC-VF.ttf。

```powershell
python -B detail_recon/west/rebuild053.py --blender E:/blender/blender.exe --release
python -B detail_recon/west/compare053.py
```

第一条从 [V0.5.2 原件](../local/053/v052.blend) 加载，缺少本地缓存时调用上一版生成器从 Git 基线恢复。省略 --release 只构建本地工作文件并刷新报告、渲染。验证通过后才更新候选文件。第二条按已有截图生成 14 张本机对照图，校方原图和拼图不入库，视角为近似匹配。回退可直接打开备份，原文件 SHA256 为 4f0b2b5d5b9cc85bac577afc53f34144e563802c5cc1e8554b60dc4194bac306。基础地理数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，沿用 ODbL。
