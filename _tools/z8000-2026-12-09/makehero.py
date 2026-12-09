# CSA Z8000 banner loop (Sandy 9 Dec 5:20 AM IST: "kill the 3D motion graphic on the banner"): real Medico footage only,
# finished rooms at Babylon by TELUS Health, 720x900 portrait crops of the reel (no upscaling), one tag per shot.
import subprocess, os
R='/tmp/claude-0/ftg/_footage/raw/Ddr-ulTvXXP.mp4'; O='/tmp/claude-0/clips/hero/'; os.makedirs(O,exist_ok=True)
F=[l.split(':')[0] for l in subprocess.run(['fc-list'],capture_output=True,text=True).stdout.splitlines() if 'Inter-' in l and ('SemiBold.otf' in l or 'Medium.otf' in l)][0]
def esc(t): return t.replace(':','\\:').replace("'","\u2019").replace(',','\\,')
SHOTS=[(5.0,1.9,'Reception: Babylon by TELUS Health'),(7.3,2.0,'Waiting area: Babylon by TELUS Health'),
       (12.3,1.9,'Corridor to the exam rooms: Babylon by TELUS Health'),(17.2,2.3,'Exam room, ready for patients: Babylon by TELUS Health')]
def run(c): subprocess.run(c,check=True)
parts=[]
for i,(ss,du,tag) in enumerate(SHOTS):
    out=f'{O}z8k-hero-{i}.mp4'
    vf=f"scale=720:1280,crop=720:900:0:150,setsar=1,fps=30,drawtext=fontfile={F}:text='{esc(tag)}':x=18:y=h-th-24:fontsize=22:fontcolor=0x0b1a33:box=1:boxcolor=white@0.94:boxborderw=9"
    run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-t',str(du),'-i',R,'-an','-vf',vf,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p',out]); parts.append(out)
open(O+'list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
n=O+'z8k-hero'
run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',O+'list.txt','-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',n+'.mp4'])
run(['ffmpeg','-loglevel','error','-y','-i',n+'.mp4','-c:v','libvpx-vp9','-b:v','0','-crf','36','-row-mt','1',n+'.webm'])
run(['ffmpeg','-loglevel','error','-y','-ss','0.5','-i',n+'.mp4','-frames:v','1','-c:v','libwebp','-q:v','82',n+'.webp'])
run(['ffmpeg','-loglevel','error','-y','-i',n+'.webm','-vf','fps=15,scale=720:-2:flags=lanczos','-c:v','libwebp','-lossless','0','-q:v','50','-compression_level','6','-loop','0','-an',n+'.anim.webp'])
run(['ffmpeg','-loglevel','error','-y','-i',n+'.mp4','-vf','fps=1.5,scale=200:-1,tile=7x2','-frames:v','1',n+'-sheet.jpg'])
print('ok')
