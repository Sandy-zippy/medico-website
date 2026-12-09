"""Labs & Clean Rooms sub-pages (Sandy 9 Dec 4:51 PM IST: "finish medico entire new site ... with all the pages done properly").
Per page: short H1, one-line lede taken from the page's own opening paragraph, and three real photos for the banner clip
(slow camera moves; no footage of any compounding room exists). Photos: the Coastal Care Compounding Lab site photos (2026),
Humble Compounding's finished room (2026) and Coastal Care Pharmacy (2020)."""
L = 'img/2026/12/coastal-care-lab/'
SITE = {'site-01': L + 'site-01-1440.jpg', 'site-01c': L + 'site-01c-840.jpg', 'site-02': L + 'site-02-1440.jpg', 'site-05': L + 'site-05-1320.jpg',
        'site-06': L + 'site-06-960.jpg', 'site-07': L + 'site-07-1320.jpg', 'site-08': L + 'site-08-1200.jpg', 'site-09': L + 'site-09-1200.jpg',
        'hood': 'img/2026/06/AME02901-HDR-1440.jpg', 'sink': 'img/2026/06/AME02909-HDR-1440.jpg', 'hdisp': 'img/2026/06/AME02800-HDR-1440.jpg',
        'ccwin': 'img/2021/09/Coastal_care_pharmacy_02-1-1440.jpg', 'ccfront': 'img/2021/09/Coastal_care_pharmacy_01-1-1440.jpg',
        'ccdisp': 'img/2021/09/Coastal_care_pharmacy_11-1-1440.jpg'}
LAB, HUM, CCP = 'Coastal Care Compounding Lab', 'Humble Compounding Pharmacy', 'Coastal Care Pharmacy'
TAG = {'site-01': ('Clean room', LAB), 'site-01c': ('Clean room', LAB), 'site-02': ('Clean room', LAB), 'site-05': ('Modular pod', LAB),
       'site-06': ('Lab', LAB), 'site-07': ('Outside the pod', LAB), 'site-08': ('Ductwork', LAB), 'site-09': ('Mezzanine', LAB),
       'hood': ('Compounding room', HUM), 'sink': ('Compounding room sink', HUM), 'hdisp': ('Dispensary', HUM),
       'ccwin': ('Compounding lab window', CCP), 'ccfront': ('Front counter', CCP), 'ccdisp': ('Dispensary', CCP)}
# page: (group, H1, lede, [three photos])
PAGES = {
 'certification-commissioning': (None, 'Certification, commissioning and handover',
   'Commissioning proves the mechanical systems and controls. Certification then tests the rooms and hoods against NAPRA.', ['site-08', 'site-09', 'site-01']),
 'compounding-pharmacy-design-build': (None, 'Compounding Pharmacy design-build',
   'One team plans, designs and builds the Clean Rooms, the non-sterile rooms and the building around them.', ['ccwin', 'hood', 'site-02']),
 'hazardous-compounding': (None, 'Hazardous drug compounding rooms',
   'A negative-pressure ISO 7 Clean Room behind a positive anteroom, with at least 30 air changes an hour and exhaust outside.', ['hood', 'site-08', 'site-05']),
 'hospital-pharmacy': (None, 'Hospital Pharmacy NAPRA upgrades',
   'IV rooms and sterile compounding suites rebuilt to NAPRA, usually while the Pharmacy keeps compounding.', ['site-09', 'site-07', 'site-02']),
 'modular-vs-built-in': (None, 'Modular vs built-in Clean Rooms',
   'Modular usually costs more up front and installs faster. Built-in gives more freedom of layout.', ['site-05', 'site-07', 'site-01c']),
 'non-sterile-compounding-lab': (None, 'Compounding Labs, from one room to a full lab',
   'A single non-sterile room built to NAPRA Level A, B or C, or a full lab with sterile Clean Rooms, gowning and storage.', ['hood', 'sink', 'site-06']),
 'sterile-compounding': (None, 'Sterile compounding rooms built to NAPRA',
   'An ISO Class 7 Clean Room through an anteroom, with HEPA-filtered air, a pressure cascade and pressure alarms.', ['site-01c', 'site-01', 'site-02']),
 'guides/cleanroom-project-timeline': ('Guides', 'How long a Pharmacy Clean Room takes',
   'Building one in a private Pharmacy can take about four months. Design, College approval, long-lead equipment and certification add months on either side.', ['site-09', 'site-05', 'site-02']),
 'guides/hospital-pharmacy-phasing': ('Guides', 'Keep compounding during a NAPRA upgrade',
   'A hospital Pharmacy can’t stop compounding while its Clean Rooms are rebuilt, so the work runs in phases.', ['site-07', 'site-08', 'ccwin']),
 'guides/napra-cleanroom-requirements': ('Guides', 'NAPRA Clean Room requirements',
   'ISO Class 7 air and set pressure differences; for hazardous suites, at least 30 air changes an hour and exhaust to outdoors.', ['site-01c', 'hood', 'site-06']),
 'guides/pharmacy-renovation-approval': ('Guides', 'College approval for a Pharmacy renovation',
   'In BC, a Pharmacy adding or rebuilding a Clean Room tells the College at least 30 days before work starts.', ['ccwin', 'site-07', 'site-01']),
 'guides/usp-797-vs-napra': ('Guides', 'USP 797 vs NAPRA in Canada',
   'Canadian Pharmacy Clean Rooms are built to the NAPRA model standards as each province adopts them, not to USP 797 or 800.', ['site-02', 'site-06', 'hood']),
 'projects/coastal-care-sterile-suite': ('Projects', 'Coastal Care Pharmacy sterile suite',
   'A hazardous sterile compounding suite built in 2020, with two anterooms, HEPA diffusers and 30 air changes an hour.', ['ccwin', 'ccfront', 'ccdisp']),
 'projects/humble-compounding': ('Projects', 'Humble Compounding’s hazardous room',
   'A sealed, negative-pressure room for non-sterile hazardous compounding, built in 2026 inside a Pharmacy and clinic of about 1,600 sq ft.', ['hood', 'sink', 'hdisp']),
}
MOVES = [(.5, 1.0, 1.1, .5, .5, .45, .55), (.5, 1.1, 1.0, .5, .5, .5, .5), (.5, 1.0, 1.1, .5, .5, .35, .5)]
