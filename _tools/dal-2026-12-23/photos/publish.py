import glob,re,subprocess,os
from PIL import Image
jobs=[('img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-01','/tmp/claude-0/ph/out/ih01.png'),
('img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-14','/tmp/claude-0/ph/out/ih14.png'),
('img/2026/11/goshen/goshen-port-moody-04197','/tmp/claude-0/ph/out/go97.png'),
('img/2026/12/coastal-care-lab/site-01','/tmp/claude-0/ph/out/cc01.png'),
('img/2026/12/coastal-care-lab/site-09','/tmp/claude-0/ph/out/cc09.png')]
html=glob.glob('**/*.html',recursive=True)+glob.glob('*.html')
html=sorted(set(html))
rep={}
for base,master in jobs:
    M=Image.open(master).convert('RGB')
    for f in glob.glob(base+'-*'):
        mm=re.match(re.escape(base)+r'-(\d+)\.(jpg|webp|avif)$',f)
        if not mm: continue
        w,ext=int(mm[1]),mm[2]
        o=Image.open(f); size=o.size
        nb=base+'-clean'; nf=f'{nb}-{w}.{ext}'
        im=M.resize(size,Image.LANCZOS)
        kw={'jpg':dict(quality=86,optimize=True,progressive=True),'webp':dict(quality=82),'avif':dict(quality=62)}[ext]
        im.save(nf,**kw)
        rep['/'+f]='/'+nf
        print(nf,size)
cnt=0
for h in html:
    s=open(h).read(); t=s
    for a,b in rep.items(): t=t.replace(a,b)
    if t!=s: open(h,'w').write(t); cnt+=1
print('html changed',cnt)
