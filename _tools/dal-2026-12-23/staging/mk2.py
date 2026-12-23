import torch,numpy as np,cv2
from spandrel import ModelLoader
from PIL import Image, ImageFilter
torch.set_num_threads(4)
m=ModelLoader().load_from_file('/tmp/claude-0/sr/realesr-general-x4v3.pth').model.eval()
R='/home/user/medico-website/img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-'
def sr(im):
    a=np.asarray(im).astype(np.float32)/255; H,W=a.shape[:2]; x=torch.from_numpy(a).permute(2,0,1)[None]; T=256;P=16
    o=np.zeros((H*4,W*4,3),np.float32)
    with torch.no_grad():
      for y in range(0,H,T):
        for x0 in range(0,W,T):
          y1,x1=max(0,y-P),max(0,x0-P);y2,x2=min(H,y+T+P),min(W,x0+T+P)
          r=m(x[:,:,y1:y2,x1:x2])[0].permute(1,2,0).numpy()
          o[y*4:min(H,y+T)*4,x0*4:min(W,x0+T)*4]=r[(y-y1)*4:(y-y1+min(T,H-y))*4,(x0-x1)*4:(x0-x1+min(T,W-x0))*4]
    return Image.fromarray((o.clip(0,1)*255+.5).astype(np.uint8))
import sys
for n,f in [tuple(a.split(':')) for a in sys.argv[1:]]:
    c=Image.open(f).convert('RGB'); o=Image.open(R+n+'-1440.jpg').convert('RGB')
    d=np.abs(np.asarray(c,int)-np.asarray(o,int)).sum(2)>6
    ys,xs=np.where(d); x0,y0,x1,y1=max(0,xs.min()-40),max(0,ys.min()-40),min(1440,xs.max()+40),min(o.size[1],ys.max()+40)
    mk=cv2.dilate(d.astype('uint8'),np.ones((9,9),np.uint8))*255
    big=Image.open(R+n+'-2560.avif').convert('RGB'); W,H=big.size; k=W/1440
    up=sr(c.crop((x0,y0,x1,y1))).resize((round((x1-x0)*k),round((y1-y0)*k)),Image.LANCZOS)
    layer=big.copy(); layer.paste(up,(round(x0*k),round(y0*k)))
    al=Image.fromarray(mk).resize((W,H),Image.BILINEAR).filter(ImageFilter.GaussianBlur(4))
    Image.composite(layer,big,al).save(f'st_{n}_2560.png'); print(n,(x0,y0,x1,y1),big.size)
