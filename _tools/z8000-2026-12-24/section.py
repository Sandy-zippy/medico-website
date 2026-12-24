"""Insert 'What CSA Z8000 Asks of Your Specialty' into /csa-z8000-standard/ (Dal, 23 Dec call; Sandy 24 Dec).
Each clinic type Dal named gets its own subsection, built with the page's own scope markup,
and each line switches the plan diagram (plans.py) to the part it talks about. Idempotent."""
import os, re, html
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
P = os.path.join(ROOT, 'csa-z8000-standard/index.html')
C = 'data-astro-cid-mjittxup'
PLUS = '''<svg
  xmlns="http://www.w3.org/2000/svg"
  width="20"
  height="20"
  viewBox="0 0 24 24"
  fill="none"
  stroke="currentColor"
  stroke-width="1.5"
  stroke-linecap="round"
  stroke-linejoin="round"
  aria-hidden="true" focusable="false" class="sc-plus"
>
  <path stroke="none" d="M0 0h24v24H0z" fill="none"/>
  <path d="M12 5l0 14" />
  <path d="M5 12l14 0" />
</svg>'''

# (plan key, kicker for the caption, h3, lead, [(variant, title, short, body)])
S = [
 ('surg', 'Outpatient surgical centre', 'Surgical Suites and Outpatient Surgical Centres',
  'Built to pass your college\u2019s accreditation.', [
  ('rooms', 'Operating and Procedure Rooms', 'Sized for the team, the table and the kit.',
   'Room sizes, clearances and door widths are set by the procedures and the anaesthesia you plan, from the first drawing. In BC, non-hospital surgical facilities are accredited by the College of Physicians and Surgeons of BC, and we draw to its facility standards. In Alberta, to the CPSA\u2019s.'),
  ('zones', 'Restricted and Semi-Restricted Zones', 'Clean and dirty never cross.',
   'The plan steps from public space to semi-restricted to restricted, with change rooms at the line and separate routes for clean supplies and used instruments.'),
  ('air', 'Air Built for Surgery', 'Filtered, positive and controlled.',
   'Operating rooms are held at positive pressure to the corridor, with the air changes, filtration, temperature and humidity CSA Z317.2 sets for the room.'),
  ('gas', 'Medical Gases', 'Oxygen, medical air and suction at the wall.',
   'Piped medical gases and vacuum to CSA Z7396.1, with zone valves and alarms where staff can see them.'),
  ('recovery', 'Recovery', 'Every bay in view.',
   'Recovery bays laid out so the nurses see every patient, with gas, suction and power at each bay.'),
 ]),
 ('endo', 'Endoscopy suite', 'Endoscopy',
  'The scope room matters as much as the procedure room.', [
  ('rooms', 'Procedure Rooms', 'Room for the tower and the team.',
   'Each room is planned around the stretcher, the scope tower and the people working on both sides of the patient, with gas, suction and power where the tower stands.'),
  ('reprocessing', 'Scope Reprocessing', 'One way, dirty to clean.',
   'A separate reprocessing room where scopes travel one way: a dirty side under negative pressure for cleaning, then a clean side for disinfection, drying and storage cabinets, to CSA Z314.'),
  ('recovery', 'Recovery Bays', 'Close to the nurses.',
   'Recovery next to the nurses\u2019 station, so patients waking up after sedation are always in sight.'),
 ]),
 ('ivf', 'Fertility and IVF clinic', 'Fertility and IVF Clinics',
  'The lab is built around the embryo.', [
  ('lab', 'Embryology Lab', 'Clean air, quiet materials.',
   'Positive pressure and HEPA-filtered air, with finishes, sealants and paints chosen for low emissions, because the air in the lab is part of the culture.'),
  ('retrieval', 'Retrieval Next to the Lab', 'Through the wall, not down the hall.',
   'The egg retrieval room sits beside the lab with a pass-through, so eggs go straight from the procedure to the embryologist.'),
  ('cryo', 'Cryostorage', 'Liquid nitrogen, made safe.',
   'A storage room for the nitrogen tanks with its own exhaust and oxygen-depletion alarms, and a clear route for nitrogen deliveries.'),
  ('collection', 'Collection Rooms', 'Private, and close to the andrology lab.',
   'Lockable, sound-separated collection rooms a short walk from the andrology lab.'),
 ]),
 ('dial', 'Dialysis and infusion clinic', 'Dialysis and Infusion Clinics',
  'Long visits, every chair in sight.', [
  ('stations', 'Treatment Stations', 'Space for the chair, the machine and the nurse.',
   'Clear space around every chair, hand-hygiene sinks on the floor and the nurses\u2019 station placed to see each patient.'),
  ('water', 'Dialysis Water', 'Treated water at every chair.',
   'A water treatment room with a reverse-osmosis loop to a water and drain box at each dialysis station, built to the CSA Z23500 standards for dialysis water.'),
  ('med', 'Medication Room', 'A clean room for preparing infusions.',
   'Infusion clinics get a clean medication room with its own sink and counter, away from the treatment floor.'),
 ]),
 ('img', 'Diagnostic imaging, MRI and CT', 'Diagnostic Imaging, MRI and CT',
  'The walls are part of the equipment.', [
  ('shield', 'X-Ray and CT Shielding', 'Lead where the physicist says.',
   'Walls, doors and windows are shielded to a qualified expert\u2019s shielding design. In BC, community imaging is accredited by the College\u2019s Diagnostic Accreditation Program, and we build to it.'),
  ('zones', 'MRI Safety Zones', 'Four zones, one way in.',
   'The suite steps through four zones from the waiting room to the magnet, with screening and a controlled door so nothing metal walks into the magnet room.'),
  ('mri', 'The Magnet Room', 'RF shield, quench vent, structure.',
   'An RF-shielded room, a quench vent to outside, a floor checked for the magnet\u2019s weight, and a delivery route for the magnet itself.'),
 ]),
 ('proc', 'Day procedures under local anaesthesia', 'Hair Transplant, Chronic Pain and Day Procedures',
  'Procedures under local anaesthesia, done in clinic.', [
  ('room', 'Procedure Rooms', 'Light, sink and power where the work is.',
   'Procedure lighting over the table, a hand-hygiene sink in the room and outlets where the equipment goes.'),
  ('hair', 'Hair Transplant Suites', 'Long days in the chair.',
   'Rooms big enough for the chair, the team and graft-prep stations with good light for microscope work, plus a place for the patient to rest.'),
  ('fluoro', 'Image-Guided Injections', 'Shielded for the C-arm.',
   'Where pain injections are guided by X-ray, the room is shielded to a shielding design and ready for the C-arm.'),
  ('mdr', 'Instrument Reprocessing', 'Cleaned and sterilized on site.',
   'A reprocessing room that moves instruments one way, dirty to clean, to CSA Z314.'),
 ]),
 ('urg', 'Urgent care and hospital work', 'Urgent Care and Hospitals',
  'Open to anyone who walks in.', [
  ('triage', 'Triage at the Door', 'The desk sees who comes in.',
   'Triage beside the entrance, in sight of the desk and the waiting room.'),
  ('iso', 'Isolation Rooms', 'Negative pressure, with an anteroom.',
   'Where your clinic sees patients with airborne infections, an isolation room held at negative pressure with an anteroom, to CSA Z317.2.'),
  ('stretcher', 'Stretcher-Ready', 'Doors and corridors that fit.',
   'Entry, doors and corridors sized for a stretcher, from the ambulance door to the treatment room.'),
  ('hosp', 'Working in a Hospital', 'Sealed off, filtered, commissioned.',
   'Hospital and health authority work is built to CSA Z8000, with infection control during construction to CSA Z317.13 and commissioning to CSA Z8001.'),
 ]),
]


def pic(plan, var, title, kicker, on):
    b = f'/img/2026/12/z8000/z8k-{plan}-{var}'
    alt = html.escape(f'Plan diagram, {kicker.lower()}: {title.lower()}')
    return (f'<span class="z8k-v zs-rp{" on" if on else ""}" data-k="zp-{plan}-{var}"><picture>'
            f'<source type="image/avif" srcset="{b}-480.avif 480w, {b}-960.avif 960w, {b}-1440.avif 1440w" '
            f'sizes="(min-width: 900px) 720px, 100vw"><img src="{b}-1440.jpg" alt="{alt}" width="1440" height="1080" '
            f'loading="lazy" decoding="async"></picture></span>')


def build():
    arts = []
    for i, (plan, kicker, h3, lead, items) in enumerate(S):
        fig = ''.join(pic(plan, v, t, kicker, j == 0) for j, (v, t, _, _) in enumerate(items))
        det = ''.join(
            f'<details class="sc-item" data-clip="zp-{plan}-{v}" {C}> <summary {C}><span class="sc-t" {C}>'
            f'<b {C}>{html.escape(t)}</b><span {C}>{html.escape(sh)}</span></span>{PLUS}</summary> '
            f'<div class="sc-body" {C}> <p {C}>{html.escape(body)}</p> </div> </details>'
            for v, t, sh, body in items)
        arts.append(
            f'<article class="sc-ch" aria-labelledby="sp-h-{i}" {C}> <figure class="sc-doc z8k-fig" {C}>'
            f'<div class="z8k-clips" {C}>{fig}</div></figure> <div class="sc-col" {C}> '
            f'<h3 id="sp-h-{i}" {C}>{html.escape(h3)}</h3> <p class="sc-lead" {C}>{html.escape(lead)}</p> {det} </div> </article>')
    return (f'<section class="scope z8k-spec" aria-labelledby="spec-h" {C}> <div class="wrap" {C}> '
            f'<header class="sc-head" {C}> <h2 id="spec-h" {C}>What CSA Z8000 Asks of Your Specialty</h2> '
            f'<p {C}>Every clinic on the list above asks something different of the building. Open any line for what we build in.</p> '
            f'</header> <div class="sc-cols" {C}> {" ".join(arts)} </div> </div> </section>')


h = open(P).read()
h = re.sub(r'<section class="scope z8k-spec".*?</section>', '', h, flags=re.S)
anchor = '<section class="scope" aria-labelledby="scope-h"'
assert h.count(anchor) == 1
h = h.replace(anchor, build() + anchor)
h = h.replace('<h2 id="scope-h" data-astro-cid-mjittxup>What it means for your clinic</h2>',
              '<h2 id="scope-h" data-astro-cid-mjittxup>What It Means in Every Clinic We Build</h2>')
open(P, 'w').write(h)
print('ok', h.count('z8k-spec'))
