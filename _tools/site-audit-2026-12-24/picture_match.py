"""Every size of a picture must be the same picture. Finds <picture> sets where one size shows something else.
Usage: python3 picture_match.py   (exit 1 if any mismatch)
The marketing page's see-through icons are skipped (jpg copy has a filled background)."""
import re,glob,os,sys
from multiprocessing import Pool
from PIL import Image
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
def sig(p):
    try:
        im=Image.open('.'+p); a=im.width/im.height; r=im.convert('RGBA'); im=Image.new('RGB',im.size,'white'); im.paste(r,(0,0),r)
        g=np.asarray(im.convert('L').resize((24,24)),float); return p,(a,(g-g.mean())/(g.std()+1e-6))
    except Exception as e: return p,None
sets={}
for f in glob.glob('**/*.html',recursive=True):
    if f.startswith('_tools'): continue
    t=open(f,errors='ignore').read()
    for m in re.finditer(r'<picture.*?</picture>',t,re.S):
        im=re.search(r'<img[^>]*?\ssrc="([^"]+)"',m[0])
        if not im or '${' in im[1]: continue
        # media= sources may be art-directed on purpose, skip them
        src=[s for s in re.findall(r'<source[^>]*>',m[0]) if 'media=' not in s]
        v={im[1].split('?')[0]}
        for s in src+[re.search(r'<img[^>]*>',m[0])[0]]:
            q=re.search(r'srcset="([^"]+)"',s)
            if q: v|={x.strip().split(' ')[0].split('?')[0] for x in q[1].split(',')}
        a=re.search(r'<a [^>]*href="(/img/[^"]+)"[^>]*>\s*$',t[max(0,m.start()-600):m.start()])
        if a: v.add(a[1])
        sets.setdefault((im[1].split('?')[0],tuple(sorted(x for x in v if x.startswith('/')))),set()).add(f)
if __name__=='__main__':
    allp={p for _,v in sets for p in v}
    with Pool() as p: S=dict(p.imap_unordered(sig,allp,16))
    bad=0
    for (b,v),pages in sorted(sets.items()):
        if not S.get(b): print('MISSING',b,sorted(pages)[:2]); bad+=1; continue
        for x in v:
            if not S.get(x): print('MISSING',x,sorted(pages)[:2]); bad+=1; continue
            c=float((S[b][1]*S[x][1]).mean()); r=S[x][0]/S[b][0]
            if c<.88 and not (pages=={'marketing/studio/index.html'}): print(f'DIFF corr={c:.2f} ratio={r:.2f}',b,'<>',x,sorted(pages)[:3]); bad+=1
    print(len(sets),'pictures',len(allp),'files',bad,'problems'); sys.exit(bool(bad))
