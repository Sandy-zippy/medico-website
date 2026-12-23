import sys,os
from PIL import Image,ImageDraw,ImageFont
K=1920/720
F='/usr/share/fonts/opentype/inter/'
def fit(text,font,width):
    lo,hi=4,400
    while hi-lo>0.25:
        m=(lo+hi)/2;f=ImageFont.truetype(F+font,round(m*4)/4 if False else int(m) if False else m)
        w=f.getbbox(text)[2]-f.getbbox(text)[0]
        lo,hi=(m,hi) if w<width else (lo,m)
    return ImageFont.truetype(F+font,lo)
TAGS={
'con-build':[(0,38,'Day one: Coquitlam Animal Hospital, an empty shell'),(39,71,'Steel studs cut on site'),(72,113,'Framing every new wall'),(114,173,'Plumbing and electrical rough-in'),(174,200,'Drywall closed and touched up'),(201,254,'Walls painted, ceiling in'),(255,999,'Finished: Coquitlam Animal Hospital')],
'con-mill':[(0,29,'Medical-grade laminates: Axis Primary Care'),(30,86,'Instrument cabinets: CU Vision'),(87,146,'Pull-out drawers for each instrument'),(147,185,'Levelled and installed with the build'),(186,999,'Exam room counters: Apra')],
'con-trades':[(0,32,'Framing'),(33,74,'Mechanical'),(75,104,'Electrical'),(105,137,'Paint'),(138,179,'Millwork')],
}
# sizes fitted to the old 720px clips' measured ink widths, then scaled x2.667
SMALL=fit('Day one: Coquitlam Animal Hospital, an empty shell','Inter-SemiBold.otf',517*K)
BIG=fit('Framing','Inter-SemiBold.otf',112*K)
BADGE=fit('One fixed-price contract','Inter-SemiBold.otf',235*K)
NAVY=(11,22,45); BOXC=(244,247,250)
def tag(d,text,font,x,y,h,px):
    b=font.getbbox(text); w=b[2]-b[0]
    d.rectangle([x,y,x+w+2*px,y+h],fill=BOXC)
    cap=font.getbbox('H'); ch=cap[3]-cap[1]
    d.text((x+px-b[0], y+(h-ch)/2-cap[1]), text, font=font, fill=NAVY)
def card():
    im=Image.new('RGB',(1920,1280),(9,25,51));d=ImageDraw.Draw(im)
    for t,fn,wid,top,col in [('Every trade.','Inter-SemiBold.otf',251,178,(246,248,250)),('One fixed price.','Inter-SemiBold.otf',332,234,(90,165,255)),('CCDC 2 stipulated-price contract','Inter-Medium.otf',320,298,(170,180,195))]:
        f=fit(t,fn,wid*K);b=f.getbbox(t);w=b[2]-b[0]
        d.text((960-w/2-b[0], top*K-f.getbbox(t)[1] if False else top*K-f.getbbox('E')[1]), t, font=f, fill=col)
    return im
k=sys.argv[1];src=f'/home/user/conhd/fr/{k}-hd';od=f'/home/user/conhd/out/{k}';os.makedirs(od,exist_ok=True)
n=len(os.listdir(f'/home/user/conhd/fr/{k}')); total={'con-build':321,'con-mill':252,'con-trades':246}[k]
C=card() if k=='con-trades' else None
for i in range(total):
    if k=='con-trades' and i>=180: im=C.copy()
    else:
        im=Image.open(f'{src}/{i:04d}.png').convert('RGB'); d=ImageDraw.Draw(im)
        t=[x[2] for x in TAGS[k] if x[0]<=i<=x[1]][0]
        if k=='con-trades':
            tag(d,t,BIG,12*K,409*K,54*K,14*K)
            b=BADGE.getbbox('One fixed-price contract');w=b[2]-b[0];px=9*K;h=35*K
            x1=703*K;x0=x1-w-2*px;y0=16*K
            d.rectangle([x0,y0,x1,y0+h],fill=(39,82,184));cap=BADGE.getbbox('H')
            d.text((x0+px-b[0],y0+(h-(cap[3]-cap[1]))/2-cap[1]),'One fixed-price contract',font=BADGE,fill=(255,255,255))
        else: tag(d,t,SMALL,8*K,430*K,37*K,10*K)
    im.save(f'{od}/{i:04d}.png')
print('composed',k,total)
