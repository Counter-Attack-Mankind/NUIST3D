# 第六阶段 · 西苑北门、文园与三级 LOD

2026-12-26，起点 main / f89dcce，磁盘工作区为准。本机 14 机位审核（原工程本机资料） · [证据与定位](../reconstruction/west/README.md) · [材质库](../../assets/materials/nuist/README.md) · [资源登记](../../assets/third_party/README.md) · [原始测试数值](../reconstruction/west/performance.json) · [资产审查](../verification-current.json)

## 交付与检查点

- [x] 回读 local-backup/stage6-0e306bc5.blend，SHA-256 为 0e306bc585c41b5d2d4bc0a252692c30e44df1b56c8ca36b037a46bcab3b3221。原 GLB 实测 193426372 字节。本轮未连接 Blender MCP，采用后台 Blender 5.3.1。
- [x] 补入 6 张本地实景，保留既有审核与来源摘要。审核页可对照旧版和新版，附历史实景、来源、级别和待核事项。文字记录存在当前浏览器，可导出 JSON。校园照片均未进入版本库。
- [x] 插入两幅万家坝路真实网格，修整北门路缘、步道、检查井盖和入口衔接，修正 CW-N、CW-G、WY16-17 门厅及 17 幢北墙，保留旧南立面与屋顶。10 个商铺内树干停用。主文件标记 west6-v1，旧网格有假用户保留，恢复完整基线优先使用备份。
- [x] 材质库 27 项，当前 GLB 使用 16 项。新图形使用显式米制 UV。带 Base Color 贴图缺 UV 的图元 10 → 0。原 Blender 场景 Cycles、独立 Three 原始 GLB 和游戏同位核查入口及食街。Cycles 阴影更深，门窗分格、贴图分缝与招牌可辨。玻璃偏深、反射和室内层次仍待改善。Blender 导出有多图合并选用首个采样器的提示，已检查新增贴图 ORM 与法线引用。
- [x] 当前 NUIST.blend 为 72336589 字节，SHA-256 为 91e09d657f195acfa2256468c565b743b96a0069814e45875b2e8af0464d5c98。5993 个可见对象、1013 个独立网格、17658562 个展开三角形，碰撞索引 1132 项。原 data/verification.json 保持不变。
- [ ] 北门外与文园的同期竣工标高、完整排水与无障碍断面，17 幢、转角商铺、停车和树列的独立照片尚缺。首批通过了工程检查，尚待实景审核。未扩建食堂、运动场、临江楼。

## 运行时

使用原 GLB 和 BVH 建好 World 后再制作显示实例。共享源几何，保留原网格给碰撞、地表查询和降落。枝干用 Three r188 自带 Meshoptimizer 简化，叶片按连通片抽样并有限扩展，保留原图集及季节。模型以视点到分组包围盒距离、对象高度、垂直视场角和画质估算投影尺度。标准基准为 35/120 m，退出阈值多 10%。局部树冠按批切换，存在同步跳变可能。W6.F 仅近景，W6.M 到中景，主体、玻璃及大轮廓保留。重复立面远距省略细分缝等构件。极远小构件结合雾距限显。未制作三份整校模型，也未启用分区流式下载。

静态第一人称缓存日照阴影，移动超过约 3 m、LOD 改变、切换画质或第三人称时刷新。镜面按视点和方向变化更新，保留约 95 ms 最小刷新间隔。低档关阴影和动态反射，像素比上限 0.72，LOD 倍率 0.68。标准沿用 2048 阴影、曝光 0.83、环境强度 0.035，normalBias 0.072。高清用 3072 阴影、normalBias 0.045、倍率 1.42。三档都保留相同的物理机身与速度限制。

## 实机对比

RTX 5060 Laptop，Chrome ANGLE D3D11，1920 × 1080，标准画质，绿叶。初轮短测平台约 47、万家坝路约 57 FPS。下表统一采用补齐拟合机位后的完整 baseline 与 final 两轮，每点预热 1.1 秒，采样 120 个 rAF 间隔。调用和三角形为最后一次主渲染统计，含当帧阴影，单独的反射另计。堆为 performance.memory 的瞬时 MB，受 GC 影响。

|机位与离地 m|平均帧时 ms 前 → 后|FPS|P95 ms|调用|三角形|JS 堆 MB|
|---|---|---|---|---|---|---|
|文园街道 1.70|5.56 → 5.56|180 → 180|5.6 → 5.7|432 → 149|1121026 → 371383|461 → 512|
|群英河平台 3.83|16.30 → 8.98|61 → 111|27.8 → 11.2|4106 → 2574|17162922 → 5091007|280 → 525|
|万家坝路 15.18|13.80 → 9.26|72 → 108|16.7 → 11.2|4039 → 2736|17561101 → 4158756|272 → 521|
|西苑俯视 85.18|8.06 → 7.08|124 → 141|11.2 → 11.2|1750 → 1596|5107554 → 1632393|259 → 519|

- 从页面导航到开始按钮可用 2099 → 2241 ms。GLB 193426372 → 202287840 字节，内部图像 48 → 78 张，占 16145424 → 21495670 字节。nvidia-smi 全机已用 2964 → 3078 MiB，含桌面与其他进程。没有单独统计游戏显存。JS 堆上升，需后续检测长时 GC 后的常驻占用。
- 分组 60 / 120 / 200 m 的街道 FPS 为 180 / 180 / 180，平台 87 / 111 / 126，道路 84 / 108 / 110，俯视 128 / 141 / 162。200 m 对部分静止机位更快，但平台三角形增至 5872880，粗分组也放大整批切换范围。默认保留 120 m，允许复测。
- 群英河原静态每帧主画面约 3854 次调用，另有 252 次阴影、平均约 642 次反射。新静止机位缓存后额外调用为零。另测平台平移 60 帧，主画面约 2514 次 / 502 万三角，阴影 8 次 / 6.9 万，倒影 251 次 / 50 万。万家坝路同法约 2879 次 / 426 万，短窗口未触发阴影或倒影刷新。该统计与计时分开。平台和道路原地转向各 180 帧，分别 95.6、99.7 FPS，P95 为 16.7、11.2 ms。
- 实时北门往返 409.79 m，8 段共 5041 帧，平均 6.94 ms / 144 FPS，P95 为 11.2 ms，4 帧超过 33.4 ms，139 次批次切级。最小离地 1.70 m，各段无碰撞。整校稳定 60 FPS 仍未经长时间验证。
- 单独的 60 Hz 物理往返共 2084 步。北门、万家坝两处、文园道路和入口平台五处自动降落通过。接缝抽样 101 次。门前标高依次为 0.062、0.207、0.352、0.497 m。以上均为模型读数。

## 复现与回归

从根目录操作。仅在需要从此阶段之前的精确备份重现时运行下列增量流程。脚本锁定输入散列，只在 .work/six 写候选。现有主文件已包含增量，不重复应用。

```powershell
python -X utf8 scripts/photo_alignment/west.py
python -X utf8 scripts/review_sources.py
python scripts/material_bake/nuist.py
E:/blender/blender.exe -b local-backup/stage6-0e306bc5.blend --python-exit-code 1 -P scripts/road_profile/extract.py
python scripts/road_profile/west.py
E:/blender/blender.exe -b local-backup/stage6-0e306bc5.blend --python-exit-code 1 -P scripts/west6.py
```

主文件执行 STAGE4.md 导出、构建、audit_current 与 check_scene 后重新读取审查。可见网格无非法面及零面积面，文达、文畅净空检查最低 4.359、3.835 m。构建有约 824 kB 的 JS 分块提示。原 41 条路线全通过，覆盖既有 15 条。基础控制、调试、东苑 16 机位、西苑 7 机位、地图与传送、48 km/h 合成限速、自动降落和下潜、春秋预览、101 项审核页、新增 14 处滑动对照均通过。独立 LOD 检查悬铃木叶片 2890 → 1676 → 560 三角，门框及拉手逐级退出，碰撞保持一致。生产预览验证高清、附加机位与开发对象隔离。

```powershell
Set-Location web
pnpm.cmd run export
pnpm.cmd run build
node passages.mjs
node test.mjs
node east-test.mjs
node navigation-test.mjs
node review-test.mjs
node compare.mjs six
node compare.mjs six-autumn --flora --autumn
node compare.mjs six-spring --flora --spring
node west-test.mjs
node west-motion.mjs
node west-lod-test.mjs
node west-viewer.mjs
node west-build-test.mjs
node west-bench.mjs final
node west-bench.mjs final60 cell=60
node west-bench.mjs final200 cell=200
Set-Location ..
E:/blender/blender.exe -b NUIST.blend --python-exit-code 1 -P scripts/audit_current.py -P scripts/check_scene.py
E:/blender/blender.exe -b NUIST.blend --python-exit-code 1 -P scripts/photo_alignment/render_west.py
python -X utf8 scripts/photo_alignment/review.py
Set-Location web
node west-review-test.mjs
```

改前截图使用原资产与原代码采集，保存在 .work/six/baseline。保留目录后才能重生对照。照片识别用本机 .work/six/packages 的 OpenCV，审核与游戏不依赖它。详见 web 使用说明（原工程本机资料）。正式推送、部署和域名均未操作。

## 后续

1. 先补齐北门外侧、17 幢正反向、入口侧视及商铺转角的同期连续实景，再确定天际线、店数、灯、树池、停车与排水。扩展顺序为文园其他宿舍、食堂、运动场、临江楼。
2. 中苑从图书馆南广场和通道试用相机匹配、材质配方、共享构件 LOD。保持各建筑自身窗格与层高，另建证据表。
3. 东苑先验证群英河的移动倒影和柳梢开销，再复查气象楼、文德楼入口断面。沿用历史高差直到取得统一竖向基准。
