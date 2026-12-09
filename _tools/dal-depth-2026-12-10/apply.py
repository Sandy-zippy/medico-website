#!/usr/bin/env python3
"""Dal 5 Dec meeting depth on the sector/service pages (10 Dec).
Adds two sections from Dal's own words: the three checks before you sign a lease (his order: code/accessibility/egress
take floor area, zoning usually means a development permit, existing plumbing/electrical/mechanical may not be enough)
and how Medico works (CCDC 2 fixed price, one team, drawings you already have, bank budget proposal, every trade and
inspection, millwork in scope). Idempotent: re-run after any page rebuild. Run from the repo root."""
import re, sys
CSS = '<link rel="stylesheet" href="/medico-website/dal-depth.css?v=1">'

def checks(kicker, h2, lead, fit, zone, systems):
    rows = [
        ('The rooms have to fit after code, not before.',
         'Building code, accessibility and egress all take floor area: hallway widths, room sizes, door clearances and the way out. A room count worked out from square footage alone comes up short.',
         'We draw a test fit of your rooms on the real unit.', fit),
        ('The zoning has to allow what you want to open.',
         'A unit can be zoned for another use. Changing that usually means a development permit, which is its own process with its own timeline.',
         'We confirm the permitted use with the city.', zone),
        ('The plumbing, electrical and mechanical have to be enough.',
         'An existing unit was serviced for the last tenant. If the systems cannot carry your rooms, the upgrade is a cost you want to see before the lease, not after.',
         'We walk the unit and check what is there against what you need.', systems),
    ]
    li = ''.join(f'<li><div class="dd-q"><h3>{q}</h3><p>{b}</p></div><div class="dd-c"><span>What we check</span><p>{c}</p><p class="dd-x">{x}</p></div></li>' for q, b, c, x in rows)
    return (f'<section class="dd dd-checks" aria-labelledby="dd-c-h"><div class="wrap"><p class="dd-k">{kicker}</p><h2 id="dd-c-h">{h2}</h2>'
            f'<p class="dd-lead">{lead}</p><ol class="dd-rows">{li}</ol></div></section>')

def how(h2, lead, final, extra=None):
    rows = [
        ('The contract', 'A standard CCDC 2 fixed price contract. Every change is written down and agreed before it is built, so there are no surprise costs.'),
        ('The team', 'Medical architects, interior designers, engineers, project managers, site supervisors and project coordinators, in one group.'),
        ('If you have drawings', 'We start where you are. We review them against the unit, then price and build from them.'),
        ('Your bank', 'We prepare the preliminary budget proposal a lender asks for.'),
        ('On site', f'We hire and manage every trade, and book and attend every city inspection, through to {final}.'),
        ('Millwork', 'Drawn by the design team and installed by the build crew, inside the same contract.'),
    ]
    if extra: rows = [extra] + rows
    dl = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows)
    return (f'<section class="dd dd-how" aria-labelledby="dd-h-h"><div class="wrap"><div class="dd-howhead"><p class="dd-k">How we work</p><h2 id="dd-h-h">{h2}</h2>'
            f'<p class="dd-lead">{lead}</p><p class="dd-two"><span><b>What decides cost</b>Your unit and your vision.</span><span><b>What decides time</b>Size, permits and design.</span></p></div><dl class="dd-dl">{dl}</dl></div></section>')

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
    extra=('The pieces', 'Reception desks, instrument cabinets, and pre-built displays for Optometry and Dental, in medical-grade, non-porous materials.'))),
 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab': ('<section class="cf ', how('How this lab is contracted.', 'The pod comes from the factory. Everything it stands on, plugs into and is approved under comes from us, on one contract.', 'final occupancy, certification and the College’s inspection')),
}
def run(only=None):
    for page, (anchor, html) in P.items():
        if only and page != only: continue
        p = page + '/index.html'; h = open(p, encoding='utf-8').read()
        h = re.sub(r'<!--dd-start-->.*?<!--dd-end-->', '', h, flags=re.S)
        if page == 'millwork': html = html.replace('<div><dt>Millwork</dt><dd>Drawn by the design team and installed by the build crew, inside the same contract.</dd></div>', '')
        i = h.find(anchor)
        if i < 0: print('NO ANCHOR', page); continue
        h = h[:i] + '<!--dd-start-->' + html + '<!--dd-end-->' + h[i:]
        if 'dal-depth.css' not in h: h = h.replace('</head>', CSS + '</head>', 1)
        open(p, 'w', encoding='utf-8').write(h); print('ok', page)
if __name__ == '__main__': run(sys.argv[1] if len(sys.argv) > 1 else None)
