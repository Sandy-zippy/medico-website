"""Dal 23 Dec: lab pictures 'way too messy'. Build-site photos (ductwork, boxes, tank, ladder, mezzanine) swapped for clean
Clean Room images on every Labs page except the Coastal Care Compounding Lab build story."""
import glob, re
D = '/img/2026/12/coastal-care-lab/'
SW = [('site-08-', 'clean/cl-pod-', 'Ductwork', 'Clean Room pod'),
      ('site-07-', 'clean/cl-hoods-', 'Outside the pod', 'Compounding hoods'),
      ('site-05-', 'clean/cl-ante-', None, 'Anteroom'),
      ('site-06-', 'clean/cl-room-', 'Lab', 'Clean Room'),
      ('site-09-clean-', 'clean/cl-window-', 'Mezzanine', 'Clean Room window')]
ALTS = {'alt="Ductwork at Coastal Care Compounding Lab"': 'alt="Clean Room pod for a compounding lab"',
        'alt="Outside the pod at Coastal Care Compounding Lab"': 'alt="Compounding hoods in a Clean Room"',
        'alt="Lab at Coastal Care Compounding Lab"': 'alt="Inside a sterile Clean Room"',
        'alt="Mezzanine at Coastal Care Compounding Lab"': 'alt="Clean Room seen through the window"',
        'alt="Compounding hood and lab equipment set up for testing, Coastal Care Compounding Lab, Surrey"': 'alt="Compounding hood in a sterile Clean Room"',
        'alt="The clean room pod going in at the Coastal Care Compounding Lab in Surrey"': 'alt="Anteroom of a sterile Clean Room"'}
CAP = {'>Ductwork: Coastal Care Compounding Lab<': '>Clean Room pod<', '>Outside the pod: Coastal Care Compounding Lab<': '>Compounding hoods<',
       '>Lab: Coastal Care Compounding Lab<': '>Clean Room<', '>Hood and lab: Coastal Care Compounding Lab<': '>Compounding hood<',
       '>Mezzanine: Coastal Care Compounding Lab<': '>Clean Room window<'}
n = 0
for p in glob.glob('pharmacy-clean-rooms/**/index.html', recursive=True):
    if 'coastal-care-compounding-lab' in p: continue
    t = open(p).read(); o = t
    for a, b, _, _ in SW: t = t.replace(D + a, D + b)
    for a, b in {**ALTS, **CAP}.items(): t = t.replace(a, b)
    if t != o: open(p, 'w').write(t); n += 1
print('pages', n)
