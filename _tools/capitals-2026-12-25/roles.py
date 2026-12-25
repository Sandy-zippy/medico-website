# Which kinds of text are titles (T) and which are running copy (C). Read by capitals.py.
WORD=set('w'.split())
# never touched, with everything inside them: client words, sources, chat bubbles
FROZEN=set('vs pf-words tm-quote tm-head bub o-src sb-src dc-sources lx-sources ab-bib refs'.split())|{'p.tm-head'}
C='''p <li.|p <div.ab-text|p <div.sc-body|p.cf-lead|p <div.cs-text|p <div.lxb|p.cs-lede|p <div.prose|p <div.|p <div.dd-q
p <details.|p.tip|p.dd-lead|p.pfh-lead|p.sb-lead|p.sb-note|p.eq-lead|p.sv-lede|p.zh-lede|span.bp-dek|span.bf-dek|p.ct-lead|p.ct-sub|p.job-s
p <blockquote.pull|p <details.pf-more|p <details.tm-more|p <div.m-card-body|p <div.sv-head|p <article.|p <article.found|p.ty-lead|p.ty-small
p <div.ty-mhead|button <li.|span <p.job-n|p <header.sc-head|p.sc-after|p.eq-fine|p.wl-lead|p.gm-lead|p.dc-intro|p <div.c-draft|p.o-note|p.svh-sub|a.inl|p <header.svx-head|p <header.z8k-types-head'''
T='''p.ab-big|p <div.dd-c|span.f-when|span.room-cap|p.dd-x|span.svx-l|span <div.bd-final|p.sc-cities|p.rooms-list|p.dc-lead|p.job-we|p.eq-spec|span <li.done|span <li.now|span <li.
p.sv-line|p.sc-lead|span <li.sv-lab|p.ft-line|p.cf-q|p.ft-h|p.lx-by|p.o-kick|p.ah-dek|summary <details.pf-more|summary <details.tm-more'''
FORCE={k:v for s,v in((C,False),(T,True)) for k in re.split(r'[|\n]',s)}
# words drawn by scripts: 3D labels, stage names, button states
LAB='pharmacy-clean-rooms/projects/coastal-care-compounding-lab/'
JS={LAB+'lab3d.js':['Non-haz anteroom','Non-haz clean room','Haz anteroom','Haz clean room','Non-haz non-sterile','Haz non-sterile'],
LAB+'labfx.js':['Clean room','Slab and drains','New steel','Washrooms and staff room','Exhaust and fresh air','Rooftop unit and condenser'],
'millwork/mw3d.js':['Solid surface top','Laminate front','Cabinet boxes','Lower check-in counter','Outlets and data inside the desk','Sink drain set by the drawing','Backing in the wall','Sealed, adjusted and checked'],
'telehealth-equipment-integration/th3d.js':['STC 50 wall, built to the structure','Gaskets and a drop seal','CAC 40 ceiling tiles','Soft light in front','Network point at the desk','Exam room down the hall'],
'_astro/des-plan3d.js':['City review set'],
'_astro/svcmini.BJgmgYXf.js':['Clinic fit-out, floor plan','Coastal blue','Furniture and equipment','Issued for permit','Lights on, keys handed over','Plumbing and electrical rough-in','Room layout','Sage and walnut','Site assessment','Slab and set-out','Steel stud framing','Walls set out','Warm oak'],
'_astro/build3d.oGFksA7D.js':['Consult rooms','Exam rooms'],
'lead-form.js':['Sending your details…'],
'_astro/ProjectGrid.astro_astro_type_script_index_0_lang.DDPxOPCB.js':['clinic','clinics']}
