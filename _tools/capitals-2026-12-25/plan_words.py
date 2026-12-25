"""Room names drawn on the architect's plan inside design/des-arch, first letter made a capital in every frame.
plan_words.py <frames dir in> <frames dir out>  (frames of the clip; words tracked on the floor, painted only where the old letter is still visible)"""
import cv2,numpy as np,sys,os,glob
from PIL import Image,ImageDraw,ImageFont
A,B=sys.argv[1:3];os.makedirs(B,exist_ok=True);R=20;Z=4
FT=ImageFont.truetype(glob.glob('/usr/share/fonts/**/LiberationSans-Regular.ttf',recursive=True)[0],80)
rd=lambda i:cv2.imread(f'{A}/{i:04d}.png')
# word, left end and right end of its baseline middle, in frame 20 enlarged 3x with x offset 60
W=[('exam 7',634,252,730,274),('exam 8',527,396,627,420),('exam 9',402,562,508,590),('exam 10',274,745,404,782),('exam 6',965,668,1080,697),('exam 2',731,822,848,853),('exam 1',935,892,1053,924),('exam 5',1347,957,1473,992),('exam 4',1259,1184,1392,1224),('office',985,368,1058,384),('admin',1136,395,1220,412),('elec',860,276,915,288),('waiting',1452,484,1553,508)]
UP=np.array([97,-197.])/220
def ren(t,right,W_=520,H=160):
    im=Image.new('L',(W_,H),0);d=ImageDraw.Draw(im);b=FT.getbbox(t[0]);d.text((right,120),t,font=FT,fill=255,anchor='rs');return np.float32(im)/255
ref=rd(R);g=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY).astype(np.float32);big=cv2.resize(g,None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC)
bg=cv2.medianBlur(big.clip(0,255).astype(np.uint8),61).astype(np.float32);dark=(bg-big).clip(0,255)/200
items=[]
for t,x0,y0,x1,y1 in W:
    p0,p1=[(np.array(p)/3+[60,0])*Z for p in((x0,y0),(x1,y1))]
    L=FT.getlength(t);old=ren(t,460);u=(p1-p0)/L;s=np.linalg.norm(u);v=-UP*s*.93
    best=None
    for vy in(.8,1.,1.2,1.4,1.6):
        # text coords: right end x=460, baseline y=120, middle of x-height y=98
        M=np.float32(np.column_stack([u,v*vy,p1-u*460-v*vy*(98 if t not in('office','elec') else 94)]))
        try:
            tmpl=cv2.GaussianBlur(old,(0,0),4);cc,M2=cv2.findTransformECC(tmpl,cv2.GaussianBlur(dark,(0,0),4*s),M.copy(),cv2.MOTION_AFFINE,(3,300,1e-7),None,5)
            q=max(0,int(450-L));M3=M2.copy();M3[:,2]+=M2[:,0]*q+M2[:,1]*45;cc,M3=cv2.findTransformECC(cv2.GaussianBlur(old,(0,0),2.5)[45:150,q:470],dark,M3,cv2.MOTION_AFFINE,(3,300,1e-7),None,3);M2=M3.copy();M2[:,2]-=M3[:,0]*q+M3[:,1]*45
            if best is None or cc>best[0]:best=(cc,M2)
        except cv2.error:pass
    
    print(t,best and round(best[0],3))
    if not best:continue
    new=ren(t[0].upper()+t[1:],460)
    # keep only first letter in both
    cut=460-FT.getlength(t[1:]);o=old.copy();o[:,int(cut)+1:]=0;n=new.copy();n[:,int(cut)+1:]=0
    items.append((t,best[1],o,n))
sift=cv2.SIFT_create(6000,contrastThreshold=.01);k0,d0=sift.detectAndCompute(ref[:425],None);bf=cv2.BFMatcher()
Hs={R:np.eye(3)};N=len(glob.glob(A+'/*.png'));
def track(i,near):
    im=rd(i)[:425];k1,d1=sift.detectAndCompute(im,None);m=[a for a,b in bf.knnMatch(d0,d1,k=2) if a.distance<.78*b.distance]
    P=np.float32([k0[a.queryIdx].pt for a in m]);Q=np.float32([k1[a.trainIdx].pt for a in m])
    if len(P)<12:return None
    pr=cv2.perspectiveTransform(P[None],near)[0];ok=np.linalg.norm(pr-Q,axis=1)<14;P,Q=P[ok],Q[ok]
    if len(P)<10:return None
    H,ms=cv2.findHomography(P,Q,cv2.RANSAC,1.0);return (H,int(ms.sum())) if H is not None else None
rng=[*range(R-1,-1,-1),*range(R+1,90)];S0=np.diag([Z,Z,1.]);log={}
for i in rng:
    if i==R+1 or i==R-1: near=np.eye(3)
    r=track(i,near)
    if r is None or r[1]<10: 
        if i>R:break
        continue
    Hs[i]=near=r[0];log[i]=r[1]
print('tracked',max(Hs),log)
# "admin" stays in view to the end of the shot: refit the word itself in every later frame
END=93;HA=dict(Hs);Ma=[M for t,M,o,n in items if t=='admin'][0];old=cv2.GaussianBlur(ren('admin',460),(0,0),3)[40:155,220:475]
m=Ma.astype(np.float64).copy();m[:,2]+=m[:,0]*220+m[:,1]*40
for i in range(R,END):
    b_=cv2.resize(cv2.cvtColor(rd(i),cv2.COLOR_BGR2GRAY).astype(np.float32),None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC);x,y=(m@[120,60,1]).astype(int);x0,y0=max(0,x-160),max(0,y-160)
    p=b_[y0:y+160,x0:x+160];d=(cv2.medianBlur(p.clip(0,255).astype(np.uint8),61)-p).clip(0,255)/200;q=m.copy();q[:,2]-=(x0,y0)
    try:cc,q=cv2.findTransformECC(old,d.astype(np.float32),q.astype(np.float32),cv2.MOTION_AFFINE,(3,200,1e-6),None,5)
    except cv2.error:cc=0
    if cc<.6:print('admin ends',i,cc);break
    m=q.astype(np.float64);m[:,2]+=(x0,y0);f=m.copy();f[:,2]-=f[:,0]*220+f[:,1]*40
    # as a floor-to-frame map: frame20 word box -> this frame word box
    HA[i]=np.linalg.inv(S0)@np.vstack([f,[0,0,1]])@np.linalg.inv(np.vstack([Ma,[0,0,1]]))@S0
def setup(i,gi,t,M,o):
    H=(HA if t=='admin' else Hs).get(i)
    if H is None:return None
    F=H@np.linalg.inv(S0)@np.vstack([M,[0,0,1]]);T=cv2.warpPerspective(gi,F,(o.shape[1],o.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
    px=np.linalg.norm(F[:2,0]/F[2,2]);sg=max(.3/px,2.5);os_=cv2.GaussianBlur(o,(0,0),sg)
    ys,xs=np.where(o>.1);a,b,c,e=xs.min()-10,xs.max()+4,ys.min()-10,ys.max()+10
    y=T[c:e,a:b].ravel();x=os_[c:e,a:b].ravel();G=np.mgrid[c:e,a:b];X=np.column_stack([x,np.ones_like(x),G[0].ravel()/50,G[1].ravel()/50])
    co,*_=np.linalg.lstsq(X,y,rcond=None);base=y-X[:,1:]@co[1:];return F,px,sg,os_,-co[0],1-(y-X@co).var()/max(base.var(),1e-3)
K={}
for i in range(END):
    gi=cv2.cvtColor(rd(i),cv2.COLOR_BGR2GRAY).astype(np.float32)
    for t,M,o,n in items:
        r=setup(i,gi,t,M,o)
        if r:K.setdefault(t,{})[i]=(r[4],r[5])
use={}
for t,d in K.items():
    good=[i for i,(k,r) in d.items() if i>=14 and k>14 and r>.22];last=14
    for i in good:
        if i-last<=(28 if i<44 else 4):last=i
    ks=np.array([d[i][0] for i in good if i<=last]);u={}
    for i in range(0,last+1):
        if i in d:
            v=[d[j][0] for j in range(i-3,i+4) if j in d and d[j][1]>.22 and d[j][0]>14 and j<=last];u[i]=float(np.median(v)) if v else float(np.median(ks))
    use[t]=u;print(t,'to',last,'good',len(good),'k',round(float(np.median(ks))) if len(ks) else 0)
for i in range(N):
    im=rd(i);out=im.astype(np.float32)
    if i<END:
        gi=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);h,w=gi.shape
        for t,M,o,n in items:
            if i not in use[t]:continue
            F,px,sg,os_,_,_=setup(i,gi,t,M,o);D=(cv2.GaussianBlur(n,(0,0),sg)-os_)*use[t][i]
            out-=cv2.warpPerspective(cv2.GaussianBlur(D,(0,0),.35/px),F,(w,h),flags=cv2.INTER_AREA)[...,None]
    cv2.imwrite(f'{B}/{i:04d}.png',out.clip(0,255).astype(np.uint8))
