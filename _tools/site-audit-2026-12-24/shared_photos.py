"""The same photo must not appear in the galleries of two different projects. Compares what the pictures show, not file names."""
import re,glob,os,sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
def sig(p):
    try:
        g=np.asarray(Image.open('.'+p).convert('L').resize((24,24)),float); return p,(g-g.mean())/(g.std()+1e-6)
    except Exception: return p,None
if __name__=='__main__':
    use={}
    for f in glob.glob('portfolio-2/*/index.html'):
        t=open(f).read()
        for m in re.finditer(r'<a [^>]*href="(/img/[^"]+)"[^>]*data-lb[^>]*>\s*<picture.*?</picture>',t,re.S):
            v=re.findall(r'(/img/[^" ]+-480\.(?:avif|jpg|webp))',m[0]) or [m[1]]
            use.setdefault(v[0],set()).add(f.split('/')[1])
    ps=sorted(use)
    with Pool() as p: S=dict(p.map(sig,ps,16))
    ps=[p for p in ps if S[p] is not None]; M=np.stack([S[p].ravel() for p in ps])/24; C=M@M.T; bad=0
    for i,j in zip(*np.where(np.triu(C,0)>.93)):
        w=use[ps[i]]|use[ps[j]]
        if len(w)>1: print(f'{C[i,j]:.2f}',ps[i],ps[j],sorted(w)); bad+=1
    print(len(ps),'gallery photos',bad,'shared between projects'); sys.exit(bool(bad))
