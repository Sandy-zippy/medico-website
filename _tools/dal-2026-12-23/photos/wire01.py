import sys, numpy as np, cv2
sys.path.insert(0,"/tmp/claude-0/ph"); from inp import inpaint
from PIL import Image, ImageFilter
im=Image.open('img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-01-2560.avif').convert('RGB')
g=np.asarray(im.convert('L')).astype(int)
bg=cv2.medianBlur(np.asarray(im.convert('L')),61).astype(int)
m=np.zeros(g.shape,bool)
# ceiling conduit: core = clearly dark; then grow into its shadow
core=np.zeros_like(m); core[0:566,1125:1350]=g[0:566,1125:1350]<150
grow=cv2.dilate(core.astype('uint8'),np.ones((41,41),'uint8'))>0
shadow=(bg-g)>4
xs=np.arange(g.shape[1])[None,:]; m|= core | (grow & shadow & (np.arange(g.shape[0])[:,None]<566) & (xs>=1125))
c=np.zeros_like(m); c[884:935,975:1048]=g[884:935,975:1048]<110; m|=c
t=np.zeros_like(m); t[140:280,1940:2080]=g[140:280,1940:2080]<150; m|=t
mi=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(9))
r=inpaint(im,mi,9)
r.save('/tmp/claude-0/ph/out/ih01.png')
a=im.crop((850,0,1450,1000)); b=r.crop((850,0,1450,1000))
s=Image.new('RGB',(1200,1000));s.paste(a,(0,0));s.paste(b,(600,0));s.save('/tmp/claude-0/ph/out/cmp01.jpg')
