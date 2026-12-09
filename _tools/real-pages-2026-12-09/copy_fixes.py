"""Small copy fixes found in the 9 Dec page-by-page pass. Idempotent; run with the other real-pages scripts.
- Dr. Petreman's clinic is Origin Optometry (Nanaimo; Medico's own reels and the clinic's Instagram), not "Origins".
- About: the three proof lines were in Title Case ("Across BC And Alberta"); sentence case like the rest of the site.
- Site pass: buttons and labels in Title Case (Comments Or Questions, Plan A Clinic Like This, Read The Full Note...)."""
import glob, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
FIX = [('Origins Optometry', 'Origin Optometry'),
       ('100+ Healthcare Projects Across BC And Alberta', '100+ healthcare projects across BC and Alberta'),
       ('>15+ Years<', '>15+ years<'), ('Licensed, Bonded And Insured', 'Licensed, bonded and insured'),
       # 9 Dec site pass: button and label text left in Title Case (sentence case; category words keep capitals)
       ('>Comments Or Questions', '>Comments or questions'), ('>Plan A Clinic Like This<', '>Plan a clinic like this<'),
       ('>Book A Clean Room Walk-Through<', '>Book a Clean Room walk-through<'), ('>Read The Full Note<', '>Read the full note<'),
       ('>In This Article<', '>In this article<'), ('>On This Page<', '>On this page<'), ('>See The Project<', '>See the project<'),
       ('>See The Projects<', '>See the projects<')]
n = 0
for p in glob.glob('**/index.html', recursive=True):
    if p.startswith(('_tools', 'node_modules', 'marketing/')):  # Marketing stays untouched (Sandy)
        continue
    s0 = s = open(p, encoding='utf-8').read()
    for a, b in FIX:
        s = s.replace(a, b)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); n += 1; print(p)
print(n, 'pages')
