"""CSA Z8000 page rebuilt like Construction, Design and Labs (Sandy 9 Dec 12:10 AM IST: "CSA Z8000, let's finish that one next
... go in depth as you went for construction, design and labs"; Dal 5 Dec: "a separate section for Z8000").

Runs AFTER _tools/construction-2026-12-08/apply.py (reuses its helpers and zs-con-css) and before millwork-off.
- /csa-z8000-standard/ main = a compact hero with one real Medico clip (Sandy 9 Dec 5:20 AM IST: "kill the 3D motion graphic
  on the banner"). No 3D, no floor plan, nothing pinned on scroll. Clip cut by makehero.py beside this file.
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
LEDE = 'CSA Z8000 sets how healthcare spaces in Canada are planned, designed and built. We build every Medico clinic to it.'
# Sandy 9 Dec 5:20 AM IST: "kill the 3D motion graphic on the banner". The banner is a compact two-column hero with one
# real Medico clip (finished rooms at Babylon by TELUS Health, cut by makehero.py beside this file). Nothing pins on scroll.
HERO = ('z8k-hero', 'Real Medico footage: reception, waiting area, corridor and exam room at Babylon by TELUS Health')
# Banner motion follows the About ring and the Projects wall (Sandy 9 Dec 5:49 AM IST: "animate the banner as we have
# animated the banner in our projects and about"): a tilted wall of real Medico clinic photos drifts behind, and the real
# clip sits in a white frame that swings in, floats, and settles flat as you scroll. Human-health clinics only (Z8000
# does not apply to veterinary), none of them used elsewhere on this page.
WALL = ['img/2026/11/freya/freya-medical-surrey-1', 'img/2026/02/Dr-Tony-Lin-02', 'img/2025/06/iCollab-Healthcare-09-1', 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-04',
        'img/2026/11/vida/vida-medical-clinic-vancouver-5', 'img/2026/02/Cornerstone-Pediatric-02', 'img/2024/04/White-Rock-Optometry-02', 'img/2023/02/ClearLight-Eyecare-03',
        'img/2026/11/goshen/goshen-port-moody-04053', 'img/2026/02/Meadowcure-8-1', 'img/2024/03/Mt-Pleasant-Optometry-15', 'img/2023/01/Divine-Pharmacy-Medical-Clinic-03',
        'img/2023/11/Integra-Eyecare-Centre-03', 'img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-01', 'img/2023/05/pulse-medical-02-1']
EZ = 'cubic-bezier(.2,.8,.2,1)'
HCSS = ('<style id="zs-z8kh-css">.zh{position:relative;overflow:hidden;isolation:isolate;background:#040d1c;color:#fff;padding:clamp(112px,14vh,148px) 0 clamp(56px,8vh,96px)}'
        '.zh .wrap{position:relative;z-index:2;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(32px,5vw,72px);align-items:center}'
        # the photo wall
        '.zh-wall{position:absolute;inset:0 0 0 30%;z-index:0;pointer-events:none;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 34%);mask-image:linear-gradient(90deg,transparent 0,#000 34%)}'
        '.zh-plane{position:absolute;top:-38%;bottom:-38%;left:0;right:-12%;display:grid;grid-template-columns:repeat(3,1fr);gap:18px;opacity:.72;'
        'transform:perspective(1600px) rotateX(20deg) rotateY(-10deg) rotateZ(-12deg) translate3d(0,calc(var(--k,0)*-140px),0);transform-origin:50% 50%}'
        f'.zh-col{{display:flex;flex-direction:column;gap:18px;animation:zh-col var(--d,40s) ease-in-out infinite alternate}}.zh-col:nth-child(2){{margin-top:-160px;animation-direction:alternate-reverse}}'
        '.zh-col picture{display:block;aspect-ratio:3/2;border-radius:10px;overflow:hidden;box-shadow:0 12px 30px rgb(0 0 0/.35)}.zh-col img{display:block;width:100%;height:100%;object-fit:cover}'
        '@keyframes zh-col{to{transform:translateY(-34%)}}'
        '.zh:after{content:"";position:absolute;inset:auto 0 0;height:30%;z-index:1;pointer-events:none;background:linear-gradient(transparent,#040d1c)}'
        # text
        '.zh-crumbs{display:flex;gap:8px;font:500 13px/1 var(--body,Inter,sans-serif);color:rgb(255 255 255/.6);margin:0 0 22px}.zh-crumbs a{color:inherit;text-decoration:none}.zh-crumbs a:hover{color:#fff}'
        '.zh-kick{font:400 12px/1 var(--brand,Michroma,sans-serif);letter-spacing:.14em;text-transform:uppercase;color:#7fb3e6;margin:0 0 18px}'
        '.zh h1{font:700 clamp(36px,4.6vw,64px)/1.02 var(--display,Inter Tight,sans-serif);letter-spacing:-.035em;margin:0 0 20px;color:#fff;max-width:13ch}'
        '.zh-lede{font:400 clamp(16px,1.3vw,19px)/1.55 var(--body,Inter,sans-serif);color:rgb(255 255 255/.78);max-width:46ch;margin:0 0 30px}'
        f'.zh-txt>*{{animation:zh-up .9s {EZ} both}}.zh-txt>:nth-child(2){{animation-delay:.08s}}.zh-txt>:nth-child(3){{animation-delay:.16s}}.zh-txt>:nth-child(4){{animation-delay:.26s}}.zh-txt>:nth-child(5){{animation-delay:.36s}}'
        '@keyframes zh-up{from{opacity:0;transform:translateY(26px)}}'
        # the framed clip
        '.zh-tilt{justify-self:end;width:min(100%,calc(66vh*.8),480px);perspective:1400px}'
        '.zh+.scope,.zh+section{padding-top:clamp(56px,7vw,88px)}'  # 9 Dec phone test: 128 px of white under the banner
        '.zh-media{margin:0;padding:10px;border-radius:24px;background:linear-gradient(150deg,#fff,#dfe7f1);box-shadow:0 40px 90px rgb(0 0 0/.55),0 0 0 1px rgb(255 255 255/.25);'
        'transform:rotateY(calc(-12deg*(1 - var(--k,0)))) rotateX(calc(4deg*(1 - var(--k,0))));transform-style:preserve-3d;'
        f'animation:zh-in 1.2s {EZ} .15s both,zh-float 7s ease-in-out 1.4s infinite alternate}}'
        '.zh .zh-media>*{display:block;width:100%!important;aspect-ratio:4/5!important;height:auto!important;object-fit:cover;border-radius:16px;background:#0b1a33}'
        '@keyframes zh-in{from{opacity:0;transform:rotateY(-34deg) rotateX(8deg) translate3d(60px,40px,-120px) scale(.9)}}'
        '@keyframes zh-float{to{translate:0 -12px}}'
        '@media(max-width:860px){.zh{padding-top:104px}.zh .wrap{grid-template-columns:1fr;gap:32px}.zh-tilt{justify-self:center;width:min(100%,calc(44svh*.8),360px)}'
        '.zh-wall{inset:auto 0 0 0;top:42%;-webkit-mask-image:linear-gradient(transparent,#000 22%);mask-image:linear-gradient(transparent,#000 22%)}.zh-plane{left:-30%;right:-30%;opacity:.6}'
        '.zh-media{transform:rotateY(calc(-8deg*(1 - var(--k,0))))}}'
        '@media(prefers-reduced-motion:reduce){.zh-col,.zh-txt>*,.zh-media{animation:none!important}.zh-plane,.zh-media{transform:none}}'
        '</style>')
HJS = ('<script id="zs-z8kh-js">(function(){var h=document.querySelector(".zh");if(!h||matchMedia("(prefers-reduced-motion: reduce)").matches)return;var q=0;'
       'function u(){q=0;var k=Math.min(1,Math.max(0,scrollY/(h.offsetHeight*.8)));h.style.setProperty("--k",k.toFixed(3))}'
       'addEventListener("scroll",function(){q||(q=requestAnimationFrame(u))},{passive:true});u()})()</script>')

def sv_section():
    v = (f'<video class="con-vid zh-v on" data-anim="{Z}/{HERO[0]}.anim.webp" poster="{Z}/{HERO[0]}.webp" width="720" height="900" autoplay muted loop playsinline preload="auto" aria-label="{HERO[1]}" {C}>'
         f'<source src="{Z}/{HERO[0]}.webm" type="video/webm"><source src="{Z}/{HERO[0]}.mp4" type="video/mp4"></video>')
    cols = ''.join(f'<div class="zh-col" style="--d:{d}s" {C}>' + ''.join(pic(b_, '', sizes='(max-width: 860px) 200px, 320px', eager=False) for b_ in WALL[c::3]) + '</div>'
                   for c, d in enumerate((46, 38, 52)))
    return (f'<section class="zh" aria-labelledby="zh-h1" data-dark {C}> <div class="zh-wall" aria-hidden="true" {C}><div class="zh-plane" {C}>{cols}</div></div> '
            f'<div class="wrap" {C}> <header class="zh-txt" {C}> '
            f'<nav aria-label="Breadcrumb" class="zh-crumbs" {C}><a href="{B}/" {C}>Home</a><span aria-hidden="true" {C}>/</span><span aria-current="page" {C}>CSA Z8000</span></nav> '
            f'<p class="zh-kick" {C}>CSA Z8000</p> <h1 id="zh-h1" {C}>{H1}</h1> <p class="zh-lede" {C}>{LEDE}</p> '
            f'<div class="svh-ctas" {C}><a class="btn btn-primary" href="#consult" {C}>Check My Unit</a></div> </header> '
            f'<div class="zh-tilt" {C}><figure class="zh-media" {C}>{v}</figure></div> </div> </section>')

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
         'Before work starts in an open clinic, the zone is assessed and sealed: hoarding to the ceiling, a sticky mat at the door and negative air filtered and sent outside. The job runs one zone at a time, so patients never walk through the work.', 'z8k-reno', RV + 'phase two framing at Origin Optometry while the clinic next door stays open', None),
        ('Health authority work', 'Built to their design requirements.',
         'Health authority projects name CSA Z8000 and CSA Z317.13 in their contracts. We plan the job around them from the first drawing.', 'z8k-plan', RV + 'changes marked on the construction drawing for Humble Pharmacy', None)]),
    ('Commissioning and handover', 'Tested before the first patient.', [
        ('Commissioning', 'Tested to CSA Z8001.',
         'Air, water, power and room assemblies are tested against the design, acoustic barriers included, before your first patient.', 'z8k-comm', RV + 'reception and an office at Axis Primary Care, ready for handover', None),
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
       'document.querySelectorAll(".zh-v").forEach(function(x){new IntersectionObserver(function(e,o){if(e[0].isIntersecting){go(x);o.disconnect()}}).observe(x)});'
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
s = re.sub(r'<style id="zs-z8kh-css">.*?</style>', '', s, flags=re.S)
s = re.sub(r'<script id="zs-z8kh-js">.*?</script>', '', s, flags=re.S)
s = s.replace('</head>', ZCSS + HCSS + '</head>', 1).replace('</body>', ZJS + HJS + '</body>', 1)
if s != s0: open(p, 'w', encoding='utf-8').write(s); print('z8000 rebuilt')
