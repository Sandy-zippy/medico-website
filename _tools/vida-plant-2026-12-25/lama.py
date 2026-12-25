import cv2,numpy as np,onnxruntime as ort,sys
a=cv2.imread(sys.argv[1]); m=cv2.imread(sys.argv[2],0); X0,Y0,S=map(int,sys.argv[3].split(',')); out=sys.argv[4]
s=ort.InferenceSession('/tmp/vida/lama.onnx')
c=a[Y0:Y0+S,X0:X0+S]; mc=m[Y0:Y0+S,X0:X0+S]
ci=cv2.resize(cv2.cvtColor(c,cv2.COLOR_BGR2RGB),(512,512),interpolation=cv2.INTER_AREA).astype(np.float32)/255
mi=(cv2.resize(mc,(512,512),interpolation=cv2.INTER_NEAREST)>127).astype(np.float32)
r=s.run(None,{'image':ci.transpose(2,0,1)[None],'mask':mi[None,None]})[0][0].transpose(1,2,0)
if r.max()>2: r=r/255.
r=cv2.cvtColor(np.clip(r*255,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)
r=cv2.resize(r,(S,S),interpolation=cv2.INTER_CUBIC).astype(np.float32)
# add back fine grain from photo statistics (light noise)
mm=cv2.GaussianBlur((mc>127).astype(np.float32),(0,0),2.5)[...,None]
o=a.copy().astype(np.float32); o[Y0:Y0+S,X0:X0+S]=c*(1-mm)+r*mm
cv2.imwrite(out,np.clip(o,0,255).astype(np.uint8)); print('ok')
