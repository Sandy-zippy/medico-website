import os,re,glob,subprocess
from PIL import Image
R='/home/user/medico-website'; os.chdir(R)
X='/tmp/claude-0/ph/labs/'
OUT='img/2026/12/coastal-care-lab/clean'; os.makedirs(OUT,exist_ok=True)
def crop(src,ratio,cx):
    im=Image.open(src).convert('RGB'); W,H=im.size
    if W/H>ratio: w=int(H*ratio); x=int(min(max(cx*W-w/2,0),W-w)); return im.crop((x,0,x+w,H))
    h=int(W/ratio); y=(H-h)//2; return im.crop((0,y,W,y+h))
# (old base, new name, source, cx, caption-old, caption-new, alt-old-regex, alt-new)
JOBS=[('site-08','cl-pod',X+'lab-pod-x2.png',0.55),
      ('site-07','cl-hoods',X+'guides-banner-x2.png',0.6),
      ('site-05','cl-ante',X+'lab-ante-x2.png',0.6),
      ('site-06','cl-room',X+'lab-hero-x2.png',0.6)]
D='img/2026/12/coastal-care-lab/'
for old,new,src,cx in JOBS:
    files=[f for f in os.listdir(D) if re.match(re.escape(old)+r'-\d+\.(jpg|webp|avif)$',f)]
    w0,h0=Image.open(D+files[0]).size
    c=crop(src,w0/h0,cx)
    for f in files:
        sz=Image.open(D+f).size; ext=f.rsplit('.',1)[1]; wv=f.split('-')[-1].split('.')[0]
        im=c.resize(sz,Image.LANCZOS)
        kw={'jpg':dict(quality=86,optimize=True,progressive=True),'webp':dict(quality=82),'avif':dict(quality=62)}[ext]
        im.save(f'{OUT}/{new}-{wv}.{ext}',**kw)
    print(old,'->',new,len(files))
