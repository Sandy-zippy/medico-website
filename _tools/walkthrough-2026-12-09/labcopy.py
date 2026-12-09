"""Compounding Lab page copy fixes (Sandy 9 Dec 9 PM IST): talk about the lab, not 'the next Pharmacy',
plain strata wording, accurate room count. Idempotent exact replacements."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(ROOT, 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html')

REPL = [
    ('Seven compounding rooms in one factory-built pod. We are building the lab around it.',
     'Two sterile Clean Rooms, two non-sterile compounding rooms and their anterooms, all in one factory-built pod. We are building the lab around it.'),
    ('Three things we would tell the next Pharmacy.', 'Three things to know before you build a Compounding Lab.'),
    ('Wall panels take 2 to 3 percent of each room. Size hoods for that.',
     'Pod wall panels take 2 to 3 percent off each room. Fit the hoods and benches to the finished room, not the first outline.'),
    ('Leave time for strata review.', 'Leave time for the strata to approve your drawings.'),
    ('In a business park, the strata approves plans before anyone bids.',
     'If your unit is in a strata-titled business park, the strata council has to approve the drawings too. On this lab that review came after the permit and before we could tender the work.'),
    ('Roof openings, ducts and permits are extra. Compare full installed cost.',
     'A pod price covers the rooms. Roof openings, ducts, power and permits are extra, so compare the full installed cost.'),
]


def run():
    s = open(F).read()
    for a, b in REPL:
        if a in s:
            s = s.replace(a, b)
    # garbing room: the pressure plan gives its pressure, not an ISO class
    s = s.replace('<small>Shared entry</small></span><span class="lx-iso">ISO 7</span>', '<small>Shared entry</small></span><span class="lx-iso">Gowning</span>')
    open(F, 'w').write(s)


if __name__ == '__main__':
    run()
