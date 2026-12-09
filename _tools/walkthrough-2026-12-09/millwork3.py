"""Millwork: 'What we make' becomes 8 in-depth subsections (Sandy 9 Dec 17:53Z: subsections empty).
Facts: BC PODSA Bylaws s.25 (verified verbatim 9 Dec), BCBC Section 3.8 (counters), Public Health Ontario
reprocessing space guide (2015). Idempotent: rebuilds from the card list or replaces an earlier dc-grid."""
import re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
F = os.path.join(R, 'millwork/index.html')
CK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"/></svg>'
# (match title in old card, new title, seen-at, lead, bullets, built-to)
ITEMS = [
 ('Reception desks', 'Reception desks', 'Mt Pleasant Optometry',
  'The first thing patients see, and where your team sits all day.',
  ['A lower check-in section with knee space for wheelchair users',
   'A standing-height transaction top, with the work surface behind it at sitting height',
   'Power and data inside the desk for screens, printers and card readers',
   'Lockable drawers for files and the day’s paperwork'],
  'Accessible counters: BC Building Code, Section 3.8'),
 ('Pharmacy dispensaries', 'Pharmacy dispensaries', 'Meadowcure Pharmacy, Victoria',
  'A dispensary drawn to the College’s rules before the first cabinet is built.',
  ['At least 30 sq ft of clear dispensing counter, on top of the service counters',
   'A double stainless steel sink with hot and cold running water',
   'Gates or doors that keep the public out of the dispensary',
   'Separate drop-off and pick-up, and a private or semi-private consultation area'],
  'College of Pharmacists of BC, PODSA Bylaws s.25'),
 ('Optometry displays', 'Optometry frame displays', 'Integra Eyecare Centre',
  'Frames sell when they are lit, at eye level and easy to reach.',
  ['Back-lit frame panels, with power run in the wall before it is closed',
   'Drawers and doors below for frame stock and trays',
   'A fitting counter for adjustments and pick-ups',
   'Surfaces that wipe clean between customers'],
  ''),
 ('Instrument cabinets', 'Dental operatory cabinetry', 'Chilliwack Dental',
  'Everything the dentist and assistant need, within reach of the chair.',
  ['Side cabinets with drawers sized for instruments and supplies',
   'Sink, power and data placed in the cabinet before the chair goes in',
   'Seamless, non-porous tops that are wiped down after every patient',
   'A layout that keeps the assistant’s side clear'],
  ''),
 ('Exam room cabinetry', 'Exam room cabinetry', 'Axis Primary Care',
  'The same layout in every room, so nobody hunts for gloves.',
  ['Upper and lower cabinets with a non-porous counter',
   'A hand-hygiene sink built into the counter',
   'Backing in the wall for the diagnostic set and the monitor arm',
   'A small desk for charting, clear of the exam table'],
  ''),
 ('Clinical work areas', 'Sterilization and clinical work areas', 'Freya Medical, Surrey',
  'Used instruments go in one end. Clean ones come out the other.',
  ['A dirty side and a clean side, so used and sterile instruments never cross',
   'Counters that are seamless, non-porous and easy to disinfect',
   'Tall cabinets sized for the sterilizers, with power at the right height',
   'A separate hand-hygiene sink, and room for the fridge under the counter'],
  'Reprocessing space guidance: Public Health Ontario'),
 ('Staff rooms', 'Veterinary exam and comfort rooms', 'Woodland Veterinary Clinic',
  'A room that calms the pet and the owner.',
  ['A built-in bench for the owner',
   'An exam table built into the cabinetry',
   'Cabinets and drawers with sealed edges that stand up to disinfectant',
   'Wall panels and counters that clean easily'],
  ''),
 ('Retail shelving', 'Pharmacy retail shelving', 'Coastal Care Pharmacy',
  'Aisles that hold the stock and keep the counter in view.',
  ['Wall and island shelving with adjustable shelves',
   'Professional products kept within 25 feet of the dispensary',
   'A clear path from the door to drop-off and pick-up',
   'A private counselling room off the shop floor'],
  'College of Pharmacists of BC, PODSA Bylaws s.25'),
]
CSS = ('<style id="zs-mw3">'
 '.dc-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}'
 '.dc{background:#fff;border:1px solid #e3e9f1;border-radius:20px;overflow:hidden;display:flex;flex-direction:column}'
 '.dc .sv-ph{aspect-ratio:16/10;overflow:hidden;margin:0;border-radius:0}.dc .sv-ph img{width:100%;height:100%;object-fit:cover;display:block}'
 '.dc-b{padding:24px 26px 26px;display:flex;flex-direction:column;gap:12px;flex:1}'
 '.dc-at{margin:0;font:600 .72rem/1.2 var(--display);letter-spacing:.08em;text-transform:uppercase;color:#1A73BB}'
 '.dc h3{margin:0;font:700 clamp(1.25rem,1.8vw,1.6rem)/1.15 var(--display);letter-spacing:-.02em;color:#0b1a33}'
 '.dc-lead{margin:0;color:#4a5a70;font-size:1rem;line-height:1.5}'
 '.dc ul{list-style:none;margin:4px 0 0;padding:0;display:grid;gap:9px}'
 '.dc li{display:grid;grid-template-columns:20px 1fr;gap:10px;font-size:.95rem;line-height:1.45;color:#0b1a33}'
 '.dc li svg{width:18px;height:18px;margin-top:2px;fill:none;stroke:#1A73BB;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}'
 '.dc-src{margin:auto 0 0;padding-top:14px;border-top:1px solid #e3e9f1;font:600 .8rem/1.4 var(--display);color:#5d6b80}'
 '.dc-src b{color:#0b1a33;font-weight:600}'
 '@media(max-width:820px){.dc-grid{grid-template-columns:1fr}.dc-b{padding:20px}}'
 '</style>')

def run():
    s = open(F).read()
    m = re.search(r'<ul class="sv-cards four keep2">(.*?)</ul>', s, re.S)
    cards = {}
    if m:
        for li in re.findall(r'<li[^>]*>(.*?)</li>', m.group(1), re.S):
            t = re.search(r'<h3[^>]*>([^<]*)</h3>', li).group(1)
            cards[t] = re.search(r'<div class="sv-ph"[^>]*>.*?</picture></div>', li, re.S).group(0)
        span = m.span()
    else:
        m = re.search(r'<ul class="dc-grid">.*?</ul><!--dc-end-->', s, re.S)
        for art in re.findall(r'<li class="dc"[^>]*data-k="([^"]+)"[^>]*>(<div class="sv-ph".*?</picture></div>)', m.group(0), re.S):
            cards[art[0]] = art[1]
        span = m.span()
    out = []
    for key, title, at, lead, bul, src in ITEMS:
        ph = cards[key].replace('sizes="(min-width: 960px) 26vw, (min-width: 600px) 50vw, 50vw"', 'sizes="(min-width: 820px) 45vw, 100vw"')
        out.append('<li class="dc" data-k="%s">%s<div class="dc-b"><p class="dc-at">Seen at %s</p><h3>%s</h3><p class="dc-lead">%s</p><ul>%s</ul>%s</div></li>'
                   % (key, ph, at, title, lead, ''.join('<li>%s<span>%s</span></li>' % (CK, b) for b in bul),
                      ('<p class="dc-src"><b>Built to:</b> %s</p>' % src) if src else ''))
    s = s[:span[0]] + '<ul class="dc-grid">' + ''.join(out) + '</ul><!--dc-end-->' + s[span[1]:]
    s = s.replace('Built for the room it goes in.</h2>', 'Built for the room it goes in.</h2><p class="dc-intro">Eight kinds of millwork we make most, what goes into each, and the rules they are drawn to.</p>', 1) if 'dc-intro' not in s else s
    if 'zs-mw3' not in s:
        s = s.replace('</head>', CSS + '<style>.dc-intro{margin:10px 0 0;color:#4a5a70;font-size:1.05rem;max-width:60ch}</style></head>', 1)
    open(F, 'w').write(s)
run()
print('millwork3 ok')

STEPS = {
 'On the plans from day one.': ('Every piece is drawn on your floor plan, sized to the room and the equipment that goes in it.',
   ['Equipment sizes from your suppliers, before drawing', 'Finishes chosen with the rest of the interior', 'Drawings you review before anything is made']),
 'Sinks, power and data line up.': ('Plumbing, electrical and data are roughed in where the cabinets will be, before the walls close.',
   ['Sink and drain locations set by the millwork drawing', 'Outlets and data placed inside desks and cabinets', 'Backing in the walls for uppers and wall equipment']),
 'Installed by the team that builds it.': ('The crew building your clinic installs the millwork, so nothing falls between two contractors.',
   ['Installed after flooring and paint, before final clean', 'Tops sealed and hardware adjusted on site', 'Checked on the deficiency walk before handover']),
}
SRC = ('<p class="dc-sources">Sources: <a href="https://library.bcpharmacists.org/6_Resources/6-1_Provincial_Legislation/5082-PODSA_Bylaws.pdf" rel="noopener">College of Pharmacists of BC, PODSA Bylaws</a> · '
       '<a href="https://www2.gov.bc.ca/gov/content/industry/construction-industry/building-codes-standards/bc-codes" rel="noopener">BC Building Code, Section 3.8</a> · '
       '<a href="https://www.publichealthontario.ca/-/media/documents/c/2015/crmd-space-requirements-healthcare-facilities.pdf" rel="noopener">Public Health Ontario, space for reprocessing medical devices</a></p>')
def steps():
    s = open(F).read()
    for short, (body, bul) in STEPS.items():
        new = '<p>%s</p><ul class="st-ul">%s</ul>' % (body, ''.join('<li>%s</li>' % b for b in bul))
        s = s.replace('<p data-astro-cid-%s>%s</p>' % ('x', short), new)
        s = re.sub(r'<p( data-astro-cid-\w+)?>%s</p>' % re.escape(short), new, s)
    if 'dc-sources' not in s:
        s = s.replace('</ul><!--dc-end-->', '</ul><!--dc-end-->' + SRC, 1)
    if 'zs-mw3b' not in s:
        s = s.replace('</head>', '<style id="zs-mw3b">.st-ul{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:6px}.st-ul li{position:relative;padding-left:16px;font-size:.92rem;line-height:1.45;color:#4a5a70}.st-ul li::before{content:"";position:absolute;left:0;top:.6em;width:6px;height:6px;border-radius:50%;background:#1A73BB}.dc-sources{margin:22px 0 0;font-size:.82rem;line-height:1.6;color:#5d6b80}.dc-sources a{color:#1A73BB;text-decoration:underline}</style></head>', 1)
    open(F, 'w').write(s)
steps()
