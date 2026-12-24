# NUIST3D V0.5.2-West · 西苑实景对齐与景观

[V0.5.2 归档原件](../local/053/v052.blend) · [西苑全景](renders/052/Campus.png) · [北向鸟瞰](renders/052/West.png) · [检查结果](data/052/qa.json) · [上一版记录](REPORT051.md)

以 2024—2025 年为目标，直接加载 db9f590 的 V0.5.1-West，沿用原坐标及建筑轮廓。新增集合以 052 开头，分别管理 W2 连廊与屋顶、W3 厚贤园外梯、W5 铺装、T 乔木和 G 绿化。打开文件时视口对准文园。中苑、东苑未做改动。根目录 NUIST.blend 仍为 V0.4。

![文园宿舍群](renders/052/Dorm.png)

## 参考与对比

在 [官方地图](https://map.nuist.edu.cn/maps/index.html) 的平面和三维视图分别放大至继续滚轮不再增加图面细节，检查了楼体轮廓、路口、园路、树冠和标签。用 Playwright 访问六个官方全景，调整角度或视场，并复查了航拍中 11—12 栋的平顶。未使用未授权模型或贴图。公开图层及全景缺少可靠拍摄日期，保留 [同期来源和排除项](evidence.json)，未将已知 2026 改建纳入模型。

以下右列为本机文件，存于忽略目录 detail_recon/local/052/comparison，不随仓库分发。参考图与模型采用相近方向，未标定相机。文园夜景仅定位到宿舍群，无法确定具体巷道。

|核对区域|独立渲染|本机官方参考与模型并排图|
|---|---|---|
|西苑整体|[斜视](renders/052/Campus.png) · [北向](renders/052/West.png)|[斜视](../local/052/comparison/Campus.jpg) · [北向](../local/052/comparison/West.jpg)|
|文园组团|[斜视](renders/052/Dorm.png) · [平面](renders/052/North.png)|[三维地图](../local/052/comparison/Dorm.jpg) · [高清平面](../local/052/comparison/North.jpg)|
|11—12 栋|[屋面](renders/052/Link.png) · [门廊](renders/052/Passage.png)|[航拍局部](../local/052/comparison/Link.jpg)|
|宿舍通道、绿地|[楼间](renders/052/Alley.png) · [园路](renders/052/Garden.png)|[楼间](../local/052/comparison/Alley.jpg) · [园路](../local/052/comparison/Garden.jpg)|
|老食堂|[转角](renders/052/Old.png) · [外梯](renders/052/Stairs.png)|[转角](../local/052/comparison/Old.jpg) · [斜棚](../local/052/comparison/Stairs.jpg)|
|新食堂与服务楼|[厚真园](renders/052/New.png) · [门面](renders/052/Service.png)|[厚真园](../local/052/comparison/New.jpg) · [服务楼](../local/052/comparison/Service.jpg)|
|正气路、运动场|[主路](renders/052/Avenue.png) · [场边](renders/052/Sport.png)|[主路](../local/052/comparison/Avenue.jpg) · [运动场](../local/052/comparison/Sport.jpg)|

## 逐区复核

- **W1**　沿用临江楼、揽江楼、滨江楼、阅江楼入口。按图补充揽江楼北横道、滨江楼引道和教学区路口，调整周边树列与绿化。建筑高度未获新测量依据。未将校图中临江楼西南侧的矩形绿地推断为新增运动场。
- **W2**　替换原来的 21 条 COURT 楼侧铺地。结合 [文园实景](https://map.nuist.edu.cn/qj/nxd396/index.html) 与高清平面图，描出楼间横路、纵巷、端部入口小径、花池间短路和转角。南组包括 1/2、3/4/19、5—7、8—10，北组包括 11/12、13/14、15/16、17、18、20/21。按原坡面加入不同色调的屋面薄层。道路采用 75 条描线和 4 块铺装轮廓，裁去楼体、柱脚、场地和已有路面后合并为 33 块，部分小段被裁掉。未对每个宿舍门扇作定位承诺。
- **W2 连接**　[人工记录](data/052/manual.json) 确认 11、12 栋存在连接。[航拍](https://map.nuist.edu.cn/qj/DJI0333/index.html) 可辨认折线平顶、侧边玻璃挑檐和相邻绿地。WY11-12 独立连接 W862959384 与 W862959383。按上下两层组合估建，上部连廊、下部局部开敞，侧边设置玻璃门面。其余 10 处按平面和斜视图还原 1—2、19—3、3—4、5—6、6—7、8—9、9—10、13—14、15—16、16—17 的连接轮廓。图上不能确认全部下部空间是否封闭，暂保留通行。未将 20、21 栋之间的环形铺地推断成有盖连廊。
- **W3**　[厚贤园](https://map.nuist.edu.cn/qj/nxd315/index.html) 可见开放钢架、长斜棚、分片面板、侧缘垂绿和楼层转接。撤下旧实体梯和罩棚，重做 OLD-EXT、OLD-COVER、平台回接、南侧窗带和转角。按第三层接入估建 48 级，顶平台标高 8.182 m。原楼体四层估值保留，未确认实际楼层数及门洞位置。[厚真园](https://map.nuist.edu.cn/qj/nxd348/index.html) 与 [学生生活服务楼](https://map.nuist.edu.cn/qj/nxd352/index.html) 保留已有入口构件，补周边通道及绿化。
- **W4**　复核 [运动场](https://map.nuist.edu.cn/qj/nxd307/index.html)、篮球、排球和网球区域，调整场外支路、林带。未改变既有划线。文园北场 1316148870 继续保留原轮廓、附房、园路与非篮球标记，只补航拍可见位置的树丛。正式用途待核。
- **W5**　复核香樟路、正气路、南北门和围墙周边。保留前版门房与路轴，在交叉口裁开路缘，新增 9 处过街标线。标线位置、道路名称分段和实际路宽待核。西侧、运动区和教学区植被按地图树冠分布与道路排列估建。

## 配准与景观数据

[配准参数](data/052/alignment.json) 使用正视平面截图上的建筑中心与角点，分南北做仿射拟合。北组 26 点均方根误差 3.69 m，南组 23 点 2.97 m。运动区和教学区植被用另两组平面控制点，拟合误差约 7.20 m 和 3.79 m。误差来自参与拟合的点，未用独立测量点验证。斜视图只用来判读遮挡、轮廓转折与层次。全部新增构件的位置、绝对高程、尺寸和通行方式均按估算管理。

[道路](data/052/roads.json) · [连接与外梯](data/052/links.json) · [植被](data/052/vegetation.json) · [草地](data/052/lawns.json) · [图面采样](data/052/crowns.json) · [隐藏的原程序树](data/052/retired.json)

基于地图绿色区域的局部纹理和覆盖率筛选候选位置，再用建筑、连廊、路缘和运动场排除冲突。1,142 株乔木中 812 株来自图面采样，323 株沿道路生成，7 株按航拍绿地估读。树种、数量、冠幅和树高均为示意。6 种共享网格采用分枝、多簇树冠和颜色变化，另有 67 片草坪与绿篱。隐藏 565 个旧版西苑程序树对象，包含先前已隐藏的冲突树。保留人工景观。

## 验证与复现

交付文件重新打开后共 3,726 个对象、781,392 个面，压缩约 6.80 MB。面数按实例展开计。140 个建筑 ID 保留，1,885 个未编辑对象的几何、变换、集合、材质名称和基础色等指纹一致。检查未发现新增网格非流形边、异常绕向及退化面。未测试笔记本实时帧率。

- 保存后提取路面和步行面，扣除支撑后 34 条既有道路与新增铺装形成一个平面连通分量。21 栋宿舍轮廓到网络的最短距离均小于 0.46 m。新增铺装与楼体或连廊支脚投影交叠为零。连通性不代表轮椅可达或所有门洞可进入。
- 11 座连接体均与两端楼体相交，连廊轴线下方共 210 个射线样点，样点净空最小 3.298 m。11—12 栋侧雨棚下方局部模型净空约 2.97 m。6 处主要入口 1,464 点及老食堂外梯平台 156 点通过。树干与预留通行面、树冠包络与楼体及连廊的平面筛查均无冲突。未穷举所有装饰构件间的三维自交。
- 本地保留 [V0.5.1 原始文件](../local/052/v051.blend)，另可从 Git 提交 db9f590 取回。原件 SHA256 为 7ef2ca2c4bb9db57eee874bf82eb1bb121ed3a6107e882fe7cd1959f851df69e。只关闭新集合不会恢复旧铺装和外梯。

仓库根目录执行以下命令。使用 Blender 5.3.1、Python 3.12、NumPy、Pillow、Shapely 2.2 和支持约束三角剖分的 GEOS。

```powershell
python -B -m unittest discover -s detail_recon
python -B detail_recon/west/rebuild052.py --blender E:/blender/blender.exe --release
```

脚本从本地缓存或 Git 恢复并核对 V0.5.1 原件。默认离线使用已保存的图面采样，省略 --release 时只生成工作模型和检查输出。带 --release 时通过后才更新西苑候选，已有其他版本会按摘要保存在本机。旧入口 rebuild.py 仅写入 local/west。

如需复查参考图，使用 Playwright 与 Chrome 运行 `python detail_recon/west/capture052.py sector link plan map pano`，然后运行 `python detail_recon/west/compare052.py`。复查截图位置和缩放与控制点一致后，才可用 `python detail_recon/west/green052.py --extract` 重新提取树冠候选。校图界面可能变化。模型基础地理数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，沿用 ODbL。
