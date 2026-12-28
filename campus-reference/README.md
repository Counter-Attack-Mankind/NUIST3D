# 南京信息工程大学南京本部 · E12 网页参考资料

[漫游设置与全图覆盖](data/realism/README.md) · [同机位前后对照](data/realism/views.md) · [性能复核](data/realism/performance.md) · [资源说明](data/realism/CREDITS.md)。新增动态天气、第一人称骨骼动作、灯光和表面细节。基准场景与碰撞网格沿用原 E12，近景窗框单独加载。旧机位表保留历史版本，新对照见 index.json 的 realismViews。

这里对应 [campus-lite 轻量版](../campus-lite/README.md)，目标年代为 2024–2025 年。该版本的模型源摘要以 cdfe78f4 开头。仓库根目录保留早期工程，核对当前漫游请优先使用本目录和 campus-lite。

[网页读取入口](index.json) · [清单与校验值](files.json) · [区域和机位](views/README.md) · [公开实景出处](sources.md) · [材质检索](model/README.md) · [网页源码](web/src/main.ts)

![滨江楼北侧模型](views/current/n0.webp)

## 按问题阅读

|要查的内容|依据和数据|实现与画面|
|---|---|---|
|逸夫楼至沁园 35 栋附近的道路|[5 个可复现机位](views/road-review.json) · [道路断面](data/reconstruction/routes/sections.csv) · [路宽变化](data/reconstruction/routes/roads.csv)|[当前画面](views/review/) · [铺装切分](scripts/evening/paving.py) · [接缝](scripts/evening/seams.py)|
|滨江楼南北面|[南面及路网 R11](data/reconstruction/routes/README.md) · [北面与停车 E12](data/reconstruction/evening/README.md)|[北面生成](scripts/evening/north.py) · [修改前](views/previous/mark15.webp) · [修改后](views/current/mark15.webp)|
|天鹅湖、见山园与水立方一带|[岸线和木阶估算](data/reconstruction/evening/README.md) · [七级踏步](views/current/r18.webp)|[木栈道](scripts/evening/swan.py) · [堤岸](scripts/evening/shore.py) · [水面](web/src/water.ts)|
|文园门厅和步行路线|[文园西门](views/current/west.webp) · [西苑逐秒定位](data/reconstruction/west_video/comparison.csv) · [步道抽测](data/reconstruction/evening/walk.json)|[门厅](scripts/evening/ten.py) · [路点](web/src/explore/path.ts) · [角色](web/src/explore/figure.ts) · [跟随和交互](web/src/explore/walk.ts)|
|车辆、飞行、碰撞|[碰撞盒](model/collision.csv) · [导航平面](web/src/navigation.json)|[骑行](web/src/explore/fleet.ts) · [飞行](web/src/flight.ts) · [碰撞查询](web/src/world.ts) · [控制](web/src/explore/controls.ts)|
|光照、天气、声音|[灯位](web/src/explore/lamps.json) · [天气机位](data/reconstruction/evening/wx.json)|[天空雨滴](web/src/explore/weather.ts) · [灯光](web/src/explore/light.ts) · [环境音](web/src/explore/audio.ts) · [渲染](web/src/render.ts)|
|更早的校区及影像定位|[西苑](data/reconstruction/west/README.md) · [西苑视频](data/reconstruction/west_video/README.md) · [航拍随拍](data/reconstruction/dual/README.md) · [逐秒表](data/reconstruction/dual/seconds.csv)|[39 个站点](data/reconstruction/routes/views.json) · [东苑](data/environment/east-review.md) · [视频机位](web/src/main.ts)|
|版本与验证|[完整工程核验](data/verification-current.json) · [本轮报告](data/environment/evening.md) · [操作清单](model/changes.csv)|[桌面性能](data/reconstruction/evening/standard.json) · [触控模拟](data/reconstruction/evening/small.json) · [通行检测](web/passages.mjs)|

## 怎样从建筑查到材质

1. 在 [导航建筑](model/buildings.csv) 查名称。中心取导航轮廓顶点均值，节点按名称包含关系提供候选，可能有漏配或同名。也可以直接在 [全部节点](model/objects.csv) 搜索楼名、对象号或网格，例如滨江楼 W862959375。网页读取较小文件可按节点编号每 500 条读取 [分片](model/objects/)。
2. 用 mesh 查 [网格](model/meshes.csv)，用 materials 的空格分隔编号查 [450 种材质](model/README.md) 和 [PBR 数据](model/materials.json)。点击图号可看轻量包内的实际像素。另有 [图片索引](model/images.json)、[采样器](model/textures.json)、[米制材质库](assets/materials/nuist/README.md)、[木板](assets/evening/) 和 [植被](assets/central/LICENSE.md)。
3. 对比 [现场资料出处](sources.json)、[机位](views/views.json)、[实景依据](data/reconstruction/evening/README.md) 和 [估计与待核项](data/environment/evening.md)。所有画面是模型截图，实景来源只给链接与观察笔记。同一全景转向或视频连续帧不构成独立测量。

节点和材质均从已发布轻量版解析。节点范围取网格局部轴对齐包围盒八角经父级与自身变换后的外包框，旋转会放大范围，不可直接当作实际楼高。碰撞表取模型原始碰撞索引，细部可能没有单独碰撞。完整工程与轻量版节点数不同。节点表采用东、北、高，碰撞表及网页坐标采用东、高、南，单位为米。相对零点非海拔，东苑低约 10 米仍属历史假设。证据 A 至 D 依次为实测或明确记录、多源印证、单图与比例估算、资料不足的估计。

## 在网页或程序中读取

[Raw 入口](https://raw.githubusercontent.com/Counter-Attack-Mankind/NUIST3D/main/campus-reference/index.json) 给出推荐起点及 JSON、CSV、Markdown 和场景文件地址。浏览器可以先读取目录，按需取表。访问权限沿用 GitHub 仓库。若需登录，请使用有权限的仓库连接，勿把个人令牌写入前端。

~~~js
const root = new URL('https://raw.githubusercontent.com/Counter-Attack-Mankind/NUIST3D/main/campus-reference/')
async function readJSON(path) {
  const response = await fetch(new URL(path, root))
  if (!response.ok) throw Error(path + ' ' + response.status)
  return response.json()
}
const index = await readJSON('index.json')
const materials = await readJSON(index.entries.materials)
const images = await readJSON(index.entries.images)
const withColor = materials.find(m => m.images.base !== null)
console.log(withColor.name, new URL(images[withColor.images.base].path, root).href)
~~~

## 运行和修改

保留同级的 campus-lite 和 campus-reference。在 campus-reference/web 下执行下列命令。参考源码移除了本地专用模式，使用 Vite 配置直接复用已发布的场景分块、贴图与音乐。运行页面从终端输出的网址打开。生成静态目录用 pnpm.cmd run build。

~~~powershell
pnpm.cmd install --frozen-lockfile
pnpm.cmd run dev
~~~

只想运行成品请看 [轻量版使用说明](../campus-lite/README.md)。GitHub 文件页用于阅读，不能直接运行 3D 网页。模型打包见 [编码](web/lite/pack.mjs) 和 [解码](web/src/explore/compact.ts)。历史 Blender 脚本、按秒对齐和原版测试脚本供查阅，部分依赖本机不同版本的 Blender、导出资源、原片或缓存，不能只用此目录重建完整 Blender 工程。历史报告中的路径与性能数据对应各自阶段。

[素材许可](../campus-lite/CREDITS.md) · [来源登记](assets/third_party/README.md) · [参考年代](references/2025.md) · [学校地图](https://map.nuist.edu.cn/)。地图数据 © OpenStreetMap contributors，适用 ODbL 1.0。未包含实景原照、原视频、个人审核意见、音频选择或留言。
