# Our Services becomes the index of every service (audit 9 Dec: it covered only Planning, Design, Construction,
# in the old WordPress copy, and never named Millwork, Maintenance, Telehealth, Marketing or Labs). Each card's lines
# restate that service page's own headline and content. Replaces the old "The full scope" section; re-runnable.
import re, os, html
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
B = '/medico-website/'
S = [
 ('construction', 'Construction', 'From an empty shell to a finished clinic.', 'Every trade hired and managed by us, on one fixed-price CCDC 2 contract, through to final occupancy.', 'img/2021/09/Axis_care_clinic_10', 'Axis Primary Care, Surrey'),
 ('design', 'Design', 'Walk through your clinic before it is built.', 'Space planning, architecture, interiors, engineering and permit drawings, to CSA Z8000.', 'img/2026/11/freya/freya-medical-surrey-1', 'Freya Medical, Surrey'),
 ('pharmacy-clean-rooms', 'Labs & Clean Rooms', 'Clean Rooms and Compounding Labs, built to NAPRA.', 'Sterile, hazardous and non-sterile rooms, certified before the first preparation.', 'img/2021/09/Coastal_care_pharmacy_02-1', 'Coastal Care Pharmacy, Surrey'),
 ('millwork', 'Millwork', 'Desks and cabinets made for clinic work.', 'Reception desks, dispensaries and instrument cabinets in non-porous, medical-grade finishes.', 'img/2024/03/Mt-Pleasant-Optometry-08', 'Mt Pleasant Optometry, Vancouver'),
 ('maintenance', 'Maintenance', 'Repairs, refreshes and the next phase.', 'By the team that built your clinic, planned around your patient hours.', 'img/2022/08/legend-physiotherapy-04', 'Legend Physiotherapy, Surrey'),
 ('telehealth-equipment-integration', 'Telehealth', 'Rooms for video visits and in-person care.', 'Consult rooms, exam equipment and screens, fitted before you open.', 'img/2021/09/Telus-Victoria-17', 'Babylon by TELUS Health, Victoria'),
 ('marketing', 'Marketing', 'We built your clinic. Now we fill it.', 'Content, ads, every enquiry answered and patients reminded, done for you.', 'img/2024/08/Harvard-Place-Medical-Clinic-01', 'Harvard Place Medical Clinic, Vancouver'),
]
ARROW = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 12l14 0"/><path d="M13 18l6 -6"/><path d="M13 6l6 6"/></svg>'
cards = ''.join(
  f'<li><a class="svx-c" href="{B}{slug}/"><picture><source type="image/avif" srcset="{B}{img}-480.avif 480w, {B}{img}-960.avif 960w" sizes="(min-width: 1100px) 30vw, (min-width: 700px) 45vw, 92vw">'
  f'<img src="{B}{img}-1440.jpg" alt="{html.escape(alt)}" width="1440" height="960" loading="lazy" decoding="async"></picture>'
  f'<span class="svx-n">{html.escape(name)} {ARROW}</span><b class="svx-h">{html.escape(h)}</b><span class="svx-l">{html.escape(l)}</span></a></li>'
  for slug, name, h, l, img, alt in S)
NEW = ('<section class="svx" id="all-services" aria-labelledby="svx-h"><style>'
 '.svx{padding:clamp(56px,8vw,112px) 0}.svx-head{max-width:46ch;margin-bottom:clamp(28px,4vw,48px)}'
 '.svx-head h2{margin:0 0 10px}.svx-head p{margin:0;opacity:.72}'
 '.svx ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2vw,28px)}'
 '.svx-c{display:flex;flex-direction:column;gap:8px;height:100%;color:inherit;text-decoration:none}'
 '.svx-c picture{display:block;aspect-ratio:3/2;overflow:hidden;border-radius:12px;margin-bottom:8px;background:#e8e8e8}'
 '.svx-c img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s ease}'
 '.svx-c:hover img{transform:scale(1.03)}.svx-n{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#1A73BB}'
 '.svx-h{font-size:clamp(19px,1.6vw,22px);line-height:1.25}.svx-l{opacity:.75;line-height:1.5}'
 '@media(max-width:1024px){.svx ul{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:640px){.svx ul{grid-template-columns:1fr}}'
 '</style><div class="wrap"><header class="svx-head"><h2 id="svx-h">Every service, from one group.</h2>'
 '<p>Design and construction first, then the millwork, the labs, the rooms for video visits, the upkeep and the patients.</p></header>'
 f'<ul role="list">{cards}</ul></div></section>')
f = 'services/index.html'; s = open(f, encoding='utf8').read()
m = re.search(r'(?s)<section class="svx".*?</ul></div></section>', s) or re.search(r'(?s)<section class="scope"[^>]*>.*?</section>(?=\s*<section class="cf)', s)
assert m, 'section not found'
s = s[:m.start()] + NEW + s[m.end():]
open(f, 'w', encoding='utf8').write(s); print('services: index of', len(S), 'services')
