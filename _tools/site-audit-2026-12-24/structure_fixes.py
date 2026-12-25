#!/usr/bin/env python3
"""Labels, counts, cards and photos fixed after the 24 Dec page-by-page look. Safe to run again."""
import re,os,glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
def rd(f): return open(f,encoding='utf-8',newline='').read()
def wr(f,s):
    if s!=rd(f): open(f,'w',encoding='utf-8',newline='').write(s); print('fixed',f)
allf=[f for f in glob.glob('**/index.html',recursive=True)+glob.glob('llms*.txt') if not f.startswith('_')]
A='data-astro-cid-46fmlofg'
# 1 Smile Plus is a Dental clinic only
for f in allf:
    s=rd(f)
    if 'dental-clinic medical-clinic' in s or 'Dental Clinic, Medical Clinic' in s:
        wr(f,s.replace('dental-clinic medical-clinic','dental-clinic').replace('Dental Clinic, Medical Clinic','Dental Clinic'))
f='portfolio-category/medical-clinic/index.html'; s=rd(f)
s=re.sub(r'<div class="pg-it"(?:(?!<div class="pg-it").)*?/portfolio-2/smile-plus(?:(?!<div class="pg-it").)*?</div>\s*(?=<div class="pg-it")','',s,flags=re.S); wr(f,s)
f='medical-clinic/index.html'; s=rd(f)
s=re.sub(r'<li data-astro-cid-f7rssh7a><a href="/portfolio-2/smile-plus.*?</a></li>','',s,flags=re.S)
s=re.sub(r'<div class="sq" role="listitem"(?:(?!<div class="sq").)*?>Smile Plus Dentistry, 2,840 sq ft</span> </div>','',s,flags=re.S); wr(f,s)
# 2 Pulse has a Pharmacy beside the clinic: same label everywhere
for f in ('portfolio','portfolio-category/medical-clinic'):
    f+='/index.html'; s=rd(f)
    def g(m):
        b=m[0]
        return b.replace('data-types="medical-clinic"','data-types="medical-clinic pharmacy"').replace('>Medical Clinic<','>Medical Clinic, Pharmacy<') if '/portfolio-2/pulse-medical' in b else b
    wr(f,re.sub(r'<div class="pg-it"(?:(?!<div class="pg-it").)*',g,s,flags=re.S))
f='portfolio-2/pulse-medical-clinic-surrey-bc/index.html'; wr(f,rd(f).replace(f'<dd {A}>Medical Clinic</dd>',f'<dd {A}>Medical Clinic and Pharmacy</dd>'))
# 3 counts say what the page lists
for f in ['portfolio/index.html']+glob.glob('portfolio-category/*/index.html'):
    s=rd(f); n=len(re.findall('class="pg-it"',s))
    if n: wr(f,re.sub(r'(<b data-pg-n[^>]*>)\d+(</b>)',rf'\g<1>{n}\2',s))
# 4 missing one-line descriptions
for t,k,l in (('medical-lab','Medical labs','We design and build medical labs with room for equipment, clear specimen and patient flow, and surfaces that are easy to clean.'),('pediatrics','Pediatric clinics','We design and build Pediatric clinics that put children and parents at ease, with storage, durable finishes and a calm waiting area.')):
    f=f'portfolio-category/{t}/index.html'; s=rd(f)
    if 'pfh-lead" data' not in s: s=re.sub(r'(<h1 class="pfh-h1.*?</h1>)',lambda m:m[0]+f' <p class="pfh-kick" data-astro-cid-6pthdjhn>{k}</p> <p class="pfh-lead" data-astro-cid-6pthdjhn>{l}</p>',s,count=1)
    wr(f,s)
# 5 cards that match the article
cards={}
for f in allf:
    if f.endswith('.html'):
        for m in re.finditer(r'<a class="pcard clip-in" href="/portfolio-2/([^/]+)/".*?</a>',rd(f),re.S): cards.setdefault(m[1],m[0])
SW={'veterinary-clinic-in-canada':('woodland','coquitlam','paws-on'),'what-to-consider-when-building-a-new-optometry-clinic':('mt-pleasant','white-rock','integra'),
'what-to-consider-when-building-a-new-dental-practice':('chilliwack-dental','smile-plus','west-airdrie'),
'leasing-vs-buying-medical-office-space':('metrotown','marine-drive','icollab'),
'exploring-the-significance-of-csa-z8000-in-canadian-healthcare-facilities-construction':('neurofocus','optima','freya')}
for a,w in SW.items():
    f=a+'/index.html'; s=rd(f); c=[next(v for k,v in cards.items() if k.startswith(x)) for x in w]
    wr(f,re.sub(r'(id="seen-h".*?<div class="grid3"[^>]*>).*?(</div> </div>)',lambda m:m[1]+' '.join(c)+' '+m[2],s,count=1,flags=re.S))
# 6 the Surrey Medical clinic article showed a Coquitlam animal hospital
f='medical-clinic-design-in-surrey/index.html'; s=rd(f)
for o,n in (('2024/10/coquitlam-animal-hospital-24','2021/09/Axis_care_clinic_03-1'),('2024/10/coquitlam-animal-hospital-15','2021/09/Axis_care_clinic_10'),('2024/10/coquitlam-animal-hospital-30','2021/09/IPqsXfEQ')): s=s.replace(o,n)
s=s.replace('alt="medical clinic design in Surrey"','alt="Axis Primary Care in Surrey: reception desk and waiting chairs"').replace('/portfolio-2/coquitlam-animal-hospital-bc/','/portfolio-2/axis-primary-care/').replace('Coquitlam Animal Hospital - Coquitlam','Axis Primary Care, Surrey'); wr(f,s)
# 7 lab hub photo caption
f='pharmacy-clean-rooms/index.html'; wr(f,rd(f).replace('Coastal Care Compounding Lab, Surrey: the Clean Room behind the pod window. Medico is the general contractor.','Coastal Care Pharmacy, Surrey: the Compounding Lab window beside the counter. Built by Medico.'))
# 8 article titles
for f in allf:
    s=rd(f)
    s=re.sub(r'(?i)(what to look for when choosing your medical clinic builder)\?',r'\1',s)
    s=re.sub(r'(?i)(infection control is important during healthcare design (?:&amp;|&|and|&#x26;|\\u0026) construction in canada)\?',r'\1',s)
    s=re.sub(r'(/innovative-medical-office/" data-astro-cid-vuhfnwai>.*?<h3[^>]*>)[^<]*',r'\1Innovative Medical Office Design That Puts Patients at Ease',s,flags=re.S) if 'br-title' in s else s
    if f.startswith('innovative-medical-office'):
        s=re.sub('(?i)How Good Design Contributes To Patient Experience','Innovative Medical Office Design That Puts Patients at Ease',s)
    if f=='llms.txt': s=re.sub(r'\[[^]]*\](\(https://themedicogroup.com/innovative-medical-office/\))',r'[Innovative Medical Office Design That Puts Patients at Ease]\1',s)
    if f=='llms-full.txt': s=re.sub(r'## [^\n]*(\n+URL: https://themedicogroup.com/innovative-medical-office/)',r'## Innovative Medical Office Design That Puts Patients at Ease\1',s)
    # 9 sentences without a verb, in the infection article
    s=s.replace('Materials that have antimicrobial properties such as copper alloys used','Choose materials with antimicrobial properties, such as copper alloys,').replace('Choose materials with antimicrobial properties, such as copper alloys, for high-touch','Choose materials with antimicrobial properties, such as copper alloys, for high-touch')
    s=re.sub(r'Physical barriers such as single-patient rooms( ?)(\([^)]*\)) as per CSA Z8000\.',r'Use physical barriers such as single-patient rooms \2, as CSA Z8000 asks.',s)
    s=s.replace('Hand-hygiene infrastructure that promotes hand-hygiene compliance through','Hand-hygiene stations support good habits through')
    s=s.replace('The purpose of the following document is to inform you of:','What this policy covers')
    s=s.replace('two anterooms and 30 ACH,','two anterooms and 30 air changes an hour,')
    s=s.replace('so the baseline starts on a Clean Room','so the baseline test starts in a clean room')
    # 10 "Clean Room" is two words in our own sentences
    for o,n in (('Pharmacy Cleanroom Certification','Pharmacy Clean Room Certification'),('NAPRA Cleanroom Requirements','NAPRA Clean Room Requirements'),('NAPRA cleanroom requirements','NAPRA Clean Room requirements'),('How long does cleanroom certification take?','How long does Clean Room certification take?'),('US cleanroom design','US Clean Room design'),('much of the Cleanroom content','much of the Clean Room content'),('Most commercial Cleanroom content','Most commercial Clean Room content'),('Pharmacy Cleanroom searches','Pharmacy Clean Room searches'),('a compounding Cleanroom.','a compounding Clean Room.'),('of a Cleanroom budget','of a Clean Room budget'),('Modular Cleanroom Pharmacy','Modular Clean Room Pharmacy'),('Modular cleanroom pharmacy','Modular Clean Room Pharmacy'),('See pharmacy cleanroom certification','See Pharmacy Clean Room certification'),('What pharmacy cleanroom certification','What Pharmacy Clean Room certification')): s=s.replace(o,n)
    wr(f,s)
# 11 Babylon heading, Motion Lab facts row
f='portfolio-2/babylon-by-telus-health/index.html'; s=rd(f); wr(f,s.replace(f'{A}>By</span>',f'{A}>by</span>').replace(f'{A}>Telus</span>',f'{A}>TELUS</span>'))
f='portfolio-2/the-motion-lab-surrey-bc/index.html'; s=rd(f); 
if '>Size</dt>' not in s: s=s.replace(f'<dt {A}>Design</dt>',f'<dt {A}>Size</dt><dd {A}>1,000 sq ft</dd></div><div style="--n:2" {A}><dt {A}>Design</dt>',1)
m=re.search(r'<dl class="cs-spec wrap".*?</dl>',s,re.S)[0]; n=[-1]
def nx(_): n[0]+=1; return f'<div style="--n:{n[0]}"'
b=re.sub(r'<div style="--n:\d"',nx,m); wr(f,s.replace(m,re.sub(r'--cols:\d',f'--cols:{n[0]+1}',b)))
# 12 each lab project page shows its own rooms first (Humble's photos were on the Coastal Care page)
L='pharmacy-clean-rooms/'
def sp(s,k): return re.search(rf'(<span class="rc-v zs-rp[^"]*" data-k="{k}">)(.*?</span>)(</span>)',s,re.S)
hf,cf=L+'projects/humble-compounding/index.html',L+'projects/coastal-care-sterile-suite/index.html'
h,c,t=rd(hf),rd(cf),rd(L+'sterile-compounding/index.html')
if 'AME02901' in sp(c,'lx-r1')[2]:
    new_h={k:sp(c,k)[2] for k in ('lx-r1','lx-r2')}; new_c={'lx-r1':sp(t,'lx-r1')[2],'lx-r2':sp(h,'lx-r2')[2]}
    for k in new_h: h=h.replace(sp(h,k)[0],sp(h,k)[1]+new_h[k]+'</span>',1); c=c.replace(sp(c,k)[0],sp(c,k)[1]+new_c[k]+'</span>',1)
    wr(hf,h); wr(cf,c)
# 13 Sectors, desktop: fetch the clinic photos ahead so the frame never shows a plain colour while scrolling
f='sectors/index.html'; s=rd(f)
if 'id="sx-ahead"' not in s: s=s.replace('</body>','<script id="sx-ahead">matchMedia("(min-width:900px)").matches&&addEventListener("load",()=>document.querySelectorAll("main img[loading=lazy]").forEach(i=>i.loading="eager"))</script></body>',1)
wr(f,s)
# 14 photos whose smaller sizes held a different picture (a COVID graphic at Metrotown, Metrotown's desks at West Airdrie)
from PIL import Image
def sizes(src,out,ws):
    for w in ws:
        for e in ('avif','jpg'):
            p=f'{out}-{w}.{e}'
            if not os.path.exists(p):
                i=Image.open(src).convert('RGB'); i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).save(p,quality=60 if e=='avif' else 84)
os.makedirs('img/2026/12/photo-fix',exist_ok=True); P='/img/2026/12/photo-fix/'
sizes('img/2021/09/1-1-1200.jpg','img/2026/12/photo-fix/metrotown-desks',(480,960,1200)); sizes('img/2021/09/1-480.jpg','img/2026/12/photo-fix/airdrie-waiting',(480,))
for f in glob.glob('**/*.html',recursive=True):
    s=rd(f)
    if '/img/2021/09/1-' in s:
        s=re.sub(r'/img/2021/09/1-1-(480|960|1200)\.(avif|jpg)',P+r'metrotown-desks-\1.\2',s)
        s=re.sub(r'/img/2021/09/1-480\.(avif|jpg)',P+r'airdrie-waiting-480.\1',s); wr(f,s)
# 15 Dental page: chair services shows the chair, offices shows a Smile Plus work desk (it showed an optometry room)
f='dental-clinic/index.html'; s=rd(f)
if 'Office: West Airdrie Dental' in s:
    ch=sp(s,'den-chair'); of=sp(s,'den-office')
    s=s.replace(of[0],of[1]+ch[2].replace('Operatory at','Work desk at').replace('Operatory:','Work desk:')+of[3],1)
    s=s.replace(ch[0],ch[1]+ch[2].replace('01.06.20','01.06.21').replace('Operatory at','Treatment chair at').replace('Operatory:','Treatment chair:')+ch[3],1)
    wr(f,s)
# 16 Opto-mization opens on the clinic, not on a blurred close-up
f='portfolio-2/opto-mization-neurovisual-vision-therapy-victoria/index.html'; s=rd(f)
if s.find('Opto-mization-0127')<s.find('Opto-mization-0041'):
    wr(f,s.replace('mization-0127','mization-@@').replace('mization-0041','mization-0127').replace('mization-@@','mization-0041'))
# 17 Optima is a pharmacy: its related list and the link to it say so. The Motion Lab is a physiotherapy gym
def rel(k): return re.search(r'<section class="cs-rel wrap".*?</section>',rd(f'portfolio-2/{k}/index.html'),re.S)[0]
f='portfolio-2/optima-pharmacy-surrey-bc/index.html'; s=rd(f)
wr(f,s.replace(rel('optima-pharmacy-surrey-bc'),rel('coastal-care-pharmacy')) if 'More Medical clinic projects' in s and 'optima' not in rel('coastal-care-pharmacy') else s)
f='portfolio-2/the-motion-lab-surrey-bc/index.html'; wr(f,re.sub(r'(nx-cta"[^>]*>)Medical Clinic, Surrey',r'\1Pharmacy, Surrey',rd(f)))
f='portfolio-2/icollab-healthcare-surrey-bc/index.html'; wr(f,re.sub(r'(nx-cta"[^>]*>)Medical Lab, Surrey',r'\1Physiotherapy, Surrey',rd(f)))
# 18 Coastal Care lab: the fallback file is the real photo too
f=L+'projects/coastal-care-compounding-lab/index.html'; s=rd(f)
wr(f,re.sub(r'src="/img/2026/12/coastal-care-lab/gen/lab-ante-1440\.jpg"( srcset="/img/2026/12/coastal-care-lab/site-06-480)',r'src="/img/2026/12/coastal-care-lab/site-06-960.jpg"\1',s))
# 19 a computer drawing must not carry a project's name
f=L+'index.html'; wr(f,re.sub(r'(cr-hoods-1200\.jpg"[^>]*></picture><span class="zs-rp-t"[^>]*>)Clean Room: Coastal Care Compounding Lab',r'\1Sterile Clean Room',rd(f)))
# 20 the city under each project name matches the Location row, written the same way everywhere
for f in glob.glob('portfolio-2/*/index.html'):
    s=rd(f); m=re.search(r'Location\s*</dt>\s*<dd[^>]*>\s*([^<]*)',s)
    if not m: continue
    loc=m[1].strip()
    if 'class="cs-place"' in s: s=re.sub(r'(<span class="cs-place"[^>]*><span class="sr-only"[^>]*>, </span>)[^<]*',lambda k:k[1]+loc,s,count=1)
    else: s=re.sub(r'(<span class="cs-big".*?</span></span></span>)\s*</h1>',lambda k:f'{k[1]} <span class="cs-place" {A}><span class="sr-only" {A}>, </span>{loc}</span> </h1>',s,count=1,flags=re.S)
    s=s.replace(f'{A}>By</span>',f'{A}>by</span>').replace(f'{A}>Telus</span>',f'{A}>TELUS</span>')
    wr(f,s)
# 21 Canadian spelling in the visible words only
CA={'color':'colour','Color':'Colour','colors':'colours','Colors':'Colours','colored':'coloured','centers':'centres','labor':'labour','favorable':'favourable','odors':'odours','neighborhood':'neighbourhood'}
for f in glob.glob('**/index.html',recursive=True):
    if f.startswith('marketing/'): continue
    s=rd(f); p=re.split(r'(<(?:script|style|svg)\b.*?</(?:script|style|svg)>|<[^>]+>)',s,flags=re.S)
    p[::2]=[re.sub(r'\b('+'|'.join(CA)+r')\b(?! doppler)',lambda m:CA[m[1]],x) for x in p[::2]]
    s=''.join(p).replace('Color doppler','Colour Doppler'); wr(f,s)
