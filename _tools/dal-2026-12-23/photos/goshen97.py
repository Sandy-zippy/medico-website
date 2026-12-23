import sys, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/ph'); from lama import lama
from PIL import Image
im=Image.open('img/2026/11/goshen/goshen-port-moody-04197-2400.avif').convert('RGB')
H,W=im.size[1],im.size[0]
hsv=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2HSV); sat=hsv[...,1].astype(int)
band=np.zeros((H,W),np.uint8)
pts=np.array([[0,885],[40,850],[100,812],[160,800],[230,800],[280,815],[305,845],[305,870]],np.int32)
cv2.polylines(band,[pts],False,1,thickness=40)
chrome=(band>0)&(sat<45)
chrome=cv2.morphologyEx(chrome.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
m=np.zeros((H,W),bool)
m[700:1002,50:236]=True
m&=~chrome
m[640:800,472:608]=True; m[798:850,544:608]=True
im=lama(im,m,(0,520,760,1150))
im.save('/tmp/claude-0/ph/out/go97.png')
A=Image.open('img/2026/11/goshen/goshen-port-moody-04197-2400.avif').convert('RGB').crop((0,600,750,1100)); B=im.crop((0,600,750,1100))
s=Image.new('RGB',(750,1000));s.paste(A,(0,0));s.paste(B,(0,500));s.save('/tmp/claude-0/ph/out/cmp97.jpg')
