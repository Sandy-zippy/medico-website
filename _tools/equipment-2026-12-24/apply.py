"""Equipment page + Equipment tab (Dal, 24 Dec: "There is no equipment"; Dal, 28 Nov call: own tab, marked coming soon).
Rebuilds /equipment/ from the millwork page shell, then adds the tab to the desktop menu, the phone menu,
the footer, /services/, sitemap.xml and llms.txt on every page. Idempotent: run again after a pull.
Nothing here names a product, brand, price or supplier: none has been given to us."""
import os, re, glob, html
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
URL = 'https://themedicogroup.com/equipment/'
TITLE = 'Clinic Equipment, Coming Soon | The Medico Group'
DESC = ('Clinic equipment is the next service from The Medico Group: supplied by the team that designs and builds the room '
        'it goes in. See what each room needs, and send us your list.')

# ---------- photo crop: Humble compounding room, landscape part of the real photo
def crop():
    from PIL import Image
    out = Path('img/2026/12/equipment'); out.mkdir(parents=True, exist_ok=True)
    if (out / 'humble-compounding-room-1440.jpg').exists(): return
    im = Image.open('img/2026/06/AME02901-HDR-1440.jpg').convert('RGB').crop((0, 640, 1440, 1600))
    im.save(out / 'humble-compounding-room-1440.jpg', quality=88, optimize=True, progressive=True)
    for w in (480, 960, 1440):
        im.resize((w, w * 2 // 3), Image.LANCZOS).save(out / f'humble-compounding-room-{w}.avif', quality=70)

def pic(base, alt, sizes, eager=False):
    v = sorted((int(re.search(r'-(\d+)\.avif$', f)[1]), f) for f in glob.glob(base + '-*.avif') if re.fullmatch(re.escape(base) + r'-\d+\.avif', f))
    jpg = max((f for f in glob.glob(base + '-*.jpg') if re.fullmatch(re.escape(base) + r'-\d+\.jpg', f)), key=lambda f: int(re.search(r'-(\d+)\.jpg$', f)[1]))
    from PIL import Image
    w, h = Image.open(jpg).size
    load = 'loading="eager" decoding="sync" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<picture><source type="image/avif" srcset="{", ".join(f"/{f} {n}w" for n, f in v)}" sizes="{sizes}">'
            f'<img src="/{jpg}" alt="{html.escape(alt)}" width="{w}" height="{h}" {load}></picture>')

IC = {
 'Power': '<path d="M13 3v7h6l-8 11v-7H5z"/>',
 'Data': '<path d="M4 4h6v5H4zM14 15h6v5h-6zM7 9v4h10v2"/>',
 'Water': '<path d="M12 3c3.500 4.500 6 7.300 6 11a6 6 0 0 1-12 0c0-3.700 2.500-6.500 6-11z"/>',
 'Drain': '<path d="M5 4v5a7 7 0 0 0 14 0V4M12 16v5M9 18.500l3 2.500 3-2.500"/>',
 'Gas': '<path d="M9 8h6a2 2 0 0 1 2 2v11H7V10a2 2 0 0 1 2-2zM12 8V3M9.500 3h5"/>',
 'Air': '<path d="M3 9h11a3 3 0 1 0-3-3M3 14h15a3 3 0 1 1-3 3"/>',
 'Exhaust': '<path d="M12 21V4M6 10l6-6 6 6M5 21h14"/>',
 'Wall Backing': '<path d="M4 4h16v16H4zM4 12h16M12 4v8M8 12v8M16 12v8"/>',
 'Ceiling Support': '<path d="M3 4h18M12 4v7M7 17a5 5 0 0 1 10 0z"/>',
 'Clear Floor': '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
 'Shielding': '<path d="M12 3l8 3v6c0 5-3.500 7.700-8 9-4.500-1.300-8-4-8-9V6z"/>',
}
def chip(n): return f'<li><svg viewBox="0 0 24 24" aria-hidden="true">{IC[n]}</svg>{n}</li>'

P = 'img/'
# key, tab, clinic, link, photo, alt, lead, [(x%, y%, title, needs, line)]
ROOMS = [
 ('vet', 'Veterinary', 'Coquitlam Animal Hospital', '/portfolio-2/coquitlam-animal-hospital-bc/', P + '2024/10/coquitlam-animal-hospital-20',
  'Surgery room at Coquitlam Animal Hospital with a surgical light, surgery table and anesthesia cart', 'Surgery Room', [
  (52.7, 15, 'Surgical Light', ['Ceiling Support', 'Power'], 'The arm hangs its full weight from one point, so that point is built into the ceiling before the tiles go up.'),
  (75, 10, 'Gas Line', ['Gas'], 'Dropped from the ceiling beside the table, so hoses stay off the floor.'),
  (50, 60, 'Surgery Table', ['Power', 'Clear Floor'], 'Placed first. Everything else in the room is measured from it.'),
  (84.500, 50, 'Anesthesia Cart', ['Power', 'Clear Floor'], 'A parking spot at the head of the table, with outlets on the wall behind.')]),
 ('rx', 'Pharmacy', 'Humble Compounding Pharmacy', '/portfolio-2/humble-compounding-pharmacy-langley-bc/', P + '2026/06/AME02887-HDR',
  'Back of house at Humble Compounding Pharmacy with a glass-door fridge, a network cabinet and wall shelving', 'Pharmacy Back of House', [
  (21.500, 52, 'Medication Fridge', ['Power', 'Clear Floor'], 'An outlet behind it, air around it, and room for the door to open all the way.'),
  (24, 11, 'Network Cabinet', ['Data', 'Power'], 'Tills, cameras and workstations all run back to one spot, picked before the cabling goes in.'),
  (69, 45, 'Shelving', ['Wall Backing'], 'Full shelves are heavy. The wall behind them is framed to carry the load.')]),
 ('lab', 'Compounding', 'Humble Compounding Pharmacy', '/portfolio-2/humble-compounding-pharmacy-langley-bc/', P + '2026/12/equipment/humble-compounding-room',
  'Compounding room at Humble Compounding Pharmacy with a powder hood, a balance and an under-counter washer', 'Compounding Room', [
  (31, 19, 'Powder Hood', ['Power', 'Air', 'Exhaust'], 'The room’s air is balanced around the hood. If it vents outside, the duct is on the drawings from the start.'),
  (13, 50, 'Balance', ['Power'], 'A steady surface, away from the ceiling vents, so the reading holds still.'),
  (91, 62, 'Under-Counter Washer', ['Water', 'Drain', 'Power'], 'Supply, drain and outlet land inside the cabinet, sized to the machine.')]),
 ('med', 'Medical', 'Freya Medical', '/portfolio-2/freya-medical-surrey-bc/', P + '2026/11/freya/freya-medical-surrey-9-real',
  'Exam room at Freya Medical with an exam table, wall-mounted diagnostic set and hand-hygiene sink', 'Exam Room', [
  (85.500, 31, 'Diagnostic Set', ['Wall Backing', 'Power'], 'Mounted within reach of the table, with blocking in the wall and an outlet beside it.'),
  (77, 62, 'Exam Table', ['Power', 'Clear Floor'], 'Space to walk around it, and power at the base when the table lifts.'),
  (31.700, 52, 'Hand-Hygiene Sink', ['Water', 'Drain'], 'Best near the door, so hands are washed on the way in and on the way out.')]),
 ('opt', 'Optometry', 'Mishe Optometry', '/portfolio-2/mishe-optometry-surrey-bc/', P + '2022/08/mishe-optometry-19',
  'Exam lane at Mishe Optometry with an exam chair, instrument stand, acuity screen and charting desk', 'Exam Lane', [
  (68, 30, 'Acuity Screen', ['Wall Backing', 'Power', 'Data'], 'Hung at eye level, at the distance the test is set for.'),
  (91, 44, 'Instrument Arm', ['Clear Floor'], 'It swings over the patient, so cabinets and lights are drawn out of its path.'),
  (72, 76, 'Chair and Stand', ['Power', 'Clear Floor'], 'Power is planned under the stand, so no cord crosses the floor.'),
  (31.700, 58, 'Charting Desk', ['Power', 'Data'], 'The doctor turns from the patient to the screen without getting up.')]),
 ('den', 'Dental', 'Chilliwack Dental', '/portfolio-2/chilliwack-dental/', P + '2021/08/sd_4',
  'Operatory at Chilliwack Dental with a dental chair, delivery unit, overhead light and X-ray arm', 'Operatory', [
  (13, 36, 'X-Ray Arm', ['Wall Backing', 'Power', 'Shielding'], 'The wall carries the arm. Any shielding goes in before the drywall does.'),
  (50, 18, 'Operatory Light', ['Ceiling Support', 'Power'], 'Fixed above the chair, so the chair’s position is settled first.'),
  (77, 52, 'Delivery Unit', ['Air', 'Water', 'Power'], 'Parked where the dentist reaches it without turning away.'),
  (54, 62, 'Dental Chair', ['Water', 'Drain', 'Air', 'Power'], 'Every line comes up through the floor at one spot, so the chair is picked before the floor is opened.')]),
]

def rooms():
    tabs = ''.join(f'<button type="button" role="tab" id="eq-t-{r[0]}" aria-controls="eq-p-{r[0]}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{r[1]}</button>' for i, r in enumerate(ROOMS))
    out = []
    for i, (k, tab, clinic, link, base, alt, room, items) in enumerate(ROOMS):
        pins = ''.join(f'<button type="button" class="eq-pin" data-n="{n}" style="left:{x}%;top:{y}%" aria-label="{t}"><i>{n}</i></button>' for n, (x, y, t, _, _) in enumerate(items, 1))
        lis = ''.join(f'<li data-n="{n}"><i class="eq-num" aria-hidden="true">{n}</i><div><h4>{t}</h4><p>{line}</p><ul class="eq-needs" aria-label="What the room provides">{"".join(map(chip, needs))}</ul></div></li>' for n, (_, _, t, needs, line) in enumerate(items, 1))
        out.append(f'<div class="eq-room{" on" if i == 0 else ""}" role="tabpanel" id="eq-p-{k}" aria-labelledby="eq-t-{k}">'
                   f'<figure class="eq-fig"><div class="eq-ph">{pic(base, alt, "(min-width: 960px) 760px, 100vw")}{pins}</div>'
                   f'<figcaption><a href="{link}">{clinic}</a>, built by our team</figcaption></figure>'
                   f'<div class="eq-list"><h3>{room}</h3><ol>{lis}</ol></div></div>')
    return tabs, ''.join(out)

FAQ = [
 ('Can I Buy Equipment From You Today?', 'Not yet. Today you choose the equipment and we shape the room around it. Supply comes next. Send your list now and you will hear from us when it opens.'),
 ('What Will You Carry?', 'The range is being put together now. Your list tells us what clinics like yours need, so include the pieces you can’t open without.'),
 ('I Already Have a Supplier. Is That a Problem?', 'Not at all. Send us their spec sheets and we draw the rooms to fit.'),
 ('Can I Bring Equipment From My Current Clinic?', 'Yes. Give us the model and the measurements early, so the new room has the power, water and space it needs.'),
 ('When Should I Choose My Equipment?', 'The big pieces, before the drawings are finished. Chairs, X-ray units, hoods and sterilizers decide where walls, drains and outlets go.'),
]

def main_html():
    tabs, panels = rooms()
    hero = ('<header class="phead has-pic svh svh-equipment" data-dark data-astro-cid-cjp6lpap> <div class="ph-pic" data-astro-cid-cjp6lpap>'
      + pic('img/2023/08/paws-on-fraser-16', 'Surgery room at Paws on Fraser Veterinary Hospital with two surgical lights over the table', '(max-width: 600px) 160vw, 100vw', True)
      + '<i class="zlamp" aria-hidden="true"></i></div> <div class="wrap ph-in" data-astro-cid-cjp6lpap> <nav aria-label="Breadcrumb" class="crumbs t-sm" data-astro-cid-cjp6lpap> <a href="/" data-astro-cid-cjp6lpap>Home</a><span aria-hidden="true" data-astro-cid-cjp6lpap>/</span><span aria-current="page" data-astro-cid-cjp6lpap>Clinic Equipment</span> </nav>'
      '<div class="svh-copy"><p class="eq-soon"><i aria-hidden="true"></i>Coming soon</p><h1 class="ph-h1 svh-h1" data-astro-cid-cjp6lpap>Equipment that fits the room, because we built the room.</h1>'
      '<p class="svh-sub">Soon the team behind your clinic will supply the equipment inside it too.</p>'
      '<div class="svh-ctas"><a class="btn btn-primary" href="#consult">Talk to Us About Equipment</a><a class="svh-more" href="#eq-rooms">See what each room needs <span aria-hidden="true">&darr;</span></a></div></div> </div> </header>')
    sec_rooms = ('<section class="sv mist eq-sec" id="eq-rooms" aria-labelledby="eq-h"><div class="wrap"><div class="sv-head"><h2 id="eq-h">Every piece asks something of the room.</h2>'
      '<p>Pick your clinic. These are rooms we built, marked with what each piece needs from the walls, floor and ceiling.</p></div>'
      f'<div class="eq-tabs" role="tablist" aria-label="Clinic type">{tabs}</div><div class="eq-view">{panels}</div>'
      '<p class="eq-fine">The equipment pictured belongs to the clinics. It is not a list of what we will sell.</p></div></section>')
    sec_now = ('<section class="sv night" data-dark><div class="wrap"><div class="sv-head"><h2>One team for the room and what goes in it.</h2></div>'
      '<div class="eq-two"><div><h3>What We Do Today</h3><ul><li>Place every piece of equipment on your drawings</li><li>Run the power, data and plumbing each one needs</li><li>Build the wall backing and ceiling supports that carry them</li><li>Work from your supplier’s spec sheets</li></ul></div>'
      '<div class="soon"><h3>What We Are Adding</h3><ul><li>Clinical and office equipment, supplied through The Medico Group</li><li>Delivery planned around the build schedule</li><li>One team to call about the room and the equipment</li></ul><a class="btn btn-primary" href="#consult">Talk to Us About Equipment</a></div></div></div></section>')
    steps = [('Before the Drawings', 'List what each room needs. Sizes, weights and power loads shape the plan.'),
             ('Before the Walls Close', 'Power, data, water and backing go in where each piece will stand.'),
             ('Before Delivery Day', 'Doors, corridors and elevators are checked against the largest piece.'),
             ('Before the First Patient', 'Everything is in place, connected and switched on.')]
    sec_when = ('<section class="sv eq-sec" aria-labelledby="eq-w"><div class="wrap"><div class="sv-head"><h2 id="eq-w">Settle it on paper, not on moving day.</h2><p>Four points in a build when equipment decisions count.</p></div><ol class="eq-when">'
      + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in steps) + '</ol></div></section>')
    sec_faq = ('<section class="sv mist eq-sec" aria-labelledby="eq-q"><div class="wrap eq-faqw"><h2 id="eq-q">What owners ask us about equipment</h2><div class="eq-faq">'
      + ''.join(f'<details{" open" if i == 0 else ""}><summary>{q}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ)) + '</div></div></section>')
    return hero + '<div class="sv-page">' + sec_rooms + sec_now + sec_when + sec_faq + '</div>'

JS = r"""<script>(()=>{const s=document.getElementById("eq-rooms");if(!s||s.dataset.ready)return;s.dataset.ready="1";
const T=[...s.querySelectorAll("[role=tab]")],P=[...s.querySelectorAll("[role=tabpanel]")];
const go=(i,f)=>{T.forEach((t,k)=>{t.setAttribute("aria-selected",k===i);t.tabIndex=k===i?0:-1});P.forEach((p,k)=>p.classList.toggle("on",k===i));
const b=T[i],r=b.parentNode;r.scrollTo({left:b.offsetLeft-(r.clientWidth-b.offsetWidth)/2,behavior:"smooth"});if(f)b.focus({preventScroll:true})};
T.forEach((t,i)=>{t.addEventListener("click",()=>go(i));t.addEventListener("keydown",e=>{const n=T.length,k={ArrowRight:(i+1)%n,ArrowLeft:(i+n-1)%n,Home:0,End:n-1}[e.key];if(k!==undefined){e.preventDefault();go(k,true)}})});
P.forEach(p=>{const all=[...p.querySelectorAll("[data-n]")],set=n=>all.forEach(e=>e.classList.toggle("hit",e.dataset.n===n));
all.forEach(e=>{e.addEventListener("pointerenter",v=>{if(v.pointerType==="mouse")set(e.dataset.n)});e.addEventListener("click",()=>set(e.dataset.n));e.addEventListener("focus",()=>set(e.dataset.n))});p.addEventListener("pointerleave",()=>set(""))});
})()</script>"""

def build():
    s = Path('millwork/index.html').read_text()
    a = s.index('<header class="phead'); b = s.index('<section class="cf tone-light"')
    s = s[:a] + main_html() + s[b:]
    s = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', s)
    s = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m[1] + DESC, s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + TITLE, s)
    s = re.sub(r'(<link rel="canonical" href="|<meta property="og:url" content=")[^"]*', lambda m: m[1] + URL, s)
    s = re.sub(r'"position":2,"name":"[^"]*","item":"[^"]*"', f'"position":2,"name":"Clinic Equipment","item":"{URL}"', s)
    s = s.replace('<link rel="stylesheet" href="/millwork/mw3d.css?v=1">', '')
    s = re.sub(r'<script type="module" src="/millwork/mw3d\.js[^"]*"></script>', JS, s)
    s = s.replace('</head>', '<link rel="stylesheet" href="/equipment/equipment.css?v=1"></head>', 1)
    # the form at the end asks for the list
    i = s.index('<section class="cf tone-light"'); f = s[i:]
    f = re.sub(r'(id="cfqnpevs-h"[^>]*>)[^<]*', r'\1Send us your equipment list.', f, count=1)
    f = re.sub(r'Tell us about your unit[^<]*', 'Tell us what your rooms need and when you plan to open. We will be in touch about the rooms, and again when supply opens.', f, count=1)
    f = re.sub(r'placeholder="[^"]*"', 'placeholder="The rooms, the equipment on your list, your opening date."', f, count=1)
    f = f.replace('Anything we should know?', 'What is on your list?', 1)
    f = re.sub(r'(type="submit"[^>]*>)Check My Unit', r'\1Send My List', f, count=1)
    Path('equipment/index.html').write_text(s[:i] + f)

def menus():
    n = 0
    for f in ROOT.rglob('*.html'):
        if '_tools' in f.parts or '.git' in f.parts: continue
        s = o = f.read_text(errors='ignore')
        h = s.find('<nav aria-label="Main"')
        if h >= 0:
            e = s.index('</nav>', h); nav = s[h:e]
            if '/equipment/"' not in nav:
                nav, k = re.subn(r'(<li class (data-astro-cid-\w+)> <a href="/csa-z8000-standard/" \2>CSA Z8000</a> </li>)', r'\1<li class \2> <a href="/equipment/" \2>Equipment</a> </li>', nav)
                assert k == 1, f; s = s[:h] + nav + s[e:]
        h = s.find('<ul class="sh-main"')
        if h >= 0:
            e = s.index('</div>', h); nav = s[h:e]
            if '/equipment/"' not in nav:
                nav, k = re.subn(r'(<li (data-astro-cid-\w+)><a class="sh-top" href="/csa-z8000-standard/" \2>CSA Z8000</a></li>)', r'\1<li \2><a class="sh-top" href="/equipment/" \2>Equipment</a></li>', nav)
                assert k == 1, f; s = s[:h] + nav + s[e:]
        h = s.find('<nav class="ft-nav')
        if h >= 0:
            e = s.index('</nav>', h); nav = s[h:e]
            if '/equipment/"' not in nav:
                nav, k = re.subn(r'(<li><a href="/csa-z8000-standard/">CSA Z8000</a></li>)', r'\1<li><a href="/equipment/">Equipment</a></li>', nav)
                assert k == 1, f; s = s[:h] + nav + s[e:]
        if s != o: f.write_text(s); n += 1
    print('menus', n)

def services():
    p = Path('services/index.html'); s = p.read_text()
    if 'class="svx-c" href="/equipment/"' in s: return
    m = re.search(r'<li><a class="svx-c" href="/millwork/">.*?</a></li>', s, re.S)
    arrow = re.search(r'<svg.*?</svg>', m[0], re.S)[0]
    card = ('<li><a class="svx-c" href="/equipment/">' + pic('img/2024/10/coquitlam-animal-hospital-20', 'Surgery room at Coquitlam Animal Hospital, Coquitlam', '(min-width: 1100px) 30vw, (min-width: 700px) 45vw, 92vw')
            + f'<span class="svx-n">Equipment {arrow}</span><b class="svx-h">Coming soon: the equipment, too.</b><span class="svx-l">Supplied by the team that builds the room it goes in. Send us your list.</span></a></li>')
    p.write_text(s[:m.end()] + card + s[m.end():])

def maps():
    p = Path('sitemap.xml'); s = p.read_text()
    if URL + '<' not in s:
        p.write_text(s.replace('</urlset>', f'<url><loc>{URL}</loc><image:image><image:loc>https://themedicogroup.com/img/2023/08/paws-on-fraser-16-1440.jpg</image:loc></image:image></url>\n</urlset>'))
    p = Path('llms.txt'); s = p.read_text()
    l = '- [CSA Z8000 standard](https://themedicogroup.com/csa-z8000-standard/)\n'
    if URL not in s: assert l in s; p.write_text(s.replace(l, l + f'- [Clinic equipment, coming soon]({URL})\n', 1))

crop(); build(); menus(); services(); maps()
