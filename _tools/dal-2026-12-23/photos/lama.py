import numpy as np, cv2, onnxruntime as ort
from PIL import Image
_s=None
def lama(im, mask, box):
    """im PIL RGB, mask bool array full-size, box=(x0,y0,x1,y1) crop to process"""
    global _s
    if _s is None: _s=ort.InferenceSession('/tmp/claude-0/ph/lama.onnx')
    x0,y0,x1,y1=box
    a=np.asarray(im)
    c=a[y0:y1,x0:x1]; mk=mask[y0:y1,x0:x1].astype(np.uint8)
    h,w=c.shape[:2]
    ci=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    mi=(cv2.resize(mk*255,(512,512),interpolation=cv2.INTER_NEAREST)>127).astype(np.float32)
    mi=cv2.dilate(mi,np.ones((3,3),np.uint8))
    o=_s.run(None,{'image':ci.transpose(2,0,1)[None],'mask':mi[None,None]})[0][0].transpose(1,2,0)
    if o.max()<=1.5: o=o*255
    o=cv2.resize(o.clip(0,255).astype(np.uint8),(w,h),interpolation=cv2.INTER_CUBIC)
    f=cv2.GaussianBlur(mk.astype(np.float32),(0,0),2)
    f=np.maximum(f,mk)[...,None]
    out=a.copy()
    out[y0:y1,x0:x1]=(c*(1-f)+o*f).astype(np.uint8)
    return Image.fromarray(out)
