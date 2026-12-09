"""Sandy 9 Dec 9:27 PM IST: no project counts anywhere in Projects. Category headings follow the All
Projects line ('Our clinics, designed and built.'); chip counts removed. Idempotent."""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
H = {'chiro': 'Chiropractic clinics', 'dental-clinic': 'Dental clinics', 'med-spa': 'Med Spas', 'medical-clinic': 'Medical clinics',
     'medical-lab': 'Medical labs', 'optometry-clinic': 'Optometry clinics', 'pediatrics': 'Pediatric clinics', 'pharmacy': 'Pharmacies',
     'physio': 'Physiotherapy clinics', 'veterinary': 'Veterinary clinics'}
for f in ['portfolio/index.html'] + glob.glob('portfolio-category/*/index.html'):
    s = o = open(f).read()
    slug = f.split('/')[1]
    if slug in H:
        s = re.sub(r'(<h1 class="pfh-h1[^>]*>)[^<]*(</h1>)', lambda m: f'{m.group(1)}{H[slug]}, designed and built.{m.group(2)}', s, count=1)
    # chip counts (links and buttons)
    s = re.sub(r'(<(?:a|button)[^>]*class="chip"[^>]*>[^<]*?)\s*<span[^>]*>\d+</span>', r'\1', s)
    # any "N ... projects, finished." left in meta/og text
    s = re.sub(r'\b\d+ ([A-Za-z][^"<]{0,40}?) projects?, finished\.', lambda m: f'{m.group(1)} projects, finished.', s)
    if s != o:
        open(f, 'w').write(s); print('fixed', f)
