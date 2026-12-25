"""Labels baked into the Construction and Design clips, redrawn in Title Case (Dal: capitals everywhere).
Reads the clip that is in the repo, paints the same white label box with the new words, writes every format the page uses.
python3 clip_labels.py <scratch dir>"""
import subprocess as sp,sys,os
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/opentype/inter/'
def fit(t,font,w):
    lo,hi=4,400
    while hi-lo>.25:
        m=(lo+hi)/2;b=ImageFont.truetype(F+font,m).getbbox(t);lo,hi=(m,hi) if b[2]-b[0]<w else (lo,m)
    return ImageFont.truetype(F+font,lo)
SB='Inter-SemiBold.otf'
CLIPS={
'construction/con-build-hd':(8/3,[(0,'Day One: Coquitlam Animal Hospital, an Empty Shell'),(39,'Steel Studs Cut on Site'),(72,'Framing Every New Wall'),(114,'Plumbing and Electrical Rough-In'),(174,'Drywall Closed and Touched Up'),(201,'Walls Painted, Ceiling In'),(255,'Finished: Coquitlam Animal Hospital')]),
'construction/con-mill-hd':(8/3,[(0,'Medical-Grade Laminates: Axis Primary Care'),(30,'Instrument Cabinets: CU Vision'),(87,'Pull-Out Drawers for Each Instrument'),(147,'Levelled and Installed with the Build'),(186,'Exam Room Counters: Apra')]),
'construction/con-trades-hd':(8/3,None),
'design/des-arch':(1,[(0,'Every Wall Drawn, Then Modelled in 3D'),(-1,'Built as Designed: The Reception'),(-2,'Built as Designed: The Waiting Room')]),
}
def cuts(src,n):  # frames where the picture changes completely
    d=[Image.open(f'{src}/{i:04d}.png').convert('L').resize((36,24)) for i in range(n)]
    s=[(sum(abs(a-b) for a,b in zip(d[i].tobytes(),d[i-1].tobytes())),i) for i in range(1,n)]
    return sorted(i for _,i in sorted(s)[-2:])
def box(d,x,y,h,px,t,f,right=None,fill=(244,247,250),ink=(11,22,45)):
    b=f.getbbox(t);w=b[2]-b[0];x=right-w-2*px if right else x;c=f.getbbox('H')
    d.rectangle([x,y,x+w+2*px,y+h],fill=fill);d.text((x+px-b[0],y+(h-(c[3]-c[1]))/2-c[1]),t,font=f,fill=ink)
def card(K):
    im=Image.new('RGB',(1920,1280),(9,25,51));d=ImageDraw.Draw(im)
    for t,o,fn,w,top,col in [('Every Trade.','Every trade.',SB,251,178,(246,248,250)),('One Fixed Price.','One fixed price.',SB,332,234,(90,165,255)),('CCDC 2 Stipulated-Price Contract','CCDC 2 stipulated-price contract','Inter-Medium.otf',320,298,(170,180,195))]:
        f=fit(o,fn,w*K);b=f.getbbox(t);d.text((960-(b[2]-b[0])/2-b[0],top*K-f.getbbox('E')[1]),t,font=f,fill=col)
    return im
tmp=sys.argv[1]
for name,(K,tags) in CLIPS.items():
    k=name.split('/')[1];fr=f'{tmp}/{k}';os.makedirs(fr,exist_ok=True)
    sp.run(['ffmpeg','-v','error','-y','-i',name+'.mp4','-start_number','0',fr+'/%04d.png'],check=True)
    n=len(os.listdir(fr));small=fit('Day one: Coquitlam Animal Hospital, an empty shell',SB,517*K);badge=fit('One fixed-price contract',SB,235*K)
    if tags and tags[1][0]<0: c=cuts(fr,n);tags=[(0,tags[0][1]),(c[0],tags[1][1]),(c[1],tags[2][1])]
    print(k,n,tags)
    for i in range(n):
        im=Image.open(f'{fr}/{i:04d}.png').convert('RGB')
        if tags: box(ImageDraw.Draw(im),8*K,430*K,37*K,10*K,[t for s,t in tags if s<=i][-1],small)
        elif i>=180: im=card(K)
        else: box(ImageDraw.Draw(im),0,16*K,35*K,9*K,'One Fixed-Price Contract',badge,703*K,(39,82,184),(255,255,255))
        im.save(f'{fr}/{i:04d}.png',compress_level=1)
    I=['ffmpeg','-v','error','-y','-framerate','30','-i',fr+'/%04d.png'];E=['-pix_fmt','yuv420p','-an'];crf='22' if K>1 else '18'
    sp.run(I+['-c:v','libx264','-preset','slow','-crf',crf]+E+['-movflags','+faststart',name+'.mp4'],check=True)
    sp.run(I+['-c:v','libvpx-vp9','-crf','34' if K>1 else '28','-b:v','0','-row-mt','1','-deadline','good','-cpu-used','3']+E+[name+'.webm'],check=True)
    ims=lambda w,h,st:[Image.open(f'{fr}/{i:04d}.png').resize((w,h),Image.LANCZOS) for i in range(0,n,st)]
    def anim(o,w,h,q,st=2): a=ims(w,h,st);a[0].save(o,save_all=True,append_images=a[1:],duration=round(1000*st/30),loop=0,quality=q,method=4)
    if K>1:
        Image.open(fr+'/0000.png').resize((1440,960),Image.LANCZOS).save(name+'.webp',quality=82);anim(name+'.anim.webp',960,640,55)
        s=name.replace('-hd','-sm');w,h=1080,720;sp.run(I+['-vf',f'scale={w}:{h}:flags=lanczos','-c:v','libx264','-preset','slow','-crf','25']+E+['-movflags','+faststart',s+'.mp4'],check=True);anim(s+'.anim.webp',600,400,50,3)
    else:
        Image.open(fr+'/0000.png').save(name+'.webp',quality=82);anim(name+'.anim.webp',720,480,55)
