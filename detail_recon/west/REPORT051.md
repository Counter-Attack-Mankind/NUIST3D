# V0.5.1-West · 西苑地面漫游候选版

[V0.5.1 原件](../local/052/v051.blend) · [西苑鸟瞰](renders/West.png) · [资料与限制](evidence.json) · [几何检查](data/validation.json)

从主工程 V0.4（82b40b0）读取完整校园。沿用 [PR #1](https://github.com/Counter-Attack-Mankind/NUIST3D/pull/1) 和 feature/ground-detail-reconstruction 的 9be89c7 基础模块、资料索引、分组审计和台阶、平台、坡面生成器。检查时该 PR 为草稿，未合并。西苑以外沿用原场景，所有增量在单独的候选文件中。回退直接打开仓库根目录的 NUIST.blend。关闭 W1–W5 集合只隐藏新增件，不能恢复改过门洞的楼体和门房。

## 地面图与建模依据

6 组对比均为 Blender 以相同相机参数分别渲染 V0.4 和候选版。相机高度 1.66 米，未复刻全景相机姿态。可点击全景链接另行核对。

|区域与建筑|模型对比|全景观察及处理|局部标高估算|
|---|---|---|---|
|W1 阅江楼|[前后](renders/YUE-pair.jpg)|[P204](https://map.nuist.edu.cn/qj/nxd304/index.html) 宽阶、分缝方柱、通往内院的门廊，在原建筑下部开洞|6 级至 0.940 m，内侧回落|
|W1 揽江楼|[前后](renders/LAN-pair.jpg)|[P460](https://map.nuist.edu.cn/qj/nxd298/index.html) 玻璃雨棚、拉杆与两翼分层绿化，[2025 年校方资料](https://webs.nuist.edu.cn/_s66/2025/1229/c5808a293862/page.psp) 支持南门存在|14 级至 2.170 m|
|W1 滨江楼|[前后](renders/BIN-pair.jpg)|[P203](https://map.nuist.edu.cn/qj/nxd295/index.html) 两侧高柱、顶格栅、退入门厅的横向连廊及铺地|9 级至 1.375 m|
|W1 临江楼|[前后](renders/LIN-pair.jpg)|[P228](https://map.nuist.edu.cn/qj/nxd254/index.html) 竖向分格、玻璃门、侧平台及栏杆|近路平接 0.070 m|
|W3 新食堂|[前后](renders/NEW-pair.jpg)|[P207](https://map.nuist.edu.cn/qj/nxd348/index.html) 高圆柱、条梁、圆形天窗及广场|平接 0.070 m|
|W3 老食堂|[前后](renders/OLD-pair.jpg)|[P206](https://map.nuist.edu.cn/qj/nxd315/index.html) 沿墙外梯、斜罩棚与转角门面|门前 0.070 m，外梯顶 4.054 m|

![揽江楼同机位对比](renders/LAN-pair.jpg)

- W2 [文园 6](renders/WY06.png) · [文园 15](renders/WY15.png)。21 栋沿原轮廓布置分层窗带、窗台、底层格栅，部分增加屋面端部构架。[文园全景](https://map.nuist.edu.cn/qj/nxd396/index.html) 和 [航拍](https://map.nuist.edu.cn/qj/DJI0333/index.html) 支持宿舍群形态。窗距、端墙细节和楼间支路按组估算。夜景门厅无法对应具体栋号，未逐栋虚构入口。
- W3 [学生生活服务楼](renders/SERVICE.png) 沿 [P209](https://map.nuist.edu.cn/qj/nxd352/index.html) 补充沿街分格，沿用原台阶、挑檐、路灯与路缘。未将食堂经营面积换算为占地面积。
- W4 [运动场](renders/SPORT-682188471.png) · [排球场](renders/SPORT-1245982405.png) · [网球场](renders/SPORT-1245982406.png) · [独立篮球场 1057165400](renders/SPORT-1057165400.png) · [文园园路](renders/GARDEN.png)。球门与网柱依 [运动场全景](https://map.nuist.edu.cn/qj/nxd307/index.html)、[校图](https://www.nuist.edu.cn/images/59461d9.jpg) 和旧版划线配准。器械数量、尺寸和固定状态仍待核。1316148870 保留原轮廓、绿地和用途待核属性，禁止篮球设施。
- W5 [香樟路候选段](renders/Xiangzhang.png) · [正气路](renders/Zhengqi.png) · [南门](renders/SOUTH.png) · [北门](renders/NORTH.png)。依据 [2025 到校指南](https://app.gaokaozhitongche.com/newsguide/h/rgL8Opkg)、[道路说明](https://webs.nuist.edu.cn/_s75/2021/0930/c3247a183217/page.psp) 及 [南门](https://map.nuist.edu.cn/qj/nxd290/index.html)、[北门](https://map.nuist.edu.cn/qj/nxd334/index.html) 全景。12 段增设侧铺装和路缘，在路口与入口让出空间。北门按道路轴线调整门房位置，南门补接路面。坡口为局部高差过渡估算，未验证无障碍规范。

## 数据、检查与局限

[102 项参数](data/features.json) 通过 sources 关联 [西苑证据](evidence.json) 和 [通用来源](../sources.json)，按 group 和 id 组织。沿用当地平面米制坐标，X 东 Y 北，heading_deg 从东逆时针量取，入口局部 +Y 朝内。[标高表](data/levels.json) 相对模型零面。全部新增项标记 estimated。目标期 2024–2025，未纳入已识别的 2026 工程。全景拍摄日期未明，不能证明每一构件的年代。单点旋转影像缺乏测量视差，未做摄影测量。底图与建筑基础数据 © OpenStreetMap contributors，沿用 [ODbL](https://www.openstreetmap.org/copyright)。校方影像仅作观察，不打包原图或贴图。

- [重新打开后的网格](data/mesh.json) 共 2,516 个场景对象、528,287 个网格面，压缩文件约 5.29 MB。140 个建筑 ID 保留。修改 6 栋入口相关网格、替换两座校门，并在候选中隐藏 [13 棵与铺地冲突的程序树](data/planting.json)。其余 2,344 个对象的几何、变换、集合、显示与材质名称及基础色指纹一致。增改网格未发现非流形边、相邻面绕向异常或面积小于 1e-8 平方米的面。
- 从保存后的 Blender 面片重建路面。34 段候选道路按平面间距小于 1 cm 形成一个连通分量，接点路面顶高最大差 3.77 cm。按 [2024](https://gh.nuist.edu.cn/2024/0319/c2331a239375/page.htm) 和 [2025](https://gh.nuist.edu.cn/2025/0314/c2331a283623/page.htm) 活动节点验证文园 10 北、食堂西侧、阅江楼、滨江楼所在道路之间存在通路。该结果只验证通路存在，未还原活动精确轨迹。
- 21 段楼侧铺地均接路。6 组入口通行面最大平面间隙小于 1 mm。路面与新增铺地、台阶、平台对其他楼体投影的相交面积逐项低于 0.015 平方米，排除平台自身嵌墙。三条采样线共 1,464 点，从预计脚面上方 1.94 m 向下投射，命中高度偏差均在 8.1 cm 内。模型接缝误差不代表现场测量精度。
- 测试范围限于上述网格与通行线。未逐个检查所有装饰实体自交、所有支路净空或地面高程，未验证宿舍单元门、实际台阶数量、坡度、北门横向偏移及楼层内部交通。标高以局部衔接为准，缺少全区实测地形。门厅后方仍有白模实体，不支持进入室内。

## 复现与回退

在仓库根目录运行，测试环境 Blender 5.3.1、Python 3.12、Shapely 2、Pillow。复现模型不需要网络或浏览器。

```powershell
python -B -m unittest discover -s detail_recon
python -B detail_recon/west/rebuild.py --blender E:/blender/blender.exe --release
```

脚本核对 V0.4 文件摘要，依次执行 audit、prepare、build、check、validate 和同机位渲染。省略 --release 时仅在 detail_recon/local/west 生成工作模型，仍刷新报告与图像。本版归档后，加上该参数通过检查会复制到 detail_recon/local/west/NUIST-West-051.blend，已有同名候选会按摘要备份至 local/west。原始 NUIST.blend 不写入。可选的 views.py 通过 Playwright 和本机 Chrome 复查指定公开视点，截图仅留本地。
