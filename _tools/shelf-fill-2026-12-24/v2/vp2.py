import cv2,numpy as np,sys
img,box,smin,smax,lmin=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
x0,y0,x1,y1=map(int,box.split(','))
a=cv2.imread(img,0); lsd=cv2.createLineSegmentDetector(0)
L=lsd.detect(a[y0:y1,x0:x1])[0].reshape(-1,4); L[:,[0,2]]+=x0; L[:,[1,3]]+=y0
ln=np.hypot(L[:,2]-L[:,0],L[:,3]-L[:,1]); sl=(L[:,3]-L[:,1])/(L[:,2]-L[:,0]+1e-6)
S=L[(ln>lmin)&(sl>smin)&(sl<smax)]
A=[];b=[]
for p,q,r,s in S:
    n=np.array([s-q,-(r-p)]);n/=np.linalg.norm(n);A.append(n);b.append(n@[p,q])
A=np.array(A);b=np.array(b);vp=np.linalg.lstsq(A,b,rcond=None)[0]
for it in range(8):
    e=np.abs(A@vp-b); w=e<max(4,np.percentile(e,50)); vp=np.linalg.lstsq(A[w],b[w],rcond=None)[0]
print('n',len(S),'vp',vp.round(1),'inl',w.sum())
