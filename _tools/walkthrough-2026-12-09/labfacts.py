"""Labs copy fact fixes (Sandy 9 Dec: 'be sure all of this is right'). NAPRA Level A needs a set-apart
area, not a room; the pod at Coastal Care is Mecart's, Medico is the general contractor. Idempotent."""
import glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPL = [
    ('Rooms for NAPRA Level A, B and C work.', 'From a set-apart bench for Level A to a negative-pressure room for Level C.'),
    ('Dedicated rooms for NAPRA Level A, B and C non-sterile compounding, and full labs',
     'Areas and rooms for NAPRA Level A, B and C non-sterile compounding, from a set-apart bench to a negative-pressure Level C room, and full labs'),
    ('Compounding lab design for NAPRA Level A, B and C non-sterile rooms,', 'Compounding lab design for NAPRA Level A, B and C non-sterile compounding,'),
    ('Compounding Lab design for NAPRA Level A, B and C non-sterile rooms,', 'Compounding Lab design for NAPRA Level A, B and C non-sterile compounding,'),
    ('Coastal Care Pharmacy, Surrey. The Compounding Lab behind the glass, built by Medico.',
     'Coastal Care Compounding Lab, Surrey: the Clean Room behind the pod window. Medico is the general contractor.'),
]
for f in glob.glob(os.path.join(ROOT, 'pharmacy-clean-rooms/**/index.html'), recursive=True):
    s = open(f).read(); o = s
    for a, b in REPL:
        s = s.replace(a, b)
    if s != o:
        open(f, 'w').write(s); print('fixed', os.path.relpath(f, ROOT))
