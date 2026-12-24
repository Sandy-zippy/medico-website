import sys; sys.path.insert(0,'/tmp/sf/v2')
from model import *
import cv2, numpy as np
im=cv2.imread(sys.argv[1]); x0,y0,x1,y1=map(int,sys.argv[3].split(',')); sc=float(sys.argv[4]) if len(sys.argv)>4 else 1
for W in WALLS:
  C,D,T=W['C'],W['D'],W['T']
  for B in W['BAYS']:
    for z in W['ALLZ']+[W['TOPZ']]:
      for yy,T2,col in ((0,T/2,(0,0,255)),(0,-T/2,(0,0,255)),(D,T/2,(255,0,0))):
        P=np.array([[x,yy,z+T2] for x in np.linspace(B['x0'],B['x1'],30)]); p=proj(C,P)
        cv2.polylines(im,[p.astype(np.int32)],False,col,1)
    for xx in (B['x0'],B['x1']):
      p=proj(C,np.array([[xx,0,W['ALLZ'][-1]],[xx,0,W['TOPZ']]])); cv2.line(im,tuple(p[0].astype(int)),tuple(p[1].astype(int)),(0,255,0),1)
cv2.imwrite(sys.argv[2],cv2.resize(im[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC))
