"""Design page rebuilt like Construction (Sandy 8 Dec 8:56 PM IST: "other pages also, in as much detail").

Runs AFTER _tools/construction-2026-12-08/apply.py (it reuses that script's helpers and the page's zs-con-css).
- /design/ main = a 3D clinic built up from Medico's real V4 space plan on scroll (_astro/des-plan3d.js, driven by con-scroll.js with data-mod="des"):
  Planning, Space planning, Architectural design, Interior design, Engineering, Permits and CSA Z8000, Virtual walk-through,
  ending on a real finished clinic (Freya Medical reception).
- "What design covers" accordion: every chapter has its own REAL visual (Medico's V4 space plan from Dal's Drive,
  a Medico rendering, a Medico finishes board, a finished Vida corridor). Words are Dal's lists from the 4 Dec page.
Idempotent.
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HERE, '..', '..'))
src = open('_tools/construction-2026-12-08/apply.py', encoding='utf-8').read()
ns = {'__file__': os.path.abspath('_tools/construction-2026-12-08/apply.py')}
exec(compile(src[:src.index('for path in sorted(glob.glob')], 'construction-helpers', 'exec'), ns)
B, C, pic, item, article, PLUS = ns['B'], ns['C'], ns['pic'], ns['item'], ns['article'], ns['PLUS']
SVC = ns['SVC']

H1 = 'Walk through your clinic before it is built.'
LEDE = 'We design around how you see patients, then model it in 3D so you can walk it before construction starts.'
CH = [  # (rail, title, line, [(label, one-liner, anchor xyz, offset px, t)])
    ('Planning', 'Planning', 'The space is inspected and planned before design starts.',
     [('Site assessments', 'An inspection against city requirements.', '-6.3,3,-6.7', '-60,-150', .12),
      ('Zoning and feasibility', 'Checked before design starts.', '5.65,2.7,-6.7', '150,-150', .4),
      ('Preliminary budget', 'A first number, set early.', '0,0,8.45', '150,40', .62)]),
    ('Space planning', 'Space planning', 'A layout built around patient flow, privacy, staff and storage.',
     [('Patient flow', 'The route from the front door to the exam room.', '3.14,0.1,-0.74', '150,60', .45),
      ('Privacy', 'Exam rooms set away from the waiting room.', '-5.04,0.1,0.29', '-60,-150', .25),
      ('Staff and storage', 'Room for the team behind the front desk.', '-4.71,0.1,5.45', '-60,80', .6)]),
    ('Architectural design', 'Architectural design', 'Sketches, feasibility, schematics, approvals and tender documents.',
     [('Conceptual and schematic designs', 'Every wall drawn before it is built.', '-1.93,2.7,-2.31', '-40,-160', .2),
      ('Tender documents', 'Drawings every trade can price and build from.', '3.95,2.7,2.17', '150,-150', .55)]),
    ('Interior design', 'Interior design', '3D renderings, lighting, finishes and fixtures.',
     [('Finishes', 'Floors, walls and counters, chosen with you.', '4.44,0,-5.4', '150,-140', .3),
      ('Lighting', 'Planned room by room.', '3,2.86,2.62', '150,60', .72),
      ('Fixtures', 'Reception, cabinets and seating, drawn to fit.', '-0.92,1,-4.42', '-60,-150', .5)]),
    ('Engineering', 'Engineering', 'Structural, mechanical and electrical, coordinated with the consultants your clinic needs.',
     [('Plumbing', 'Water and drains to every sink.', '-5.74,0.05,-0.07', '-60,-150', .2),
      ('Electrical', 'Power and data, drawn with the room layout.', '-2.53,2.45,-2.76', '150,-150', .38),
      ('Mechanical', 'Heating, cooling and fresh air to every room.', '3.14,2.7,1.05', '150,60', .55),
      ('Sub-consultant management', 'We hire and manage the consultants.', '5.65,2.7,5.54', '150,40', .7)]),
    ('Permits', 'Permits and CSA Z8000', 'Permit drawings, approvals and tender drawings, to the national standard.',
     [('Permit drawings', 'Drawn and submitted for your city permit.', '-2.82,0,8.45', '-60,40', .2),
      ('Approvals', 'Followed through to approval.', '4.35,0,8.45', '150,40', .4),
      ('CSA Z8000', 'The Canadian standard for healthcare facilities.', '0.87,3.2,-0.85', '150,-150', .6)]),
    ('Walk-through', 'Virtual walk-through', 'Walk your clinic before construction starts.',
     [('Virtual walk-throughs', 'Every room at eye height, on screen.', '3.14,1.2,0.38', '150,-150', .35),
      ('Your sign-off', 'What you approve on screen is what gets built.', '1.66,1,2.35', '-60,-150', .7)]),
]
REAL = ('img/2026/11/freya/freya-medical-surrey-1', 'Reception at Freya Medical in Surrey, designed and built by Medico', 'Freya Medical, Surrey. Designed and built by Medico.')

def sv_section():
    a = SVC.find('<section class="sv"'); b = SVC.find('<section class="scope"')
    t = SVC[a:b].rstrip()
    t = t.replace('<section class="sv" data-sv ', '<section class="sv con" data-con data-mod="des" ', 1)
    t = re.sub(r'(<span aria-current="page" ' + C + r'>)Services(</span>)', r'\1Design\2', t)
    t = re.sub(r'(<p class="sv-kick" ' + C + r'>).*?(</p>)', r'\1Design\2', t)
    t = re.sub(r'(<h1 id="sv-h1" ' + C + r'>).*?(</h1>)', r'\g<1>' + H1 + r'\2', t)
    t = re.sub(r'(<p class="sv-lede" ' + C + r'>).*?(</p>)', r'\g<1>' + LEDE + r'\2', t)
    t = re.sub(r'(<p class="sv-cue")', f'<div class="svh-ctas" {C}><a class="btn btn-primary" href="#consult" {C}>Check My Unit</a></div> ' + r'\1', t, count=1)
    rail = ''.join(f'<li {C}>{c[0]}<i {C}><b {C}></b></i></li>' for c in CH)
    t = re.sub(r'(<ol class="sv-rail"[^>]*>).*?(</ol>)', lambda m: m.group(1) + ' ' + rail + ' ' + m.group(2), t, flags=re.S)
    arts = []
    for i, (_, title, line, labs) in enumerate(CH):
        li = ''.join(f'<li class="sv-lab" data-a="{a_}" data-o="{o_}" data-t="{t_}" {C}><b {C}>{l}</b><span {C}>{d}</span></li>' for l, d, a_, o_, t_ in labs)
        arts.append(f'<article class="sv-ch" data-ch="{i}" {C}> <img class="sv-still" src="{B}/design/des-{i + 1}.webp" alt="3D model of a ten-exam-room medical clinic built from Medico\u2019s space plan, at the {title.lower()} stage of design" width="1200" height="800" loading="lazy" decoding="async" {C}> '
                    f'<div class="sv-txt" {C}> <h2 {C}>{title}</h2> <p class="sv-line" {C}>{line}</p> </div> <ul class="sv-labs" role="list" {C}> {li} </ul> </article>')
    t = re.sub(r'<article class="sv-ch".*</article>', lambda m: ''.join(arts), t, count=1, flags=re.S)
    t = re.sub(r'\s*<figure class="sv-done".*?</figure>', '', t, flags=re.S)
    real = f'<figure class="con-real" {C}>' + pic(REAL[0], REAL[1], sizes='(min-width: 768px) 200vw, 340vw', bg='220,222,226') + f'<figcaption {C}>{REAL[2]}</figcaption></figure>'
    return t.replace('</article> </div>', '</article> ' + real + ' </div>', 1)

FIG = '(min-width: 1024px) 1280px, 200vw'
Z8 = f'<a class="link" href="{B}/csa-z8000-standard/">CSA Z8000 guide</a>'
MILL = f'<a class="link" href="{B}/millwork/">millwork</a>'
BUILD = f'<a class="link" href="{B}/construction/">builds it</a>'

def vid(kind, alt):
    # Moving clips in every section (Sandy 8 Dec 9:52 PM IST): cut from Medico's own reels, WebM first, MP4 for older Safari.
    return (f'<video class="con-vid" poster="{B}/design/{kind}.webp" width="720" height="480" '
            f'autoplay muted loop playsinline preload="auto" aria-label="{alt}" {C}>'
            f'<source src="{B}/design/{kind}.webm" type="video/webm"><source src="{B}/design/{kind}.mp4" type="video/mp4"></video>')

def scope_section():
    arts = [
        article(0, vid('des-plan', 'An empty unit at its site check, the space plan drawn room by room, then the rooms zoned around patient flow in 3D'),
                'Planning', 'Before design starts, the space is inspected and planned.', [
            ('Site assessments', 'An inspection against city requirements.',
             'We inspect the unit against city requirements before design starts: zoning, access, and the plumbing, electrical and mechanical already in place. If a unit can’t work as a clinic, you find out early.'),
            ('Market analysis', 'Who the clinic will serve, and where.',
             'We look at the area around the unit and the patients the clinic will serve, so the size and the layout fit the practice you plan to run.'),
            ('Space planning', 'A layout built around patient flow, privacy, staff and storage.',
             'Rooms are set out around how you see patients: the route from the door to the exam room, privacy where it matters, and room for staff and storage. The plan is revised with you until it works. The one shown went to a fourth version.'),
            ('Zoning and feasibility', 'Checked before design starts.',
             'We confirm the clinic use is allowed in the unit and that the space can meet the code for a healthcare clinic.'),
            ('Preliminary budget', 'A first number, set early.',
             'A preliminary budget is set before design starts, then checked against real construction costs as the design develops.')]),
        article(1, vid('des-arch', 'Every wall of the clinic drawn and modelled in 3D, then the reception and waiting room of a Medico clinic, built as designed'),
                'Architectural design', 'Sketches, feasibility, schematics, approvals and tender documents.', [
            ('Sketches, plans and renderings', 'Every room drawn and rendered in 3D.',
             'Every room is drawn, then rendered in 3D, so you see the clinic as patients will see it, not only as lines on a plan.'),
            ('Virtual walk-throughs', 'Walk the clinic before construction starts.',
             'You walk through the 3D model before construction starts. Anything you want changed is changed on screen, where it costs nothing to move a wall.'),
            ('Conceptual and schematic designs', 'From the first idea to a design every consultant can use.',
             'The design starts as a concept, then becomes a schematic design that the engineers and consultants work from.'),
            ('Sub-consultant management', 'We hire and manage the consultants your clinic needs.',
             'Structural, mechanical and electrical engineers, and any specialist the clinic needs, are hired and managed by us. You deal with one team.')]),
        article(2, vid('des-int', 'Finished Medico interiors: plank floors and seating, corridor lighting, exam room fixtures and cove lighting'),
                'Interior design', 'Permit drawings, 3D renderings, lighting, finishes and fixtures.', [
            ('Finishes', 'Floors, walls and counters, chosen with you.',
             'You choose from real samples, shown side by side on one board like the countertop options here. Exam rooms and counters get non-porous, medical-grade surfaces that stand up to daily cleaning.'),
            ('Lighting', 'Planned room by room.',
             'Exam rooms, treatment areas and the waiting room each get the light they need, drawn on the plan before the ceiling goes in.'),
            ('Fixtures and millwork', 'Reception desks, cabinets and displays, drawn to fit.',
             f'Reception desks, instrument cabinets and displays are drawn with the rooms, so they fit the first time. More on our {MILL}.')]),
        article(3, vid('des-eng', 'Mechanical, plumbing and electrical coordinated in the 3D model, ducts run on site as drawn, and permit drawings approved by the city'),
                'Engineering and permits', 'Structural, mechanical and electrical, then permits and approvals, to the CSA Z8000 standard.', [
            ('Engineering', 'Structural, mechanical and electrical, coordinated in house.',
             'Structural, mechanical and electrical work is drawn with the consultants your clinic needs and coordinated with the layout, so ducts, pipes and power land where the rooms need them.'),
            ('Permit drawings', 'Drawn and submitted for your city permit.',
             'We prepare the permit drawings and submit them to the city for you.'),
            ('Approvals', 'Followed through to approval.',
             'We answer the city’s questions and follow the permit through to approval.'),
            ('Tender drawings', 'Drawings every trade can price from.',
             'Tender drawings give every trade the same set to price and build from, so the price is real before you sign.'),
            ('CSA Z8000', 'The Canadian standard for healthcare facilities.',
             f'Clinics are designed to CSA Z8000, the Canadian standard for healthcare facilities. Read our {Z8}.')],
            after=f'<p class="sc-after" {C}>Then the same team {BUILD}, so what you approve on screen is what gets built.</p>'),
    ]
    return (f'<section class="scope" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
            f'<h2 id="scope-h" {C}>What design covers</h2> <p {C}>Every drawing your clinic needs, from one team. Open any line for the detail.</p> </header> '
            f'<div class="sc-cols" {C}> ' + ' '.join(arts) + ' </div> </div> </section>')

ns['sv_section'], ns['scope_section'] = sv_section, scope_section
p = 'design/index.html'
s0 = open(p, encoding='utf-8').read()
s = ns['construction'](s0)
s = s.replace('<p class="sv-kick" ' + C + '>Clinic design</p>', '<p class="sv-kick" ' + C + '>Design</p>')
DES_CSS = ('<style id="zs-des-css">@media(min-width:768px)and (prefers-reduced-motion:no-preference){.js .sv.con[data-mod=des]:not(.sv-static) .sv-stick:before{content:"";position:absolute;top:0;bottom:0;left:0;width:52%;z-index:2;pointer-events:none;'
           'background:linear-gradient(90deg,rgb(7 13 20 / .78),rgb(7 13 20 / .45) 55%,rgb(7 13 20 / 0))}}</style>')
PRE = '<link rel="preload" href="/medico-website/img/design/des-space-plan-v4-1440.jpg" as="image">'
if PRE not in s:
    s = s.replace('</title>', '</title>' + PRE, 1)
if 'id="zs-des-css"' not in s:
    s = s.replace('<style id="zs-con-css">', DES_CSS + '<style id="zs-con-css">', 1)
if s != s0:
    open(p, 'w', encoding='utf-8').write(s)
print('\n'.join(f'{v:4}  {k}' for k, v in sorted(ns['count'].items())) or 'nothing to change')

# Footer: the Telehealth link pointed to /design/ (the page was cloned from the Telehealth template).
_p = 'design/index.html'; _s = open(_p, encoding='utf-8').read()
_t = _s.replace('<a href="/medico-website/design/" data-astro-cid-sz7xmlte>Telehealth<', '<a href="/medico-website/telehealth-equipment-integration/" data-astro-cid-sz7xmlte>Telehealth<')
if _t != _s: open(_p, 'w', encoding='utf-8').write(_t); print('footer Telehealth link fixed')
