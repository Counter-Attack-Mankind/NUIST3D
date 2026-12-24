# V0.4 校园局部细节与证据

复原时段为 2024—2025 年，优先采用 2025 年状态。2026-12-24 在本机核看公开网页和局部全景。校方全景未注明各点拍摄日，截图时间不作为建设日期。所有细节坐标和尺寸均为估算，适合辨认空间关系。没有将后续工程按建成状态加入。

## 两条现场修正

1. **U04-1，西苑 1316148870。** [OSM 历史面](https://www.openstreetmap.org/way/1316148870/history)在 V0.2 快照中为篮球用途，用户明确否认。[P510 文园航拍](https://map.nuist.edu.cn/qj/DJI0333/index.html)向下看，结合文园 11、12、18 栋和滨江服务楼的位置，与 [F 校方航片](https://www.nuist.edu.cn/images/59461d9.jpg)交叉辨认出绿地、斜路、步石和北侧浅色低楼。保留原四角面，去掉球场材质和全部线条，未生成球架。WY-02 作为独立场地附属体量，不计入旧版主楼数，层数、用途和竣工日期待查。该地正式名称和园路形成时间仍未确认。
2. **U04-2，图书馆南广场。** [P175 图书馆全景](https://map.nuist.edu.cn/qj/nxd394/index.html)正向与放大视角可见方口、两耳、外撇器身、带纹饰的足及周边铺装。移除三杆和长台。按四足方鼎建模，通高约 2.64 米，底部采用 9 厘米薄承台。背面、底部构造及回纹均为简化推定。未杜撰铭文、名称或捐赠年份。沿用 V0.3 广场锚点，非实测定位。同期视频未得到可用于量尺的该处特写。

[现场记录](manual.json)独立于自动生成的 [细节表](details.json)。build.py 检查两项人工修正，输入冲突会停止。程序直接在 V0.3 基础上更新，保留原版可追溯性。

## 其他依据与采用范围

| 对象 | 依据与可见特征 | 处理与限制 |
|---|---|---|
| 图书馆 | P175 的方柱、双侧花钵、庭灯与嵌带铺装 | 柱面包覆、花钵和入口花坛按相对比例估读，铺地重复间距概化 |
| 西苑服务楼 | [P209 滨江服务楼](https://map.nuist.edu.cn/qj/nxd352/index.html)正反向及 [P475 文园](https://map.nuist.edu.cn/qj/nxd396/index.html) | A02 南面门阶、挑檐、竖向遮阳、路灯、方向牌、人行道、斑马线和缓坡。A02 与官网楼名对应仍为候选。未复刻店铺文字 |
| 气象楼与文德楼 | [P121](https://map.nuist.edu.cn/qj/nxd115/index.html)和 [P107](https://map.nuist.edu.cn/qj/nxd82/index.html) | 雨棚格栅、石墩、台阶侧墙和入口铺地。球墩数量按可见画面。入口轴线沿用 V0.3 |
| 东苑广场 | [P499](https://map.nuist.edu.cn/qj/nxd379/index.html)、[H-TU 校方祭扫报道](https://news.nuist.edu.cn/info/1006/110576.htm)、[P487 校训广场](https://map.nuist.edu.cn/qj/nxd117/index.html) | 气象楼前原占位改为涂长望先生雕像、方座和花坛。校方报道可证明雕像已存在。人物和衣摆仅作体块识别。校训立字为不同标注，未在雕像原点另建 |
| 天鹅湖音乐台 | [P480](https://map.nuist.edu.cn/qj/nxd241/index.html) | 在旧平台高程上建临水栏杆、座椅、救生圈及提示牌。外观按可见一段概化，安装年份待核 |
| 聚贤桥、群英河 | [P496](https://map.nuist.edu.cn/qj/nxd419/index.html)、[P500](https://map.nuist.edu.cn/qj/nxd378/index.html) | 以地图标签 495 和方位关联 R971606039_0，保留两端岸路开口。沿 R1057158539_0 选取约 92 米局部步道，增加铺装、路缘和岸栏。步道实际延伸及岸坡未全部建模 |
| 地下通道 | [P524 文通](https://map.nuist.edu.cn/qj/nxd408/index.html)及[校史馆](https://xs.nuist.edu.cn/xszl/fzlc/zxts_2000__j/tjbz.htm) | 全景可见狭长步行通道及尽头阶梯，不能据此把旧版 25 米宽工程断面改成单一人行洞。保留旧版轴线和净高，内部隔墙、分洞关系与坡度待核 |

### 同期视频与其他页面

- [校方 B 站秋景，2025-11-21](https://www.bilibili.com/video/BV1uHyMBjEKo/)查看约 7、13、20、26 秒，可辨道路边缘、林荫步道和气象楼周边。另看[宿舍到健身房的步行记录](https://www.bilibili.com/video/BV1dnkSBgEXg/)约 34、74、122、162 秒，可辨分隔栏、路缘和建筑前铺装。只辅助理解构造，未把未定位的设施沿全校复制。
- [YouTube 导览，2025-06-09](https://www.youtube.com/watch?v=ZXruKd3IuY4)浏览器能取得标题、时长和章节。图书馆章节从 9:44 开始。跳转后播放器停在首帧或未就绪，重试 586、600、625、678 秒均未获得有效帧，未作几何依据。
- 查阅[信息化服务](https://nic.nuist.edu.cn/2473/listm.htm)、[校方视频](https://www.nuist.edu.cn/index/ysxd/xysp.htm)、[天际新闻网摄影报道](https://news.nuist.edu.cn/info/1007/126084.htm)、[抖音入口](https://www.nuist.edu.cn/index/mtjz/dy.htm)、[招生网风光](https://zs.nuist.edu.cn/xyfc/xyfg.htm)。缺少可确定拍摄年份及点位的局部尺寸证据。未用未定位的照片推定新雕塑、围墙、道路中分带或楼高。V0.3 楼层、主高及其原有可信度不变。
- 本地浏览器参考脚本为 views.py、closeup.py、references.py、videos.py 和 library_video.py。可选，需 Playwright 与 Chrome。只访问正常公开页面。浏览器沙箱首次启动报 WinError 5，经批准使用本机无头 Chrome。影像留在 Git 忽略的 local，供[本机图像对照](comparison.html)使用。未引入第三方网格、成套贴图或新的渲染引擎。

## 保存后复验

- 以 Git 8c13d44 对应的原始文件和重新生成的 V0.3 分别构建，两次均得到 140 个原建筑主对象、25 组独立细节、2,365 个对象、351,219 个场景面。交付文件 2,632,712 字节。删除 4 个与新增局部空间冲突的程序树实例，记录见 [quality.json](quality.json)。
- verify.py 核对原主对象 ID、水平位置、高度属性及分件面数。新增细节检查零面积面和实体网格边，地面片允许开放边。西苑多边形顶点最大回读偏差约 0.000039 米，保留两三角面且无附加球场设施。根目录文件已重开并输出 11 张渲染。Blender 报用户缩略图和扩展缓存写入受限，不影响工程保存与渲染。
- contacts.py 取新增网格贴地水平面，与 V0.3 主体参考轮廓和道路轴线相交。当前 5 项均为步道面层、文德楼入口及路口斑马线，见 [contacts.json](contacts.json)。未见桥栏截断岸路或新增地面侵入原楼体。斜面、装饰体支承、全部上部互穿与通行净宽没有完整验证。
- 数据库的 anchor_m 为建模局部原点，可由同一建筑多组共享。local_dimensions_m 为组内局部包围盒的长、宽、高，angle_deg 为局部 X 轴由正东逆时针旋转的角度。z_range_m 为世界高程范围。年代字段为复原目标，不是竣工证明。

V0.3 原件 SHA256 为 536C82E54AEE60BB0A8F26D7AA4C4EF299969ACBD54065365D1895C1AB9D955C。交付主文件 SHA256 为 77C84435754FD6B57067319F3676B471E7682F097C0D37AA9D26674595465890。复建时压缩字节数和时间可能略有变化。
