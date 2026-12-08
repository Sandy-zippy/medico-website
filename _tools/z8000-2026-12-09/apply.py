"""CSA Z8000 page rebuilt like Construction, Design and Labs (Sandy 9 Dec 12:10 AM IST: "CSA Z8000, let's finish that one next
... go in depth as you went for construction, design and labs"; Dal 5 Dec: "a separate section for Z8000").

Runs AFTER _tools/construction-2026-12-08/apply.py (reuses its helpers and zs-con-css) and before millwork-off.
- /csa-z8000-standard/ main = one treatment room in 3D (_astro/z8k-room.js, data-mod="z8k"), sized from the construction
  drawing of a Medico Medical clinic and Pharmacy in Vancouver (not open yet, so the page does not name it). Sandy 9 Dec
  4:13 AM IST: the whole-clinic plan was too big to read while scrolling. Chapters: the room on the drawing, speech-private
  walls, the hand-hygiene sink, supply and return air, door and clear floor, plumbing and mechanical, commissioning.
- "What it means for your clinic" accordion: one REAL Medico clip per row (Sandy 9 Dec 4:13 AM IST: "pick real videos"),
  cut from Medico's own Instagram reels (cutter: makezr.py, kept beside this file), plus common questions.
- The old blog body (Core Values list, long FAQ) goes.
Facts: CSA Group's health care facilities pages (Z8000 covers all facility types regardless of size, expanded ambulatory care
section; companion standards Z317.1, Z317.2, Z317.13, Z8001, Z8002), CSA Z8001-2026 scope (acoustic testing is in commissioning),
Public Health Ontario CRMD space guide (hand-hygiene sink in each exam room near the latch side; separate clean and soiled rooms;
waiting visible from reception), Fraser Health Technical Design Requirements (work must align with CSA Z8000 and Z317.13).
No numbers are quoted that the sources above do not give.
Idempotent.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
os.chdir(os.path.join(HERE, '..', '..'))
src = open('_tools/construction-2026-12-08/apply.py', encoding='utf-8').read()
ns = {'__file__': os.path.abspath('_tools/construction-2026-12-08/apply.py')}
exec(compile(src[:src.index('for path in sorted(glob.glob')], 'construction-helpers', 'exec'), ns)
B, C, pic, article, SVC, PLUS = ns['B'], ns['C'], ns['pic'], ns['article'], ns['SVC'], ns['PLUS']
Z = f'{B}/csa-z8000-standard'
PCR = f'{B}/pharmacy-clean-rooms'

H1 = 'Clinics built to the Canadian healthcare standard.'
LEDE = 'CSA Z8000 sets how healthcare spaces in Canada are planned, designed and built. Here it is in a Medico Medical clinic and Pharmacy in Vancouver, modelled from its construction drawings.'
# Not open yet, so the page does not name the clinic (Sandy 9 Dec) and the banner ends on the finished room, not a photo.
CH = [  # world anchors are in metres inside the treatment room (_astro/z8k-room.js)
    ('The room', 'Built on real drawings', 'A treatment room in a Medico Medical clinic and Pharmacy in Vancouver, modelled to scale from its construction drawings.',
     [('Treatment room', '4.35 m by 2.72 m, from the drawing.', '0,0.05,-1.36', '-60,-120', .4),
      ('One of 14 rooms', 'Exam, treatment and cosmetic rooms.', '2.175,0.05,1.36', '80,-110', .6)]),
    ('Privacy', 'Walls that keep conversations in', 'Treatment and exam room walls built for speech privacy.',
     [('Steel studs', 'The frame of the wall.', '1.2,1.6,-1.42', '-60,-130', .3),
      ('Insulation and board', 'Fills the wall, closes both sides.', '1.2,2.2,-1.0', '80,-110', .6)]),
    ('Hand hygiene', 'A sink where hands meet patients', 'A hand-hygiene sink in the room, on the drawing.',
     [('Hand-hygiene sink', 'In the room, not down the hall.', '-1.45,0.95,-1.06', '-60,-130', .3),
      ('Counter and cabinets', 'Laminate that wipes clean.', '-0.6,0.9,-0.8', '80,-110', .6)]),
    ('Air', 'Fresh air to every room', 'A new energy recovery ventilator brings fresh air to every room.',
     [('Supply air', 'Comes in through the ceiling diffuser.', '-0.35,2.7,0.25', '-60,-130', .2),
      ('Return air', 'Leaves through the return grille.', '1.35,2.7,-0.75', '80,-120', .55)]),
    ('Access', 'Room to move', 'A wide door and clear floor beside the table.',
     [('Door', 'Swings clear of the table.', '2.175,1.2,0.75', '-60,-130', .3),
      ('Clear floor', 'Space to turn beside the table.', '1.05,0.05,0.62', '80,-110', .6)]),
    ('Services', 'Plumbing and mechanical, planned together', 'Water and drain run in the wall to the sink. The duct feeds the diffuser.',
     [('Water and drain', 'Inside the wall, to the sink.', '-1.45,0.6,-1.42', '-60,-130', .3),
      ('Supply duct', 'Above the ceiling, to the diffuser.', '-0.35,3.25,-0.85', '80,-120', .6)]),
    ('Commissioning', 'Commissioned and handed over', 'Systems tested to CSA Z8001, then handed to your team.',
     [('Air balancing', 'Every grille measured and reported.', '-0.35,2.5,0.25', '-60,-130', .3),
      ('Handover', 'Records for upkeep, to CSA Z8002.', '0.75,1.0,-0.62', '80,-120', .6)]),
]
REAL = ('z8k-end', '3D model of the finished treatment room, modelled from the construction drawings of a Medico Medical clinic and Pharmacy in Vancouver',
        'Treatment room, a Medico Medical clinic and Pharmacy, Vancouver. Modelled from its construction drawings.')

def sv_section():
    a = SVC.find('<section class="sv"'); b = SVC.find('<section class="scope"')
    t = SVC[a:b].rstrip()
    t = t.replace('<section class="sv" data-sv ', '<section class="sv con" data-con data-mod="z8k" ', 1)
    t = re.sub(r'(<span aria-current="page" ' + C + r'>)Services(</span>)', r'\1CSA Z8000\2', t)
    t = re.sub(r'(<p class="sv-kick" ' + C + r'>).*?(</p>)', r'\1CSA Z8000\2', t)
    t = re.sub(r'(<h1 id="sv-h1" ' + C + r'>).*?(</h1>)', r'\g<1>' + H1 + r'\2', t)
    t = re.sub(r'(<p class="sv-lede" ' + C + r'>).*?(</p>)', r'\g<1>' + LEDE + r'\2', t)
    t = re.sub(r'(<p class="sv-cue")', f'<div class="svh-ctas" {C}><a class="btn btn-primary" href="#consult" {C}>Check My Unit</a></div> ' + r'\1', t, count=1)
    rail = ''.join(f'<li {C}>{c[0]}<i {C}><b {C}></b></i></li>' for c in CH)
    t = re.sub(r'(<ol class="sv-rail"[^>]*>).*?(</ol>)', lambda m: m.group(1) + ' ' + rail + ' ' + m.group(2), t, flags=re.S)
    arts = []
    for i, (_, title, line, labs) in enumerate(CH):
        li = ''.join(f'<li class="sv-lab" data-a="{a_}" data-o="{o_}" data-t="{t_}" {C}><b {C}>{l}</b><span {C}>{d}</span></li>' for l, d, a_, o_, t_ in labs)
        arts.append(f'<article class="sv-ch" data-ch="{i}" {C}> <img class="sv-still" src="{Z}/z8k-{i + 1}.webp" alt="3D model of a Medico Medical clinic and Pharmacy in Vancouver, from its construction drawings: {title.lower()}" width="1200" height="800" loading="lazy" decoding="async" {C}> '
                    f'<div class="sv-txt" {C}> <h2 {C}>{title}</h2> <p class="sv-line" {C}>{line}</p> </div> <ul class="sv-labs" role="list" {C}> {li} </ul> </article>')
    t = re.sub(r'<article class="sv-ch".*</article>', lambda m: ''.join(arts), t, count=1, flags=re.S)
    t = re.sub(r'\s*<figure class="sv-done".*?</figure>', '', t, flags=re.S)
    real = f'<figure class="con-real" {C}><img src="{Z}/{REAL[0]}.webp" alt="{REAL[1]}" width="1920" height="1080" loading="lazy" decoding="async" style="background:#040d1c" {C}><figcaption {C}>{REAL[2]}</figcaption></figure>'
    return t.replace('</article> </div>', '</article> ' + real + ' </div>', 1)

def lk(href, text): return f'<a class="link" href="{href}">{text}</a>'

def vid(kind, alt):
    return (f'<video class="con-vid" poster="{Z}/{kind}.webp" width="720" height="480" '
            f'autoplay muted loop playsinline preload="auto" aria-label="{alt}" {C}>'
            f'<source src="{Z}/{kind}.webm" type="video/webm"><source src="{Z}/{kind}.mp4" type="video/mp4"></video>')

FAQ = [
    ('Is CSA Z8000 mandatory for a private clinic?', 'No law requires it for a private clinic.',
     'It is not law for a private clinic. Health authorities build to it and write it into their contracts: Fraser Health’s design requirements say work must align with CSA Z8000 and CSA Z317.13. We build every clinic to it anyway, because it is the Canadian baseline for healthcare space.'),
    ('Does it apply to a small clinic?', 'Yes. Size does not matter.',
     'CSA Group writes it for every type of healthcare facility, whatever its size, location or services, and the standard has a full section for ambulatory care: the family practice, Dental, Optometry and physiotherapy clinics we build.'),
    ('Is a Pharmacy covered?', 'Yes, with NAPRA for compounding.',
     f'A Pharmacy is a healthcare space too. Compounding rooms follow the NAPRA model standards on top of it. {lk(PCR + "/", "Labs &amp; Clean Rooms")}'),
    ('Does building to it slow the job down?', 'No. It is planned in from the first drawing.',
     'Sinks, utility rooms, air and wall types are drawn into the plan from day one, so nothing is added late. Commissioning is booked into the schedule before the walls go up.'),
]

CL = f'{B}/construction'
def clipstack(rows):
    # one clip per row (Sandy 9 Dec 1:51 AM IST: "one specific point needs to be there"); the open row picks the clip
    out = []
    for n, (k, alt, base) in enumerate(rows):
        src = base or Z
        out.append(f'<video class="con-vid z8k-v{" on" if n == 0 else ""}" data-k="{k}" data-anim="{src}/{k}.anim.webp" poster="{src}/{k}.webp" width="720" height="480" '
                   + ('autoplay ' if n == 0 else '') + f'muted loop playsinline preload="{"auto" if n == 0 else "none"}" aria-label="{alt}" {C}>'
                   f'<source src="{src}/{k}.webm" type="video/webm"><source src="{src}/{k}.mp4" type="video/mp4"></video>')
    return f'<div class="z8k-clips" {C}>' + ''.join(out) + '</div>'

def zitem(title, line, body, k):
    return (f'<details class="sc-item" data-clip="{k}" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b><span {C}>{line}</span></span>{PLUS}</summary> '
            f'<div class="sc-body" {C}> <p {C}>{body}</p> </div> </details>')

def zart(i, h, lead, rows):
    fig = clipstack([(k, alt, base) for (_, _, _, k, alt, base) in rows])
    return (f'<article class="sc-ch" aria-labelledby="sc-h-{i}" {C}> <figure class="sc-doc z8k-fig" {C}>{fig}</figure> '
            f'<div class="sc-col" {C}> <h3 id="sc-h-{i}" {C}>{h}</h3> <p class="sc-lead" {C}>{lead}</p> ' + ''.join(zitem(t, l, bd, k) for t, l, bd, k, _, _ in rows) + ' </div> </article>')

RV = 'Real Medico footage: '  # Sandy 9 Dec 4:13 AM IST: real videos of Medico jobs in every section, not 3D
ROWS = [
    ('Infection prevention', 'Infection control, drawn into the plan.', [
        ('Hand-hygiene sinks', 'Where hands meet patients.',
         'Dedicated hand-hygiene sinks in the treatment and procedure rooms, placed where the plan and your college call for them.', 'z8k-sinks', RV + 'hand hygiene at a sink at Pulse Medical and Pharmacy, and a sink at iCollab Healthcare', None),
        ('Medical-grade laminates', 'Non-porous where hands and fluids are.',
         'Counters, cabinets and exam room surfaces in medical-grade laminates that wipe down and stand up to disinfectants.', 'con-mill', 'Exam room cabinets and counters in medical-grade laminate on Medico jobs', CL)]),
    ('Patients and privacy', 'Seen from the desk, private in the room.', [
        ('Waiting room in view', 'The front desk sees every chair.',
         'Waiting is laid out so the front desk sees every seat, with room between them.', 'z8k-wait', RV + 'the waiting area at Axis Primary Care, every seat in view of the desk', None),
        ('Private rooms', 'What is said stays in the room.',
         'Exam and consult rooms with walls built for speech privacy, doors that close and glass that keeps the room private.', 'z8k-priv', RV + 'a consult room and frosted glass doors at iCollab Healthcare', None)]),
    ('Air, water and power', 'The systems behind the walls, to their own CSA standards.', [
        ('Mechanical', 'Designed to CSA Z317.2.',
         'Fresh, filtered air to every room, with air changes and pressures set by the room’s use, designed to CSA Z317.2. Where your clinic needs an isolation room, it is held at negative pressure.', 'z8k-air', RV + 'ductwork going in at the Apra clinic and Pharmacy', None),
        ('Plumbing', 'Designed to CSA Z317.1.',
         'Water and drains to every sink, with the special requirements of healthcare plumbing in CSA Z317.1.', 'z8k-pipe', RV + 'plumbing and electrical rough-in at the Apra clinic and Pharmacy', None)]),
    ('Building in a working clinic', 'Your patients keep coming while we build.', [
        ('CSA Z317.13', 'Infection control during construction.',
         'Before work starts in an open clinic, the zone is assessed and sealed: hoarding to the ceiling, a sticky mat at the door and negative air filtered and sent outside. The job runs one zone at a time, so patients never walk through the work.', 'z8k-reno', RV + 'Coquitlam Animal Hospital as an empty space, then finished', None),
        ('Health authority work', 'Built to their design requirements.',
         'Health authority projects name CSA Z8000 and CSA Z317.13 in their contracts. We plan the job around them from the first drawing.', 'z8k-plan', RV + 'changes marked on the construction drawing for Humble Pharmacy', None)]),
    ('Commissioning and handover', 'Tested before the first patient.', [
        ('Commissioning', 'Tested to CSA Z8001.',
         'Air, water, power and room assemblies are tested against the design, acoustic barriers included, before your first patient.', 'z8k-comm', RV + 'the final walkthrough of a finished Medico clinic, room by room', None),
        ('Operation and maintenance', 'Records for upkeep, to CSA Z8002.',
         'Manuals, warranties and maintenance records are handed to your team, so the clinic keeps working the way it was built.', 'z8k-om', RV + 'iCollab Healthcare at handover, reception and storefront', None),
        ('Final approvals', 'Ready for your college’s sign-off.',
         'Inspections booked and attended through to final occupancy.', 'z8k-final', RV + 'finished exam rooms at Axis Primary Care', None)]),
]

def scope_section():
    arts = [zart(i, h, lead, rows) for i, (h, lead, rows) in enumerate(ROWS)] + [
        article(len(ROWS), pic('img/2026/11/vida/vida-medical-clinic-vancouver-7', 'Exam room with exam table, casework and hand-hygiene sink at a Medico clinic in Vancouver', sizes='(min-width: 1024px) 640px, 100vw'),
                'Common questions', 'What clinic owners ask us about CSA Z8000.', FAQ)]
    return (f'<section class="scope" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
            f'<h2 id="scope-h" {C}>What it means for your clinic</h2> <p {C}>Open any line for the detail.</p> </header> '
            f'<div class="sc-cols" {C}> ' + ' '.join(arts) + ' </div> </div> </section>')

ns['sv_section'], ns['scope_section'] = sv_section, scope_section
ZJS = ('<script id="zs-z8k-js">(function(){'
       # phones in low-power mode, and browsers without the video type, never start the clip: swap in the animated WebP of the same clip
       'function fb(x){if(x.tagName!=="VIDEO"||x.dataset.fb)return;x.dataset.fb=1;var i=new Image();i.src=x.dataset.anim;i.alt=x.getAttribute("aria-label")||"";i.className=x.className;i.dataset.k=x.dataset.k;i.width=720;i.height=480;x.pause();x.replaceWith(i)}'
       'function go(x){if(x.tagName!=="VIDEO")return;x.preload="auto";var e=x.querySelectorAll("source");e.length&&e[e.length-1].addEventListener("error",function(){fb(x)});var p=x.play();p&&p.catch(function(){fb(x)});setTimeout(function(){if(x.isConnected&&x.classList.contains("on")&&((x.paused&&x.currentTime===0)||x.networkState===3||(x.readyState<2&&x.networkState!==2)))fb(x)},3000)}'
       'document.querySelectorAll(".z8k-fig").forEach(function(f){var a=f.closest("article");'
       'function show(k){f.querySelectorAll(".z8k-v").forEach(function(x){var on=x.dataset.k===k;x.classList.toggle("on",on);if(on)go(x);else if(x.tagName==="VIDEO")x.pause()})}'
       'new IntersectionObserver(function(e,o){if(e[0].isIntersecting){var c=f.querySelector(".z8k-v.on");c&&go(c);o.disconnect()}}).observe(f);'
       'a.querySelectorAll("details[data-clip]").forEach(function(d){d.addEventListener("toggle",function(){if(d.open)show(d.dataset.clip)});'
       'd.querySelector("summary").addEventListener("mouseenter",function(){show(d.dataset.clip)})})})})()</script>')
ZCSS = '<style id="zs-z8k-css">.z8k-clips{position:relative}.z8k-clips .z8k-v{display:none!important}.z8k-clips .z8k-v.on{display:block!important}.con-real img{object-fit:contain!important;background:#040d1c}</style>'
p = 'csa-z8000-standard/index.html'
s0 = open(p, encoding='utf-8').read()
s = ns['construction'](s0)
if 'mjittxup' not in ''.join(re.findall(r'<style>.*?</style>', s, re.S)):
    SV = [m for m in re.findall(r'<style>.*?</style>', open('services/index.html', encoding='utf-8').read(), re.S) if 'mjittxup' in m][0]
    s = s.replace('</head>', SV + '</head>', 1)
s = re.sub(r'<title>[^<]*</title>', '<title>CSA Z8000 Clinic Construction | The Medico Group</title>', s, count=1)
s = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="Clinics built to CSA Z8000, the Canadian standard for healthcare facilities: hand-hygiene sinks, private rooms, mechanical to CSA Z317.2, infection control during construction to CSA Z317.13 and commissioning to CSA Z8001."', s, count=1)
s = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*"', r'\1CSA Z8000 Clinic Construction | The Medico Group"', s)
if 'name="zs-gate"' not in s:
    s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
# FAQ structured data matches the questions on the page
faq = ('<script type="application/ld+json" id="zs-z8k-faq">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":['
       + ','.join('{"@type":"Question","name":"%s","acceptedAnswer":{"@type":"Answer","text":"%s"}}' % (q, re.sub(r'<[^>]+>', '', a).replace('"', '\\"').replace('&amp;', '&')) for q, _, a in FAQ) + ']}</script>')
s = re.sub(r'<script type="application/ld\+json" id="zs-z8k-faq">.*?</script>', '', s, flags=re.S)
s = re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"FAQPage".*?</script>', '', s, flags=re.S)
s = s.replace('</head>', faq + '</head>', 1)
s = re.sub(r'<script id="zs-z8k-js">.*?</script>', '', s, flags=re.S); s = re.sub(r'<style id="zs-z8k-css">.*?</style>', '', s, flags=re.S)
s = s.replace('</head>', ZCSS + '</head>', 1).replace('</body>', ZJS + '</body>', 1)
if s != s0: open(p, 'w', encoding='utf-8').write(s); print('z8000 rebuilt')
