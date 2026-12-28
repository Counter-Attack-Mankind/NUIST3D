# E12 重放与验收

下列命令从工程根目录执行。主模型从 R11 增量精修，重放只写 `.work/evening`。原件为本机 `local-backup/evening-7e920fbe.blend`。core.py 检查完整 SHA、场景版本、被切对象面数、前次切分标记和补片文件哈希。滨江楼北另核对旧生成器的顶点与面序。请给新候选取未占用的名字，避免重写后续手工成果。

```powershell
E:/blender/blender.exe -b local-backup/evening-7e920fbe.blend --disable-autoexec --python-exit-code 1 -P scripts/evening/build.py -- replay12 north paving passage swan shore ten seams finish
E:/blender/blender.exe -b .work/evening/replay12.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/ao_geometry.py
python -X utf8 scripts/dual/ao_solve.py 160 evening
E:/blender/blender.exe -b .work/evening/replay12.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/ao_apply.py -- replaylit12
E:/blender/blender.exe -b .work/evening/replaylit12.blend --disable-autoexec --python-exit-code 1 -P web/export.py
node web/pack.mjs replaylit12 evening
E:/blender/blender.exe -b .work/evening/replaylit12.blend --disable-autoexec --python-exit-code 1 -P scripts/audit_current.py -P scripts/check_scene.py
```

将第一行中的 replay12 换成 dry 只写操作记录，退出时丢弃内存场景。AO 使用原工程 Python、NumPy 和 Embree 环境。7 份压缩补片保存在 [patches](../../data/reconstruction/evening/patches/sha256.json)，重放无需下载参考资料。各 plan、sections 和 survey 是制作过程的分析脚本，重新设计补片需要在对应阶段重建临时库存和原面缓存。切分顺序为 R11 基线、北立面庭院、车道、下穿、湖岸、门厅和接缝。不要从旧版 campus.py 直接覆盖主文件。

## 局部复测

```powershell
E:/blender/blender.exe -b local-backup/evening-7e920fbe.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/inventory.py -- ../evening/base
E:/blender/blender.exe -b NUIST.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/inventory.py -- ../evening/installed
python -X utf8 scripts/evening/lamps.py installed
```

lamps.py 依据已定位灯具重写 web/src/explore/lamps.json。图库还需要本机的 R11 导出备份、参考资料和视频帧索引。网页测试在 web 下执行，先启动本机 Vite。dual-view 参数依次为机位组、输出目录、渲染宽度、预热帧、候选名、查询参数、工作区。

```powershell
pnpm.cmd run export
node verify-pack.mjs
pnpm.cmd run build
node passages.mjs
node test.mjs
node footpaths.mjs
node stroll.mjs
node weather-test.mjs
pnpm.cmd run lite
node footpaths.mjs lite
node stroll.mjs lite
node evening-profile.mjs lite standard desk 90
node evening-profile.mjs lite small mobile 100
Copy-Item ../data/reconstruction/evening/marks.json,../data/reconstruction/evening/pairs.json,../data/reconstruction/evening/wx.json -Destination ../.work/evening
node dual-view.mjs marks before 1280 4 original check evening
node dual-view.mjs marks marked4 1280 4 main check evening
node dual-view.mjs pairs pairs0 1072 4 original check evening
node dual-view.mjs pairs pairs4 1072 4 main check evening
node dual-view.mjs wx weatherFinal 960 4 main check evening
```

从项目根运行 `python -X utf8 scripts/evening/compare.py` 复建仅本机使用的三栏对照（原工程本机资料）。在 web 下运行 `pnpm.cmd run preview:lite` 后，另开终端在 web 下用 `node explore.mjs main mobile mobileE12 http://127.0.0.1:5186/NUIST3D` 检查静态包，桌面参数为 `main desk desktopE12` 加相同 URL。

### 最终静态目录的连续步行

在 web 目录执行 `python -X utf8 lite/archive.py --check` 比较本机主 ZIP 与现有静态目录。确认 `pnpm.cmd run preview:lite` 已在 5186 端口服务。另开终端在 web 目录运行 `node lite/journey.mjs journeyFinal`。该检查只通过静态页面、触控事件和界面状态判断，不访问开发版的场景对象。模拟手机端持续按住快走，从文 17 到文 10，再点击「去湖边」。两段在正常游戏时钟下约需 6 分钟。到达后试演、显示和收起测试留言，再暂停。状态与截图均留在 .work/evening/journeyFinal 下，不进入分发包。

在 web 下执行 `node portrait-test.mjs` 复核门前、转向、阶梯、路面、雨伞、湖畔和演奏时双人跟拍取景与相机净空。用 `node landing-test.mjs dev` 和 `node landing-test.mjs lite` 分别对开发版及本地静态包进行约 6 FPS 的自动降落回归。测试用 Chrome 页面延后画面回调，保留原始时间戳、15 m 高度和 6 秒检查时限。测试不会修改网页源文件或主模型。
