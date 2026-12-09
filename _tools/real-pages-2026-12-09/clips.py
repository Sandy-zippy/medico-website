# Shot lists: page -> clip -> (crop height, [(reel id, start s, length s, crop top y on the 720x1280 reel, tag)]).
# Reels: Pulse Medical DUQ0mv5E2JU (caption band y 520-620 and logo top: crop below 640), Axis Primary Care Dc4IzeDpHoX
# (watermark from y 1090), iCollab Healthcare DUeSskHk13a, Goshen DdcIyleh-OC (5-10 s and 26-30 s are empty rooms),
# Babylon by TELUS Health Ddr-ulTvXXP (watermark from y 1100), Humble Pharmacy DZjLzMqDp4V (subtitles from y 1080).
HERO, ROW = 900, 480
CLIPS = {
 'medical-clinic': {
  'med-hero': (HERO, [('DdcIyleh-OC', 7.2, 1.8, 150, 'Reception and waiting: Goshen Pharmacy & Medical Clinic'),
                      ('DUeSskHk13a', 9.2, 1.6, 150, 'Consult room: iCollab Healthcare'),
                      ('Dc4IzeDpHoX', 9.6, 1.6, 150, 'Exam room: Axis Primary Care'),
                      ('DdcIyleh-OC', 28.0, 1.6, 150, 'Corridor to the rooms: Goshen Pharmacy & Medical Clinic')]),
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
}
