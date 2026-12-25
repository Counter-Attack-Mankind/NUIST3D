# 第四阶段 · 图书馆南广场和校园通行

[当前审查](data/verification-current.json) · [历史记录](data/verification.json) · [本地对照页](.work/stage4/compare.html) · [碰撞截图](.work/stage4/debug.jpg)

## 使用与保存

- 当前主文件为 NUIST.blend。修改前 42,391,064 字节，SHA-256 为 4eb97de9e55c742b47b019373858be3120060bd7392a239ce215505e83483b1a。备份 local-backup/stage4-4eb97de9.blend 已校验并重新打开。更早的 data/verification.json 记录 42,273,287 字节，两者不能混用。
- 需要实时协作时使用 `E:/blender/blender.exe E:/NUIST3D/NUIST.blend --addons blender_mcp`。已安装 [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) 的 5.3 插件。此命令仅为当次窗口加载插件。手动打开时可在编辑 → 偏好设置 → 插件启用 MCP for Blender，在 3D 视图按 N 找到插件面板，若未运行则启动服务。保持远程访问关闭。已验证 127.0.0.1:9876。服务可执行 bpy，协作完可在面板停止。
- Codex 用户配置已备份为 config.toml.pre-nuist-blender 并追加 blender 服务。VS Code 命令面板运行 Developer: Reload Window 后新建会话检查工具。旧版命令行不接受现有 service_tier 的 default 值，本轮未改该设置。通过独立 MCP stdio 客户端调用 execute_blender_code 和 bpy.ops.screen.screenshot 验证，未验证重载后的 Codex 原生工具列表。
- 本轮以磁盘主文件增量修改。scripts/library_patch.py 可在缺少本轮改动的兼容候选中运行，脚本不保存文件。新增物体放在 LIB-SOUTH · 04 集合，旧物体的局部 UV 与材质槽也由脚本处理。重复运行检测完成标志，保留后续手工编辑。仅追加集合无法转移旧物体的材质变化。
- 历史生成器仍从西苑旧文件开始。先生成 .work/ready.blend，在副本中迁移并复核手工编辑。不要把原生重建结果直接发布。scripts/campus.py 的 --publish 需要 --replace-sha256 指定准备替换的主文件哈希，写入前再次核验。此保护无法发现其他窗口未保存的修改。后续手工修改以保存的主文件为准，未实现跨版本自动合并。

在项目根目录执行以下命令。Chrome 测试复用 localhost:5173，无服务时在 web 中启动 pnpm.cmd dev。

```powershell
Set-Location web
pnpm.cmd run export
pnpm.cmd run build
node passages.mjs
node test.mjs
node compare.mjs review
Set-Location ..
E:/blender/blender.exe -b NUIST.blend --python-exit-code 1 -P scripts/audit_current.py -P scripts/check_scene.py
```

## 空气墙定位

旧 campus.json 中 boxes 下标从 0 开始。老校门中心被 226 号覆盖，自动化通道被 72、222 号同时覆盖，图书馆东柱廊被 53、54、57、224 号覆盖，文达、文畅下穿分别被 229、230 号封住。旧逻辑忽略盒底，并以两米网格的单一高度代替多层地面。没有发现独立的东苑固定最低高度或相机反向修改机身位置。Blender 至 Web 仍用 (x,z,-y) 米。未找到 NUIST3D-passage-tests.json。

新索引按实际 GLB 节点记录 1,096 个对象。JSON 和 BIN 合计 69,793 字节，BIN 为每个对象六个 float32 边界值。排除主要共享植被、灌木、标线和树冠材质，支持 Blender 物体 collision 自定义布尔值。12 米水平栅格粗筛，按需对共享几何建立 [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) 0.10.1 的间接索引，保持渲染索引不变。精检测使用世界空间最近三角面点。第三人称独立测相机。实际离地高度自机身向下找最近表面，可能是屋顶或桥面。移除校内矩形硬边界，飞出地形后显示无地面，普通飞行低于 -25 米复位。

球半径 0.48 米，步长不超过 0.24 米。沿法向推出后去掉入墙速度，保留切向。属于离散子步，未实现连续扫掠或实体内部判定。自由穿行后请在空旷处恢复碰撞。可用 World.triangles 做后续胶囊体候选查询。

Chrome 下 24 m/s、100 ms 模拟步长，15 条固定路线通过。包括校门及门柱、自动化通道及上梁、图书馆东柱廊、两条下穿、聚贤桥拱面及桥上、赛场入口、东苑负标高、东苑围墙、宿舍通道及连廊、方鼎。另测斜墙滑动、刹停、下穿内自动降落、穿行与调试显示。测试覆盖指定航段，未逐栋扫描。原图书馆前进测试 z 从 22.30 变为 1.42，碰到实际立面后沿墙移动。

## 样板与画质

[官方图书馆全景](https://map.nuist.edu.cn/qj/nxd394/index.html) 本次在线读取失败，使用已有 .work/nxd394.png 夜景和 data/details/manual.json 的 U04-2 现场记录。可确认方鼎、低基座、地面铭牌、方石板和深色嵌带。拍摄时间未知，白天颜色、纹样、石板模数、窗格尺寸及铭牌位置均为推定，未编造铭文。保留原有入口、主体和估算楼层。新增 4,140 个展开三角形、三张 512 像素贴图。石材用显式 UV、颜色和切线法线，铜面用斑驳颜色和金属度。其余旧程序化节点仍未整体烘焙。

当前 5,744 个渲染网格对象、945 个独立网格、16,137,605 个展开三角形。Blender 152 种材质和 26 个打包图像，GLB 148 种材质和 25 张图。环境仍由 Three.js Sky、PMREM、半球光、太阳光和 ACES 曝光 0.83 生成。48 个有贴图的旧图元仍需要运行时平面投影，详见审查记录。保留原有叶片裁切、标准画质阴影和分区实例化。

## Chrome 同机位短测

RTX 5060 Laptop，D3D11，1920×1080，标准画质。每机位预热 950 ms 后记录 90 个 requestAnimationFrame 间隔的均值。首帧提交日志从 2.38 秒到 2.04 秒。单轮结果受缓存、频率和后台负载影响。

|机位|帧时间 ms 前 → 后|折算 FPS 前 → 后|绘制调用前 → 后|最终提交三角形|
|---|---:|---:|---:|---:|
|高空|7.72 → 7.04|130 → 142|1619 → 1625|8,699,204|
|广场低空|7.28 → 7.41|137 → 135|1409 → 1415|7,388,375|
|方鼎近景|6.91 → 7.16|145 → 140|1383 → 1389|7,048,243|
|自动化入口|8.27 → 6.67|121 → 150|1641 → 1642|4,973,892|

GLB 从 151,191,884 增至 152,865,488 字节。JS 堆采样约 209–220 MB，未测显存和进程总占用。首访区域按需建树可能有短时开销。生产 JS 约 705 kB，触发 Vite 分块提示。下一步建议固定路线验证植被分级、阴影绘制量和低配设备表现，再评估分区加载。未进行正式部署。

