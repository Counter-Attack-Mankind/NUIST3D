# NUIST3D · 校园漫游

## 东苑核对

在 web 运行 `pnpm.cmd dev` 后访问 [气象楼](http://localhost:5173/?east=met)、[文德楼](http://localhost:5173/?east=wen) 或 [群英河](http://localhost:5173/?east=path)。开始飞行后按 `[` / `]` 切换 16 个机位，`R` 回到当前机位。无 east 参数时保留原操作。

机位共用 [east.json](src/east.json)。`node east-test.mjs` 核对切换、复位与碰撞，`node compare.mjs review --east` 另存当前截图。保留 [修复记录](../data/environment/east-repair.md) 和本机原始对照。

[环境第三批 · 银杏友谊林、气象楼花池与 29 条飞行回归](../data/environment/flora.md)

默认绿叶。地址后加 `?season=autumn` 查看秋色，或加 `?season=spring` 预览樱花。切换只影响浏览器材质。运行 `node compare.mjs review --flora` 采集东苑九机位，追加 `--autumn` 单独复核银杏。

[环境第二批 · 群英河、聚贤桥与 25 条飞行回归](../data/environment/water.md)

[环境第一批 · 东苑道路、实景依据与 19 条飞行回归](../data/environment/README.md)

在 Windows PowerShell 中运行

```powershell
Set-Location E:\NUIST3D\web
pnpm.cmd install --frozen-lockfile
pnpm.cmd run export
pnpm.cmd dev
```

打开终端显示的本地地址，点击开始飞行。模型未变化时直接运行最后一条。默认调用 E:/blender/blender.exe，可用 BLENDER 环境变量覆盖。保存根目录 NUIST.blend 后重新导出并刷新页面。脚本只修改内存中的场景，不保存 blend。public 下的 campus.glb、campus.bin、campus.json 必须配套更新，均不进 Git。

WASD 水平移动，空格上升，Shift 下降，保留 E/Q。鼠标环视，滚轮调整巡航，默认和上限均为 48 km/h。Ctrl 慢飞，F 刹停，C 换视角，R 复位，松开移动键后 L 自动降落，Esc 暂停。水面上方 L 悬停，按住 Shift 可下潜，空格上浮。下潜深度取模型值。

M 释放鼠标并打开北向上全图，左键传送到该点最高碰撞面上方 15 m。红点为当前位置，扇形为朝向。按 M 返回。打开[西苑北门](http://localhost:5173/?west=north)或[西苑长望街区](http://localhost:5173/?west=street)，用 [ 和 ] 切换七个机位。地图数据随本地工程打包，路网或建筑源数据变更后在根目录执行 `python scripts/nav_data.py`。运行 `node navigation-test.mjs` 验证地图和下潜。

[西苑道路和高程核查](../data/environment/west-navigation.md)

## 第四阶段

B 切换附近 8 米碰撞线框、坐标、离地高度、命中对象、接触点、法向和运动检测耗时。N 切换无碰撞穿行，暂停自动降落。恢复时请停在空旷位置，R 可复位并恢复正常碰撞。

配套资源索引已升级至 v2。更新依赖并重新导出后使用。运行 `node passages.mjs` 验证 15 条通行和阻挡路线，`node compare.mjs review` 采集四个标准机位，`node test.mjs` 检查基本飞行。详见[第四阶段报告](../STAGE4.md)与[当前审查](../data/verification-current.json)。

## V0.1 历史资产检查（以下数据仅用于对比）

运行 E:/blender/blender.exe -b ../NUIST.blend -P audit.py 查看源数据。本次源文件 42,391,064 字节，SHA-256 为 4eb97de9e55c742b47b019373858be3120060bd7392a239ce215505e83483b1a，与 data/verification.json 不同，原 scripts/check_scene.py 在哈希断言处退出。未覆盖原验收记录。assets 目录约 6.39 MB。

共 6,455 个网格对象，参与渲染 5,741 个，942 个独立网格。独立顶点 1,985,346，多边形 1,803,617，三角形 2,737,083。展开后顶点 20,024,785，多边形 13,367,128，三角形 16,133,465。无可见网格修改器。源材质 145 个，23 个打包图像，最大 1024×1024。树木主要共享网格，如 1,412 个悬铃木网格用户。

GLB 151,191,884 字节，5,741 节点，942 网格，141 材质，22 图像。Blender (x,y,z) 米转为 (x,z,-y) 米。保留基础 PBR 与图片，程序化噪声、砖缝和凹凸未烘焙。缺失 UV 的路面和草地用平面投影，叶片采用透明度裁切。天空、环境反射和日照在浏览器生成。重复网格按 120 米区域实例化，仍整包加载。

234 个建筑及大型物体包围盒向下延伸至地面，可能封住连廊或内院。高度图以 2 米间距采样低矮表面，单位厘米，不能区分桥上桥下。边界取场地内矩形，未沿围墙裁剪。植被、小设施无精确碰撞。出生点可在 src/flight.ts 修改。

## V0.1 历史测试

pnpm.cmd run build 执行类型检查与生产构建。开发服务运行在 localhost:5173 时，另开终端执行 node test.mjs，使用已安装 Chrome 和 Playwright，截图保存到仓库 .work 目录。仅开发模式暴露测试对象。

RTX 5060 Laptop，Chrome 无头 D3D11，1920×1080 标准画质。本地导航至首次提交绘制约 2.36 秒，JS 堆约 198 MB，Three.js 记录 823 个几何体和 26 个纹理。未测独立显存和进程总内存。以下为固定视角短时 HUD 读数及渲染器统计，非整段平均或最低帧率。

|位置|高度 m|FPS|绘制调用|三角形|
|---|---:|---:|---:|---:|
|图书馆出生点|15|切换第三人称移动后 120|1440|7648247|
|西苑|55|96|2008|6094808|
|中苑|120|119|1532|8095436|
|东苑|70|150|913|6130572|

前进在图书馆南侧 z≈22.30 停止，升限约 149.99 米，自动降落离地约 0.5 米。后续优先测低配设备、网络下载与显存，再比较 Meshopt、分区加载和植被 LOD。

## 部署预留

wrangler.jsonc 仅指定 dist 静态目录。当前大 GLB 不适合直接发布。后续可将三件资产移至 R2，配置跨域 GET 并在构建时指定 VITE_ASSET_BASE（以 / 结尾）及 VITE_ASSET_VERSION，发布前从上传到 Workers 的 dist 中排除外置资产。公开前还需复核素材授权，尤其是标注本地研究的校标。未修改博客、域名或云端。
