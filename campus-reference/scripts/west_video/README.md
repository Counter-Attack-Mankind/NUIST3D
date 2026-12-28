# 从西苑视频复核主工程

当前结果见[工程记录](../../data/environment/west-video.md)、[沿线证据](../../data/reconstruction/west_video/README.md)与[轨迹](../../data/reconstruction/west_video/track.json)。以下命令在项目根目录下运行。脚本以本机私有材料为输入，发布包无需安装图像匹配库。原视频、照片、COLMAP 数据库、屏幕录像及核对点云都留在本机。

## 已有工程

主工程在根目录。平时只需从现有主文件导出。视频路线通过 `?video=秒数` 进入，视场和轨迹不依赖相机求解缓存。复查前检查 Blender 是否留有未保存数据，确认主工程和备份的 SHA-256。以下脚本不自动安装候选或部署站点。历史 `scripts/campus.py` 不用于本次增量。

```powershell
$blender='E:/blender/blender.exe'
$v='scripts/west_video'
$w='.work/vref'
& $blender -b NUIST.blend --disable-autoexec --python-exit-code 1 -P "$v/parking_qa.py" -P "$v/clearance.py" -P "$v/road_qa.py" -P "$v/readback.py"
Push-Location web
pnpm.cmd run export
pnpm.cmd run build
Pop-Location
& $blender -b NUIST.blend --disable-autoexec --python-exit-code 1 -P scripts/audit_current.py -P scripts/check_scene.py
python -X utf8 "$v/verify_assets.py"
```

导出使用根目录文件时，环境变量 `NUIST_BLEND` 应为空。审核读取 data/verification-current.json，历史 data/verification.json 保持原样。网页测试在 web 内使用本机 Vite 的 5173 端口、Chrome 和 Playwright。单独运行耗时测试，避免多个 3D 页面争抢显存。

```powershell
Push-Location web
node passages.mjs
node test.mjs
node west-test.mjs
node west-lod-test.mjs
node west-motion.mjs
node west-build-test.mjs
node east-test.mjs
node navigation-test.mjs
node review-test.mjs
node west-review-test.mjs
node personal.mjs vref
node corner.mjs vref
node video-passage.mjs final
node video-light-check.mjs
node video-loader.mjs
node video-walk.mjs
node video-sweep.mjs
node evac-test.mjs
node video-test.mjs after all
node video-clearance.mjs
node video-start.mjs --warm
node video-start.mjs --stretch
node video-bench.mjs bench medium
node video-bench.mjs low low
node video-bench.mjs high high
node video-play.mjs medium
node video-play.mjs low
Pop-Location
python -X utf8 "$v/performance.py"
```

## 副本重建

依赖 Blender 5.3.1，系统 Python、NumPy、Pillow、Shapely 2.1、OpenCV 和本机字形 msyhbd.ttc。在根目录使用上面的 `$v`、`$w`、`$blender`。只接受视频修订前哈希为 12df96ad… 的本机备份。重新计算会写入工作目录的中间数据，宜在新的工程副本内进行。不能用这条路径覆盖之后的手工工作。

```powershell
$old='local-backup/vref-12df96ad.blend'
& $blender -b $old --disable-autoexec --python-exit-code 1 -P "$v/scan.py"
python -X utf8 "$v/textures.py"
python -X utf8 "$v/profile.py"
& $blender -b $old --disable-autoexec --python-exit-code 1 -P "$v/build.py"
& $blender -b "$w/candidate.blend" --disable-autoexec --python-exit-code 1 -P "$v/parking_qa.py" -P "$v/clearance.py" -P "$v/road_qa.py" -P "$v/ao_geometry.py"
python -X utf8 "$v/ao_solve.py" 256
& $blender -b "$w/candidate.blend" --disable-autoexec --python-exit-code 1 -P "$v/ao_apply.py"
& $blender -b "$w/lit.blend" --disable-autoexec --python-exit-code 1 -P "$v/readback.py"
```

`profile.py` 依据原网格和路网做布尔切分，`build.py` 按顺序加载各处局部修订。分区名和模型数值仅描述对应版本。停车、通行和树列检查输出在工作目录。AO 用 Embree 和 Halton 方向估计近场可见度。材质以打包贴图为准。若要重新生成网页光照输入，`weather.py`、`drainage.py` 写入网页磨耗及湿痕，`skylight.py -- 4096 256` 用 Blender 输出 `.work/vref/visibility-4096.png`，核对后对应 `web/src/west-visibility.png`。在 Blender 运行 `render.py -- probes 512 32 probesTest` 后由系统 Python 运行 `atlas.py probesTest`，写出玻璃环境图和索引。更换模型后要用新目录名，避免继续使用旧图。

## 视频配准与立体核对

本机 Python 的扩展包放在 `.work/six/packages`、`.work/vref/fit`、`.work/vref/packages` 和 `.work/vref/colmap`。下列文件名除注明外均由系统 Python 运行。图像匹配可能受硬件和浮点迭代影响，重新估计不能保证得到逐字节相同的结果。

1. `frames.py` 核验原片哈希，抽整秒帧和上图图标。先读源文件核实裁剪和时间基准，再运行 `route.py`、`flow.py` 和 `depth.py real`。深度网络只提供相对深度。早期 `rays.py`、`alignment.py fov`、`alignment.py fit 84 384` 和 `smooth.py` 用于测试粗轨迹。初始几何不同会影响该步骤，[保留的先验](../../data/reconstruction/west_video/prior.json)对应工作目录的 prior.json，便于直接复查后续解算。
2. 在全新缓存下依次运行 `sfm.py images extract match map`、`calibrate.py`、`sfm_extra.py`，再对 sparse、fixed、fast 分别运行 `sfm_read.py 子目录`，最后 `verticals.py`。同一转角的多个时间段不是独立测量。结果中只采用[已标记的子区间](../../data/reconstruction/west_video/segment-fits.json)。`registration.py` 将相机位置约束到现有路段，输出到工作目录。增加参数 `after` 可使用已完成的同轨迹 Chrome 路面采样，`--install-track` 才会替换本地数据目录的轨迹。
3. `stereo.py` 以稀疏匹配和单目图作搜索起点，在相邻帧前后追踪，按实际视差三角化。 `cloud.py` 剔除跨时刻不能重复定位的样本，生成仅本机使用的 West-Check.ply、support.js。PLY 单位为模型米，Z 向上，不能替代测绘。votes 是邻接影像一致票数，second 是整秒编号，neighbours 是附近另有对应点的整秒数，path_scale 为 1 表示缺乏路面纹理、用局部轨迹位移定尺度。
4. 用 Blender 分别在备份和当前主文件上运行 `rays.py -- reference-old` 与 `rays.py -- reference-new`。随后运行 `depth_check.py old new compare` 生成 comparison.csv。需要补充图像检查时，先生成下节的截图，再运行 `depth.py cloudbase after` 和 `visual_check.py`。替换相机或模型后请分开保留先前版本的缓存。按文件存在跳过的任务不自动识别内容变化。

## 本机复核页与回放

- 工作目录下的 campus.glb、campus.json、campus.bin 来自修订前的导出。保留原件。在 web 目录依次运行 `node video-test.mjs previous all`、`node video-test.mjs cloudbase all`、`node video-test.mjs after all`，通过本机回环加载旧版本和新版本。前两组只在核对旧模型时使用。
- 对最终主文件运行 Blender 脚本 `review_map.py` 生成模型平面，运行 `render.py -- views 1600 128 offline all` 生成全部离线图。运行 `render.py -- timeline 1600 128 sequence` 另存独立副本 West-Video.blend。若副本已经存在会退出以防覆盖。用 Blender 在该副本上运行 `timeline.py` 回读相机。单帧换算为原片秒数 × 30 + 1。
- `node video-film.mjs` 在 web 目录按每批 720 帧录制游戏引擎输出，文件名从 00000.jpg 开始。原片和音轨都不进入合成。确认所有帧来自同一版工程和轨迹，旧的 flight 目录不可用于新轨迹。用 FFmpeg 以 30 fps、H.264、CRF 17、BT.709、yuv420p、GOP 30、无音轨封装到工作目录 flight.mp4。用 `movie_check.py` 验证。
- 在项目根目录运行 `sections.py`、`review.py`，再在 web 目录运行 `node video-review-test.mjs --movie`。打开本机 .work/vref/review.html，不要把含私人参考资料的目录放上静态网站。
- 本次早期离线图完成后，对灯杆、临江楼梯开口和转角植被附近重新渲染。使用相同参数、标签 corrected、时间 8–20、37–50 及 63–96，再用 `offline_check.py --merge` 校验并保留旧图。全新渲染不需要合并，直接使用 `offline_check.py`。
