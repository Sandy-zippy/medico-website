"""A room photo labelled "Room: Clinic" must show that clinic: its picture has to be in that project's own page."""
import re,glob,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shared_photos import sig
import html
proj={}
for f in glob.glob('portfolio-2/*/index.html')+glob.glob('pharmacy-clean-rooms/projects/*/index.html'):
    t=open(f).read(); h=re.search(r'<h1.*?</h1>',t,re.S)
    if h: n=' '.join(html.unescape(re.sub(r'<[^>]+>',' ',h[0])).split()); proj.setdefault(n,set()).update(re.findall(r'<img[^>]*?src="(/img/[^"]+)"',t))
norm=lambda s:re.sub(r'[^a-z]','',s.lower())
cache={}
def g(p):
    if p not in cache: cache[p]=sig(p)[1]
    return cache[p]
bad=n=0
for f in glob.glob('**/index.html',recursive=True):
    t=open(f).read()
    for m in re.finditer(r'<img[^>]*?src="(/img/[^"]+)"[^>]*></picture><span class="zs-rp-t"[^>]*>([^<]*)',t):
        n+=1; lab=html.unescape(m[2]); c=norm(lab.split(':')[-1])
        k=[p for p in proj if c and (c in norm(p) or norm(p) in c)]
        if not k: print('no project page',f,lab,m[1]); continue
        a=g(m[1]); 
        if a is None or max(((a*g(x)).mean() for p in k for x in proj[p] if g(x) is not None),default=0)<.88: print('NOT THERE',f,lab,m[1]); bad+=1
print(n,'labelled photos',bad,'wrong'); sys.exit(bool(bad))
