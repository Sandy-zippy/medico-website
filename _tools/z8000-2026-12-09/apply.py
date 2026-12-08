"""CSA Z8000 page rebuilt like Construction, Design and Labs (Sandy 9 Dec 12:10 AM IST: "CSA Z8000, let's finish that one next
... go in depth as you went for construction, design and labs"; Dal 5 Dec: "a separate section for Z8000").

Runs AFTER _tools/construction-2026-12-08/apply.py (reuses its helpers and zs-con-css) and before millwork-off.
- /csa-z8000-standard/ main = a 3D clinic wing (_astro/z8k-clinic.js, data-mod="z8k") that shows what the standard changes:
  built on a REAL plan (Sandy 9 Dec 1:00 AM IST): Vida Medical Clinic, Vancouver (vida-plan.json, CAD sheet by sheet.py/ezdxf):
  plan -> waiting in view of reception -> accessible washroom -> a sink in every exam room -> acoustic walls -> air
  -> commissioning; ends on the real Vida exam room, the same clinic.
- "What it means for your clinic" accordion: four clips rendered from the same model, plus common questions.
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
LEDE = 'CSA Z8000 sets how healthcare spaces in Canada are planned, designed and built. Here it is in a real Medico clinic.'
# The model is Vida Medical Clinic, Vancouver: Medico's plan (vida-plan.json, drawn as a CAD sheet by sheet.py with ezdxf).
CH = [
    ('The plan', 'Built on a real plan', 'Vida Medical Clinic in Vancouver, drawn and built by Medico.',
     [('Vida Medical Clinic', 'Vancouver. Drawn and built by Medico.', '-5.66,0.3,3.22', '-60,-120', .4),
      ('Seven exam rooms', 'Plus waiting, washroom and staff areas.', '2.18,0.3,0.15', '80,-110', .6)]),
    ('Front of house', 'Waiting in view of reception', 'The front desk can see every chair in the waiting area.',
     [('Reception', 'The desk faces the waiting area.', '-5.55,1.1,0.15', '-60,-130', .3),
      ('Waiting area', 'Every chair in view of the desk.', '-5.9,0.6,4.17', '80,-110', .6)]),
    ('Washroom', 'An accessible washroom', 'Room to turn a wheelchair, right off the waiting area.',
     [('Accessible washroom', 'Off the waiting area.', '-2.6,1.2,3.3', '-60,-130', .3),
      ('Turning circle', 'Clear floor to turn a wheelchair.', '-2.83,0.1,3.46', '80,-110', .6)]),
    ('Hand hygiene', 'A sink in every exam room', 'Seven exam rooms, seven hand-hygiene sinks.',
     [('Hand-hygiene sink', 'In every exam room.', '-2.81,1,0.41', '-60,-130', .3),
      ('Every room the same', 'Exam 1 to Exam 7.', '3.42,1,-0.4', '80,-110', .6)]),
    ('Privacy', 'Walls that keep conversations in', 'Exam room walls built for speech privacy.',
     [('Insulated walls', 'Steel studs, insulation and layered board.', '2.18,1.6,-1.38', '-60,-130', .35),
      ('Exam 4 and Exam 5', 'What is said stays in the room.', '2.18,1,0.15', '80,-110', .6)]),
    ('Air', 'Fresh air to every room', 'Supply and return air in every room, drawn with the mechanical engineer.',
     [('Supply air', 'Fresh, filtered air to every room.', '0.4,2.3,0.2', '-60,-130', .2),
      ('Return air', 'A return grille in every room.', '2.9,2.3,0.15', '80,-120', .55)]),
    ('Commissioning', 'Commissioned and handed over', 'Systems tested to CSA Z8001, then handed to your team.',
     [('Commissioning', 'Air, water, power and walls, tested.', '-1.77,2.6,-0.55', '-60,-130', .3),
      ('Handover', 'Records for upkeep, to CSA Z8002.', '4.84,2.6,0.39', '80,-120', .6)]),
]
REAL = ('img/2026/11/vida/vida-medical-clinic-vancouver-8', 'Exam room at Vida Medical Clinic in Vancouver with its hand-hygiene sink, built by Medico',
        'Vida Medical Clinic, Vancouver. The clinic in the model, finished.')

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
        arts.append(f'<article class="sv-ch" data-ch="{i}" {C}> <img class="sv-still" src="{Z}/z8k-{i + 1}.webp" alt="3D model of Vida Medical Clinic, Vancouver, built on the Medico plan: {title.lower()}" width="1200" height="800" loading="lazy" decoding="async" {C}> '
                    f'<div class="sv-txt" {C}> <h2 {C}>{title}</h2> <p class="sv-line" {C}>{line}</p> </div> <ul class="sv-labs" role="list" {C}> {li} </ul> </article>')
    t = re.sub(r'<article class="sv-ch".*</article>', lambda m: ''.join(arts), t, count=1, flags=re.S)
    t = re.sub(r'\s*<figure class="sv-done".*?</figure>', '', t, flags=re.S)
    real = f'<figure class="con-real" {C}>' + pic(REAL[0], REAL[1], sizes='(min-width: 768px) 200vw, 340vw', bg='226,222,216') + f'<figcaption {C}>{REAL[2]}</figcaption></figure>'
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

def scope_section():
    arts = [
        article(0, vid('z8k-hand', '3D model of Vida Medical Clinic: a hand-hygiene sink lights up in each of the seven exam rooms'),
                'Infection prevention', 'Infection control, drawn into the plan.', [
            ('Hand-hygiene sinks', 'One in every exam room.',
             'A dedicated hand-hygiene sink in every exam room, so hands are washed before and after every patient.'),
            ('Clean and soiled utility', 'Separate rooms, separate doors.',
             'Clean supplies are stored in their own room, off the floor. Soiled items go to a separate utility room with its own door and its own sink.'),
            ('Medical-grade laminates', 'Non-porous where hands and fluids are.',
             'Counters, cabinets and exam room surfaces in medical-grade laminates that wipe down and stand up to disinfectants.'),
            ('Waiting room in view', 'Reception can see the whole room.',
             'Waiting is laid out so reception sees every chair, with room between seats.')]),
        article(1, vid('z8k-air', '3D model of Vida Medical Clinic: fresh air falls from a ceiling diffuser in every room'),
                'Air, water and power', 'The systems behind the walls, to their own CSA standards.', [
            ('Heating, ventilation and air conditioning', 'Designed to CSA Z317.2.',
             'Fresh, filtered air to every room, with air changes and pressures set by the room’s use, designed to CSA Z317.2.'),
            ('Isolation exam room', 'Negative pressure, exhausted outside.',
             'Where a risk assessment calls for one, an airborne isolation exam room is held at negative pressure, so air flows in from the corridor and leaves the building.'),
            ('Plumbing', 'Designed to CSA Z317.1.',
             'Water and drains to every sink, with the special requirements of healthcare plumbing in CSA Z317.1.')]),
        article(2, vid('z8k-reno', '3D model of Vida Medical Clinic: Exam 7 is sealed with hoarding and a negative-air machine while the rest of the clinic stays open'),
                'Building in a working clinic', 'Your patients keep coming while we build.', [
            ('CSA Z317.13', 'Infection control during construction.',
             'Before work starts in an open clinic, the zone is assessed and sealed: hoarding to the ceiling, a sticky mat at the door and negative air filtered and sent outside.'),
            ('Phased work', 'One zone at a time.',
             'The job is split into zones, so the rest of the clinic stays open and patients never walk through the work.'),
            ('Health authority work', 'Built to their design requirements.',
             'Health authority projects name CSA Z8000 and CSA Z317.13 in their contracts. We plan the job around them from the first drawing.')]),
        article(3, vid('z8k-comm', '3D model of Vida Medical Clinic: every room is ticked off as it is commissioned'),
                'Commissioning and handover', 'Tested before the first patient.', [
            ('Commissioning', 'Tested to CSA Z8001.',
             'Air, water, power and room assemblies are tested against the design, acoustic barriers included, before your first patient.'),
            ('Operation and maintenance', 'Records for upkeep, to CSA Z8002.',
             'Manuals, warranties and maintenance records are handed to your team, so the clinic keeps working the way it was built.'),
            ('Final approvals', 'Ready for your college’s sign-off.',
             'Inspections booked and attended through to final occupancy.')]),
        article(4, pic('img/2026/11/vida/vida-medical-clinic-vancouver-7', 'Exam room with exam table, casework and hand-hygiene sink at Vida Medical Clinic in Vancouver, built by Medico', sizes='(min-width: 1024px) 640px, 100vw'),
                'Common questions', 'What clinic owners ask us about CSA Z8000.', FAQ),
    ]
    return (f'<section class="scope" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
            f'<h2 id="scope-h" {C}>What it means for your clinic</h2> <p {C}>Open any line for the detail.</p> </header> '
            f'<div class="sc-cols" {C}> ' + ' '.join(arts) + ' </div> </div> </section>')

ns['sv_section'], ns['scope_section'] = sv_section, scope_section
p = 'csa-z8000-standard/index.html'
s0 = open(p, encoding='utf-8').read()
s = ns['construction'](s0)
if 'mjittxup' not in ''.join(re.findall(r'<style>.*?</style>', s, re.S)):
    SV = [m for m in re.findall(r'<style>.*?</style>', open('services/index.html', encoding='utf-8').read(), re.S) if 'mjittxup' in m][0]
    s = s.replace('</head>', SV + '</head>', 1)
s = re.sub(r'<title>[^<]*</title>', '<title>CSA Z8000 Clinic Construction | The Medico Group</title>', s, count=1)
s = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="Clinics built to CSA Z8000, the Canadian standard for healthcare facilities: hand-hygiene sinks, clean and soiled utility, air to CSA Z317.2, infection control during construction to CSA Z317.13 and commissioning to CSA Z8001."', s, count=1)
s = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*"', r'\1CSA Z8000 Clinic Construction | The Medico Group"', s)
if 'name="zs-gate"' not in s:
    s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
# FAQ structured data matches the questions on the page
faq = ('<script type="application/ld+json" id="zs-z8k-faq">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":['
       + ','.join('{"@type":"Question","name":"%s","acceptedAnswer":{"@type":"Answer","text":"%s"}}' % (q, re.sub(r'<[^>]+>', '', a).replace('"', '\\"').replace('&amp;', '&')) for q, _, a in FAQ) + ']}</script>')
s = re.sub(r'<script type="application/ld\+json" id="zs-z8k-faq">.*?</script>', '', s, flags=re.S)
s = re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"FAQPage".*?</script>', '', s, flags=re.S)
s = s.replace('</head>', faq + '</head>', 1)
if s != s0: open(p, 'w', encoding='utf-8').write(s); print('z8000 rebuilt')
