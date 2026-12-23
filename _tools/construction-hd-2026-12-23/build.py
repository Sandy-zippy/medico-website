import cv2,numpy as np,sys,os,json
from PIL import Image,ImageDraw,ImageFont
RAW={}
import glob
for f in glob.glob('/home/user/conhd/raw*/*.mp4'): RAW[os.path.basename(f)[:-4]]=f
EDL={
'con-build':[(0,38,'DfAiuVhPVjr',0,432),(39,71,'DcwXSYuhK2O',519,332),(72,113,'DcwXSYuhK2O',813,280),(114,173,'DcwXSYuhK2O',894,260),(174,200,'Df-zbuDpeAx',48,600),(201,254,'Df-zbuDpeAx',324,320),(255,320,'DfAiuVhPVjr',-129,380)],
'con-mill':[(0,29,'DgkxGtYAVVT',247,200),(30,86,'DfAiTNOvT18',797,332),(87,146,'DfTSXLiJ8yO',525,300),(147,185,'Df-zbuDpeAx',33,420),(186,251,'Df-zbuDpeAx',780,288)],
}
if os.path.exists('/home/user/conhd/work/edl-trades.json'): EDL['con-trades']=[tuple(x) for x in json.load(open('/home/user/conhd/work/edl-trades.json'))]
def frames(path):
    c=cv2.VideoCapture(path);out=[]
    while True:
        ok,im=c.read()
        if not ok:break
        out.append(im)
    return out
def refine(k,orig):
    res=[]
    for a,b,n,o,y in EDL[k]:
        rf=RAW_FR[n];best=None
        for do in (-2,-1,0,1,2):
            for dy in range(-8,9):
                e=0
                for i in (a,(a+b)//2,b):
                    j=i+o+do
                    if j not in rf or not 0<=y+dy<=800: e=1e18;break
                    cr=rf[j][y+dy:y+dy+480].astype(np.float32); og=orig[i].astype(np.float32)
                    e+=((cr[60:400,40:680]-og[60:400,40:680])**2).mean()
                if best is None or e<best[0]: best=(e,do,dy)
        res.append((a,b,n,o+best[1],y+best[2])); print(k,a,b,n,'off',o+best[1],'y',y+best[2],'mse',round(best[0]/3,1),flush=True)
    return res
k=sys.argv[1]
orig=frames(f'/home/user/conhd/{k}.mp4')
need={}
for a,b,n,o,y in EDL[k]:
    need.setdefault(n,set()).update(range(a+o-3,b+o+4))
RAW_FR={}
for n,js in need.items():
    c=cv2.VideoCapture(RAW[n]);d={};j=0
    while True:
        ok,im=c.read()
        if not ok:break
        if j in js:d[j]=im
        j+=1
    RAW_FR[n]=d
edl=refine(k,orig)
json.dump(edl,open(f'/home/user/conhd/work/edl-final-{k}.json','w'))
od=f'/home/user/conhd/fr/{k}';os.makedirs(od,exist_ok=True)
for a,b,n,o,y in edl:
    for i in range(a,b+1):
        cv2.imwrite(f'{od}/{i:04d}.png',RAW_FR[n][i+o][y:y+480])
print('extracted',k)
