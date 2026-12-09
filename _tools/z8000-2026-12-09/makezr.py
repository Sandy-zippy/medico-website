# Real Medico footage for the CSA Z8000 accordion (Sandy 9 Dec 4:13 AM IST: real videos, not 3D). One clip per row, tagged.
import subprocess, sys, os
R='/tmp/claude-0/ftg/_footage/raw/'; O='/tmp/claude-0/clips/zr/'; os.makedirs(O,exist_ok=True)
F=[l.split(':')[0] for l in subprocess.run(['fc-list'],capture_output=True,text=True).stdout.splitlines() if 'Inter-' in l and ('SemiBold.otf' in l or 'Medium.otf' in l)][0]
def esc(t): return t.replace(':','\\:').replace("'","\u2019").replace(',','\\,')
CLIPS={
 'z8k-sinks':[('DUQ0mv5E2JU',3.15,0.8,280,'Hand hygiene at the sink: Pulse Medical and Pharmacy'),
              ('DUeSskHk13a',15.0,1.5,520,'Sink and mirror: iCollab Healthcare')],
 'z8k-wait':[('Dc4IzeDpHoX',5.0,3.8,560,'Every seat in view of the desk: Axis Primary Care')],
 'z8k-priv':[('DUeSskHk13a',9.0,2.8,400,'A consult room: iCollab Healthcare'),
             ('DUeSskHk13a',12.0,1.2,400,'Doors that close, glass that hides: iCollab Healthcare')],
 'z8k-air':[('DcwXSYuhK2O',22.6,1.4,0,'Ductwork in: Apra clinic and Pharmacy'),
            ('DcwXSYuhK2O',39.5,0.9,100,'Supply runs to every room: Apra')],
 'z8k-pipe':[('DcwXSYuhK2O',33.6,2.0,100,'Plumbing and electrical rough-in: Apra')],
 # 9 Dec: building next to a clinic that stays open (Dal in the reel: "we're not affecting the business that's currently running")
 'z8k-reno':[('DeSikLMvIzO',20.0,1.6,400,'Phase two framing beside the open clinic: Origin Optometry'),
             ('DeSikLMvIzO',38.2,1.5,420,'Open for patients through the work: Origin Optometry')],
 'z8k-plan':[('DZjLzMqDp4V',50.0,1.3,440,'Every change marked on the drawing: Humble Pharmacy')],
 # 9 Dec: the Goshen reel (DdcIyleh-OC) is never-show; Axis rooms instead (MEDICO watermark sits below y 1080, cropped out)
 'z8k-comm':[('Dc4IzeDpHoX',4.1,0.8,560,'Reception, ready for handover: Axis Primary Care'),
             ('Dc4IzeDpHoX',13.2,1.3,560,'Office, ready for handover: Axis Primary Care')],
 'z8k-om':[('DUeSskHk13a',6.0,0.95,480,'Handed over: iCollab Healthcare'),
           ('DUeSskHk13a',17.0,0.9,240,'Open for patients: iCollab Healthcare')],
 'z8k-final':[('Dc4IzeDpHoX',9.0,2.0,560,'Ready for patients: Axis Primary Care')],
}
def run(c): subprocess.run(c,check=True)
for name,shots in CLIPS.items():
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    parts=[]
    for i,(src,ss,du,y,tag) in enumerate(shots):
        out=f'{O}{name}-{i}.mp4'
        vf=f"scale=720:1280,crop=720:480:0:{y},setsar=1,fps=30,drawtext=fontfile={F}:text='{esc(tag)}':x=16:y=h-th-20:fontsize=21:fontcolor=0x0b1a33:box=1:boxcolor=white@0.94:boxborderw=8"
        run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-t',str(du),'-i',R+src+'.mp4','-an','-vf',vf,'-c:v','libx264','-crf','19','-pix_fmt','yuv420p',out]); parts.append(out)
    lst=f'{O}{name}.txt'; open(lst,'w').write(''.join(f"file '{p}'\n" for p in parts))
    run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',lst,'-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',f'{O}{name}.mp4'])
    run(['ffmpeg','-loglevel','error','-y','-i',f'{O}{name}.mp4','-c:v','libvpx-vp9','-b:v','0','-crf','36','-row-mt','1',f'{O}{name}.webm'])
    run(['ffmpeg','-loglevel','error','-y','-ss','0.4','-i',f'{O}{name}.mp4','-frames:v','1','-c:v','libwebp','-q:v','82',f'{O}{name}.webp'])
    run(['ffmpeg','-loglevel','error','-y','-i',f'{O}{name}.webm','-vf','fps=15,scale=720:-2:flags=lanczos','-c:v','libwebp','-lossless','0','-q:v','50','-compression_level','6','-loop','0','-an',f'{O}{name}.anim.webp'])
    run(['ffmpeg','-loglevel','error','-y','-i',f'{O}{name}.mp4','-vf','fps=2,scale=240:-1,tile=6x2','-frames:v','1',f'{O}{name}-sheet.jpg'])
    print(name,'ok',flush=True)
