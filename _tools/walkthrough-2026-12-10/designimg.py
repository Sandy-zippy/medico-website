"""Sandy 10 Dec note, Design > What design covers: better images.
Planning = Medico's V4 space plan, colour-zoned with a legend (zoneplan.py);
Interior design = the 3D render of an Optometry reception (was a countertop board);
Engineering and permits = crisp Mechanical permit drawing, Goshen Clinic and Pharmacy (was a rotated scan). Idempotent."""
import re
P='design/index.html'; h=open(P).read()
D='/medico-website/img/design/'
def pic(stem, ws, jpgw, alt, w, hh):
    src=', '.join(f'{D}{stem}-{x}.avif {x}w' for x in ws)
    return (f'<picture class="zs-desimg" style="background:#fff"><source type="image/avif" srcset="{src}" sizes="(min-width: 900px) 640px, 100vw">'
            f'<img src="{D}{stem}-{jpgw}.jpg" alt="{alt}" width="{w}" height="{hh}" loading="lazy" decoding="async"></picture>')
def swap(n, new):
    global h
    r=re.compile(r'(<article class="sc-ch" aria-labelledby="sc-h-%d"[^>]*>\s*<figure class="sc-doc"[^>]*>)<picture[\s\S]*?</picture>'%n)
    h,c=r.subn(lambda m: m.group(1)+new,h,count=1); print(n,c)
swap(0,pic('des-zone-plan',[480,960,1440,2120],1440,"Medico's space plan for a ten-exam-room medical clinic, coloured by zone: exam rooms, treatment, waiting, staff and admin, washrooms",2120,1414))
swap(2,pic('des-render-reception',[480,800],800,'Medico 3D rendering of an Optometry reception: desk, frame wall, lighting and finishes',800,533))
swap(3,pic('des-mech-permit',[480,960,1440,2160],1440,'Mechanical drawing issued for building permit at Goshen Clinic and Pharmacy, Port Moody: supply, return and exhaust to every room',2160,1440))
h=h.replace('<link rel="preload" href="/medico-website/img/design/des-space-plan-v4-1440.jpg" as="image">','')
open(P,'w').write(h)
