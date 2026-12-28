# D10 双视频增量与复测

主文件已经带有本轮增量。继续编辑前核对文件哈希、Blender 是否有未保存的工作，并另存可恢复副本。不要在现有主文件上叠加历史生成脚本。

## 直接检查当前版本

在工程根目录执行。网页检查需要本机 Chrome、Playwright、项目依赖和 localhost:5173 的开发服务。已有服务可复用。Vite 预览测试另用 4186 和 4192。实际导出会写 web/public 的模型和索引，导出前一并留存旧版。

```powershell
Set-Location web
pnpm.cmd run export
pnpm.cmd run build
node passages.mjs
node test.mjs
node film-check.mjs check
node east-test.mjs
node west-test.mjs
node west-lod-test.mjs
node west-motion.mjs
node west-build-test.mjs
node dual-build-test.mjs
node navigation-test.mjs
node video-light-check.mjs
node video-loader.mjs
node video-walk.mjs
node video-sweep.mjs
node evac-test.mjs
node dual-bench.mjs repeat medium
node dual-bench.mjs economy-repeat low
Set-Location ..
E:/blender/blender.exe -b NUIST.blend --disable-autoexec --python-exit-code 1 -P scripts/audit_current.py -P scripts/check_scene.py
```

计时输出在 .work/dual/repeat。浏览器首帧需准备大模型和光照贴图。标准画质按 1920 × 1080 实机测试，另支持 low 和 high。可对照 node dual-bench.mjs off medium occlusion=off。统计结果随渲染状态和机器负载而变。对照画面、离线校验和遮挡检查先执行下一节的本地准备。

## 对照两段视频

需要本机用户原片、Python、NumPy、OpenCV 和 Pillow。脚本从仓库根运行，沿用 .work/six/packages、.work/vref/fit 及 .work/vref/colmap。原始工程四个网页资产位于 .work/dual/base。复制该目录内的 campus.glb、campus.meshopt.glb、campus.bin 和 campus.json 至 .work/dual/initial/public 作为修改前输入。开发服务由 staged.mjs 在本机临时代理，只换模型文件。不要用当前模型冒充原始输入。

```powershell
python -X utf8 scripts/dual/frames.py
python -X utf8 scripts/dual/paired.py
python -X utf8 scripts/dual/plan.py
Set-Location web
node dual-view.mjs all-a initial-web 1280 2 initial film=a1
node dual-view.mjs all-w initial-web 1280 2 initial film=w1
node dual-view.mjs all-a final-web 1280 2 main film=a1
node dual-view.mjs all-w final-web 1280 2 main film=w1
node dual-visibility.mjs
Set-Location ..
python -X utf8 scripts/dual/compare.py
python -X utf8 scripts/dual/verify.py
python -X utf8 scripts/dual/gallery.py
Set-Location web
node dual-review.mjs
Set-Location ..
```

frames 读两个文件并保存整秒帧和变化量，paired 使用已归档机位，plan 从 GLB 生成地图。compare 生成 .work/dual/compare.html。仅 gallery 将 12 张纯模型图拼为 renders/dual-campus.jpg。verify 要求两个版本、完整抽帧、构建目录和当前审查记录均存在。输入源、照片和工作缓存不得加入网页静态目录。

## 复原模型副本

以下从本轮开工前的特定归档生成新副本。assemble 硬校验 dfc3db3e 开头的完整哈希，保护后续编辑。layouts.zip 只存 16 份按原面索引记载的切分数据、5 份树木车辆位置等 JSON 和 1 份几何 NPZ。cache.py restore 只补缺少的文件，已有不一致时报告错误；不带参数逐项核验。几何定稿还使用 data/reconstruction/dual 的 figures、monument 和 zhuke 数据。模型生成依赖 Windows 本机字体，默认 msyhbd.ttc。输出文件名应使用本机尚未占用的新标记。

```powershell
python -X utf8 scripts/dual/cache.py restore
python -X utf8 scripts/dual/finishes.py
E:/blender/blender.exe -b local-backup/dual-dfc3db3e.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/assemble.py -- sample10 tower pool laboratory garden gym reading meteorology wende shangxian oufang changwang library academic technology yue lan gate dorm lake store beichen north field
E:/blender/blender.exe -b .work/dual/sample10.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/ao_geometry.py
python -X utf8 scripts/dual/ao_solve.py 48
E:/blender/blender.exe -b .work/dual/sample10.blend --disable-autoexec --python-exit-code 1 -P scripts/dual/ao_apply.py -- sample10lit
```

装配例外和复核要点如下。

- finishes 生成程序材质。AO 使用 embreex、SciPy、NumPy。保留原有颜色层，局部更新 WestVisibility。新副本不自动替换主文件。跨 Blender 版本或字体版本不能保证按字节相同。
- 区域轮廓需调整时，先在对应备份上运行 inventory 和 surfaces，确认面编号再改各区域的 *_plan.py。applyplan 汇总同一网格的不同切分并检查面编号冲突。cw_plan 含藕舫园路面，north_plan 调用 avenue_plan。archive_statues 等雕塑脚本的中间体只存在本机，复用定稿无需重新拟合。
- 重新求解机位才需要 sfm.py、survey.py a、walk_survey.py、各 *_fit.py 和 tracks.py。以 frames 结果为基准，sfm.py 分别用 a、w 执行 frames extract match，在本机保存特征库。固定内参结果需要有对应的位姿锚点和补测缓存。route_fit 依赖 rider 输出及泳馆等机位缓存。直接查看用归档 a.json 与 w.json，无需外部服务。缺失运动恢复中间体时不能只靠布局包重算相机。
- 地面受光在副本上用 skylight.py -- 4096 32 central 和 east 各一次，再运行 compress_sky.py。玻璃位置由 reflection.py 从本机校准相机提取；在带 OptiX 的 Blender 中运行 cycles.py -- reflection chrome-glass 640 32 probes，另用 reflection-fix glass-fix 640 40 probes 复算泳馆近窗点。最后运行 python -X utf8 scripts/dual/reflection.py chrome-glass glass-fix 更新 web/src 的图集与查询图。几何改变时请用新的渲染目录，cycles 跳过已有文件。上述脚本依赖本机校准缓存，常规重新导出不需重烘焙。
