"""Build a local-only evidence viewer after web/compare.mjs before/final --east."""
import json, re
from html import escape
from pathlib import Path
from urllib.parse import unquote
root=Path(__file__).resolve().parents[1]
work=root/'.work/e5'
library=root/'references/校园实景'
sources=json.loads((library/'来源索引.json').read_bytes())
views=[
 ('met','气象楼南面','0baf2fc45e605a198b2005f3bf4e0fbd789156cfa00fd979cd8d2aa1c771ef5c','核对立柱、球墩、铺地和侧池。'),
 ('stairs','南阶东侧','c23450aaa31342809a1dc58bc3f9104ef60d88ee8b8b9dd585b24049789cc258','扶手、雨棚格栅和斜墙。踏步数及字形待核。'),
 ('court','前庭望向气象楼','e38791c92b3d70e09c6e4ffaa0146adad6b0f5ffaffa169289e3a1db951b3376','雕塑保留原轮廓。检查环形花坛开口、树冠与视线。'),
 ('axis','南侧轴线','44729d9db2de9537e2fa7c6e7b52776d4aa17b0fd58431613b360eda3d1cf76a','实景更靠近雕像。停车线与灯位为估计。'),
 ('entry','入口上方','c30d227aa6f90779dea29864404273064c8d35733840c95686d95db75c566c73','照片只比对铺地与绿化边界。'),
 ('high','东苑俯视',None,'观察轴线、前庭与草地关系。'),
 ('cross','两楼间道路','9c1128f3c6ee4e9290aec5f042b1b86c44908b82241355f9b7dd6fdf1c1b8bc7','方向和路段可能有偏差，标线、车位及树距待复核。'),
 ('wen','文德楼东入口','b12cf9c181de04bb931ca64f89c2551154381a829eaa8078bff480d1befce7d0','对照挑檐和两侧停放区，车辆为示意。'),
 ('wenDoor','文德楼广阶','c64dcea8f4b0822ba911f4f11045f13699dd6d245930208bbbbcc8679700c20f','保留退入的玻璃门。门厅内部未复原。'),
 ('path','沿河慢行道','e9e8286f33ac2cb64fe8109461e9b445d1c3f057437701774209dcc1a5572043','垂枝、红色铺装与横栏。坡草地断面待测。'),
 ('platform','群英河平台','f9146e1a3972c8f4c992fe715fa3fdbf71d1f207a30947e59a92b3e86975e687','对照承台、栏板和块石。照片中跌水位置未定，未添加。'),
 ('summit','聚贤桥','392ee6fd953a0bffc2a93101a82e1b406fa02f2509fbeff755d6f769d7be913b','核对桥名、石栏、岸线。桥孔待补。'),
 ('dorm','宿舍外侧',None,'仅调整外墙、窗带与阳台材质。'),
 ('canteen','厚善园','40fc9f31237f94a44f7a7d61248e6c164098af506f4c5c02ba937e5e2dc11fd8','核对外倾弧面与金属分格。实景取景更靠右。'),
 ('north','东苑北门','aae4b0491d31d9d80e8b651d644373c2175e321e3f8877e6ae847db71915b8cb','实景为夜间。柜体数量与门外道路待核。'),
 ('shops','信大藕遇',None,'缺东苑商铺外立面照片。现为门框与栏杆示意。')]
def stats(file):
    raw=(work/file).read_bytes()
    text=raw.decode('utf16' if raw.startswith(b'\xff\xfe') else 'utf8')
    matches=re.findall(r'(?m)^(\w+) \{\s*ms: ([\d.]+),\s*calls: (\d+),\s*triangles: (\d+),\s*heap: (\d+),\s*blocked: (\w+)',text)
    assert len(matches)==len(views) and all(m[-1]=='false' for m in matches)
    return {k:(float(ms),int(c),int(t),int(h)) for k,ms,c,t,h,_ in matches}
before,after=stats('before.log'),stats('final.log')
html=['''<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>东苑 · 实景与模型</title>
<style>
body{margin:auto;background:#111c22;color:#edf5ef;font:16px/1.6 system-ui;padding:0 3vw 5em}h1{margin-bottom:0}h2{margin:0}p,small{color:#b5c9ca}a{color:#84e2cc;text-decoration:none}nav{position:sticky;top:0;background:#111c22ee;display:flex;gap:1.3em;overflow:auto;white-space:nowrap;padding:.9em 0;border-block:1px solid #37525a}section{padding:2em 0;border-bottom:1px solid #37525a;scroll-margin-top:4em}article{display:grid;grid-template-columns:repeat(3,1fr);gap:1vw}img{width:100%;aspect-ratio:16/9;object-fit:contain;background:#081115;display:block;margin-bottom:.4em}small{display:block}figure{margin:0}button{cursor:pointer;background:#274047;border:0;border-radius:6px;padding:.5em 1em;color:white}body.pair article{grid-template-columns:1fr 1fr}.pair figure:first-child{display:none}@media(max-width:900px){article,body.pair article{grid-template-columns:1fr}}
</style><h1>东苑 · 实景与模型</h1><p>2024–2025 南京本部　/　16 个 Chrome 固定机位　/　仅供本地研究</p>
<p>修改前后使用同一机位。实景未经相机标定，点击图片查看原图。日期空缺用“未知”标记。</p>
<button onclick="document.body.classList.toggle('pair')">显示或隐藏实景</button>　<a href="../../references/校园实景/打开审核.html">进入资料审核</a><nav>''']
html.extend(f'<a href="#{key}">{title}</a>' for key,title,*_ in views)
html.append('</nav>')
rows=[]
def picture(path,label):
    return f'<figure><a target="_blank" href="{path}"><img loading="lazy" alt="{label}" src="{path}"></a>{label}'
for key,title,idx,detail in views:
    html.append(f'<section id="{key}"><h2>{title}</h2><p>{detail} <a href="http://localhost:5173/?east={key}" target="_blank">在本机漫游中打开 ↗</a></p><article>')
    if idx is None:
        html.append('<figure>暂无可比的同方向实景</figure>')
    else:
        s=next(row for row in sources if row['key']==idx)
        assert (library/unquote(s['src'])).is_file() and s['kind']=='实景'
        src=escape(s['src'])
        html.append(picture('../../references/校园实景/'+src,'实景 · '+escape(s['name']))+
            f'''<small>拍摄 {escape(s['captured'] or '未知')}　发布 {escape(s['published'] or '未知')}　<a href="{escape(s['url'])}">来源</a></small></figure>''')
    row=[title]
    for folder,label,data in [('before','修改前',before),('final','修改后',after)]:
        path=folder+'/'+key+'.jpg'
        assert (work/path).is_file()
        ms,c,t,h=data[key]
        values=[f'{ms:.2f}',str(round(1000/ms)),str(c),str(t),f'{h/1e6:.1f}']
        row.append(' / '.join(values))
        html.append(picture(path,label)+f'<small>{ms:.2f} ms　{1000/ms:.0f} FPS　{c} 次绘制　{t:,} 三角形　JS {h/1e6:.0f} MB</small></figure>')
    rows.append('| '+' | '.join(row)+' |')
    html.append('</article></section>')
(work/'compare.html').write_text('\n'.join(html)+'</html>',encoding='utf8')
(work/'table.md').write_text('\n'.join(rows),encoding='utf8')
print(len(rows), 'views')
