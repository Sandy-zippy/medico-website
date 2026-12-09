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
}
