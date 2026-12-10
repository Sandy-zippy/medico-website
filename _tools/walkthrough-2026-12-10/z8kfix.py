"""Sandy 10 Dec note, CSA Z8000 page:
1 banner = a finished clinic photo (Vida reception), no plan overlay;
2 Air, water and power = no building-site photos: the real Mechanical permit drawing (Goshen) + a finished exam-room sink;
3 Building in a working clinic = working clinics only (construction drawing slide -> Vida corridor). Idempotent."""
import re
P='csa-z8000-standard/index.html'; h=open(P).read()
V='/medico-website/img/2026/11/vida/vida-medical-clinic-vancouver-'
def pic(stem, ws, jpgw, alt, w, h_, sizes):
    src=', '.join(f'{stem}-{x}.avif {x}w' for x in ws)
    return (f'<picture><source type="image/avif" srcset="{src}" sizes="{sizes}">'
            f'<img src="{stem}-{jpgw}.jpg" alt="{alt}" width="{w}" height="{h_}" loading="lazy" decoding="async"></picture>')
# 1 banner
m=re.search(r'(<div class="zb zb-plan"[^>]*>)([\s\S]*?)(</div>)',h)
if m and 'zb-pic' not in m.group(2):
    s=pic(V+'5',[960,1440,2048,2400],1440,'',1440,971,'100vw').replace('<picture>','<picture class="zb-v zb-pic">').replace('loading="lazy"','fetchpriority="high"')
    s=s.replace('<img ','<img style="width:100%;height:100%;object-fit:cover;object-position:60% 50%" ')
    new=m.group(1)+s+'<b class="zt"><span class="on">Reception: Vida Medical Clinic</span></b>'+m.group(3)
    h=h[:m.start()]+new+h[m.end():]
# 2 + 3 slides
def slide(key, picture, cap):
    global h
    r=re.compile(r'(<span class="z8k-v zs-rp[^"]*" data-k="%s">)<picture>[\s\S]*?</picture><span class="zs-rp-t" aria-hidden="true">[^<]*</span>'%key)
    h,n=r.subn(lambda mm: mm.group(1)+picture+f'<span class="zs-rp-t" aria-hidden="true">{cap}</span>',h); print(key,n)
SZ='(min-width: 900px) 720px, 100vw'
slide('z8k-air', pic('/medico-website/img/design/des-mech-permit',[480,960,1440,2160],1440,'Mechanical drawing issued for building permit at Goshen Clinic and Pharmacy, Port Moody: supply, return and exhaust to every room',2160,1440,SZ),
      'Mechanical permit drawing: Goshen Clinic')
slide('z8k-pipe', pic(V+'8',[480,960,1440,2048],1440,'Finished exam room with hand-hygiene sink and casework at Vida Medical Clinic, Vancouver',1440,972,SZ),
      'Exam room sink, finished: Vida Medical Clinic')
slide('z8k-plan', pic(V+'corridor',[480,960,1440,2048],1440,'Patient corridor at Vida Medical Clinic, Vancouver',1440,966,SZ),
      'Patient corridor: Vida Medical Clinic')
h=h.replace('aria-hidden="true">Reception, open through phase two: Origin Optometry<','aria-hidden="true">Open through phase two: Origin Optometry<')
h=re.sub(r'(<div class="z8k-clips"[\s\S]*?</figure>)', lambda m: m.group(1).replace('sizes="(min-width: 900px) 45vw, 100vw"','sizes="(min-width: 900px) 720px, 100vw"'), h)
open(P,'w').write(h)
