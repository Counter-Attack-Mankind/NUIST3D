# 南信大南京本部 · V0.1 白模修订版

以此前记录的坐标和脚本重建，未读取断开连接的 Windows 原始文件。按校图概化的校园空间草模，供布局推敲与 Blender 编辑。没有实测楼角、完整层数、地形测量或通行权数据。请勿用于测绘、施工或导航。

## 在 Windows 打开

1. 将 ZIP 完整解压到一个临时文件夹。只看结果可直接打开 NUIST.blend，所有网格和材质均在文件中。
2. 迁移和复验可双击与场景同目录的 Install_and_Open.cmd。它使用 E:\blender\blender.exe，复制项目至 E:\NUIST3D，对比文件哈希，遇到内容不同的同名文件即停止。若解压在目标目录则跳过复制。不会清空目标目录。
3. 命令窗口显示进度。脚本后台重开项目、检查网格，使用场景内的 Eevee 渲染七张图片到 renders\windows，然后打开可见的 Blender 窗口。该步骤需要可用的 Windows 图形驱动。Linux 复验没有执行此批处理。如仅渲染失败仍可直接打开主文件。
4. 中键旋转，滚轮缩放，Shift 加中键平移。小键盘 0 切换相机，Home 查看全部。选中 Cameras 内某台相机后按 Ctrl 加小键盘 0 切换活动相机。通过视图菜单的导航功能进入行走模式。默认关闭叠加显示，使用视图区右上角的双圆按钮即可。

## 复建和验证

在工程根目录启动 PowerShell。下面命令按顺序读取原始数据、重建主场景并重新打开。每步完成后确认退出码为 0。重建会替换主文件，手工修改请先另存，若只改了 processed 中的 JSON，跳过第一条 Blender 命令。

```powershell
Set-Location E:\NUIST3D
$bl = 'E:\blender\blender.exe'
& $bl -b --factory-startup --python-exit-code 1 -P scripts/prepare.py
& $bl -b --factory-startup --python-exit-code 1 -P scripts/build_campus.py
& $bl -b NUIST.blend --python-exit-code 1 -P scripts/render.py -- windows
& $bl NUIST.blend
```

Linux 使用 blender 替换 PowerShell 的 & $bl。渲染参数改为 -- cpu 可在无图形桌面时用 Cycles CPU 输出到 renders，覆盖同名图。附加 test 只输出四张 40% 尺寸的预览。脚本内没有网络请求和第三方 Python 依赖。

## 结构与编辑

- data/raw/controls.csv 保存 4 个拟合点、2 个检查点。blocks.txt 各列依次为图心 u、v、宽、深、顺时针角、平面形状代码、估计层数、可选楼名。R 为矩形，O 和 B 表示单、双中庭，其余字母对应翼楼模板。重复楼群和环境点在 prepare.py 的 grid 与 areas 中。routes.txt 每行由估算米宽、名称或功能标签、图面折点组成。
- data/processed 下的 buildings、roads、environment、registration 四组 JSON 是建模输入。每栋有编号、区域、名称候选、中心、轮廓、内环、方向、层高依据和状态。编号由行序决定，新增时宜追加并核查原编号。无可靠名称时保留 null。修改米制轮廓时也要核对 centre。模型中 Storeys 子对象为示意楼层线，跟随主体移动。
- 局部原点 WGS84 经度 118.711°、纬度 32.205°。X 朝东，Y 朝北，Z 向上，1 单位等于 1 米。用当地椭球曲率半径近似投影，然后对图面做平移、旋转和等比缩放。约 2.282 米/像素，图右方向较正东逆时针 8.36°。未混入 GCJ-02、BD-09。Z 采用平地，校园地面为 −0.08 米，道路与水面微量分层防止闪烁。水面交叉处用通行平面示意桥位。
- scripts/model.py 负责网格、材质、道路、场地、树木。树木共享两套网格，位置用固定随机种子估算。build_campus.py 每次从空场景生成，配置日光、环境光和相机。assets 无外部依赖。references/SOURCES.md 记录数据来源和许可边界。
- scripts/audit.py 检查建筑外环、三条跑道和三组球场与道路中心线缓冲宽度的关系。verify_mesh.py 从实际场景路面重新计算投影相交和连通分组。render.py 复查楼体底标高、封闭边、正体积和编号，并记录渲染时间。检查覆盖二维碰撞与主体网格，不能证明所有路口的通行规则、坡度或每处模型细节均正确。

## 本轮结果

西苑跑道北侧支路移到场外，中苑步道沿球场西、北侧绕行。道路使用连续转角网格。为背光面增加天空环境光，调整太阳角度，拉远图书馆机位并避开镜头前的树。三处地面相机高度约 1.7 米。

Linux Blender 4.3.2 已保存并重开，场景默认使用 Eevee，随包 PNG 用 Cycles CPU、24 采样、一次反弹生成，暗部可见采样噪点。总计 126 个主体，东苑 20、中苑 77、西苑 29。61 条道路为单一投影连通组。1,645 个对象，共享网格去重后 27,661 面，按实例展开为 157,561 面，不含修改器细分。主文件 492,789 字节。本次建模代码执行约 1.43 秒，不含程序启动。详细记录见 renders/stats.json、data/processed/audit.json 和 mesh_audit.json。尚未测量 Windows 视口帧率。

© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright
