#!/usr/bin/env python3
"""Dal 5 Dec meeting depth on the sector/service pages (10 Dec).
Adds two sections from Dal's own words: the three checks before you sign a lease (his order: code/accessibility/egress
take floor area, zoning usually means a development permit, existing plumbing/electrical/mechanical may not be enough)
and how Medico works (CCDC 2 fixed price, one team, drawings you already have, bank budget proposal, every trade and
inspection, millwork in scope). Idempotent: re-run after any page rebuild. Run from the repo root."""
import re, sys
CSS = '<link rel="stylesheet" href="/medico-website/dal-depth.css?v=3">'

T = 'font-family="Inter,system-ui,sans-serif" font-weight="600"'
G_FIT = (f'<svg viewBox="0 0 320 200" role="img" aria-label="A test fit: rooms drawn on the unit with the hallway, the way out and the accessible washroom taken off the floor area"><rect x="14" y="14" width="292" height="172" rx="8" fill="#0b2b4f"/>'
  '<rect x="24" y="24" width="84" height="62" rx="4" fill="#fff" opacity=".16"/><rect x="114" y="24" width="84" height="62" rx="4" fill="#fff" opacity=".16"/><rect x="204" y="24" width="92" height="62" rx="4" fill="#fff" opacity=".16"/>'
  '<rect x="24" y="92" width="272" height="30" rx="4" fill="#7cc0f0"/><rect x="24" y="128" width="150" height="48" rx="4" fill="#fff" opacity=".16"/><rect x="180" y="128" width="116" height="48" rx="4" fill="#1A73BB"/><circle cx="238" cy="152" r="18" fill="#bfe2fb"/>'
  f'<text x="160" y="111" text-anchor="middle" font-size="11" fill="#0b1f3a" {T}>Hallway and the way out</text><text x="66" y="59" text-anchor="middle" font-size="10" fill="#fff" {T}>Room</text><text x="156" y="59" text-anchor="middle" font-size="10" fill="#fff" {T}>Room</text><text x="250" y="59" text-anchor="middle" font-size="10" fill="#fff" {T}>Room</text>'
  f'<text x="99" y="156" text-anchor="middle" font-size="10" fill="#fff" {T}>Reception</text><text x="238" y="156" text-anchor="middle" font-size="9" fill="#0b1f3a" {T}>Turning</text></svg>')
G_ZONE = (f'<svg viewBox="0 0 320 200" role="img" aria-label="A zoning check: permitted use confirmed, or a development permit if the use has to change"><rect x="58" y="20" width="204" height="160" rx="10" fill="#fff" transform="rotate(-3 160 100)"/><rect x="58" y="20" width="204" height="34" rx="10" fill="#bfe2fb" transform="rotate(-3 160 100)"/>'
  f'<g transform="rotate(-3 160 100)"><text x="74" y="42" font-size="12" fill="#0b1f3a" {T}>City zoning</text><circle cx="86" cy="86" r="13" fill="#1A73BB"/><path d="M79.500 86.500l4.500 4.500l8.500-9.500" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
  f'<text x="108" y="83" font-size="12" fill="#0b1f3a" {T}>Permitted use</text><text x="108" y="97" font-size="9.500" fill="#4a5a70" font-family="Inter,system-ui,sans-serif">You can apply to build</text><rect x="74" y="114" width="172" height="1.500" fill="#dfe6ef"/>'
  f'<circle cx="86" cy="142" r="13" fill="#0C4379"/><rect x="84.500" y="134" width="3" height="9" rx="1.500" fill="#fff"/><rect x="85" y="140.500" width="8" height="3" rx="1.500" fill="#fff"/>'
  f'<text x="108" y="139" font-size="12" fill="#0b1f3a" {T}>Another use</text><text x="108" y="153" font-size="9.500" fill="#4a5a70" font-family="Inter,system-ui,sans-serif">Development permit first</text></g></svg>')
def _bar(y, name, have): return (f'<text x="24" y="{y+4}" font-size="11" fill="#fff" {T}>{name}</text><rect x="110" y="{y-9}" width="186" height="9" rx="4.500" fill="#7cc0f0"/><rect x="110" y="{y+3}" width="{have}" height="9" rx="4.500" fill="#fff"/>')
G_SYS = (f'<svg viewBox="0 0 320 200" role="img" aria-label="Existing plumbing, electrical and mechanical compared with what the rooms need"><rect x="14" y="14" width="292" height="172" rx="8" fill="#0b2b4f"/>'
  + _bar(52, 'Plumbing', 96) + _bar(96, 'Electrical', 132) + _bar(140, 'Mechanical', 70)
  + f'<rect x="110" y="166" width="10" height="8" rx="4" fill="#7cc0f0"/><text x="125" y="173.500" font-size="9.500" fill="#bfe2fb" {T}>Your rooms need</text><rect x="212" y="166" width="10" height="8" rx="4" fill="#fff"/><text x="227" y="173.500" font-size="9.500" fill="#bfe2fb" {T}>In the unit</text></svg>')

def checks(kicker, h2, lead, fit, zone, systems):
    rows = [
        (G_FIT, 'The rooms have to fit after code, not before.', 'Hallways, door clearances, accessibility and the way out all take floor area.',
         'We draw a test fit of your rooms on the real unit.', fit),
        (G_ZONE, 'The zoning has to allow what you want to open.', 'If the unit is zoned for another use, that usually means a development permit first.',
         'We confirm the permitted use with the city.', zone),
        (G_SYS, 'The plumbing, electrical and mechanical have to be enough.', 'The unit was serviced for the last tenant. An upgrade is a cost to see before the lease.',
         'We walk the unit and check what is there against what you need.', systems),
    ]
    li = ''.join(f'<li><div class="dd-g">{g}</div><div class="dd-q"><h3>{q}</h3><p>{b}</p></div><div class="dd-c"><span>What we check</span><p>{c}</p><p class="dd-x">{x}</p></div></li>' for g, q, b, c, x in rows)
    return (f'<section class="dd dd-checks" aria-labelledby="dd-c-h"><div class="wrap"><p class="dd-k">{kicker}</p><h2 id="dd-c-h">{h2}</h2>'
            f'<p class="dd-lead">{lead}</p><ol class="dd-rows">{li}</ol></div></section>')

def _ic(body): return f'<svg class="dd-ic" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="12" fill="#1A73BB"/>{body}</svg>'
IC = {
 'The contract': _ic('<rect x="13" y="9" width="22" height="30" rx="3" fill="#fff"/><rect x="17" y="15" width="14" height="2.500" rx="1" fill="#1A73BB"/><rect x="17" y="20.500" width="14" height="2.500" rx="1" fill="#7cc0f0"/><rect x="17" y="26" width="9" height="2.500" rx="1" fill="#7cc0f0"/><circle cx="29" cy="32" r="4.500" fill="#0C4379"/>'),
 'The team': _ic('<circle cx="16" cy="19" r="5" fill="#bfe2fb"/><circle cx="32" cy="19" r="5" fill="#bfe2fb"/><circle cx="24" cy="16" r="6" fill="#fff"/><rect x="8" y="27" width="32" height="12" rx="6" fill="#bfe2fb"/><rect x="14" y="25" width="20" height="14" rx="7" fill="#fff"/>'),
 'If you have drawings': _ic('<rect x="9" y="12" width="30" height="24" rx="3" fill="#fff"/><rect x="13" y="16" width="10" height="8" fill="#7cc0f0"/><rect x="25" y="16" width="10" height="16" fill="#1A73BB"/><rect x="13" y="26" width="10" height="6" fill="#bfe2fb"/>'),
 'Your bank': _ic('<path d="M24 9l15 8v3H9v-3z" fill="#fff"/><rect x="12" y="22" width="4" height="12" fill="#fff"/><rect x="22" y="22" width="4" height="12" fill="#fff"/><rect x="32" y="22" width="4" height="12" fill="#fff"/><rect x="9" y="35" width="30" height="4" rx="1" fill="#bfe2fb"/>'),
 'On site': _ic('<path d="M10 30a14 14 0 0 1 28 0z" fill="#fff"/><rect x="7" y="30" width="34" height="5" rx="2.500" fill="#bfe2fb"/><rect x="21.500" y="13" width="5" height="12" rx="2" fill="#7cc0f0"/>'),
 'Millwork': _ic('<rect x="9" y="13" width="30" height="5" rx="1.500" fill="#fff"/><rect x="11" y="20" width="12" height="18" rx="2" fill="#bfe2fb"/><rect x="25" y="20" width="12" height="18" rx="2" fill="#bfe2fb"/><rect x="19" y="27" width="2" height="5" rx="1" fill="#1A73BB"/><rect x="27" y="27" width="2" height="5" rx="1" fill="#1A73BB"/>'),
 'The pieces': _ic('<rect x="8" y="24" width="32" height="14" rx="2" fill="#fff"/><rect x="8" y="19" width="32" height="4" rx="1.500" fill="#bfe2fb"/><rect x="14" y="10" width="20" height="7" rx="2" fill="#7cc0f0"/><rect x="12" y="29" width="10" height="2.500" rx="1" fill="#1A73BB"/><rect x="26" y="29" width="10" height="2.500" rx="1" fill="#1A73BB"/>'),
}
ROLES = ['Medical architects', 'Interior designers', 'Engineers', 'Project managers', 'Site supervisors', 'Project coordinators']
STEPS = ['First sketch', 'Fixed price', 'Permits', 'Build', 'Inspections', 'First patient']

def how(h2, lead, final, extra=None):
    rows = [
        ('The contract', 'CCDC 2, fixed price. Every change is written down and agreed before it is built.'),
        ('The team', '<span class="dd-roles">' + ''.join(f'<i>{r}</i>' for r in ROLES) + '</span>'),
        ('If you have drawings', 'We start where you are: review them against the unit, then price and build.'),
        ('Your bank', 'We prepare the preliminary budget proposal a lender asks for.'),
        ('On site', f'Every trade and every city inspection, through to {final}.'),
        ('Millwork', 'Drawn by the design team and installed by the build crew, inside the same contract.'),
    ]
    if extra: rows = [extra] + rows
    wide = ('The team', 'On site') if extra else ('The contract', 'The team')
    dl = ''.join(f'<div{" class=dd-wide" if a in wide else ""}>{IC[a]}<dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows)
    steps = '<ol class="dd-steps" aria-label="From first sketch to first patient">' + ''.join(f'<li>{x}</li>' for x in STEPS) + '</ol>'
    return (f'<section class="dd dd-how" aria-labelledby="dd-h-h"><div class="wrap"><div class="dd-howhead"><p class="dd-k">How we work</p><h2 id="dd-h-h">{h2}</h2>'
            f'<p class="dd-lead">{lead}</p><p class="dd-two"><span><b>What decides cost</b>Your unit and your vision.</span><span><b>What decides time</b>Size, permits and design.</span></p></div><div class="dd-right">{steps}<dl class="dd-dl">{dl}</dl></div></div></section>')

LEAD = 'These are the three places a clinic build goes wrong, in the order we see them. We check all three on your unit before you sign.'
K = 'Before you sign the lease'
COL = 'final occupancy and College approval'
P = {
 'medical-clinic': ('<section class="proof', checks(K, 'You found a unit. Three things decide if it works.', LEAD,
    'Exam rooms, an accessible washroom and a reception with room to turn a wheelchair.', 'That a Medical clinic is a permitted use in that unit.', 'Sinks where the rooms need them, power for the equipment, and mechanical for closed exam rooms.')
    + how('One team. One fixed price.', 'Design and construction sit in one group, so the price is checked against real building costs while the clinic is still on paper.', COL)),
 'dental-clinic': ('<section class="proof', checks(K, 'You found a unit. Three things decide if it works.', LEAD,
    'Operatories, a sterilization room that runs one way, and X-ray.', 'That a Dental office is a permitted use in that unit.', 'Water, air, vacuum and a drain at every chair, and power for the sterilizers.')
    + how('One team. One fixed price.', 'Design and construction sit in one group, so the price is checked against real building costs while the office is still on paper.', COL)),
 'optometry-clinic': ('<section class="proof', checks(K, 'You found a unit. Three things decide if it works.', LEAD,
    'Exam lanes, a pre-test room and an optical floor with room for the frame displays.', 'That an Optometry clinic with an optical floor is a permitted use in that unit.', 'Power and data for the exam equipment, and lighting for the frame walls.')
    + how('One team. One fixed price.', 'Design and construction sit in one group, so the price is checked against real building costs while the clinic is still on paper.', COL)),
 'pharmacy-clinic': ('<section class="proof', checks(K, 'You found a unit. Three things decide if it works.', LEAD,
    'The dispensary, a counselling room and clear aisles to the counter.', 'That a Pharmacy is a permitted use in that unit, and a clinic beside it if you plan one.', 'Hot and cold water at the dispensary sink, and power for the fridges.')
    + how('One team. One fixed price.', 'Design and construction sit in one group, so the price is checked against real building costs while the Pharmacy is still on paper.', COL)),
 'veterinary-clinic-construction': ('<section class="proof', checks(K, 'You found a unit. Three things decide if it works.', LEAD,
    'Exam rooms, treatment, surgery and kennels.', 'That a Veterinary clinic is a permitted use in that unit.', 'Drains and wash-down plumbing, and mechanical that keeps the kennel air out of the waiting room.')
    + how('One team. One fixed price.', 'Design and construction sit in one group, so the price is checked against real building costs while the hospital is still on paper.', 'final occupancy and the last approvals')),
 'telehealth-equipment-integration': ('<section class="cf ', checks(K, 'A video clinic still has to pass as a clinic.', 'The same three checks decide a telehealth clinic as any other. We run all three on your unit before you sign.',
    'Consult rooms, with an exam room close by.', 'That a Medical clinic is a permitted use in that unit.', 'A wired network point at every desk, and mechanical quiet enough for a call.')
    + how('One team. One fixed price.', 'The rooms, the equipment and the wiring behind them are designed and built by one group.', COL)),
 'pharmacy-clean-rooms': ('<section class="cf ', checks(K, 'A Clean Room asks more of a unit than a clinic does.', 'These are the three places a lab build goes wrong, in the order we see them. We check all three on your unit before you sign.',
    'Clean Rooms, anterooms and a garbing room, plus the space around them for ducts and service.', 'That the use is permitted in that unit, and what the College needs to approve the layout.', 'Exhaust to the roof, fresh air, and the power to run hoods all day.')
    + how('One team. One fixed price.', 'The rooms, the mechanical and the certification path are planned by one group, so the pieces fit before anything is ordered.', 'final occupancy, certification and the College’s inspection')),
 'millwork': ('<section class="cf ', how('Millwork is part of the build, not a separate order.', 'The desk you approve in the drawings is the desk that gets installed, because the same group draws it, prices it and fits it.', 'final occupancy',
    extra=('The pieces', 'Reception desks, instrument cabinets and pre-built displays for Optometry and Dental, in medical-grade, non-porous materials.'))),
 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab': ('<section class="cf ', how('How this lab is contracted.', 'The pod comes from the factory. Everything it stands on, plugs into and is approved under comes from us, on one contract.', 'final occupancy, certification and the College’s inspection')),
}
def run(only=None):
    for page, (anchor, html) in P.items():
        if only and page != only: continue
        p = page + '/index.html'; h = open(p, encoding='utf-8').read()
        h = re.sub(r'<!--dd-start-->.*?<!--dd-end-->', '', h, flags=re.S)
        if page == 'millwork': html = re.sub(r'<div><svg class="dd-ic"(?:(?!</svg>).)*</svg><dt>Millwork</dt><dd>[^<]*</dd></div>', '', html)
        i = h.find(anchor)
        if i < 0: print('NO ANCHOR', page); continue
        h = h[:i] + '<!--dd-start-->' + html + '<!--dd-end-->' + h[i:]
        h = re.sub(r'<link rel="stylesheet" href="/medico-website/dal-depth\.css\?v=\d+">', '', h)
        h = h.replace('</head>', CSS + '</head>', 1)
        open(p, 'w', encoding='utf-8').write(h); print('ok', page)
if __name__ == '__main__': run(sys.argv[1] if len(sys.argv) > 1 else None)
