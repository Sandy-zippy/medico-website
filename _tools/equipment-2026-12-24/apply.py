"""Equipment page + Equipment tab (Dal, 24 Dec: "There is no equipment"; Dal, 28 Nov call: own tab, marked coming soon).
Rebuilds /equipment/ from the millwork page shell, then adds the tab to the desktop menu, the phone menu,
the footer, /services/, sitemap.xml and llms.txt on every page. Idempotent: run again after a pull.
Nothing here names a product, brand, price or supplier: none has been given to us."""
import os, re, glob, html, json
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
  (31.700, 52, 'Hand-Hygiene Sink', ['Water', 'Drain'], 'Near the door, so hands are washed on the way in and on the way out.')]),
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

# ---------- the six kinds of equipment, then the whole build: one clip each, four steps timed to the clip.
# key, title, lead, [(start as a share of the clip, step, line)], spec sheet line, alt, [(step, x%, y%, label)]
KINDS = [
 ('chair', 'Chairs and Tables', 'The piece every patient remembers is also the one that decides where the floor opens.', [
  (0, 'Mark the Footprint', 'Drawn with the chair fully reclined, and with room for you and your assistant on both sides.'),
  (.2, 'Bring the Lines Up', 'A Dental chair can need water, drain, air, suction and power. You want all of it at one spot, under the base.'),
  (.46, 'Close the Floor, Set It Down', 'The chair lands on its connections, so no hose or cord crosses the floor.'),
  (.7, 'Lay It Back', 'Reach, light and the path to the door are checked with the chair all the way down.')],
  'Size upright and reclined, weight, plumbing connections, power.',
  'Animation: lines are run under a clinic floor, the floor is closed and a Dental chair is set down on them',
  [(1, 31, 81, 'Water, Drain, Air, Power')]),
 ('light', 'Surgical and Exam Lights', 'Ceiling tiles can’t carry a surgical light. The structure above them has to.', [
  (0, 'Put Support Above the Tiles', 'A mounting plate is fixed to the structure at the exact point where the arm will hang.'),
  (.19, 'Run Power to the Plate', 'One feed, landed where the installer needs it, before the ceiling hides it.'),
  (.35, 'Close the Ceiling', 'Vents, sprinklers and room lights are drawn clear of the arm’s swing.'),
  (.49, 'Hang It and Aim It', 'The light reaches the whole table, and the arm clears heads, doors and monitors.')],
  'Weight of the full arm, mounting plate drawing, reach, power, lowest ceiling it allows.',
  'Animation: a mounting plate and power go in above a ceiling, then a surgical light is hung and aimed at the table',
  [(0, 50, 4, 'Mounting Plate'), (1, 34, 3, 'Power')]),
 ('steri', 'Sterilizers and Washers', 'You already know the rule: instruments move one way, dirty to clean. The counter should make it easy to keep.', [
  (0, 'Clean', 'The sink and washer sit at the dirty end, with their own water and drain.'),
  (.38, 'Pack', 'Dry counter, good light, and pouches within reach.'),
  (.56, 'Sterilize', 'Clear space around the unit for heat and steam, and the power it calls for.'),
  (.78, 'Store', 'Clean packs finish at the far end, away from the sink.')],
  'Size with the door open, cycle time, water and drain, power, clearance above.',
  'Animation: an instrument tray moves along a counter from sink to washer to packing to sterilizer to clean storage',
  [(0, 30, 9, 'Water and Drain'), (2, 66, 9, 'Power')]),
 ('xray', 'X-Ray and Imaging', 'Your patients see the machine. The part that protects everyone is inside the wall.', [
  (0, 'Add Backing for the Arm', 'An X-ray arm pulls on the wall every time it unfolds, so solid backing goes in behind it.'),
  (.17, 'Shield Before the Drywall', 'Where the radiation expert’s plan calls for it, shielding goes in while the studs are still open.'),
  (.38, 'Close the Wall', 'After this it looks like any other wall. That is why the unit is picked first.'),
  (.55, 'Mount It, Switch Outside', 'The arm reaches the chair, and the control sits where staff can see the patient from behind a barrier.')],
  'Model and output for the shielding plan, arm weight, mounting height, power, data.',
  'Animation: backing and shielding panels go into an open wall, the wall is closed and an X-ray arm is mounted',
  [(1, 48, 25, 'Shielding'), (3, 72, 12, 'Power to the Switch')]),
 ('hood', 'Powder Hoods and Balances', 'A hood only works as well as the room around it. A door in the wrong place can undo it.', [
  (0, 'Find the Calm Spot', 'Away from doors, walkways and ceiling vents that push air across the opening.'),
  (.25, 'Steady the Balance', 'A solid surface out of the draft, so the reading settles and stays.'),
  (.43, 'Send the Air Out', 'If the hood vents outside, the duct route is on the drawings from the first day.'),
  (.68, 'Bring Fresh Air Back', 'Air that leaves has to be replaced, so the room’s supply is balanced to the hood.')],
  'Airflow, vented or recirculating, duct size, filter access, height with the sash up, power.',
  'Animation: air is drawn into a powder hood and up a duct while a ceiling vent brings fresh air into the room',
  [(2, 51, 5, 'Air Out'), (3, 80, 16, 'Fresh Air In')]),
 ('fridge', 'Medication and Vaccine Fridges', 'Nobody thinks about the fridge until the morning it is warm.', [
  (0, 'Let It Breathe', 'Open space behind and beside it, so the heat it gives off has somewhere to go.'),
  (.25, 'Give It Its Own Outlet', 'Not a power bar, and not the outlet someone unplugs to vacuum.'),
  (.48, 'Watch It Day and Night', 'A data point at the fridge lets a monitor warn you before the stock is lost. Vaccines are kept between 2 and 8 °C.'),
  (.74, 'Open the Door All the Way', 'The swing is drawn on the plan, so shelves slide out and staff can pass.')],
  'Size with the door open, clearance on each side, power, alarm or data connection.',
  'Animation: a medication fridge gets air space, its own outlet and a temperature monitor, then its door swings open',
  [(1, 42, 4, 'Its Own Outlet'), (2, 66, 8, 'Data')]),
]
BUILD = ('build', 'Settle it on paper, not on moving day.', 'There are four moments in a build when an equipment decision is easy. After each one, it gets harder.', [
  (0, 'Before the Drawings', 'List what each room needs. Sizes, weights and power loads shape the plan.'),
  (.23, 'Before the Walls Close', 'Power, data, water and backing go in where each piece will stand.'),
  (.47, 'Before Delivery Day', 'Doors, corridors and elevators are measured against the largest crate.'),
  (.71, 'Before the First Patient', 'Everything is in place, connected and switched on.')],
  'Animation: a room goes from drawing to framed walls to a delivered crate to a finished operatory')
V = 'v=2'
def clip(k, alt, marks=()):
    lab = ''.join(f'<span class="eq-tag" data-s="{i}" style="left:{x}%;top:{y}%" aria-hidden="true">{t}</span>' for i, x, y, t in marks)
    b = f'/equipment/eq-{k}'
    return (f'<figure class="eq-clip"><video muted playsinline preload="none" width="960" height="720" poster="{b}.webp?{V}" aria-label="{html.escape(alt)}" data-webp="{b}.anim.webp?{V}">'
            f'<source src="{b}.webm?{V}" type="video/webm"><source src="{b}.mp4?{V}" type="video/mp4"></video>{lab}'
            '<button type="button" class="eq-pp" aria-label="Pause the animation"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="a" d="M8 5v14M16 5v14"/><path class="b" d="M8 5l11 7-11 7z"/></svg></button></figure>')
def steps(items, h):
    return '<ol class="eq-steps">' + ''.join(f'<li data-at="{a}"><button type="button"><{h}>{t}</{h}><span>{p}</span></button></li>' for a, t, p in items) + '</ol>'
def kinds():
    nav = ''.join(f'<a href="#eq-{k[0]}">{k[1]}</a>' for k in KINDS)
    art = ''.join(f'<article class="eq-k" id="eq-{k}" data-clip>{clip(k, alt, marks)}<div class="eq-kt"><h3>{t}</h3><p class="eq-lead">{lead}</p>{steps(st, "h4")}'
                  f'<p class="eq-spec"><b>Ask your supplier for:</b> {spec}</p></div></article>' for k, t, lead, st, spec, alt, marks in KINDS)
    return ('<section class="sv eq-sec" id="eq-kinds" aria-labelledby="eq-kh"><div class="wrap"><div class="sv-head"><h2 id="eq-kh">The equipment shapes more of your clinic than you would guess.</h2>'
      '<p>A chair needs a drain. A light needs steel above it. A fridge needs air behind it. All of it is settled long before your first delivery.</p></div>'
      f'<nav class="eq-jump" aria-label="Kinds of equipment">{nav}</nav>{art}</div></section>')
def build_sec():
    k, h, p, st, alt = BUILD
    return (f'<section class="sv night eq-sec eq-build" data-dark aria-labelledby="eq-w"><div class="wrap"><div class="sv-head"><h2 id="eq-w">{h}</h2><p>{p}</p></div>'
            f'<div class="eq-k" data-clip>{clip(k, alt)}<div class="eq-kt">{steps(st, "h3")}</div></div></div></section>')

def rooms():
    tabs = ''.join(f'<button type="button" role="tab" id="eq-t-{r[0]}" aria-controls="eq-p-{r[0]}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{r[1]}</button>' for i, r in enumerate(ROOMS))
    out = []
    for i, (k, tab, clinic, link, base, alt, room, items) in enumerate(ROOMS):
        pins = ''.join(f'<button type="button" class="eq-pin" data-n="{n}" style="left:{x}%;top:{y}%" aria-label="{t}"><i>{n}</i></button>' for n, (x, y, t, _, _) in enumerate(items, 1))
        lis = ''.join(f'<li data-n="{n}"><i class="eq-num" aria-hidden="true">{n}</i><div><h4>{t}</h4><p>{line}</p><ul class="eq-needs" aria-label="What the room provides">{"".join(map(chip, needs))}</ul></div></li>' for n, (_, _, t, needs, line) in enumerate(items, 1))
        out.append(f'<div class="eq-room{" on" if i == 0 else ""}" role="tabpanel" id="eq-p-{k}" aria-labelledby="eq-t-{k}">'
                   f'<figure class="eq-fig"><div class="eq-ph">{pic(base, alt, "(min-width: 960px) 760px, 100vw")}{pins}</div>'
                   f'<figcaption><a href="{link}">{clinic}</a>, a Medico build</figcaption></figure>'
                   f'<div class="eq-list"><h3>{room}</h3><ol>{lis}</ol></div></div>')
    return tabs, ''.join(out)

FAQ = [
 ('Can I Buy Equipment From You Today?', 'Not yet. Today you choose the equipment and we shape the room around it. Supply comes next. Send your list now and you will hear from us when it opens.'),
 ('What Will You Carry?', 'The range is being put together now. Your list tells us what clinics like yours need, so include the pieces you can’t open without.'),
 ('When Should I Choose My Equipment?', 'The big pieces, before the drawings are finished. Chairs, X-ray units, hoods and sterilizers decide where walls, drains and outlets go.'),
 ('What If I Haven’t Picked a Model Yet?', 'Tell us the type and the two or three models you are deciding between. We draw to the one that asks the most of the room, so whichever you pick has its place.'),
 ('I Already Have a Supplier. Is That a Problem?', 'Not at all. Send us their spec sheets and we draw the rooms to fit.'),
 ('Can I Bring Equipment From My Current Clinic?', 'Yes. Give us the model and the measurements early, so the new room has the power, water and space it needs.'),
 ('What Should I Send You?', 'The rooms you want, the equipment you have in mind for each one, and your opening date. A rough list is enough to start.'),
]

def main_html():
    tabs, panels = rooms()
    hero = ('<header class="phead has-pic svh svh-equipment" data-dark data-astro-cid-cjp6lpap> <div class="ph-pic" data-astro-cid-cjp6lpap>'
      + pic('img/2023/08/paws-on-fraser-16', 'Surgery room at Paws on Fraser Veterinary Hospital with two surgical lights over the table', '(max-width: 600px) 160vw, 100vw', True)
      + '<i class="zlamp" aria-hidden="true"></i></div> <div class="wrap ph-in" data-astro-cid-cjp6lpap> <nav aria-label="Breadcrumb" class="crumbs t-sm" data-astro-cid-cjp6lpap> <a href="/" data-astro-cid-cjp6lpap>Home</a><span aria-hidden="true" data-astro-cid-cjp6lpap>/</span><span aria-current="page" data-astro-cid-cjp6lpap>Clinic Equipment</span> </nav>'
      '<div class="svh-copy"><p class="eq-soon"><i aria-hidden="true"></i>Coming soon</p><h1 class="ph-h1 svh-h1" data-astro-cid-cjp6lpap>Equipment that fits the room, because we built the room.</h1>'
      '<p class="svh-sub">You shouldn’t find out on delivery day that the chair needs a drain. Soon the team that builds your clinic will supply what goes inside it, too.</p>'
      '<div class="svh-ctas"><a class="btn btn-primary" href="#consult">Talk to Us About Equipment</a><a class="svh-more" href="#eq-kinds">See what each piece needs <span aria-hidden="true">&darr;</span></a></div></div> </div> </header>')
    sec_rooms = ('<section class="sv mist eq-sec" id="eq-rooms" aria-labelledby="eq-h"><div class="wrap"><div class="sv-head"><h2 id="eq-h">See it in rooms that are open today.</h2>'
      '<p>Pick your clinic. These are rooms we built, marked with what each piece needed from the walls, floor and ceiling.</p></div>'
      f'<div class="eq-tabs" role="tablist" aria-label="Clinic type">{tabs}</div><div class="eq-view">{panels}</div>'
      '<p class="eq-fine">The equipment pictured belongs to the clinics. It is not a list of what we will sell.</p></div></section>')
    sec_now = ('<section class="sv eq-sec"><div class="wrap"><div class="sv-head"><h2>When something doesn’t fit, you shouldn’t have to referee.</h2><p>The builder points at the supplier. The supplier points at the builder. We are putting both on one team.</p></div>'
      '<div class="eq-two"><div><h3>What We Do Today</h3><ul><li>Place every piece of equipment on your drawings</li><li>Run the power, data and plumbing each one needs</li><li>Build the wall backing and ceiling supports that carry them</li><li>Work from your supplier’s spec sheets</li></ul></div>'
      '<div class="soon"><h3>What We Are Adding</h3><ul><li>Clinical and office equipment, supplied through The Medico Group</li><li>Delivery planned around the build schedule</li><li>One team to call about the room and the equipment</li></ul><a class="btn btn-primary" href="#consult">Talk to Us About Equipment</a></div></div></div></section>')
    sec_faq = ('<section class="sv mist eq-sec" aria-labelledby="eq-q"><div class="wrap eq-faqw"><h2 id="eq-q">What owners ask before they order</h2><div class="eq-faq">'
      + ''.join(f'<details{" open" if i == 0 else ""}><summary>{q}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ)) + '</div></div></section>')
    return hero + '<div class="sv-page">' + kinds() + sec_rooms + build_sec() + sec_now + sec_faq + '</div>'

JS = r"""<script>(()=>{const s=document.getElementById("eq-rooms");if(!s||s.dataset.ready)return;s.dataset.ready="1";
const T=[...s.querySelectorAll("[role=tab]")],P=[...s.querySelectorAll("[role=tabpanel]")];
const go=(i,f)=>{T.forEach((t,k)=>{t.setAttribute("aria-selected",k===i);t.tabIndex=k===i?0:-1});P.forEach((p,k)=>p.classList.toggle("on",k===i));
const b=T[i],r=b.parentNode;r.scrollTo({left:b.offsetLeft-(r.clientWidth-b.offsetWidth)/2,behavior:"smooth"});if(f)b.focus({preventScroll:true})};
T.forEach((t,i)=>{t.addEventListener("click",()=>go(i));t.addEventListener("keydown",e=>{const n=T.length,k={ArrowRight:(i+1)%n,ArrowLeft:(i+n-1)%n,Home:0,End:n-1}[e.key];if(k!==undefined){e.preventDefault();go(k,true)}})});
P.forEach(p=>{const all=[...p.querySelectorAll("[data-n]")],set=n=>all.forEach(e=>e.classList.toggle("hit",e.dataset.n===n));
all.forEach(e=>{e.addEventListener("pointerenter",v=>{if(v.pointerType==="mouse")set(e.dataset.n)});e.addEventListener("click",()=>set(e.dataset.n));e.addEventListener("focus",()=>set(e.dataset.n))});p.addEventListener("pointerleave",()=>set(""))});

const still=matchMedia("(prefers-reduced-motion:reduce)").matches;
document.querySelectorAll("[data-clip]").forEach(k=>{const v=k.querySelector("video"),L=[...k.querySelectorAll(".eq-steps li")],A=L.map(l=>+l.dataset.at),G=[...k.querySelectorAll(".eq-tag")],B=k.querySelector(".eq-pp");let held=still,seen=false,raf=0,cur=-1;
const show=()=>{const d=v.duration||1,t=v.currentTime/d;let i=A.length-1;while(i>0&&t<A[i]-.002)i--;const e=i<A.length-1?A[i+1]:.96;L[i].style.setProperty("--p",Math.min(1,Math.max(0,(t-A[i])/(e-A[i]))));if(i!==cur){cur=i;L.forEach((l,n)=>l.classList.toggle("on",n===i))}G.forEach(g=>g.classList.toggle("on",+g.dataset.s===i&&t>A[i]+.05&&t<.95))};
const tick=()=>{show();raf=v.paused?0:requestAnimationFrame(tick)};
const swap=()=>{if(k.dataset.swapped)return;k.dataset.swapped=1;const m=new Image();m.src=v.dataset.webp;m.alt=v.getAttribute("aria-label");m.width=960;m.height=720;v.replaceWith(m);B.remove();G.forEach(g=>g.remove())};
const play=()=>{v.play().then(()=>{},e=>{if(e&&e.name==="NotAllowedError"&&!still)swap()})};
v.addEventListener("play",()=>{B.classList.remove("off");B.setAttribute("aria-label","Pause the animation");if(!raf)tick()});v.addEventListener("pause",()=>{B.classList.add("off");B.setAttribute("aria-label","Play the animation")});v.addEventListener("seeked",show);v.addEventListener("ended",()=>{v.currentTime=0;if(seen&&!held)play()});
v.querySelector("source:last-of-type").addEventListener("error",()=>{if(!still)swap()});
B.classList.toggle("off",still);B.addEventListener("click",()=>{if(v.paused){held=false;play()}else{held=true;v.pause()}});
L.forEach((l,i)=>l.firstChild.addEventListener("click",()=>{if(k.dataset.swapped)return;const go=()=>{v.currentTime=Math.min((A[i]+.004)*v.duration,v.duration-.1);if(!still){held=false;play()}};if(v.readyState>0)go();else{v.addEventListener("loadedmetadata",go,{once:true});v.preload="auto";v.load()}}));
new IntersectionObserver(e=>{seen=e[e.length-1].isIntersecting;if(k.dataset.swapped)return;if(seen&&!held)play();else if(!seen)v.pause()},{threshold:.35}).observe(k.querySelector(".eq-clip"))});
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
    s = s.replace('</head>', '<link rel="stylesheet" href="/equipment/equipment.css?v=2"></head>', 1)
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
