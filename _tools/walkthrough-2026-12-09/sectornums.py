"""Sector pages: no project counts (Sandy 9 Dec 15:57Z). Idempotent."""
import re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = ['medical-clinic', 'dental-clinic', 'optometry-clinic', 'veterinary-clinic-construction', 'pharmacy-clinic']
for p in PAGES:
    f = os.path.join(R, p, 'index.html')
    if not os.path.exists(f): continue
    s = open(f).read(); t = s
    # "21 Medical clinics, drawn to scale." -> "Medical clinics we built, drawn to scale."
    t = re.sub(r'>\d{1,3} ([A-Z][a-z]+(?: clinics)?), drawn to scale\.<', r'>\1 we built, drawn to scale.<', t)
    # lede tail "... one team. 16 Optometry clinics across BC." -> "... one team, across BC."
    t = re.sub(r'one team\. \d{1,3} [A-Z][a-z]+(?: clinics)? (across BC|in BC(?: and Alberta)?)\.<', r'one team, \1.<', t)
    if t != s:
        open(f, 'w').write(t); print('fixed', p)
