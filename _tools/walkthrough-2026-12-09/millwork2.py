"""Millwork page (Sandy 9 Dec 9:27 PM IST: 'why is it copy heavy'): one short line per block, the FAQ
section removed, card captions cut to a few words. Idempotent."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(ROOT, 'millwork/index.html')
R = [
    ('Your front desk, your dispensary and your exam room cabinets get used hundreds of times a day and wiped down after every patient. We draw them with the rest of your clinic, so they fit the room, the workflow and the equipment, and the build team installs them.',
     'Used all day, wiped down after every patient. Drawn with your clinic, installed by our team.'),
    ('Porous surfaces hold moisture and bacteria and are hard to disinfect. In clinical areas we use medical-grade laminates and non-porous surfaces, and we keep exposed porous materials out of the rooms where cleaning matters most.',
     'Every surface your team touches wipes clean.'),
    ('Check-in counters with accessible heights and room for the screens.', 'Accessible check-in counters.'),
    ('Dispensing counters, drop-off and pick-up, and retail shelving.', 'Dispensing, drop-off and pick-up.'),
    ('Pre-built frame displays and lit frame walls for your dispensary.', 'Lit frame walls and displays.'),
    ('Dental and exam room cabinetry with instrument storage, sinks and power.', 'Instrument storage, sinks and power.'),
    ('Upper and lower cabinets, counters and sinks sized for each room.', 'Cabinets and sinks sized to the room.'),
    ('Nurse stations and sterilization counters with space for the equipment.', 'Nurse stations and sterilization.'),
    ('Kitchens, lockers and storage for the people who run the clinic.', 'Kitchens, lockers and storage.'),
    ('Front-of-store shelving that holds stock and keeps aisles clear.', 'Front-of-store shelving.'),
    ('Every piece is on the plans from the start, sized to the room and the equipment that goes in it.', 'On the plans from day one.'),
    ('Sinks, power and data are placed so plumbing, electrical and millwork meet exactly.', 'Sinks, power and data line up.'),
    ('The same team that builds your clinic installs it, so there is no gap between contractors.', 'Installed by the team that builds it.'),
]
s = open(F).read()
for a, b in R:
    s = s.replace(a, b)
s = s.replace('>Book a unit walk-through<', '>Check My Unit<')
# drop the FAQ band ("About millwork.")
s = re.sub(r'<section class="sv mist"[^>]*>(?:(?!</section>).)*?About millwork\.(?:(?!</section>).)*</section>', '', s, count=1, flags=re.S)
open(F, 'w').write(s)
