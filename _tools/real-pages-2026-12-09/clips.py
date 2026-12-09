# Shot lists: page -> clip -> (crop height, [(reel id, start s, length s, crop top y on the 720x1280 reel, tag)]).
# Reels: Pulse Medical DUQ0mv5E2JU (caption band y 520-620 and logo top: crop below 640), Axis Primary Care Dc4IzeDpHoX
# (watermark from y 1090), iCollab Healthcare DUeSskHk13a, (Goshen DdcIyleh-OC is never-show, 3 Dec),
# Babylon by TELUS Health Ddr-ulTvXXP (watermark from y 1100), Humble Pharmacy DZjLzMqDp4V (subtitles from y 1080).
HERO, ROW = 900, 480
CLIPS = {
 'medical-clinic': {
  'med-hero': (HERO, [('DUeSskHk13a', 6.3, 1.0, 150, 'Reception: iCollab Healthcare'),
                      ('DUeSskHk13a', 9.3, 0.9, 150, 'Waiting area: iCollab Healthcare'),
                      ('Dc4IzeDpHoX', 9.6, 1.6, 150, 'Exam room: Axis Primary Care'),
                      ('Dc4IzeDpHoX', 13.6, 1.4, 150, 'Office: Axis Primary Care')]),
  'med-recep': (ROW, [('DUQ0mv5E2JU', 5.3, 1.6, 700, 'Reception: Pulse Medical Clinic'),
                      ('Ddr-ulTvXXP', 5.0, 1.6, 330, 'Reception: Babylon by TELUS Health')]),
  'med-wait': (ROW, [('DUQ0mv5E2JU', 7.4, 1.6, 720, 'Waiting room: Pulse Medical Clinic'),
                     ('Dc4IzeDpHoX', 12.2, 1.4, 560, 'Waiting room: Axis Primary Care')]),
  'med-exam': (ROW, [('DUQ0mv5E2JU', 16.75, 0.8, 700, 'Exam room: Pulse Medical Clinic'),
                     ('Ddr-ulTvXXP', 17.2, 2.0, 420, 'Exam room: Babylon by TELUS Health')]),
  'med-priv': (ROW, [('DUeSskHk13a', 12.0, 1.4, 400, 'Frosted glass, doors that close: iCollab Healthcare')]),
  'med-flow': (ROW, [('Ddr-ulTvXXP', 12.3, 2.4, 330, 'Corridor to the exam rooms: Babylon by TELUS Health')]),
  'med-staff': (ROW, [('DUeSskHk13a', 13.8, 1.6, 500, 'Staff kitchen: iCollab Healthcare')]),
  'med-pharm': (ROW, [('DUQ0mv5E2JU', 10.9, 1.8, 660, 'Pharmacy beside the clinic: Pulse Medical Clinic'),
                      ('DZjLzMqDp4V', 35.0, 1.2, 250, 'Dispensary: Humble Pharmacy')]),
 },
 'dental-clinic': {
  # No dental footage exists (Instagram, Drive, site checked 9 Dec); Sandy chose slow camera moves on the real photos.
  # ('img:<file>', (crop x, zoom from, zoom to, pan x from, pan x to, pan y from, pan y to), seconds, None, tag)
  'den-hero': (HERO, [('img:img/2026/02/WhatsApp-Image-2026-03-01-at-01.06.21-1-900.jpg', (.62, 1.0, 1.1, .5, .5, .3, .6), 2.6, None, 'Reception: Smile Plus Dentistry'),
                      ('img:img/2026/02/WhatsApp-Image-2026-03-01-at-01.06.21-683.jpg', (.5, 1.12, 1.0, .5, .5, .7, .4), 2.6, None, 'Operatory: Smile Plus Dentistry'),
                      ('img:img/2021/09/sd_6-960.jpg', (.35, 1.0, 1.12, .3, .6, .5, .5), 2.6, None, 'Operatory: Chilliwack Dental')]),
  'den-recep': (ROW, [('img:img/2021/09/sd_10-960.jpg', (.5, 1.0, 1.12, .2, .6, .5, .5), 4.0, None, 'Reception: Chilliwack Dental')]),
  'den-wait': (ROW, [('img:img/2021/09/Summit-Dental-800.jpg', (.5, 1.12, 1.0, .7, .3, .5, .5), 4.0, None, 'Waiting room: Chilliwack Dental')]),
  'den-entry': (ROW, [('img:img/2021/09/West-Air-Dental-800.jpg', (.5, 1.0, 1.12, .4, .6, .4, .6), 4.0, None, 'Entrance: West Airdrie Dental')]),
  'den-op': (ROW, [('img:img/2021/09/sd_3-960.jpg', (.5, 1.0, 1.12, .6, .3, .5, .5), 4.0, None, 'Operatory: Chilliwack Dental')]),
  'den-chair': (ROW, [('img:img/2026/02/WhatsApp-Image-2026-03-01-at-01.06.20-683.jpg', (.5, 1.0, 1.06, .5, .5, .92, 1.0), 4.0, None, 'Operatory: Smile Plus Dentistry')]),
  'den-office': (ROW, [('img:img/2021/09/1-1200.jpg', (.5, 1.0, 1.1, .5, .5, .3, .7), 4.0, None, 'Office: West Airdrie Dental')]),
  'den-steri': (ROW, [('img:img/2021/09/sd_11-960.jpg', (.5, 1.0, 1.12, .3, .7, .5, .5), 4.0, None, 'Sterilization: Chilliwack Dental')]),
  'den-hall': (ROW, [('img:img/2021/09/sd_7-960.jpg', (.5, 1.12, 1.0, .3, .5, .5, .5), 4.0, None, 'Corridor to the operatories: Chilliwack Dental')]),
  'den-staff': (ROW, [('img:img/2021/09/sd_13-960.jpg', (.5, 1.0, 1.12, .7, .4, .5, .5), 4.0, None, 'Staff room: Chilliwack Dental')]),
 },
 'optometry-clinic': {
  # Mt Pleasant Optometry DU1_T8tETdx (watermark top right, y<100), Origin Optometry DUZPRu6k5Nk (watermark y<100) and
  # DeSikLMvIzO 36-43 s (finished rooms), Surrey Ophthalmic Surgeons DUuWNLFkVIs (a hand in frame 5-6.5 s: not used),
  # Opto-mization DgkxGtYAVVT 8-12 s (watermark from y 1150). Mishe Dal5LYWiATe has burned song lyrics: not used.
  'opt-hero': (HERO, [('DU1_T8tETdx', 7.0, 1.7, 220, 'Optical floor: Mt Pleasant Optometry'),
                      ('DUZPRu6k5Nk', 10.3, 1.2, 220, 'Reception: Origin Optometry'),
                      ('DUuWNLFkVIs', 8.0, 1.0, 330, 'Exam lane: Surrey Ophthalmic Surgeons'),
                      ('DU1_T8tETdx', 9.0, 1.6, 230, 'Frame wall: Mt Pleasant Optometry')]),
  'opt-recep': (ROW, [('DU1_T8tETdx', 5.0, 1.8, 500, 'Reception: Mt Pleasant Optometry'),
                      ('DUuWNLFkVIs', 7.0, 0.9, 470, 'Front desk: Surrey Ophthalmic Surgeons')]),
  'opt-floor': (ROW, [('DUZPRu6k5Nk', 11.8, 1.5, 560, 'Optical floor: Origin Optometry')]),
  'opt-frames': (ROW, [('DeSikLMvIzO', 38.4, 1.8, 380, 'Frame wall: Origin Optometry')]),
  'opt-lane': (ROW, [('DeSikLMvIzO', 41.2, 1.8, 560, 'Exam lane: Origin Optometry')]),
  'opt-pretest': (ROW, [('DU1_T8tETdx', 11.0, 1.6, 480, 'Exam room: Mt Pleasant Optometry'),
                        ('DUuWNLFkVIs', 9.4, 1.4, 560, 'Consult room: Surrey Ophthalmic Surgeons')]),
  'opt-cases': (ROW, [('DgkxGtYAVVT', 8.4, 3.0, 560, 'Display cases: Opto-mization')]),
  'opt-store': (ROW, [('DUZPRu6k5Nk', 17.0, 1.2, 470, 'Display shelving: Origin Optometry')]),
  'opt-entry': (ROW, [('DUZPRu6k5Nk', 9.0, 1.0, 330, 'Entrance: Origin Optometry')]),
 },
 'pharmacy-clinic': {
  # Humble Compounding Pharmacy DZyesEVjy6T (subtitles y 860-910: rows y<=380) and DZjLzMqDp4V (subtitles y 930-980),
  # Pulse Medical DUQ0mv5E2JU (caption band y 520-620: crop below 640), Meadowcure DVPeAdJE-2D ("I DID IT" y 670-720).
  # Medical already uses DZjLzMqDp4V 35.0 and Pulse 10.9-12.7: other windows here. Photos only where no footage exists.
  'phm-hero': (HERO, [('DZjLzMqDp4V', 33.5, 1.1, 20, 'Shop floor: Humble Compounding Pharmacy'),
                      ('DZjLzMqDp4V', 36.4, 1.0, 20, 'Dispensary counters: Humble Compounding Pharmacy'),
                      ('img:img/2026/02/Meadowcure-5-1-1440.jpg', (.5, 1.0, 1.1, .5, .5, .4, .6), 2.4, None, 'Retail aisles: Meadowcure Pharmacy + Coffee')]),
  'phm-floor': (ROW, [('DZyesEVjy6T', 33.8, 1.2, 330, 'Shop floor: Humble Compounding Pharmacy')]),
  'phm-retail': (ROW, [('img:img/2021/09/Coastal_care_pharmacy_07-1-1440.jpg', (.5, 1.0, 1.1, .4, .6, .5, .5), 2.6, None, 'Retail aisles: Coastal Care Pharmacy')]),
  'phm-coffee': (ROW, [('DVPeAdJE-2D', 2.9, 1.6, 735, 'Coffee bar: Meadowcure Pharmacy + Coffee')]),
  'phm-drop': (ROW, [('DZyesEVjy6T', 36.8, 1.4, 200, 'Prescription drop-off: Humble Compounding Pharmacy')]),
  'phm-seat': (ROW, [('img:img/2026/02/Meadowcure-10-1-1440.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Seating: Meadowcure Pharmacy + Coffee')]),
  'phm-disp': (ROW, [('img:img/2026/11/goshen/goshen-port-moody-04149-1440.jpg', (.5, 1.0, 1.1, .3, .6, .5, .5), 2.6, None, 'Dispensary: Goshen Pharmacy & Medical Clinic')]),
  'phm-mill': (ROW, [('img:img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-06-1440.jpg', (.5, 1.1, 1.0, .5, .5, .6, .4), 2.6, None, 'Dispensary millwork: iHealth Pharmacy & Clinic')]),
  'phm-clinic': (ROW, [('img:img/2023/01/Divine-Pharmacy-Medical-Clinic-02-1440.jpg', (.5, 1.0, 1.1, .4, .6, .5, .5), 2.6, None, 'Pharmacy and clinic: Divine Pharmacy and Medical Clinic')]),
 },
 'veterinary-clinic-construction': {
  # Paws on Fraser DgVcjw1JS4n and Coquitlam Animal Hospital DfAiuVhPVjr: finished parts carry only the MEDICO watermark from
  # y 1090 (crop above it). EPIC Veterinary Hospital is a never-show clinic (LP v24, 3 Dec): none of its footage or photos.
  'vet-hero': (HERO, [('DfAiuVhPVjr', 4.1, 1.8, 150, 'Reception: Coquitlam Animal Hospital'),
                      ('img:img/2026/05/Woodland-veterinary-05-1440.jpg', (.5, 1.0, 1.1, .5, .5, .4, .6), 2.4, None, 'Reception: Woodland Veterinary Clinic'),
                      ('DgVcjw1JS4n', 12.0, 1.6, 150, 'Surgery: Paws on Fraser Veterinary Hospital')]),
  'vet-recep': (ROW, [('DgVcjw1JS4n', 3.6, 1.8, 300, 'Reception: Paws on Fraser Veterinary Hospital')]),
  'vet-front': (ROW, [('DfAiuVhPVjr', 9.8, 1.8, 420, 'Front desk: Coquitlam Animal Hospital')]),
  'vet-wait': (ROW, [('img:img/2026/05/Woodland-veterinary-11-1440.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Waiting area: Woodland Veterinary Clinic')]),
  'vet-exam': (ROW, [('DgVcjw1JS4n', 6.0, 1.8, 450, 'Exam room: Paws on Fraser Veterinary Hospital')]),
  'vet-treat': (ROW, [('img:img/2026/05/Woodland-veterinary-26-1440.jpg', (.5, 1.0, 1.1, .4, .6, .5, .5), 2.6, None, 'Treatment area: Woodland Veterinary Clinic')]),
  'vet-lab': (ROW, [('DgVcjw1JS4n', 8.8, 1.6, 500, 'Treatment and lab: Paws on Fraser Veterinary Hospital')]),
  'vet-surg': (ROW, [('img:img/2024/10/coquitlam-animal-hospital-20-1440.jpg', (.5, 1.0, 1.1, .5, .5, .4, .6), 2.6, None, 'Surgery: Coquitlam Animal Hospital')]),
  'vet-kennel': (ROW, [('img:img/2024/10/coquitlam-animal-hospital-26-1440.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Kennels: Coquitlam Animal Hospital')]),
 },
 'maintenance': {
  # Origin Optometry phase two (DeSikLMvIzO: framing 19.8-22.4, rough-in 24.3-26.0, phase one reception 36.0-37.7;
  # Dfsn81AycQV framing 30.75-33.0 with a card above y 330 and subtitles from y 890).
  'mnt-hero': (HERO, [('DeSikLMvIzO', 19.9, 1.8, 200, 'Phase two framing: Origin Optometry'),
                      ('DeSikLMvIzO', 24.4, 1.5, 200, 'Phase two rough-in: Origin Optometry'),
                      ('DeSikLMvIzO', 36.05, 1.6, 200, 'Reception, open through phase two: Origin Optometry')]),
  'mnt-phase': (ROW, [('Dfsn81AycQV', 30.8, 2.0, 370, 'Phase two: Origin Optometry')]),
  'mnt-rooms': (ROW, [('img:img/2021/09/Axis_care_clinic_10-1440.jpg', (.5, 1.0, 1.1, .4, .6, .5, .5), 2.6, None, 'Exam room: Axis Primary Care')]),
  'mnt-fix': (ROW, [('img:img/2022/08/legend-physiotherapy-04-1440.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Treatment room: Legend Physiotherapy and Wellness')]),
  'mnt-reno': (ROW, [('img:img/2023/11/Integra-Eyecare-Centre-31-1440.jpg', (.5, 1.0, 1.1, .5, .5, .4, .6), 2.6, None, 'Exam room millwork: Integra Eyecare Centre')]),
  'mnt-trades': (ROW, [('img:img/2024/04/White-Rock-Optometry-02-1440.jpg', (.5, 1.0, 1.1, .3, .6, .5, .5), 2.6, None, 'Reception: White Rock Optometry')]),
 },
 'telehealth-equipment-integration': {
  # Babylon by TELUS Health, Vancouver (Ddr-ulTvXXP: title card to 2.6 s, reception 3.0-6.6, waiting 7.0-11.8, hallway
  # 12.0-15.6, exam room 16.0-20.0; MEDICO watermark below y ~1060, so crops stay above it).
  'th-hero': (HERO, [('Ddr-ulTvXXP', 3.1, 1.8, 140, 'Reception: Babylon by TELUS Health'),
                     ('Ddr-ulTvXXP', 12.2, 1.8, 140, 'Hallway: Babylon by TELUS Health'),
                     ('Ddr-ulTvXXP', 8.0, 1.8, 140, 'Waiting area: Babylon by TELUS Health')]),
  'th-consult': (ROW, [('img:img/2021/09/babylon_pure_03-1-1440.jpg', (.5, 1.0, 1.1, .4, .6, .5, .5), 2.6, None, 'Consult room: Babylon by TELUS Health')]),
  'th-exam': (ROW, [('Ddr-ulTvXXP', 17.6, 2.2, 520, 'Exam room: Babylon by TELUS Health')]),
  'th-quiet': (ROW, [('img:img/2021/09/babylon_pure_05-1-1440.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Consult desk: Babylon by TELUS Health')]),
  'th-equip': (ROW, [('img:img/2021/09/Telus-Victoria-22-1440.jpg', (.5, 1.0, 1.1, .5, .5, .4, .6), 2.6, None, 'Exam room: Babylon by TELUS Health, Victoria')]),
  'th-front': (ROW, [('img:img/2021/09/Telus-Victoria-18-1-1440.jpg', (.5, 1.0, 1.1, .3, .6, .5, .5), 2.6, None, 'Reception: Babylon by TELUS Health, Victoria')]),
  'th-mill': (ROW, [('img:img/2021/09/babylon_pure_01-1-1440.jpg', (.4, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Exam room millwork: Babylon by TELUS Health')]),
  'th-wait': (ROW, [('img:img/2021/09/Telus-Victoria-15-1440.jpg', (.5, 1.0, 1.1, .4, .6, .5, .5), 2.6, None, 'Waiting room: Babylon by TELUS Health, Victoria')]),
  'th-after': (ROW, [('img:img/2021/09/Telus-Victoria-13-1440.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Waiting area: Babylon by TELUS Health, Victoria')]),
 },
 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab': {
  # No footage of the lab exists (Instagram checked 9 Dec): slow camera moves on the site photos, as on Dental.
  'lab-hero': (HERO, [('img:img/2026/12/coastal-care-lab/site-01-1440.jpg', (.5, 1.0, 1.1, .5, .5, .4, .6), 2.6, None, 'Clean room: Coastal Care Compounding Lab'),
                      ('img:img/2026/12/coastal-care-lab/site-05-1320.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'The pod: Coastal Care Compounding Lab'),
                      ('img:img/2026/12/coastal-care-lab/site-09-1200.jpg', (.5, 1.0, 1.1, .5, .5, .3, .5), 2.6, None, 'Mezzanine: Coastal Care Compounding Lab')]),
 },
 'pharmacy-clean-rooms/guides': {
  # Real site photos of the Coastal Care lab (no clean room footage exists), none of them used in the lab page's banner.
  'gd-hero': (HERO, [('img:img/2026/12/coastal-care-lab/site-02-1440.jpg', (.5, 1.0, 1.1, .5, .5, .5, .4), 2.6, None, 'Clean room: Coastal Care Compounding Lab'),
                     ('img:img/2026/12/coastal-care-lab/site-07-1320.jpg', (.5, 1.1, 1.0, .5, .5, .5, .5), 2.6, None, 'Outside the pod: Coastal Care Compounding Lab'),
                     ('img:img/2026/12/coastal-care-lab/site-08-1200.jpg', (.5, 1.0, 1.1, .5, .5, .4, .6), 2.6, None, 'Ductwork: Coastal Care Compounding Lab')]),
 },
}

# Labs & Clean Rooms sub-pages (9 Dec 4:51 PM IST): photo moves set in labsub_cfg.py.
from labsub_cfg import PAGES as _LX, SITE as _LS, TAG as _LT, MOVES as _LM
for _p, (_g, _h, _l, _ph) in _LX.items():
    CLIPS['pharmacy-clean-rooms/' + _p] = {'lx-hero': (HERO, [('img:' + _LS[k], _LM[i], 2.6, None, f'{_LT[k][0]}: {_LT[k][1]}') for i, k in enumerate(_ph)])}
