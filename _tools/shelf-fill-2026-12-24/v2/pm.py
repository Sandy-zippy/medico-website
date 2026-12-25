# product-local merge: python3 pm.py RDIR FJPG BASEIMG OUT [near_px] [shadow_strength]
import cv2,numpy as np,sys
R,F,B,O=sys.argv[1:5]; near=int(sys.argv[5]) if len(sys.argv)>5 else 70; st=float(sys.argv[6]) if len(sys.argv)>6 else 1.0
b=cv2.imread(B).astype(np.float32); H,W=b.shape[:2]
f=cv2.resize(cv2.imread(F),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
p=cv2.imread(R+'/prod.png',cv2.IMREAD_UNCHANGED); s=cv2.imread(R+'/shad.png',cv2.IMREAD_UNCHANGED).astype(np.float32); q=cv2.imread(R+'/base.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
a=(p[...,3]>1500).astype(np.uint8)
r=(s[...,:3].mean(2)+50)/(q[...,:3].mean(2)+50); r=np.clip(r,0.45,1.0)
nearm=cv2.GaussianBlur(cv2.dilate(a,np.ones((2*near+1,2*near+1),np.uint8)).astype(np.float32),(0,0),near/2)
r=1-(1-r)*nearm*st
r=cv2.resize(r,(W,H),interpolation=cv2.INTER_AREA)[...,None]
m=cv2.resize(cv2.dilate(a,np.ones((3,3),np.uint8)).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); m=cv2.GaussianBlur(m,(0,0),1.0)[...,None]
out=(b*r)*(1-m)+f*m
cv2.imwrite(O,np.clip(out,0,255).astype(np.uint8)); print('mask',float(m.mean()))
