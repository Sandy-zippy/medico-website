"""Clinic-type pages: 'built to the rules' block (Sandy 9 Dec 18:02Z 'fix all of this properly').
Sources read 9 Dec: PHO IPAC dental reprocessing checklist (3.1-3.5), Health Canada Safety Code 30 (overview, A.1.1.1),
CPSBC NHMSFAP Levels of Accreditation + Non-hospital pre-construction, CVBC Schedule D (Std 3, 9(g)(ii), 41(b)(iv), 49)
+ CVBC new facility accreditation page, PODSA Bylaws s.25. Optometry: no regulator room rules exist; room list only.
Idempotent: <!--sr-start-->..<!--sr-end--> before the testimonials section. Reuses substance.py CSS (zs-sb)."""
import re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SBCSS = open(os.path.join(os.path.dirname(__file__), 'substance.py')).read()
CSS = re.search(r"CSS = \((.*?)\n '</style>'\)", SBCSS, re.S)
CSS = eval('(' + CSS.group(1) + "\n '</style>')")

def block(k, h, lead, tiles, note, src):
    t = ''.join('<li><b>%02d</b><h3>%s</h3><p>%s</p></li>' % (i + 1, a, b) for i, (a, b) in enumerate(tiles))
    s = ''.join('<a href="%s" rel="noopener">%s</a>' % x if isinstance(x, tuple) else x for x in src)
    return ('<section class="sb mist" aria-labelledby="sr-h"><div class="wrap">'
            '<p class="sb-k">%s</p><h2 id="sr-h">%s</h2><p class="sb-lead">%s</p><ul class="sb-grid">%s</ul>'
            '%s%s</div></section>') % (k, h, lead, t,
            ('<p class="sb-note">%s</p>' % note) if note else '',
            ('<p class="sb-src">Sources: %s</p>' % ' · '.join('<a href="%s" rel="noopener">%s</a>' % x for x in src)) if src else '')

PHO = ('https://www.publichealthontario.ca/-/media/documents/checklist-ipac-dental-reprocessing.pdf?la=en', 'Public Health Ontario, IPAC checklist for Dental reprocessing')
SC30 = ('https://www.canada.ca/en/health-canada/services/environmental-workplace-health/reports-publications/radiation/radiation-protection-dentistry-recommended-safety-procedures-use-dental-equipment-safety-code-30.html', 'Health Canada, Safety Code 30')
LVL = ('https://www.cpsbc.ca/files/pdf/NHMSFAP-P-Levels-of-Accreditation.pdf', 'CPSBC, Levels of accreditation')
PRE = ('https://www.cpsbc.ca/files/pdf/NH-New-Facility-Pre-construction.pdf', 'CPSBC, Non-hospital facility pre-construction')
CVD = ('https://cvbc.ca/wp-content/uploads/2020/03/Schedule-D-Accreditation-Standards.pdf', 'CVBC, Schedule D accreditation standards')
CVN = ('https://cvbc.ca/practice-facilities-homepage/new-facility-accreditation-process/', 'CVBC, New facility accreditation')
POD = ('https://library.bcpharmacists.org/6_Resources/6-1_Provincial_Legislation/5082-PODSA_Bylaws.pdf', 'College of Pharmacists of BC, PODSA Bylaws s.25')

PAGES = {
 'dental-clinic': block('Built to the rules', 'What a Dental office is checked against.',
  'Sterilization and X-ray decide more of a Dental floor plan than the chairs do. We plan both before the first wall.',
  [('Sterilization in four zones', 'Cleaning, packaging, sterilizing and storage each get their own area in the reprocessing room.'),
   ('One way, dirty to clean', 'Instruments move in one direction through the room, so used and clean never cross.'),
   ('A sink built for instruments', 'Big and deep enough to clean instruments, apart from the sinks where staff wash hands.'),
   ('Hand sinks at the doors', 'CSA Z314 recommends a hand sink at the way in and the way out of the dirty side.'),
   ('Counters that clean flat', 'Seamless, non-porous, cut-resistant work surfaces. No joints for anything to sit in.'),
   ('X-ray planned before walls', 'Health Canada’s Safety Code 30 covers room design and shielding, and applies when an office is built or changed. The exposure switch sits on a wall out of the beam.')],
  'Public Health Ontario’s checklist is the clearest public version of these reprocessing rules. It is built on CSA Z314, the Canadian standard for reprocessing medical devices.',
  [PHO, SC30]),
 'medical-clinic': block('Built to the rules', 'Planning procedures? The College comes first.',
  'A clinic that does procedures under sedation or anaesthesia in BC is accredited by the College of Physicians and Surgeons. That shapes the build long before opening day.',
  [('Accredited before the first procedure', 'A facility in the College’s non-hospital program must be accredited before it can provide Medical, surgical, Dental or anaesthesia procedures.'),
   ('The sedation sets the level', '<em>Class 1</em>: general anaesthesia or deep sedation. <em>Class 2</em>: minimal or moderate sedation. <em>Class 3</em>: local anaesthesia.'),
   ('A physician leads it', 'At least one College registrant has to lead the project.'),
   ('A full design team', 'Architect, Mechanical and electrical engineers, an infection control advisor, and a medical director licensed with the College.'),
   ('CSA standards from day one', 'The team works to CSA Z8000 and the CSA standards for Mechanical and electrical systems.'),
   ('The site is checked first', 'Before you commit, the team confirms the space can fit the build-out and meet those standards.')],
  'If procedures are in your plan, tell us before you sign the lease. The room count, ceiling space and Mechanical system all change.',
  [LVL, PRE]),
 'veterinary-clinic-construction': block('Built to the rules', 'The College inspects before you open.',
  'In BC, a vet clinic can’t see a patient until the College of Veterinarians accredits the building. These are the rules the rooms are built to.',
  [('Accredited before opening', 'Practices must be accredited before they open to the public. An inspector visits in person or by live video.'),
   ('Approval to operate', 'No services until Provisional Approval to Operate is granted. Anything flagged has 30 days to be fixed.'),
   ('Private exam rooms', 'Exam and treatment areas must be built for client privacy and confidentiality.'),
   ('Isolation away from traffic', 'The isolation area should be contained in a separate, low-traffic part of the hospital.'),
   ('Kennel partitions', 'Runs need solid partitions at least <em>4 ft (1.22 m)</em> up from the floor.'),
   ('A sink in treatment', 'In a standalone clinic, the treatment area needs a drained sink with hot and cold running water.')],
  'We walk the plan against the College’s standards before construction, so the inspection is a formality, not a rebuild.',
  [CVD, CVN]),
 'pharmacy-clinic': block('Built to the rules', 'What BC requires of a dispensary.',
  'The College of Pharmacists sets the minimums in its bylaws. We draw the dispensary to them first and fit the store around it.',
  [('At least 160 sq ft', 'The dispensary itself, before the retail floor.'),
   ('30 sq ft of clear counter', 'Dispensing counter space, on top of the service counters.'),
   ('A double stainless sink', 'Stainless steel, with hot and cold running water.'),
   ('A refrigerator', 'Inside the dispensary, for medications that need it.'),
   ('A private consultation area', 'A private room, or a semiprivate area with suitable barriers, marked with a “Medication Information” sign.'),
   ('Products close to the pharmacist', 'Professional products kept within 25 feet of the dispensary.')],
  '', [POD]),
 'optometry-clinic': block('Room by room', 'Plan the lanes first. The rest fits around them.',
  'Eye clinics are a chain of rooms a patient moves through in order. This is how we lay them out.',
  [('Pretest', 'Room for the screening instruments, so the doctor’s time starts with results, not set-up.'),
   ('Exam lanes', 'The chart sits at a fixed testing distance. A short room folds it with a mirror, so the chair and chart go on the plan before the walls.'),
   ('Imaging', 'Retinal cameras and scanners need a dim, quiet spot, power and a data point of their own.'),
   ('Frame wall and dispensing', 'Lit frame displays, fitting tables and lockable storage under them. The part of the clinic that sells.'),
   ('Contact lens teaching', 'A sink and a mirror where patients learn to put lenses in and take them out.'),
   ('Edging lab', 'If you cut lenses in-house, the edger needs a bench, power and often water.')],
  'BC has no room-size rules for Optometry the way it does for pharmacies. The plan comes from how patients move, and from the eye clinics we’ve built.',
  []),
}

for page, b in PAGES.items():
    f = os.path.join(R, page, 'index.html')
    s = open(f).read()
    s = re.sub(r'<!--sr-start-->.*?<!--sr-end-->', '', s, flags=re.S)
    i = s.find('What clinic owners say.')
    j = s.rfind('<section', 0, i)
    s = s[:j] + '<!--sr-start-->' + b + '<!--sr-end-->' + s[j:]
    if 'zs-sb' not in s:
        s = s.replace('</head>', CSS + '</head>', 1)
    open(f, 'w').write(s)
    print(page, s.count('<!--sr-start-->'))

# Row photos: the row box is ~624x468 css px at desktop and photos are 3:2 with object-fit cover, so they paint ~702 px wide.
# sizes said 45vw (648 px), which made the browser treat the chosen file as 648 px and the page gate flag it as upscaled.
import glob
for f in [os.path.join(R, d, 'index.html') for d in ('dental-clinic', 'medical-clinic', 'optometry-clinic', 'pharmacy-clinic', 'veterinary-clinic-construction', 'pharmacy-clean-rooms', 'telehealth-equipment-integration')]:
    s = open(f).read()
    t = s.replace('sizes="(min-width: 900px) 45vw, 100vw"', 'sizes="(min-width: 900px) 720px, 100vw"')
    if t != s: open(f, 'w').write(t); print('sizes', f.split('/')[-2], s.count('45vw, 100vw'))
