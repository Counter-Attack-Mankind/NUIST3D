import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {staged} from './staged.mjs'
const {server,base}=await staged(process.argv[2],process.argv[3])
const browser=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist']})
try{
 const p=await browser.newPage()
 p.on('pageerror',console.error)
 p.on('console',m=>{if(m.type()==='error')console.error(m.text())})
 await p.goto(base+'/')
 await p.waitForSelector('#start:enabled',{timeout:30000})
 const rows=await p.evaluate(()=>{
   const f=flight
   // Blender local right/forward axes to Web X/Z.
   function local(cx,cz,a,u,v){
     return [cx+u*Math.cos(a)-v*Math.sin(a),cz-u*Math.sin(a)-v*Math.cos(a)]
   }
   const auto=u=>local(-464.962,12.558,.1533,u,0)
   const east=v=>local(-254.866,-18.381,.12861,46.05,v)
   const gate=(v,u=0)=>local(244.734,-12.6,.0764,u,v)
   const bridge=u=>local(623.41,-407.45,.1571,u,0)
   const met=v=>local(593.95276,-188.63971,.14543828,-1,v)
   const metEast=v=>local(593.95276,-188.63971,.14543828,.11,v)
   const planter=(side,v)=>local(593.95276,-188.63971,.14543828,-1+side*8.046,v)
   const wen=u=>local(458.456787,-86.760605,.164898708,u,0)
   const wenSide=(s,u)=>local(458.456787,-86.760605,.164898708,u,s*13.2)
   const routes=[
    ['盘城新街桥面',[333,-189],[326,-205],1.78],
    ['气象楼前庭',met(-60),met(-32.07),-8.3],
    ['文德楼入口',wen(62),wen(31),-8.3],
    ['文园支路',[-814, -113],[-814,-125],1.7],
    ['老校门',gate(-9),gate(9),2],
    ['门柱',gate(-9,3.02),gate(9,3.02),2,'老校门'],
    ['自动化',auto(36),auto(8),2],
    ['自动化顶梁',auto(36),auto(8),6,'学科3'],
    ['东柱廊',east(-8),east(8),3],
    ['文达',[316,-187.5],[347,-191.5],-7.6],
    ['文畅',[379,-9.6],[406,1],-8],
    ['桥面拱起',bridge(-11),bridge(11),-8.3,'聚贤桥'],
    ['聚贤桥',bridge(-11),bridge(11),-6.4],
    ['原南栏高度上方',bridge(0),local(623.41,-407.45,.1571,0,-3),-7.02],
    ['聚贤桥南栏',bridge(0),local(623.41,-407.45,.1571,0,-3),-7.78,'聚贤桥 · 石栏与题名板'],
    ['拱腹上缘',[625,-401],[623,-410],-9,'聚贤桥'],
    ['聚贤桥下南北向',[625,-401],[623,-413],-10.46],
    ['聚贤桥下北南向',[623,-413],[625,-401],-10.46],
    ['聚贤桥下西侧拱脚',[616,-401],[614.8,-410],-10.4,'聚贤桥'],
    ['群英河东岸栏',[648,-335],[656,-335],-9.31,'岸栏'],
    ['群英河西岸红道',[614.04,-379],[623.81,-343],-7.81],
    ['群英河东岸下层',[641.09,-386],[646.82,-364],-9.03],
    ['群英河北端西岸',[599.44,-466.14],[594.72,-478.43],-9.04],
    ['群英河北端东岸',[611.25,-468.29],[607.81,-481.31],-9.04],
    ['北段东岸护栏',[607.81,-481.31],[603,-481.31],-9.04,'北段沿河栏杆'],
    ['行政楼转角向北',[715.51,-110],[708.61,-145],-8.19],
    ['行政楼转角向南',[708.61,-145],[715.51,-110],-8.19],
    ['气象楼前水面',[688,-162],[677,-208],-10.56],
    ['行政楼南桥向北',[769.3,-49.2],[764.63,-84],-8.54],
    ['行政楼南桥向南',[764.63,-84],[769.3,-49.2],-8.54],
    ['沿河树下',[702.17,-185],[706.34,-164],-8.02],
    ['南河边界水下',[859,-32],[915,-15.9],-11.68],
    ['南河栏杆',[840,-39.88],[844,-54],-9.32,'水边护栏'],
    ['群英河低堰',[639,-330],[643,-313],-10.1],
    ['群英河低飞',[628,-390],[637,-355],-9.15],
    ['西岸护栏',[620,-390],[614,-390],-9.22,'西岸护栏'],
    ['西岸步道',[613.3,-390],[618.7,-370],-8.3],
    ['平台横索',[636,-333],[630,-333],-9.25,'平台'],
    ['赛场入口',[54,-77],[54,-94],4],
    ['东苑',[650,-100],[680,-100],-6],
    ['围墙',[1012,-263],[1030,-263],-9,'围墙'],
    ['宿舍连廊',[-842,-23],[-789,-23],3,'WY6-7'],
    ['宿舍间',[-770,-45],[-770,22],3],
    ['方鼎',[-247,51],[-247,41],1.6,'LIB-SOUTH']
   ]
   for(const side of [-1,1]){
     routes.push([side<0?'南阶西池':'南阶东池',planter(side,-34),planter(side,-29),-9.2,'南阶双侧花池'])
     for(const v of [-30,-27,-24,-21]){
       const [x,z]=planter(side,v)
       const h=f.world.ground(x,z,-5)
       if(!Number.isFinite(h)||Math.abs(h-(-10+.456+(v+31.72)*.333))>.01)
         throw Error('花池坡面 '+[side,v,h])
       const [u,w]=local(593.95276,-188.63971,.14543828,-1+side*6.982,v)
       const cheek=f.world.ground(u,w,-5)
       if(!Number.isFinite(cheek)||Math.abs(cheek-(-10+.701+(v+31.72)*.333))>.012)
         throw Error('翼墙连续性 '+[side,v,cheek])
     }
   }
   routes.push(['涂长望先生像',met(-73.1),local(593.95276,-188.63971,.14543828,-2.296,-82.21),-8.79,'涂长望'],
               ['气象楼石球',met(-54),met(-48),-9.26,'九枚石球'],
               ['友谊林路侧',[401,-77],[394,-110],-8.35],
               ['气象楼阶前横穿',planter(-1,-33),planter(1,-33),-8.3])
   const north=(u,v)=>local(382.7,-433.5,Math.PI/15,u,v)
   const deck=(u,v)=>local(630.56,-333,-74.7*Math.PI/180,u,v)
   routes.push(['南阶门前',met(-26),met(-12),-4.7,'气象楼 · 门楣和柱套'],
               ['文德楼门前',wen(29),wen(9),-4.54,'文德楼 · 门前'],
               ['文德楼南架空',wenSide(-1,19),wenSide(-1,2),-8.29],
               ['文德楼北架空',wenSide(1,19),wenSide(1,2),-8.29],
               ['文德楼东阶底',wen(37),wen(22),-9.12,'文德楼 · 门前'],
               ['前庭支路',[573,-106],[526,-98],-8.3],
               ['北门机动车道',north(7,-6),north(7,6),-8.2],
               ['北门取餐',north(-13,-5),north(-13,0),-8.8,'智能外卖柜'],
               ['平台侧栏',deck(0,2),deck(7,2),-9.27,'平台木栏'],
               ['河面下切',[628,-390],[637,-355],-10.60])
   const gym=(x,y)=>local(803.57182233,-348.600913,9.121*Math.PI/180,x,y)
   const studio=(x,y)=>local(-529.67,275.12,.14231,x,y)
   routes.push(['体育馆南阶前',gym(-14,-29),gym(14,-29),-8.3],
               ['体育馆雨棚下',gym(0,-12),gym(0,-3),-2],
               ['体育馆雨棚前沿',gym(0,-12),gym(0,-3),5.3,'体育馆 · 南幕墙'],
               ['体育馆架空层',gym(-40,-7.02),gym(46,-7.02),-8.3],
               ['见山园临水馆南墙',studio(0,-36),studio(0,-28),2,'JS-W'],
               ['图书馆西翼南窗',local(-254.866,-18.381,.12861,-35,-42),
                 local(-254.866,-18.381,.12861,-35,-32),7,'图书馆 · 南翼'])
   routes.push(['天鹅湖曲桥西段',[-655.13,53.68],[-646.09,48.27],1.51],
               ['天鹅湖曲桥中段',[-646.09,48.27],[-641.79,43.61],1.51],
               ['天鹅湖曲桥东段',[-637.56,41.041],[-625.48,40.974],1.51],
               ['天鹅湖西栏',[-638.97,41.898],[-642,37.2],1.07,'桥栏'],
               ['天鹅湖音乐台东桥',[-548.6,69.03],[-536.014,67.189],1.59])
   const eg=(x,y)=>local(1016.048,-293.127,84.25*Math.PI/180,x,y)
   routes.push(['东大门校名石',eg(0,-9),eg(0,1),-8.3,'校名石'],
               ['东大门貔貅柱',eg(9.46,-8),eg(9.46,5),-6,'东苑东门'],
               ['东大门球仪柱',eg(-5.66,-8),eg(-5.66,5),-6,'东苑东门'],
               ['东大门北口',eg(12.84,-12),eg(12.84,9),-8.3],
               ['东大门南口',eg(-12.84,9),eg(-12.84,-12),-8.3],
               ['东大门行人通道',eg(20.23,-8),eg(20.23,4),-8.19],
               ['东大门分流岛',eg(0,-20),eg(0,-7.5),-8.3],
               ['东大门花坛',eg(0,-9),eg(0,-5),-9.22,'花坛'])
   const yu=(x,y)=>local(-813.48592744,405.26658395,120.001*Math.PI/180,x,y)
   routes.push(['阅江楼台阶至门厅',yu(12,-40),yu(12,-22),1.9],
               ['阅江楼门厅柱脚',yu(16.263,-37),yu(16.263,-21),2.1,'阅江楼入口构件'],
               ['阅江楼廊下',yu(1,-23),yu(32,-23),2.2],
               ['阅江楼盆栽',yu(24.033,-35),yu(24.033,-25),1.51,'门外盆栽'],
               ['揽江楼北门台阶',yu(-42.92,4.34),yu(-54,4.34),5.48],
               ['揽江楼北门幕墙',yu(-48,4.34),yu(-57,4.34),5.96,'揽江楼'],
               ['揽江楼东门台阶',yu(-116.56,-35),yu(-116.56,-26),4.49])
   const tec=(x,y)=>local(-626.245274,339.41910,119.872*Math.PI/180,x,y)
   routes.push(['临江楼蓝梯上沿',tec(52.54,-42.39),tec(44,-37.1),6.69],
               ['临江楼高台回蓝梯',tec(42,-34.1),tec(52.21,-42.53),6.71],
               ['临江楼架空层',tec(-9.13,-30),tec(-9.13,-20),1.7],
               ['临江楼湖侧高台',tec(-18,-24.67),tec(-5,-24.67),6.68],
               ['临江楼低廊玻璃',tec(-9.01,-22),tec(-9.01,-11.21),1.7,'临水高台'])
   const academic=(x,y)=>local(-444.216,9.359,98.785*Math.PI/180,x,y)
   routes.push(['学科楼一至三号轴线',academic(0,-105),academic(0,29),1.7],
               ['学科楼三至一号轴线',academic(-1.8,29),academic(-1.8,-105),4.8],
               ['学科二号楼门',academic(-20.093,-97),academic(-20.093,-80),1.9,'学科2号楼'],
               ['学科一号楼门',academic(17.944,-97),academic(17.944,-80),1.9,'学科1号楼'])
   for(let i=-105;i<=31;i+=.0625){
     const [x,z]=academic(0,i),h=f.world.ground(x,z,1.31)
     if(h<.019||h>.092||!Number.isFinite(h))throw Error('架空通道地坪 '+[i,h])
   }
   const li=(x,y)=>local(-254.8664225,-18.38149786,7.369*Math.PI/180,x,y)
   routes.push(['图书馆南门外平台',li(0,-41),li(0,-23),2.12],
               ['图书馆南门玻璃',li(0,-29),li(0,-18),2.5,'南门幕墙'],
               ['图书馆柱脚',li(3.648,-30),li(3.648,-19),2.27,'内凹式柱廊'],
               ['图书馆南阶西钵',li(-7.381,-40),li(-7.381,-31),2.55,'花钵'],
               ['图书馆南阶东钵',li(7.381,-40),li(7.381,-31),2.55,'花钵'])
   const of=(x,y)=>local(209.03803,-274.78362,9.754*Math.PI/180,x,y)
   const sx=(x,y)=>local(217.52684,-138.583788,9.105*Math.PI/180,x,y)
   routes.push(['藕舫楼南侧车道',of(-31,-32.2),of(28,-32.2),1.7],
               ['藕舫楼檐下',of(-19.817,-27),of(-19.817,-19.14),2],
               ['藕舫楼檐下后墙',of(-19.817,-26),of(-19.817,-16.14),2,'藕舫楼'],
               ['藕舫楼西门',of(-48,-5.232),of(-31,-5.232),2.1,'藕舫楼'],
               ['藕舫楼内院',of(-26.573,-16.28),of(-26.573,-1.7),9.886],
               ['竺可桢先生像',sx(8.966,-60.71),sx(8.966,-52.14),2.9,'竺可桢'],
               ['尚贤楼南阶',sx(9.612,-41.914),sx(9.612,-8.817),2.1,'尚贤楼'])
   const cw=(x,y)=>local(28.001,-284.082,9.482*Math.PI/180,x,y)
   routes.push(['长望塔东路',cw(130,.2),cw(23,-.9),1.74],
               ['塔基台阶',cw(17,0),cw(3,0),1.57,'长望塔'],
               ['1960餐厅街道',cw(5.4,-40),cw(5.4,-107),1.7],
               ['1960餐厅东门',cw(4.51,-95.64),cw(-3.1,-95.64),1.9,'1960餐厅'],
               ['藕舫园月洞',cw(100.187,-2),cw(100.187,-13),1.12],
               ['藕舫园月洞肩部',cw(101.539,-2),cw(101.539,-8),1.12,'月洞门'],
               ['藕舫园北墙',cw(104,-2),cw(104,-9),1.5,'月洞门'],
               ['北辰楼台阶',cw(94.12,1),cw(94.12,11.7),1.703,'北辰楼'],
               ['长望楼北石球',cw(39.381,-1),cw(39.381,-8),.64,'石球'],
               ['启明楼西侧车道',cw(-10,18),cw(5,12),1.8])
   const store=(x,y)=>local(-144.60204506,49.74810944,-82.198*Math.PI/180,x,y)
   const [jx,jz]=store(19.53,95.2)
   const jd=(x,y)=>local(jx,jz,-134.398*Math.PI/180,x,y)
   routes.push(['沁园盲道',store(.65,-2),store(-.936,69),1.72],
               ['沁园十字路',store(9.17,4),store(9.17,110),1.72],
               ['沁园向南',store(1.82,79.58),store(37,77.06),1.72],
               ['有町檐下',jd(3.8,-4),jd(3.8,3.42),1.72,'1960'],
               ['有町门头',jd(3.8,-4),jd(3.8,1),3.94,'1960'],
               ['藕舫园东路北行',cw(135.09,-77.6),cw(135.09,2.1),1.71],
               ['藕舫园东路南行',cw(134.28,1.81),cw(134.28,-77.6),1.73],
               ['北辰楼坡道',cw(134.109,1.24),cw(134.109,15.65),1.791],
               ['北辰楼东翼窗',cw(131.75,5),cw(131.75,13.081),1.716,'北辰楼'])
   for(const [point,start,end,top,count] of [[v=>cw(132.41,v),9.44,11.51,.678,4],[v=>cw(135.87,v),9.44,11.51,.678,4],[met,-31.86,-17.9,-5.815,32],[wen,33.39,16.3,-5.514,32],[v=>gym(0,v),-26.3,-4.9,-3.7,42],[v=>yu(12,v),-34,-25,.795,5],[v=>yu(v,4.34),-43,-54.8,4.786,30],[v=>yu(-116.56,v),-32.82,-25.32,3.752,21],[v=>tec(-2.031,v),-38,-26,5.47,32],[v=>tec(-50.453,v),-16.82,-6.32,9.831,26],[v=>tec(-1.496,v),-20.3,-9.73,9.831,26],[v=>tec(45.723,v),-35.11,-25.27,9.831,26],[v=>li(0,v),-38,-23,1.44,9],[v=>li(-27.8,v),-40,-35.94,1.44,9],[v=>li(27.8,v),-40,-36.36,1.44,9],[v=>of(v,-5.232),-37,-33,1.036,7],[v=>sx(9.612,v),-15.8,-12,.92,6]]){
     let previous,steps=0
     for(let i=0;i<=240;i++){
       const [x,z]=point(start+(end-start)*i/240)
       const h=f.world.ground(x,z,top+.28)
       if(!Number.isFinite(h)||h<previous-.005||h>previous+.205)throw Error('台阶断面 '+[x,z,h])
       if(h>previous+.08)steps++
       previous=h
     }
     if(steps!==count||Math.abs(previous-top)>.01)throw Error('台阶级数或平台 '+[steps,previous])
   }
   const field=(x,y)=>local(-434.188,266.9555,98.355*Math.PI/180,x,y)
   routes.push(['田径场东侧通道',field(65.52,-127.26),field(65.52,-99.03),1.68],
               ['中苑看台北口',field(43,9.16),field(43,-19.6),1.73],
               ['中苑看台南口',field(-43,-19.01),field(-43,9.14),1.73],
               ['看台铁门',field(-3.18,9.28),field(-3.18,3.09),1.74,'看台'],
               ['中苑看台后场',field(-71.4,9.82),field(70.5,8.62),1.7],
               ['天鹅湖北桥西行',[-631.26,-71.39],[-684.618,-72.03],1.7],
               ['天鹅湖北桥东行',[-683.1,-69.4],[-631.5,-68.61],1.7],
               ['天鹅湖北桥步道',[-678.24,-77.153],[-636,-76.72],1.76],
               ['天鹅湖北桥石栏',[-664,-75.1],[-664,-80],1.041,'桥栏'],
               ['观测基地南侧',[-633.68,-70.9],[-577.82,-70.69],1.73],
               ['学科楼西桥',[-502.41,-73.445],[-468.82,-76.581],1.73],
               ['学科楼西桥南栏',[-484,-71.832],[-484,-65.624],1.06,'桥栏'],
               ['人才公寓南路',[-431.7,-83.31],[-307,-98.39],1.72],
               ['人才公寓停车带',[-411,-85.71],[-411,-89.23],1.1,'停靠'],
               ['图书馆北路',[-307.02,-96.21],[-174.451,-118.402],1.71])
   for(const [x,z] of [field(65.51,-108),field(-43,1),store(7.4,81.733),cw(135,-35.02),[-661,-72.243],[-485,-74.78]]){
     // Sample below the lintel inside the stand. Also check the overhead surface.
     const underStand=x===field(-43,1)[0]
     if(underStand&&Math.abs(f.world.ground(x,z)-2.975)>.005)throw Error('看台口梁底')
     const h=f.world.ground(x,z,1.8)
     if(!(h>-.01&&h<.2))throw Error('地表断点 '+[x,z,h])
     f.reset();f.p.set(x,h+(underStand?2:3),z);f.landing=true
     for(let i=0;i<130;i++)f.update(1/60,new Set())
     if(f.landing||Math.abs(f.altitude-.48)>.023||f.world.blocked(f.p))throw Error('航拍区降落 '+[x,z,f.altitude])
   }
   let lastRamp=.0399
   for(let j=0;j<=100;j++){
     const [x,z]=cw(134.109,8.45+j*.03)
     const h=f.world.ground(x,z,1.03)
     if(!Number.isFinite(h)||h<lastRamp-.004||h>lastRamp+.013)throw Error('北辰楼坡道断面 '+[j,h,lastRamp])
     lastRamp=h
   }
   if(Math.abs(lastRamp-.678)>.005)throw Error('北辰楼入口标高')
   for(const [label,point,start,end] of [['气象楼',metEast,-61,-31.9],['文德楼',wen,33.41,63]]){
     let maxStep=0,previous
     for(let i=start;i<end;i+=.05){
       const [x,z]=point(i)
       const ground=f.world.ground(x,z,-8.9)
       if(!Number.isFinite(ground)||ground< -10.01||ground> -9.89)
         throw Error([label,i,ground].join(' '))
       if(previous!==undefined)maxStep=Math.max(maxStep,Math.abs(previous-ground))
       previous=ground
     }
     if(maxStep>.021)throw Error(label+' 接缝 '+maxStep)
     const [x,z]=point((start+end)/2)
     f.reset();f.p.set(x,-7,z);f.landing=true
     for(let i=0;i<120;i++)f.update(1/60,new Set())
     if(f.landing||Math.abs(f.altitude-.48)>.01)throw Error(label+' 降落失败')
   }
   // The former back edge of the deck is now on a stair nosing. The landing
   // sphere touches the next riser before its centre reaches flat-ground height.
   if(Math.abs(f.world.ground(630.56,-333)+9.506)>.005)throw Error('平台梯级')
   f.reset();f.p.set(630.56,-6.506,-333);f.landing=true
   for(let i=0;i<120;i++)f.update(1/60,new Set())
   if(f.landing||f.altitude<.47||f.altitude>.53||f.world.blocked(f.p))throw Error('梯级降落')
   for(const [x,z,height] of [[628,-390,-11.43],[623.41,-407.45,-8.68],[...deck(0,2),-9.84],[617.9,-370,-8.921]]){
     if(Math.abs(f.world.ground(x,z)-height)>.005)throw Error('河桥地表 '+[x,z,f.world.ground(x,z)])
     f.reset();f.p.set(x,height+3,z);f.landing=true
     for(let i=0;i<120;i++)f.update(1/60,new Set())
     if(f.landing||Math.abs(f.altitude-.48)>.01)throw Error('河桥降落 '+[x,z,f.altitude])
   }
   // The south reach used to be above the lawn and fragmented by three road meshes.
   for(const [x,y] of [[859,32],[825,42],[768,62],[710,93],[684,176],[670,233],[644,331],[623.41,407.45]]){
     if(Math.abs(f.world.water(x,-y)+11.43)>.003)throw Error('群英河水位 '+[x,y,f.world.water(x,-y)])
   }
   for(const [x,y,expected] of [[710.9,132,-9.955],[769.4,46,-9.953],[703.79,141,-9.84],[700.176,143,-10.724]]){
     const floor=f.world.ground(x,-y)
     if(Math.abs(floor-expected)>.04)throw Error('南河断面 '+[x,y,expected,floor])
     f.reset();f.p.set(x,floor+2,-y);f.landing=true
     for(let i=0;i<120;i++)f.update(1/60,new Set())
     if(f.landing||Math.abs(f.altitude-.48)>.022)throw Error('南河自动降落 '+[x,y,f.altitude])
   }
   const bin=(x,y)=>local(-716.876612,374.59477,30.537*Math.PI/180,x,y)
   routes.push(
     ['滨江楼旗坪东侧',bin(25.1,-104),bin(25.1,-53),1.75],
     ['滨江楼旗坪西侧',bin(-23.3,-104),bin(-23.3,-53),1.75],
     ['滨江楼东西通路',bin(-32,-60.9),bin(32,-60.9),1.73],
     ['滨江楼东架空',bin(23.3,-45.6),bin(23.3,-19),1.31],
     ['滨江楼西架空',bin(-23.3,-45.6),bin(-23.3,-19),1.31],
     ['滨江楼入口上空',bin(0,-54),bin(0,-16),3.86],
     ['滨江楼连廊下',bin(0,-26),bin(0,-8),3.31,'滨江楼入口构件'],
     ['滨江楼旗台',bin(0,-65),bin(0,-70),1.1,'旗台'])
   {
     let prev=.07,steps=0
     for(let i=0;i<=280;i++){
       const [x,z]=bin(0,-36+i*.05),h=f.world.ground(x,z,2.9)
       if(!Number.isFinite(h)||h<prev-.008||h-prev>.184)throw Error('滨江楼台阶 '+[i,prev,h])
       if(h-prev>.139)steps++
       prev=h
     }
     if(steps!==12||Math.abs(prev-2.17)>.006)throw Error('滨江楼平台 '+[steps,prev])
     for(const [u,v,h] of [[25,-86,.039],[0,-49,.039],[0,-23,2.17],[23.51,-31,.039]]){
       const [x,z]=bin(u,v)
       f.reset();f.p.set(x,h+1.45,z);f.landing=true
       for(let i=0;i<85;i++)f.update(1/60,new Set())
       if(f.landing||f.world.blocked(f.p)||Math.abs(f.p.y-h-.48)>.015)throw Error('滨江楼降落 '+[u,v,f.p.y])
     }
   }
   // Crossings and both levels of the S8 entrance are independent. A ground
   // sample from the sky would hit the canopy rather than the landing.
   const station=(x,y)=>local(962.792,33.844,-12.74349*Math.PI/180,x,y)
   const sequence=(label,points,h,frame=(x,y)=>[x,-y])=>{
     const path=points.map(([x,y])=>frame(x,y))
     for(let i=1;i<path.length;i++)routes.push([label+' '+i,path[i-1],path[i],h])
   }
   routes.push(['站厅西向东',station(2,0),station(108,0),-.78],
               ['站厅东向西',station(108,0),station(2,0),-.77],
               ['站台桥下西车道',station(30,-35),station(30,35),-8.27],
               ['站台桥下西内侧',station(41,-33),station(41,35),-8.25],
               ['站台桥下东内侧',station(63,30),station(63,-31),-8.26],
               ['站台桥下东车道',station(73,34),station(73,-33),-8.25],
               ['站口小门',station(9.9,24.52),station(-.4,24.84),-8.25],
               ['东苑南河桥头',station(-.28,25),station(.51,40),-8.25],
               ['体育馆北门洞',[741.53,-483],[738.27,-509],-8.3],
               ['天鹅湖南短桥',[-536.4,67.27],[-548.4,69],1.73],
               ['湖心桥',[-625.48,40.97],[-637.54,41.04],1.73],
               ['群英河过街',[658.43,-218.81],[653.33,-229.14],-8.18],
               ['群英河北行',[653.33,-229.14],[651.66,-241.16],-8.18],
               ['西苑边路',[-1022.32,-106.69],[-993.24,-244.22],1.92])
   sequence('站口东门步行道',[[3.32,-25],[8.36,-24.55],[9.94,-21],[9.96,22],[11.2,33],[15,53],[16,66],[19,148],[22,253],[19,284]],-8.265,station)
   sequence('体育馆西北东环线',[[766.33,299.6],[763.42,321.87],[756.72,359.74],[747.24,426.43],[741.58,482.3],[752.24,486.79],[763.81,490.57],[805.12,496.38],[830.35,497.78],[838.66,453.35],[846.24,412.09],[860.53,308.77]],-8.25)
   sequence('1960南侧',[[ -13.313,-244.136],[31.047,-227.214],[35.714,-220.661],[36.412,-211.368]],1.75)
   sequence('1960南侧返回',[[36.412,-211.368],[35.714,-220.661],[31.047,-227.214],[-13.313,-244.136]],1.75)
   sequence('北门外侧',[[-204.23,338.6],[-205.639,357.023],[-206.05,362.7],[-206.46,370.12]],1.745)
   sequence('北门外侧返回',[[-190.66,370.09],[-190.648,356.269]],1.745)
   for(const [x,y] of [[-205.64,357.1],[-206,361.5],[-206.39,367.5],[-190.69,358.2],[-190.99,364.16],[-211,357.4],[-199,356.3]]){
     const floor=f.world.surface(x,-y,.35)
     if(Math.abs(floor.height-.045)>.012||!Number.isFinite(floor.height))throw Error('北门接路 '+[x,y,floor.height,floor.material])
   }
   sequence('文德楼环路',[[378.24,177],[385.66,137],[391.66,115],[401,74],[410.09,33.33],[415.49,8.05],[419.32,3.13],[432.62,-10.49],[441.45,-19.09],[448,-22.8],[454,-22.57],[462.1,-21],[472.1,-19.35],[495.24,-15.54],[531.24,-10],[535.1,-2.12],[525.57,60],[515.31,115],[503,192]],-8.25)
   const wende=(u,v)=>local(458.45679476,-86.76060773,99.448*Math.PI/180,u,v)
   for(const [a,b,v,count,target] of [[-103.2,-96,-4.67,22,-6.513],[17.08,10.85,18.193,20,-6.543],[-28.96,-36.2,47.5145,22,-13.311]]){
     let last=-9.923,steps=0
     const direction=Math.sign(target-last)
     for(let i=0;i<=320;i++){
       const [x,z]=wende(a+(b-a)*i/320,v)
       const h=f.world.ground(x,z,last+.312)
       const delta=(h-last)*direction
       if(!Number.isFinite(h)||delta<-.084||delta>.201)throw Error('文德楼梯 '+[v,i,x,z,h,last])
       if(delta>.103)steps++
       last=h
     }
     if(steps!==count||Math.abs(last-target)>.01)throw Error('文德楼平台 '+[v,steps,last])
   }
   sequence('临江湖滨',[
     [-605.38,-239.55],[-603.36,-251.24],[-603.7,-263.23],[-602.93,-275.19],[-598.72,-298.76],
     [-593.56,-309.58],[-588.94,-320.62],[-582.41,-330.58],[-577.63,-341.56],[-570,-364.3],
     [-567.24,-375.91],[-563.39,-387.23],[-561.09,-398.97],[-562.47,-410.88],[-564.83,-422.61],
     [-574.01,-429.87],[-584.62,-435.47],[-596.1,-438.65]],1.76)
   for(const [x,y,h] of [[-606.658,-195.27,-1.14],[-538.906,27.4615,-1.14],[-287.003,163.059,-.758],[132.112,254.188,-.212]]){
     const level=f.world.water(x,-y)
     if(!Number.isFinite(level)||Math.abs(level-h)>.005)throw Error('水面标高 '+[x,y,h,level])
   }
   for(const [u,v] of [[1.923,-21.804],[4.137,-16.179],[108.671,20.54]]){
     const end=v>0?2.276:-2.28,count=u===4.137?40:48
     let last=-9.956,steps=0
     for(let i=0;i<=500;i++){
       const [x,z]=station(u,v+(end-v)*i/500)
       const h=f.world.ground(x,z,last+.313)
       if(!Number.isFinite(h)||h<last-.006||h-last>.194)throw Error('地铁梯级 '+[u,i,x,z,h,last])
       if(h>last+.107)steps++
       last=h
     }
     if(steps!==count||Math.abs(last+2.468)>.01)throw Error('地铁梯台 '+[u,steps,last])
   }
   for(const [x,z,h] of [[...station(16,0),-2.468],[...station(30,0),-9.954],[...station(10,10),-9.938],
                            [747.24,-426.43,-9.964],[773.5,-492,-9.964],[-600.82,287,.052],[-588.94,320.62,.198],
                            [-591.73,257.28,.064],[-582.73,288.41,.064],[-577.33,317.48,.064],[-565.36,341.46,.064],[-552.39,376.88,.064]]){
     const h0=f.world.ground(x,z,h+.99)
     if(!Number.isFinite(h0)||Math.abs(h-h0)>.082)throw Error('岸边、北门或车站断面 '+[x,z,h0,h])
     f.reset();f.p.set(x,h+1.68,z);f.landing=true
     for(let i=0;i<110;i++)f.update(1/60,new Set())
     if(f.landing||f.world.blocked(f.p)||Math.abs(f.p.y-h-.48)>.085)throw Error('岸边、北门或车站降落 '+[x,z,f.p.y,h])
   }
   // E12 checks in Three.js X,Z metres. Use separate vertical probes for
   // stairs and landing pads, never cast through roofs to the floor below.
   for(const [name,points,h] of [
     ['文17门外',[[-851.76,-272.12],[-851.35,-278.41]],1.93],
     ['文10门阶',[[-762.3,-27.31],[-754.13,-28.05],[-748.63,-28.367]],2.11],
     ['见山园至木栈道',[[-520.5,309.16],[-536.29,310.14],[-539.43,310.14],[-545.8,310.14]],2.22],
     ['基嘉至明德',[[184.799,-171.58],[181.42,-194.82],[179.1,-205.66],[176.12,-218.67],[174.33,-228.621]],1.72],
     ['文达南侧走道',[[327.46,-181.94],[332.28,-182.61],[339.89,-183.69]],-8.88],
     ['文达北侧走道',[[325.78,-194.8],[330.7,-195.43],[338.02,-196.69]],-8.88],
     ['滨江楼北步道',[[-756,-309],[-748.1,-325.65],[-741,-333.4]],1.77]
   ]){
     sequence(name,points,h,(x,z)=>[x,z])
     sequence(name+'返回',points.slice().reverse(),h,(x,z)=>[x,z])
   }
   for(const [x,z,y]of [[-545.8,310.14,.017],[-748.63,-28.367,.998],[-851.76,-272.12,.497],[179.1,-205.66,.046]]){
     f.reset();f.p.set(x,y+1.72,z);f.landing=true
     for(let j=0;j<120;j++)f.update(1/60,new Set())
     if(f.landing||f.world.blocked(f.p)||Math.abs(f.p.y-y-.48)>.064)throw Error('E12 自动降落 '+[x,z,f.p.y,y])
   }
   for(const [a,b,lo,hi,n]of [
     [[-545.8,310.14],[-539.42,310.14],.017,1.116,7],
     [[-754.13,-28.05],[-748.63,-28.367],.062,.998,6]
   ]){
     let steps=0,last=lo
     for(let i=1;i<=220;i++){
       const t=i/220,x=a[0]*(1-t)+b[0]*t,z=a[1]*(1-t)+b[1]*t
       const h=f.world.ground(x,z,last+.22)
       if(!Number.isFinite(h)||h<last-.021||h-last>.172)throw Error('E12 梯级 '+[x,z,h,last])
       if(h-last>.118)steps++
       last=h
     }
     if(n!==steps||Math.abs(last-hi)>.012)throw Error('E12 平台 '+[a,steps,last])
   }
   return routes.map(([name,[x,z],[a,b],y,expect])=>{
     f.reset();f.p.set(x,y,z);f.yaw=Math.atan2(x-a,z-b)
     const length=Math.hypot(a-x,b-z),keys=new Set(['KeyW'])
     const inside=f.world.contact(f.p,.48)?.name
     let hit='',ms=0
     for(let i=0;i<Math.ceil(length/(f.speed*.1))+3;i++){
       const remaining=length-Math.hypot(f.p.x-x,f.p.z-z)
       f.update(Math.min(.1,remaining/f.speed),keys);ms+=f.cost
       if(f.hit){hit=f.hit.name;break}
       if(Math.hypot(f.p.x-x,f.p.z-z)>=length-.01)break
     }
     return [name,inside||'-',hit||'-',f.p.toArray().map(v=>v.toFixed(1)).join(','),f.altitude.toFixed(2),ms.toFixed(2),!inside&&Number.isFinite(f.altitude)&&(expect?hit.includes(expect):!hit&&Math.hypot(f.p.x-x,f.p.z-z)>=length-.01)]
   })
 })
 console.table(rows)
 await p.click('#start')
 await p.waitForSelector('main',{state:'hidden'})
 await p.keyboard.press('b')
 await p.evaluate(()=>{flight.reset();flight.p.set(-247,1.6,49);flight.pitch=0})
 await p.keyboard.down('w')
 await p.waitForFunction(()=>document.querySelector('#info').textContent.includes('LIB-SOUTH'),null,{timeout:5000})
 await p.screenshot({path:'../.work/stage4/debug.jpg'})
 await p.keyboard.press('n')
 await p.waitForFunction(()=>flight.p.z<43,null,{timeout:5000})
 await p.keyboard.up('w')
 assert(await p.evaluate(()=>flight.free&&flight.debug&&!document.querySelector('#info').hidden))
 await p.keyboard.press('r')
 assert(await p.evaluate(()=>!flight.free))
 const checks=await p.evaluate(()=>{
   const f=flight
   f.reset()
   for(let i=0;i<700;i++)f.update(1/60,new Set(['KeyW']))
   const slide=Math.abs(f.p.x+247)>1&&f.p.z>0&&f.p.z<5&&!f.world.blocked(f.p)
   f.update(.1,new Set(['KeyF']))
   const hover=f.velocity.length()===0
   f.reset()
   f.p.set(330,-8,-189.1);f.landing=true
   for(let i=0;i<150;i++)f.update(1/60,new Set())
   return [slide,hover,!f.landing&&f.altitude<.6&&f.p.y<-10]
 })
 assert.deepEqual(checks,[true,true,true])
 assert(rows.every(row=>row.at(-1)))
}finally{server?.close();await browser.close()}
