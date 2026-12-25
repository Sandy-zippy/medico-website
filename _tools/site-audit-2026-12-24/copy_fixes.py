#!/usr/bin/env python3
"""Wording and fact fixes from the 24 Dec page-by-page read. Safe to run again.
Usage: python3 copy_fixes.py [--check]   (--check: list any old wording still on the site, exit 1)"""
import re,sys,glob,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
P='portfolio-2/'
# (page or '*', old, new)
F=[
(P+'coastal-care-pharmacy','a 1,800 sq ft full-service','a 1,950 sq ft full-service'),
(P+'coastal-care-pharmacy',"It's functional floor plan and task specific areas allows","Its functional floor plan and task-specific areas allow"),
(P+'cornerstone-pediatric-langley-bc','cabinetry storage while maintaining','cabinetry provides storage while maintaining'),
(P+'cornerstone-pediatric-langley-bc','from check-in through consultation</p>','from check-in through consultation.</p>'),
(P+'cornerstone-pediatric-langley-bc','<p data-astro-cid-46fmlofg>1,000 sq ft PEDIATRIC CLINIC</p>',''),
('*','My Health Centre Surrey BC in 10,000 sq ft was designed','My Health Centre in Surrey, BC is an 8,203 sq ft clinic designed'),
('*','is a 3,000 sq ft community Pharmacy','is a 2,854 sq ft community Pharmacy'),
('*','Beyond Physiotherapy: A sanctuary for fitness and rehabilitation is an outstanding 2,345 sq ft clinic located in Surrey, BC.','Neurofocus Physiotherapy is a 2,343 sq ft clinic in Surrey, BC, built as a sanctuary for fitness and rehabilitation.'),
('*','NeuroFocus','Neurofocus'),
(P+'smile-plus-dentistry-surrey-bc','href="/medical-clinic/" data-astro-cid-46fmlofg>More Medical clinics','href="/dental-clinic/" data-astro-cid-46fmlofg>More Dental clinics'),
(P+'smile-plus-dentistry-surrey-bc','<span data-astro-cid-46fmlofg>Pulse</span></span><span class="nx-line" data-astro-cid-46fmlofg><span data-astro-cid-46fmlofg>Pharmacy</span>','<span data-astro-cid-46fmlofg>Pulse Medical</span></span><span class="nx-line" data-astro-cid-46fmlofg><span data-astro-cid-46fmlofg>Clinic</span>'),
('*','three-exam lanes','three exam lanes'),
(P+'shangyee-wellness-vancouver-bc','<p data-astro-cid-46fmlofg>1,100 sq ft WELLNESS &amp; SPA</p>',''),
(P+'shangyee-wellness-vancouver-bc','<div style="--n:2" data-astro-cid-46fmlofg><dt data-astro-cid-46fmlofg>Photos</dt>','<div style="--n:2" data-astro-cid-46fmlofg><dt data-astro-cid-46fmlofg>Size</dt><dd data-astro-cid-46fmlofg>1,100 sq ft</dd></div><div style="--n:3" data-astro-cid-46fmlofg><dt data-astro-cid-46fmlofg>Photos</dt>'),
(P+'shangyee-wellness-vancouver-bc','class="cs-spec wrap" style="--cols:3"','class="cs-spec wrap" style="--cols:4"'),
(P+'restore-sports-medicine','More chiro projects.','More Medical clinic projects.'),
(P+'optima-pharmacy-surrey-bc','<dd data-astro-cid-46fmlofg>Medical Clinic and Pharmacy</dd>','<dd data-astro-cid-46fmlofg>Pharmacy</dd>'),
(P+'optima-pharmacy-surrey-bc','"about":"Medical Clinic and Pharmacy design','"about":"Pharmacy design'),
(P+'optima-pharmacy-surrey-bc','href="/medical-clinic/" data-astro-cid-46fmlofg>More Medical clinics','href="/pharmacy-clinic/" data-astro-cid-46fmlofg>More Pharmacies'),
('*','reception and dispensary. Allowing for','reception and dispensary, allowing for'),
('*',"the patient's remained comfortable","patients remained comfortable"),
('*','a clinic with newest and best','a clinic with the newest and best'),
('*','Clearlight Eye Care provide unmatched','ClearLight Eyecare provides unmatched'),
('*','Clearlight Eye Care','ClearLight Eyecare'),
('*','Marine Drive Vet Clinic Veterinary clinic is a 1,400 sq ft clinic','Marine Drive Vet Clinic is a 1,400 sq ft Veterinary clinic'),
('*','Pulse Medical is a multidisciplinary healthcare clinic, with years of experience, our medical team provides our patients with comprehensive, accessible, and quality medical services. We strive to help you improve your quality of life, achieve your wellness goals, and support your best possible life.','Pulse Medical is a multidisciplinary healthcare clinic in Surrey, BC. Its experienced medical team gives patients comprehensive, accessible and quality care, and helps them improve their quality of life and reach their wellness goals.'),
('*','Ophthalmology /Gynecology','Ophthalmology and Gynecology'),
('*','had a pleasure of installing','had the pleasure of installing'),
('*','Babylon By Telus Health','Babylon by TELUS Health'),('*','Babylon by Telus Health','Babylon by TELUS Health'),
('*','Telus Communications','TELUS Communications'),
('*','cool colors with','cool colours with'),('*','neutral-colored tile','neutral-coloured tile'),('*','neutral colors from','neutral colours from'),('*','light colored walls','light-coloured walls'),
('*','to maximise the use','to maximize the use'),
('*','throughout the entire clinic, to tie the look together the lighting','throughout the entire clinic. To tie the look together, the lighting'),
('*','Because of how busy the clinic is all','Because of how busy the clinic is, all'),
('*','construct this Medical clinic from the ground up','construct this Optometry clinic from the ground up'),
(P+'the-motion-lab-surrey-bc','More Medical lab projects.','More Physiotherapy projects.'),
# service pages
('*','plumbing and Mechanical trades','plumbing and mechanical trades'),('*','plumbing, Mechanical and fire','plumbing, mechanical and fire'),
('*','Architect, Mechanical and electrical engineers','Architect, mechanical and electrical engineers'),
('*','standards for Mechanical and electrical systems','standards for mechanical and electrical systems'),
('*','ceiling space and Mechanical system','ceiling space and mechanical system'),
('*','>Enter medical','>Enter Medical'),
('*','Comments Or Questions','Comments or questions'),
('*','What decides cost','What Decides Cost'),('*','What decides time','What Decides Time'),
('*','local anesthesia','local anaesthesia'),
('*','\u200b',''),
('*','Burnaby Burnaby','Burnaby'),
('*','task specific areas','task-specific areas'),('*','day to day functions','day-to-day functions'),('*','comfortable welcoming','comfortable, welcoming'),
('*','up to date computer security','up-to-date computer security'),
# labs
('*','NAPRA Level A, b and c rooms','NAPRA Level A, B and C rooms'),
('*','at at least 12 ACPH','at 12 ACPH or more'),
('*','sit in a less Clean Room','sit in a less clean room'),
('*','Is us cost data','Is US cost data'),('*','use a us Cleanroom design','use a US Clean Room design'),
('*','Pharmacy Cleanroom certification','Pharmacy Clean Room certification'),('*','NAPRA Cleanroom requirements','NAPRA Clean Room requirements'),
('*','modular Cleanroom Pharmacy','modular Clean Room Pharmacy'),('*','Cleanroom project timeline','Clean Room project timeline'),
('*','temporary Cleanroom','temporary Clean Room'),('*','does Cleanroom certification take','does Clean Room certification take'),
# blog
('*','Americans with Disabilities Act (ADA) guidelines','BC Building Code accessibility requirements'),
('*','ADA compliance','accessibility code compliance'),
('*','Ensure that examination','Ensuring that examination'),
('*','local, state, and federal','local, provincial, and federal'),
('*','Before the construction start','Before construction starts'),
('*','already has an experience','already has experience'),
('*','Team Medico design to comply with Canadian Standard Association (CSA) standard','Team Medico designs to comply with the Canadian Standards Association (CSA) standard'),
('*','No many chairs','Too many chairs'),
('*','The Multi-purpose furniture is','Multi-purpose furniture is'),
('*','Use light, warm-colored paint on the walls can','Light, warm-coloured paint on the walls can'),
('*','a space for chair','a space for a chair'),
('*','for designing Veterinary clinic','for designing a Veterinary clinic'),
('*','pleasure in doing','pleasure of doing'),('*','with lot of','with lots of'),('*','injured or escape','injured or escaping'),
('*','is a top priority when designing Veterinary Clinic','are a top priority when designing a Veterinary clinic'),
('*','Noise from Veterinary Clinic','Noise from a Veterinary clinic'),
('*','about modern and contemporary','about the modern and contemporary'),
('*','designing Veterinary practice','designing a Veterinary practice'),
('*','company with right team','company with the right team'),('*','is the crucial step','is a crucial step'),
('*','to creating a distinctive','to create a distinctive'),('*','facilities; emphasizing','facilities, emphasizing'),('*','For example; an','For example, an'),
('*','is a intricate','is an intricate'),('*','Canada wide recognized','Canada-wide recognized'),
('*',"Inquire about the choosing a Medical clinic builder's","Inquire about the Medical clinic builder's"),
('*','and nearby Vancouver Island area','and the nearby Vancouver Island area'),
('*','Report shows','Reports show'),('*','builder that specialize ','builder that specializes '),
('*','like Dermatology','like dermatology'),
('*','How good design contributes to patient experience?','How good design contributes to patient experience'),
('*','What to look for when choosing a Medical clinic builder?','What to look for when choosing a Medical clinic builder'),
('*','such as medical and dental clinics','such as Medical and Dental clinics'),
('*','sq ft dental clinic','sq ft Dental clinic'),
('*','<meta name="zs-gate" content="web">','<meta name="zs-gate" content="landing-page-build">'),
('*','Dental, Optometry and physiotherapy clinics','Dental, Optometry and Physiotherapy clinics'),
('*','<b>Dispensary</b><span>and pharmacy</span>','<b>Dispensary</b><span>and Pharmacy</span>'),
('*','a projecting pharmacy sign','a projecting Pharmacy sign'),
('*','building a new dental practice','building a new Dental practice'),
# Sandy, 25 Dec: he is a doctor
('*','Ravinder Sarai','Dr. Ravinder Sarai'),
# Dal, 23 Dec: construction management and sub-trade management are the exact same thing
('*','<li data-astro-cid-qzaukqrv>Sub-Trade Management</li>',''),
# Dal, 5 Dec: add millwork to the build-out line; sub-trades have years of experience and are accredited
('construction','Drywall, Flooring and Finishes.</span>','Drywall, Flooring, Finishes and Millwork.</span>'),
('construction','drywall, flooring and finishes, in that order','drywall, flooring, finishes and millwork, in that order'),
('construction','every sub-trade we use is accredited. You','every sub-trade we use is accredited, with years of healthcare experience. You'),
# Dal, 5 Dec: "the team that created it", not "drew it"
('*','Managed by the Firm That Drew It','Managed by the Team That Created It'),
# walk-through photos are cropped tall on phones, so ask for a wider file than the screen
('*','sizes="(min-width: 768px) 80vw, 100vw"','sizes="(min-width: 768px) 80vw, 140vw"'),
]
E1={"'":r"(?:'|’|‘|&#39;|&#x27;|&rsquo;)"," ":r"(?: |&nbsp;)"}
def rx(o):
    if '<' in o or '"' in o or '>' in o: return re.compile(re.escape(o))
    return re.compile(''.join(E1.get(c) or (re.escape(c)) for c in o))
def pages():
    return [f for f in glob.glob('**/index.html',recursive=True)+glob.glob('*.html')+glob.glob('llms*.txt') if not f.startswith(('_tools','_astro'))]
if __name__=='__main__':
    chk='--check' in sys.argv; hits=0; src={f:open(f,encoding='utf-8',newline='').read() for f in set(pages())}; new=dict(src)
    for pg,o,n in F:
        r=rx(o); fs=[pg+'/index.html'] if pg!='*' else list(new); c=0
        for f in fs:
            s=new[f]
            if n and o in n and n in s: s0=s.replace(n,'\0'); t,k=r.subn('\0',s0); t=t.replace('\0',n)
            else: t,k=r.subn(lambda m:n.replace("'",'’') if '<' not in n and "'" in n else n,s)
            if k: c+=k; new[f]=t
        if chk and c: print('STILL THERE',c,o); hits+=c
        if not chk: print(('%4d '%c)+o[:90])
    if chk: sys.exit(1 if hits else 0)
    for f in new:
        if new[f]!=src[f]: open(f,'w',encoding='utf-8',newline='').write(new[f])
