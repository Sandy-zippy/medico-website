"""Sector and service pages finished in the CSA Z8000 pattern (Sandy 9 Dec 6:20 AM IST: "finish those pages also in as much
detail as we have finished the previous 3 pages"). See lib.py for the pattern; clips are cut by cut.py from clips.py.

Per page: the template banner (sx-hero) becomes a real-footage banner, and the one-line "What we build" band (sx-do)
becomes articles whose rows each play their own real clip. The project sheets, the to-scale wall, the testimonials, the
process and the form stay as they are (Sandy's own design). Copy: few words, only what the projects and footage show.
Run after construction, z8000, millwork-off; before clips-play. Idempotent.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(os.path.join(HERE, '..', '..'))
from lib import B, hero, scope, install, section_swap
import ast
_MOB = ast.parse(open('_tools/mobile-2026-12-07/apply.py', encoding='utf-8').read())
SXJS = next(ast.literal_eval(n.value) for n in _MOB.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SXJS')

RV = 'Real Medico footage: '

PAGES = {
 'medical-clinic': dict(
    crumb='Medical Clinics', kick='Medical clinics', h1='Medical clinic construction and design',
    lede='Reception, exam rooms and the Pharmacy next door, designed and built by one team. 21 Medical clinics across BC.',
    hero=('med-hero', RV + 'reception and the waiting area at iCollab Healthcare, an exam room and an office at Axis Primary Care'),
    wall=['img/2026/11/freya/freya-medical-surrey-2', 'img/2024/08/Harvard-Place-Medical-Clinic-06', 'img/2023/05/pulse-medical-05',
          'img/2026/11/vida/vida-medical-clinic-vancouver-corridor', 'img/2026/02/Dr-Tony-Lin-03', 'img/2022/10/restore-sports-medicine-clinic_06',
          'img/2022/11/CPRI-05', 'img/2026/02/Cornerstone-Pediatric-03', 'img/2023/01/Divine-Pharmacy-Medical-Clinic-06',
          'img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-04', 'img/2025/06/iCollab-Healthcare-12', 'img/2026/11/freya/freya-medical-surrey-9',
          'img/2024/08/Harvard-Place-Medical-Clinic-04', 'img/2023/05/pulse-medical-08', 'img/2026/11/vida/vida-medical-clinic-vancouver-2'],
    h2='What a Medical clinic needs', sub='Open any line for the detail.',
    arts=[
     ('Patients arrive', 'A front desk that sees the whole room.', [
       ('Reception', 'Sized for your check-in team.',
        'A reception desk with room for your front-desk team, built in durable millwork, with a clear line to the entrance and the waiting room.',
        'med-recep', RV + 'reception desks at Pulse Medical Clinic and Babylon by TELUS Health'),
       ('Waiting room', 'Every chair in view of the desk.',
        'Seating laid out so the front desk sees every chair, with room to pass for wheelchairs and strollers.',
        'med-wait', RV + 'waiting rooms at Pulse Medical Clinic and Axis Primary Care')]),
     ('Care rooms', 'Where patients spend their visit.', [
       ('Exam rooms', 'Built around the exam table.',
        'Exam rooms sized for the table, the physician and a companion, with casework, a hand-hygiene sink and wall-mounted diagnostics where you want them.',
        'med-exam', RV + 'exam rooms at Pulse Medical Clinic and Babylon by TELUS Health'),
       ('Private rooms', 'What is said stays in the room.',
        'Walls built for speech privacy, doors that close and frosted glass that lets light in and keeps eyes out.',
        'med-priv', RV + 'frosted glass doors at iCollab Healthcare')]),
     ('Behind the rooms', 'Flow, your team and the Pharmacy next door.', [
       ('Corridors', 'Patients find their own way.',
        'Clear corridors from the waiting room to the exam rooms, so patients and staff are not crossing at the front desk.',
        'med-flow', RV + 'the corridor to the exam rooms at Babylon by TELUS Health'),
       ('Staff room', 'A place for your team.',
        'A staff kitchen and storage away from patients, so your team has somewhere to take a break.',
        'med-staff', RV + 'the staff kitchen at iCollab Healthcare'),
       ('Medical clinic and Pharmacy', 'Planned side by side.',
        'Goshen in Port Moody, iHealth in Chilliwack and Divine in Burnaby share a unit with their Pharmacy. We plan both together: the counter, the dispensary and the flow between them.',
        'med-pharm', RV + 'the Pharmacy at Pulse Medical Clinic and the dispensary at Humble Pharmacy')]),
    ]),

 'dental-clinic': dict(
    crumb='Dental Clinics', kick='Dental clinics', h1='Dental clinic construction and design',
    lede='Operatories, sterilization and the front desk, designed and built by one team. 3 Dental clinics in BC and Alberta.',
    hero=('den-hero', 'Real Medico photos: reception and an operatory at Smile Plus Dentistry, an operatory at Chilliwack Dental'),
    wall=['img/2021/09/sd_4', 'img/2021/09/4', 'img/2021/09/3', 'img/2021/09/sd_10', 'img/2021/09/Summit-Dental',
          'img/2021/09/West-Air-Dental', 'img/2021/09/sd_3', 'img/2026/02/WhatsApp-Image-2026-03-01-at-01.06.20', 'img/2021/09/sd_11',
          'img/2021/09/sd_7', 'img/2026/02/WhatsApp-Image-2026-03-01-at-01.06.21', 'img/2021/09/sd_13', 'img/2021/09/1',
          'img/2021/09/sd_6', 'img/2026/02/WhatsApp-Image-2026-03-01-at-01.06.21-1'],
    h2='What a Dental clinic needs', sub='Open any line for the detail.',
    arts=[
     ('Patients arrive', 'Calm from the front door.', [
       ('Reception', 'Check-in and checkout at one desk.',
        'A reception desk with room for your front-desk team, built in durable millwork, in view of the door and the waiting room.',
        'den-recep', 'Real Medico photo: the reception desk at Chilliwack Dental'),
       ('Waiting room', 'Seats your desk can see.',
        'Seating laid out in view of the front desk, with room to pass for wheelchairs and strollers.',
        'den-wait', 'Real Medico photo: the waiting room at Chilliwack Dental'),
       ('Entrance', 'Your name on the glass.',
        'Frosted glass with your logo, so the waiting room stays private from the corridor and the street.',
        'den-entry', 'Real Medico photo: the frosted glass entrance at West Airdrie Dental')]),
     ('Operatories', 'Built around the chair.', [
       ('Operatory layout', 'Pick your chairs, then plan the rooms.',
        'Each operatory is laid out around the chair and delivery unit you choose, with casework, a sink and a monitor where the dentist and assistant need them.',
        'den-op', 'Real Medico photo: an operatory at Chilliwack Dental'),
       ('Chair services', 'Water, air and vacuum to every chair.',
        'We route water, air, vacuum and power to every operatory, planned before the walls go up.',
        'den-chair', 'Real Medico photo: an operatory at Smile Plus Dentistry'),
       ('Offices', 'Space for the work behind the chair.',
        'Offices and desks for treatment planning and paperwork, away from the patient areas.',
        'den-office', 'Real Medico photo: the office at West Airdrie Dental')]),
     ('Behind the chairs', 'Sterilization, flow and your team.', [
       ('Sterilization', 'One clear path for instruments.',
        'A sterilization room with counters, sinks and storage laid out so instruments move one way, from dirty to clean.',
        'den-steri', 'Real Medico photo: the sterilization room at Chilliwack Dental'),
       ('Corridors', 'Short walks between rooms.',
        'A corridor that links the operatories, sterilization and the front desk, so the team is never far from the next patient.',
        'den-hall', 'Real Medico photo: the corridor to the operatories at Chilliwack Dental'),
       ('Staff room', 'A place for your team.',
        'A staff kitchen with storage, away from patients, so your team has somewhere to take a break.',
        'den-staff', 'Real Medico photo: the staff room at Chilliwack Dental')]),
    ]),
 'optometry-clinic': dict(
    crumb='Optometry Clinics', kick='Optometry clinics', h1='Optometry clinic construction and design',
    lede='Exam lanes, the optical floor and frame walls, designed and built by one team. 16 Optometry clinics across BC.',
    hero=('opt-hero', RV + 'the optical floor at Mt Pleasant Optometry, reception at Origin Optometry, an exam lane at Surrey Ophthalmic Surgeons'),
    wall=['img/2023/02/ClearLight-Eyecare-13', 'img/2021/09/Delta-Eye-Clinic_03', 'img/2023/11/Integra-Eyecare-Centre-02',
          'img/2022/08/mishe-optometry-02', 'img/2024/03/Mt-Pleasant-Optometry-14-1', 'img/2022/11/Opto-mization-0008',
          'img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-02', 'img/2024/04/White-Rock-Optometry-13', 'img/2021/09/Sigma-Eyecare_05-1',
          'img/2023/02/ClearLight-Eyecare-12', 'img/2023/11/Integra-Eyecare-Centre-10', 'img/2024/03/Mt-Pleasant-Optometry-01',
          'img/2022/11/Opto-mization-0103', 'img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-06', 'img/2024/04/White-Rock-Optometry-03'],
    h2='What an Optometry clinic needs', sub='Open any line for the detail.',
    arts=[
     ('Patients arrive', 'A shop front and a clinic in one.', [
       ('Entrance', 'Seen from the street.',
        'A storefront with your name on it and frames in view through the glass.',
        'opt-entry', RV + 'the entrance at Origin Optometry'),
       ('Reception', 'One desk for exams and eyewear.',
        'A reception desk where patients check in for exams and pick up their glasses, in view of the door.',
        'opt-recep', RV + 'reception at Mt Pleasant Optometry and the front desk at Surrey Ophthalmic Surgeons'),
       ('Optical floor', 'Room to sit and try frames.',
        'Fitting tables and seating on the optical floor, near the frames and the window light.',
        'opt-floor', RV + 'fitting tables on the optical floor at Origin Optometry')]),
     ('Frames on show', 'Millwork that sells eyewear.', [
       ('Frame walls', 'Every frame lit and in reach.',
        'Lit frame walls in built-in millwork, so patients can see and reach every frame.',
        'opt-frames', RV + 'the frame wall at Origin Optometry'),
       ('Display shelving', 'Open shelves for featured frames.',
        'Open shelving for featured brands, set between the frame walls.',
        'opt-store', RV + 'display shelving at Origin Optometry'),
       ('Display cases', 'Glass cases with storage below.',
        'Glass-topped display cases with drawers underneath for stock.',
        'opt-cases', RV + 'glass display cases at Opto-mization')]),
     ('Eye exams', 'Rooms built around the equipment.', [
       ('Exam lanes', 'Laid out around your chair and stand.',
        'Each exam lane is laid out around the chair, stand and instruments you choose, with power and data where they go.',
        'opt-lane', RV + 'an exam lane at Origin Optometry'),
       ('Exam and consult rooms', 'Space for testing and talking.',
        'Rooms for testing equipment and for consults, with desks and monitors where the doctor needs them.',
        'opt-pretest', RV + 'an exam room at Mt Pleasant Optometry and a consult room at Surrey Ophthalmic Surgeons')]),
    ]),
 'pharmacy-clinic': dict(
    crumb='Pharmacies', kick='Pharmacies', h1='Pharmacy construction and design',
    lede='The dispensary, the retail floor and the counter between them, designed and built by one team. 9 Pharmacies across BC.',
    hero=('phm-hero', 'Real Medico footage and photo: the shop floor and dispensary counters at Humble Compounding Pharmacy, retail aisles at Meadowcure Pharmacy + Coffee'),
    wall=['img/2026/02/Meadowcure-3-1', 'img/2021/08/babylon_pure_22', 'img/2021/09/Coastal_care_pharmacy_01-1',
          'img/2023/01/Divine-Pharmacy-Medical-Clinic-03', 'img/2026/11/goshen/goshen-port-moody-04083', 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-03',
          'img/2023/05/pulse-medical-07', 'img/2026/02/Meadowcure-7-1', 'img/2021/08/babylon_pure_25',
          'img/2021/09/Coastal_care_pharmacy_10-1', 'img/2021/08/babylon_pure_30', 'img/2026/02/Meadowcure-5-1',
          'img/2023/01/Divine-Pharmacy-Medical-Clinic-02', 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-06', 'img/2026/11/goshen/goshen-port-moody-04149'],
    h2='What a Pharmacy needs', sub='Open any line for the detail.',
    arts=[
     ('Patients arrive', 'Clear from the door.', [
       ('Shop floor', 'The counter in view from the door.',
        'An open floor with the Pharmacy counter in view from the entrance, so patients know where to go.',
        'phm-floor', RV + 'the shop floor at Humble Compounding Pharmacy'),
       ('Seating', 'Somewhere to sit while they wait.',
        'Seats near the counter for patients waiting on a prescription.',
        'phm-seat', 'Real Medico photo: seating at Meadowcure Pharmacy + Coffee'),
       ('Coffee bar', 'A Pharmacy with a café inside.',
        'At Meadowcure we built a coffee bar into the Pharmacy, with its own counter and display case.',
        'phm-coffee', RV + 'the coffee bar at Meadowcure Pharmacy + Coffee')]),
     ('The dispensary', 'Built around your workflow.', [
       ('Prescription drop-off', 'One clear place to start.',
        'A marked drop-off point, so patients hand over prescriptions in one place.',
        'phm-drop', RV + 'the prescription drop-off at Humble Compounding Pharmacy'),
       ('Dispensary', 'Room to fill and check.',
        'Counters, shelving and workstations behind the counter, laid out for filling and checking prescriptions.',
        'phm-disp', 'Real Medico photo: the dispensary at Goshen Pharmacy & Medical Clinic'),
       ('Dispensary millwork', 'Shelving built to fit.',
        'Built-in shelving, drawers and counters made for the dispensary.',
        'phm-mill', 'Real Medico photo: dispensary millwork at iHealth Pharmacy & Clinic, Chilliwack')]),
     ('Retail and the clinic', 'More than a counter.', [
       ('Retail aisles', 'Shelving patients can shop.',
        'Retail aisles set out in view of the counter.',
        'phm-retail', 'Real Medico photo: retail aisles at Coastal Care Pharmacy'),
       ('Pharmacy and clinic', 'Two businesses, one build.',
        'A Pharmacy beside a Medical clinic, designed and built together.',
        'phm-clinic', 'Real Medico photo: the Pharmacy counter at Divine Pharmacy and Medical Clinic, Burnaby')]),
    ]),
 'veterinary-clinic-construction': dict(
    crumb='Veterinary Clinics', kick='Veterinary clinics', h1='Veterinary clinic construction and design',
    lede='Exam rooms, treatment, surgery and kennels, designed and built by one team. 5 Veterinary clinics in BC.',
    hero=('vet-hero', 'Real Medico footage and photo: reception at Coquitlam Animal Hospital and Woodland Veterinary Clinic, surgery at Paws on Fraser Veterinary Hospital'),
    wall=['img/2026/05/Woodland-veterinary-03', 'img/2026/05/Woodland-veterinary-21', 'img/2023/08/paws-on-fraser-04',
          'img/2024/10/coquitlam-animal-hospital-04', 'img/2023/02/Marine-and-Fraser-Veterinary-Clinic-02', 'img/2026/05/Woodland-veterinary-06',
          'img/2024/10/coquitlam-animal-hospital-23', 'img/2023/08/paws-on-fraser-21', 'img/2024/10/coquitlam-animal-hospital-05',
          'img/2023/02/Marine-and-Fraser-Veterinary-Clinic-14', 'img/2026/05/Woodland-veterinary-09', 'img/2023/02/Marine-and-Fraser-Veterinary-Clinic-01',
          'img/2023/08/paws-on-fraser-24', 'img/2023/02/Marine-and-Fraser-Veterinary-Clinic-20', 'img/2026/05/Woodland-veterinary-19'],
    h2='What a Veterinary clinic needs', sub='Open any line for the detail.',
    arts=[
     ('Pets and owners arrive', 'A calm first stop.', [
       ('Reception', 'Your name behind the desk.',
        'A reception desk in view of the door, with your logo on the wall behind it.',
        'vet-recep', RV + 'reception at Paws on Fraser Veterinary Hospital'),
       ('Front desk', 'Room for the team at the counter.',
        'Workstations behind the counter for check-in, checkout and calls.',
        'vet-front', RV + 'the front desk at Coquitlam Animal Hospital'),
       ('Waiting area', 'Seats by the window.',
        'Built-in bench seating for owners and their pets while they wait.',
        'vet-wait', 'Real Medico photo: the waiting area at Woodland Veterinary Clinic')]),
     ('Exams and treatment', 'Built for the work on the table.', [
       ('Exam rooms', 'A table, a sink and storage.',
        'Exam rooms with a wall-mounted exam table, cabinets and a sink.',
        'vet-exam', RV + 'an exam room at Paws on Fraser Veterinary Hospital'),
       ('Treatment area', 'Tables, sinks and supplies in reach.',
        'A treatment area with tables, counters and cabinets along the wall.',
        'vet-treat', 'Real Medico photo: the treatment area at Woodland Veterinary Clinic'),
       ('Lab and treatment', 'Lab equipment beside the cages.',
        'Counter space for lab equipment and computers, next to the recovery cages.',
        'vet-lab', RV + 'the lab and treatment area at Paws on Fraser Veterinary Hospital')]),
     ('Surgery and kennels', 'The rooms behind the scenes.', [
       ('Surgery', 'A room for the operating table.',
        'A surgery room with the operating table, surgical light and equipment where your team needs them.',
        'vet-surg', 'Real Medico photo: the surgery room at Coquitlam Animal Hospital'),
       ('Kennels', 'Built-in housing for animals.',
        'Kennels for animals staying in, in their own room.',
        'vet-kennel', 'Real Medico photo: kennels at Coquitlam Animal Hospital')]),
    ]),
 'maintenance': dict(
    crumb='Clinic Maintenance', kick='Clinic maintenance', h1='Clinic maintenance and expansions',
    lede='Repairs, refreshes and the next phase, by the team that built your clinic. Origin Optometry called us back after ten years.',
    hero=('mnt-hero', RV + 'phase two of Origin Optometry in Nanaimo, framing and rough-in next door to the reception that stays open'),
    wall=['img/2022/08/legend-physiotherapy-02', 'img/2022/10/restore-sports-medicine-clinic_04', 'img/2022/11/CPRI-02',
          'img/2023/02/Marine-and-Fraser-Veterinary-Clinic-01', 'img/2025/06/iCollab-Healthcare-19-1', 'img/2026/05/Woodland-veterinary-04',
          'img/2024/03/Mt-Pleasant-Optometry-13-1', 'img/2021/09/Coastal_care_pharmacy_06-1', 'img/2026/02/Shangyee-Wellness-01-1',
          'img/2023/01/Divine-Pharmacy-Medical-Clinic-03', 'img/2026/11/freya/freya-medical-surrey-2', 'img/2024/08/Harvard-Place-Medical-Clinic-01',
          'img/2022/08/legend-physiotherapy-06', 'img/2024/10/coquitlam-animal-hospital-04', 'img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-01'],
    h2='What we help with', sub='Small fixes to the next phase of your clinic. Open any line for the detail.',
    arts=[
     ('Changes as you grow', 'Origin Optometry, ten years on.', [
       ('Phase two next door', 'Built beside a clinic that stays open.',
        'We built Origin Optometry in Nanaimo ten years ago. Phase two is going up next door while the clinic keeps seeing patients. When it is done, one wall comes out and the two halves become one.',
        'mnt-phase', RV + 'phase two framing at Origin Optometry'),
       ('New rooms', 'Room for a growing practice.',
        'New exam rooms, moved walls and extra storage.',
        'mnt-rooms', 'Real Medico photo: an exam room at Axis Primary Care')]),
     ('Repairs and refreshes', 'Small fixes, by the team that built it.', [
       ('Repairs after opening', 'Wear and the things that break.',
        'Deficiencies, wear and the things that break in a busy clinic.',
        'mnt-fix', 'Real Medico photo: a treatment room at Legend Physiotherapy and Wellness'),
       ('Small renovations', 'Finishes, millwork and lighting.',
        'Refreshes to finishes, millwork and lighting.',
        'mnt-reno', 'Real Medico photo: exam room millwork at Integra Eyecare Centre'),
       ('Trades and permits', 'One team runs it.',
        'We coordinate the trades and any city requirements the work needs.',
        'mnt-trades', 'Real Medico photo: reception at White Rock Optometry')]),
    ]),
 'telehealth-equipment-integration': dict(
    crumb='Telehealth and equipment', kick='Telehealth and equipment',
    h1='Rooms for video visits and in-person care',
    lede='Consult rooms that work on camera and in person, with the equipment fitted before you open. We built both Babylon by TELUS Health clinics, in Vancouver and Victoria.',
    hero=('th-hero', RV + 'reception, hallway and exam room at Babylon by TELUS Health, Vancouver'),
    wall=['img/2021/09/babylon_pure_02-1', 'img/2021/09/babylon_pure_14-1', 'img/2021/09/babylon_pure_10-1', 'img/2021/09/Telus-Victoria-17',
          'img/2021/09/babylon_pure_04-1', 'img/2021/09/Telus-Victoria-14-copy', 'img/2021/09/babylon_pure_12-1', 'img/2021/09/babylon_pure_07-1',
          'img/2021/09/babylon_pure_15-1', 'img/2021/10/Telus-Victoria-2', 'img/2021/09/babylon_pure_18-1-1', 'img/2021/09/babylon_pure_06-1',
          'img/2021/09/babylon_pure_20-1-1', 'img/2021/09/babylon_pure_11-1', 'img/2026/11/freya/freya-medical-surrey-2'],
    h2='What a telehealth-ready clinic needs', sub='Rooms, equipment and the space around the visit. Open any line for the detail.',
    arts=[
     ('Rooms for both kinds of visit', 'One room, on camera or in person.', [
       ('Consult rooms', 'A desk and screen beside the exam table.',
        'A desk and screen for video visits and an exam table for in-person ones, in the same room.',
        'th-consult', 'Real Medico photo: a consult room at Babylon by TELUS Health, Vancouver'),
       ('Exam rooms', 'Everything within reach.',
        'Exam table, wall-mounted diagnostic set, sink and storage, laid out so the doctor is not crossing the room.',
        'th-exam', RV + 'an exam room at Babylon by TELUS Health, Vancouver'),
       ('Private rooms', 'Video visits stay private.',
        'Sound insulation in the walls and a door that closes, so a call is not heard in the hallway.',
        'th-quiet', 'Real Medico photo: a consult desk at Babylon by TELUS Health, Vancouver')]),
     ('Equipment in place on opening day', 'Fitted before handover.', [
       ('Exam equipment', 'Tables, diagnostic sets, holders.',
        'Exam tables, wall diagnostic sets, sharps and glove holders, fitted before handover.',
        'th-equip', 'Real Medico photo: an exam room at Babylon by TELUS Health, Victoria'),
       ('Screens and front desk', 'Coordinated with your IT provider.',
        'Screens, network points and devices, coordinated with your IT provider and equipment vendors.',
        'th-front', 'Real Medico photo: reception at Babylon by TELUS Health, Victoria'),
       ('Storage and millwork', 'Room for supplies.',
        'Cabinets and counters sized for the supplies and equipment each room uses.',
        'th-mill', 'Real Medico photo: exam room millwork at Babylon by TELUS Health, Vancouver')]),
     ('Around the visit', 'The rest of the clinic.', [
       ('Waiting room', 'For the patients who come in.',
        'Seating, a screen and a calm space for the patients who come in.',
        'th-wait', 'Real Medico photo: the waiting room at Babylon by TELUS Health, Victoria'),
       ('After opening', 'By the team that built it.',
        'Repairs, changes and new rooms as the practice grows.',
        'th-after', 'Real Medico photo: the waiting area at Babylon by TELUS Health, Victoria')]),
    ]),
}


def no_epic(s):
    """EPIC Veterinary Hospital is a never-show clinic (LP v24, 3 Dec; gate rules never-show-epic / never-show-media).
    Drop its project sheet, list row and to-scale tile, then fix the counts and the scale that included it."""
    import math
    if 'EPIC Veterinary Hospital' not in s:
        return s
    i = s.find('<h3 data-astro-cid-f7rssh7a>EPIC Veterinary Hospital</h3>')
    if i > 0:
        a = s.rfind('<article class="sheet"', 0, i); e = s.find('</article>', i) + len('</article>')
        s = s[:a].rstrip() + ' ' + s[e:].lstrip()
    i = s.find('<li data-astro-cid-f7rssh7a><a href="/medico-website/portfolio-2/epic-veterinary')
    if i > 0:
        s = s[:i] + s[s.find('</li>', i) + 5:]
    i = s.find('EPIC Veterinary Hospital, 3,300 sq ft')
    if i > 0:
        a = s.rfind('<div class="sq"', 0, i); e = s.find('</div>', i) + 6
        s = s[:a].rstrip() + ' ' + s[e:].lstrip()
    areas = [int(x.replace(',', '')) for x in re.findall(r'class="sq-n"[^>]*>([\d,]+)<', s)]
    top = max(areas); rs = iter(math.sqrt(a / top) for a in areas)
    s = re.sub(r'(class="sq" role="listitem" style="--r:)[\d.]+', lambda m: m.group(1) + f'{next(rs):.4f}', s)
    s = re.sub(r'(class="sc-row" role="list" style="--k:)[\d.]+', lambda m: m.group(1) + f'{sum(math.sqrt(a / top) for a in areas):.3f}', s)
    s = s.replace('<span data-astro-cid-f7rssh7a>3,300 sq ft</span></div>', f'<span data-astro-cid-f7rssh7a>{top:,} sq ft</span></div>')
    s = s.replace('6 Veterinary clinics, drawn to scale.', '5 Veterinary clinics, drawn to scale.')
    s = s.replace('Built in Vancouver, Coquitlam, Richmond.', 'Built in Vancouver and Coquitlam.')
    s = s.replace('<p data-astro-cid-f7rssh7a>5 of 6, sheet by sheet.</p>', '<p data-astro-cid-f7rssh7a>4 of 5, sheet by sheet.</p>')
    return s


def th_seen(s):
    """Telehealth: "See it built" shows the two Babylon by TELUS Health clinics, not an optometry and a vet project."""
    from lib import pic
    if 'portfolio-2/babylon-by-telus-health/' in s[s.find('<section class="seen'):]:
        return s
    i = s.find('<div class="grid3"', s.find('<section class="seen')); j = s.index('</div> </div>', i)
    C = 'data-astro-cid-mspuyifq'
    def card(slug, base, name, meta):
        p = pic(base, f'{name}, finished clinic', '(min-width: 1100px) 33vw, (min-width: 700px) 50vw, 100vw').replace('<picture ', '<picture class="pcard-img" ', 1).replace(' loading="lazy"', ' loading="lazy"')
        return (f'<a class="pcard clip-in" href="{B}/portfolio-2/{slug}/" data-types="medical-clinic" {C}> {p} <span class="pcard-cap glass" {C}> '
                f'<span class="pcard-name" {C}>{name}</span> <span class="pcard-meta" {C}>{meta}</span> </span> </a>')
    g = ('<div class="grid3" data-astro-cid-fzx4jmue>' + card('babylon-by-telus-health', 'img/2021/09/babylon_pure_19-1', 'Babylon by TELUS Health', 'Vancouver, BC, 900 sq ft')
         + ' ' + card('babylon-by-telus-health-victoria', 'img/2021/09/Telus-Victoria-25', 'Babylon by TELUS Health', 'Victoria, BC, 1,475 sq ft') + ' ')
    return s[:i] + g + s[j:]


FIX = {'veterinary-clinic-construction': no_epic, 'telehealth-equipment-integration': th_seen}


def sv_page(s):
    """Service pages built on the "sv" sections (Maintenance): the page-head banner becomes the real-footage banner, the
    intro ("sv", one photo) goes, and "sv mist" (four cards) becomes the articles. "Why the same team", the questions, "See
    it built" and the form stay as they are."""
    if '<section class="zh' in s or '<header class="phead has-pic svh' not in s:
        return s
    i = s.find('<header class="phead has-pic svh'); j = s.index('</header>', i) + len('</header>')
    s = s[:i] + '<section class="sx-hero"></section>' + s[j:]
    s = section_swap(s, 'sv ', '')
    return s.replace('<section class="sv mist', '<section class="sx-do', 1)


def wp_page(s):
    """Old WordPress-template pages (Telehealth): the photo page-head becomes the banner slot and the long "page-body"
    (core-values boilerplate, unverified promises) becomes the articles slot."""
    if '<section class="zh' in s or '<header class="phead has-pic' not in s or '<section class="wrap page-body' not in s:
        return s
    i = s.find('<header class="phead has-pic'); j = s.index('</header>', i) + len('</header>')
    s = s[:i] + '<section class="sx-hero"></section>' + s[j:]
    i = s.find('<section class="wrap page-body'); j = s.index('</section>', i) + len('</section>')
    return s[:i] + '<section class="sx-do"></section>' + s[j:]


def build(page, cfg):
    p = f'{page}/index.html'
    s0 = open(p, encoding='utf-8').read()
    src = f'{B}/{page}'
    s = section_swap(sv_page(wp_page(s0)), 'zh' if '<section class="zh' in s0 else 'sx-hero',
                     hero(cfg['crumb'], cfg['kick'], cfg['h1'], cfg['lede'], src, cfg['hero'][0], cfg['hero'][1], cfg['wall']))
    s = section_swap(s, 'scope' if '<section class="scope' in s else 'sx-do', scope(cfg['h2'], cfg['sub'], src, cfg['arts']))
    s = install(s)
    s = FIX.get(page, lambda x: x)(s)
    # gate fixes shared with Construction: one CTA on screen, logo not counted twice, sheet photos sharp at desktop size
    if SXJS not in s:
        s = s.replace('</body>', SXJS + '</body>', 1)
    s = re.sub(r'(<img class="ft-logo" src="/medico-website/brand/the-medico-group\.png" alt="")(?! aria-hidden)', r'\1 aria-hidden="true"', s)
    s = s.replace('sizes="(min-width: 768px) 64vw, 100vw"', 'sizes="(min-width: 768px) 80vw, 100vw"')
    s = s.replace('<meta name="zs-gate" content="web">', '')  # Maintenance carried the plain web marker; it is a landing page now
    if 'name="zs-gate"' not in s:
        s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(page, 'rebuilt')


for page in (sys.argv[1:] or PAGES):
    build(page, PAGES[page])
