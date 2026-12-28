# R11 增量、复测和本机对照

当前主文件已经包含增量。继续编辑前用 Blender 查看未保存状态，留存主文件和四件套的副本，验证哈希并回读。不要把历史生成器直接应用到当前文件。

## 现用模型与网站

项目根目录启动 PowerShell，复用本机 Vite 服务 localhost:5173。没有服务时，在另一个终端的 web 目录运行 pnpm.cmd dev。导出覆盖 web/public 下的 campus 文件，构建刷新 web/dist，审查更新 data/verification-current.json。

```powershell
Set-Location web
pnpm.cmd run export
node verify-pack.mjs
pnpm.cmd run build
node passages.mjs
node test.mjs
node routes-test.mjs
node compare.mjs review
node film-check.mjs check
node dual-build-test.mjs
node west-test.mjs
node west-lod-test.mjs
node west-motion.mjs
node west-build-test.mjs
node east-test.mjs
node navigation-test.mjs
node review-test.mjs
node west-review-test.mjs
node personal.mjs routes
node corner.mjs routes
node video-passage.mjs routes
node video-light-check.mjs
node video-loader.mjs
node video-walk.mjs
node video-sweep.mjs
node evac-test.mjs
node video-test.mjs routes
Set-Location ..
E:/blender/blender.exe -b NUIST.blend --disable-autoexec --python-exit-code 1 -P scripts/audit_current.py -P scripts/check_scene.py
```

## 断面与通行

在根目录执行。使用原工程 Python、NumPy、OpenCV、SciPy、Shapely 2 和 Embreex，原有 .work/six/packages 与 .work/vref/fit 在搜索路径中。camp11 是本轮终稿对应的本机缓存，base 是 D10 原件的只读导出数据。重做时用新目录名保存，不把更新后的模型与旧的缓存混用。库存脚本对输出相对目录的基准是 .work/dual。每次核对脚本的退出码。

```powershell
python -X utf8 scripts/routes/prepare.py
E:/blender/blender.exe -b NUIST.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/inventory.py -- ../routes/camp11
python -X utf8 scripts/routes/network.py base
python -X utf8 scripts/routes/network.py camp11
python -X utf8 scripts/routes/alignment.py camp11
python -X utf8 scripts/routes/wheelpaths.py camp11
python -X utf8 scripts/routes/clearway.py camp11 --solids
python -X utf8 scripts/routes/corners_plan.py camp11
python -X utf8 scripts/routes/report.py camp11
python -X utf8 scripts/routes/probe.py camp11
Set-Location web
node routes-probe.mjs
Set-Location ..
python -X utf8 scripts/routes/report.py camp11 --chrome
```

report.py 追加 --save 才会覆写数据目录中的 CSV。probe.py 读取本轮候选回读报告 .work/routes/camp11/verification.json，需与正式审查哈希一致。浏览器检测相对模型路面的 1.7 m 与 4 m，半径 0.48 m。实际记录在 .work/routes/probe-results.json。接触量包含有意保留的门禁、树冠与顶棚，结合地点判读。

## 本机画面与性能

```powershell
python -X utf8 scripts/routes/review.py --prepare
Set-Location web
node dual-view.mjs finalshots after 1280 5 main check routes
Set-Location ..
python -X utf8 scripts/routes/review.py
Set-Location web
node routes-review.mjs --sheets
node routes-memory.mjs
node routes-bench.mjs repeat medium main neutral=1 135
node routes-bench.mjs repeatLow low main neutral=1 135
node routes-bench.mjs repeatHigh high main neutral=1 135
Set-Location ..
```

同机位复拍使用 .work/routes/before、beforetrim、ends11Test 中记录的实际相机参数。对照页还需要本机 r、b、m 的采样图，网页漫游独立运行。性能命令单独运行，避免并行 GPU 任务。每段稳定 1.15 秒，再采 135 个帧间隔。内存诊断只在独立 Chrome 测试页请求垃圾回收。浏览器内的 JS 堆和外部数组占用不能代替操作系统进程内存或显存。

保留原始计时组时，可在根目录运行 `python -X utf8 scripts/routes/timings.py` 重算性能表，加 `--save` 写入 [timings.csv](../../data/reconstruction/routes/timings.csv)。脚本按 .work/routes 下的 initial、initial2，release1、release2，releaseLow、releaseHigh，wetOld、warm2 分组。上面的 repeat 命令另存一轮原始数据，避免覆盖原组。FPS 用 1000 除以平均帧间隔毫秒数，堆占用以 MiB 计。

## 在 D10 副本上重放

本机备份 local-backup/routes-00013c3a.blend 必须匹配 model.py 里的 SHA-256。prepare.py 按 data/reconstruction/routes/patches/hashes.json 放置 19 个裁切计划和一幅合图，遇到同名异内容的工作文件会停下。字形需要本地字体，旗阵图依 MIT 许可（原工程本机资料）使用。各 *_plan 与高程脚本保留制作中间过程，依赖不同步骤的面序、外部参考和临时缓存，通常直接重放已定稿的计划。此前候选版大缓存已清理。

```powershell
python -X utf8 scripts/routes/prepare.py
E:/blender/blender.exe -b local-backup/routes-00013c3a.blend --disable-autoexec --python-exit-code 1 -P scripts/routes/build.py -- replay11 binjiang flagcourt terrain south_tunnel north_tunnel reset boulevard central mingde avenue shortwalk juxian riverside estuary lagoon boardwalk park bluff junctions s8 arena friendship pan corners apron
E:/blender/blender.exe -b .work/routes/replay11.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/ao_geometry.py
python -X utf8 scripts/dual/ao_solve.py 48 routes
E:/blender/blender.exe -b .work/routes/replay11.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/ao_apply.py -- replaylit
```

最终重放结果写入 .work/routes/replaylit.blend，变动清单在 .work/routes/replay11-edits.json。重放不处理主文件后续手工编辑。先核对现状再决定是否移植。


### 独立检查重放结果

已有上文的 camp11 正式版库存时，也可以单独在后台从 D10 运行下列检查。脚本在内存中应用修改，退出前比对名字、实例复用、世界变换、顶点坐标、三角面、材质槽名称及每个面的槽位。变换分量容差为 0.00001，其余上述项目逐项相等。这个步骤不写入 blend，不验证后续烘焙的遮蔽、UV 或着色器。

```powershell
python -X utf8 scripts/routes/prepare.py
E:/blender/blender.exe -b local-backup/routes-00013c3a.blend --disable-autoexec --python-exit-code 1 -P scripts/routes/verify_replay.py
```
