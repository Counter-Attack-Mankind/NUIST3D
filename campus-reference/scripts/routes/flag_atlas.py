"""Rasterise a fixed MIT-licensed vector subset as a single shared colour map.
The arrangement is illustrative. The source footage does not document the roster.
"""
from pathlib import Path
import hashlib,base64,tarfile
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
b=Path('.work/routes')
# Flags visible at M185 include Thailand, Kenya, Zimbabwe, and Spain.
flags="""dz ao bj bw bf bi cv cm cf td km cg cd ci dj eg gq er sz et ga gm gh gn gw ke ls
lr ly mg mw ml mr mu ma mz na ne ng rw st sn sc sl so za ss sd tz tg tn ug zm zw
ar bs bb bz bo br ca cl co cr cu dm do ec sv gd gt gy ht hn jm mx ni pa py pe
kn lc vc sr tt us uy ve am az bh bd bt bn kh ge in id ir iq il jp jo kz kw kg la lb my mv mn mm
np om pk ph qa sa sg kr lk sy tj th tl tr tm ae uz vn ye al at be ba bg hr cy cz dk fi fr de gr hu ie
it lu nl no pl pt ro es se ch gb au fj nz pg ws to vu sb rs ua de ru lt ee lv by mt is md sk si mk me""".split()
# Two wings and three taller standards. Preserve a stable illustrative order.
flags=list(dict.fromkeys(flags))[:154]+['un','cn','un']
assert len(flags)==157
def main():
    f=b/'flag-icons-7.3.2.tar.gz'
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='6a5497e1029e66415c3941a5e5ee001944b0a7e46bf365c6d5a91a033acee87e'
    name='flag-icons-7.3.2/'
    with tarfile.open(f) as tf,sync_playwright()as pw:
        raw=lambda file:tf.extractfile(name+file).read()
        (Path('web/public')/'flag-icons-LICENSE.txt').write_bytes(b'flag-icons 7.3.2 (https://github.com/lipis/flag-icons)\n'+raw('LICENSE'))
        browser=pw.chromium.launch(channel="chrome",headless=True)
        p=browser.new_page()
        p.route('**/*',lambda r:r.abort())
        out=Image.new('RGB',(2048,1024))
        for i,k in enumerate(flags):
            svg=base64.b64encode(raw('flags/4x3/'+k+'.svg')).decode()
            data=p.evaluate("""async s=>{
                const img=new Image();img.src='data:image/svg+xml;base64,'+s;await img.decode()
                const c=document.createElement('canvas');c.width=480;c.height=354;
                const ctx=c.getContext('2d');ctx.fillStyle='#f9f9f8';ctx.fillRect(0,0,480,354)
                ctx.drawImage(img,0,0,480,354);return c.toDataURL().split(',')[1]}""",svg)
            im=Image.open(BytesIO(base64.b64decode(data))).convert('RGB').resize((120,94),Image.Resampling.LANCZOS)
            v=np.pad(np.asarray(im),((4,4),(4,4),(0,0)),mode='edge')
            out.paste(Image.fromarray(v),(i%16*128,i//16*102))
        out.save(b/'R11_flags.png',optimize=True)
        browser.close()
if __name__=='__main__':main()
