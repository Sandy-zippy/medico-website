"""24 Dec 2026 photo audit (Sandy: AI-filled shelves look fake).
1. REVERT: AI fills on rooms that are not sales shelves go back to the real photo (from commit 28cfed4c, before the 8 Dec fill).
2. DROP: AI fills whose real photo is an empty sales shelf come out of project galleries.
3. SWAP: anywhere else those photos were used (cards, banners, page heroes) gets a real/clean photo of the same project.
Idempotent: re-running changes nothing."""
import os, re, glob, subprocess
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.chdir(R)
REVERT = ['img/2023/01/Divine-Pharmacy-Medical-Clinic-27', 'img/2023/01/Divine-Pharmacy-Medical-Clinic-26',
          'img/2026/06/AME02927-HDR', 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-13',
          'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-12']
for b in REVERT:
    for f in glob.glob(b + '-[0-9]*'):
        if re.fullmatch(re.escape(b) + r'-\d+\.(jpg|avif|webp)', f):
            subprocess.run(['git', 'checkout', '28cfed4c', '--', f], check=True)
IH = 'iHealth-45619-Yale-Rd-Chilliwack-'
DROP = {  # project page -> photo bases to take out of its gallery
    'portfolio-2/ihealth-pharmacy-clinic-construction-chilliwack/index.html': [IH + '05', IH + '08', IH + '01-staged'],
    'portfolio-2/divine-pharmacy-and-medical-clinic-burnaby/index.html': ['Divine-Pharmacy-Medical-Clinic-02'],
    'portfolio-2/humble-compounding-pharmacy-langley-bc/index.html': ['AME02800-HDR', 'AME02864-HDR', 'AME02816-HDR'],
    'portfolio-2/coastal-care-pharmacy/index.html': ['Coastal_care_pharmacy_10-1'],
}
SWAP = {  # everywhere else
    '/img/2024/08/' + IH + '04-': '/img/2024/08/' + IH + '01-staged-',
    '/img/2024/08/' + IH + '05-': '/img/2024/08/' + IH + '06-',
    '/img/2024/08/' + IH + '08-': '/img/2024/08/' + IH + '10-',
    '/img/2023/01/Divine-Pharmacy-Medical-Clinic-02-': '/img/2023/01/Divine-Pharmacy-Medical-Clinic-03-',
    '/img/2021/09/Coastal_care_pharmacy_10-1-': '/img/2025/06/iCollab-Healthcare-02-',
}
ITEM = [('<li class="room"', '</li>'), ('<figure class="lt-item"', '</figure>'), ('<li class="sh-it"', '</li>')]

def drop_items(s, base):
    n = 0
    for op, cl in ITEM:
        i = 0
        while True:
            i = s.find(op, i)
            if i < 0: break
            j = s.find(cl, i) + len(cl)
            if base + '-' in s[i:j] and s.find(op, i + 1, j) < 0:
                s = s[:i] + s[j:]; n += 1
            else:
                i = j
    return s, n

def renumber(s):
    nums = sorted({int(x) for x in re.findall(r'aria-label="Open photo (\d+) of \d+"', s)})
    if not nums: return s
    mp = {o: k + 1 for k, o in enumerate(nums)}; tot = len(nums)
    s = re.sub(r'aria-label="Open photo (\d+) of \d+"', lambda m: 'aria-label="Open photo %d of %d"' % (mp.get(int(m.group(1)), int(m.group(1))), tot), s)
    s = re.sub(r'(alt="[^"]*?, photo )(\d+)"', lambda m: m.group(1) + str(mp.get(int(m.group(2)), int(m.group(2)))) + '"', s)
    return s

def dedupe_pv(s):
    def fx(m):
        seen, out = set(), []
        for p in m.group(1).split('|'):
            if p not in seen: seen.add(p); out.append(p)
        return 'data-pv="%s"' % '|'.join(out)
    return re.sub(r'data-pv="([^"]*)"', fx, s)

total = 0
for f in sorted(glob.glob('**/*.html', recursive=True)):
    if f.startswith('_'): continue
    s0 = s = open(f).read()
    if f in DROP:
        for b in DROP[f]:
            s, n = drop_items(s, b)
            if n: print('drop', f, b, n)
        s = renumber(s)
    if f == 'portfolio-2/humble-compounding-pharmacy-langley-bc/index.html':
        s = s.replace('/img/2026/06/AME02816-HDR-1440.jpg', '/img/2026/06/AME02850-HDR-1440.jpg')  # schema image list
    for a, b in SWAP.items():
        s = s.replace(a, b)
    s = dedupe_pv(s)
    if s != s0:
        open(f, 'w').write(s); total += 1
print('pages changed', total)

# Spec strip "Photos N": distinct photos shown in the case study (hero + galleries), after the drops
for f in DROP:
    s = open(f).read()
    a = s.find('<header class="cs-open'); z = s.find('<section class="cs-rel')
    seg = re.sub(r'<script.*?</script>', '', s[a:z], flags=re.S)
    n = len(set(re.findall(r'/img/[^"\s,]+?/([^/"\s,]+?)-\d+\.(?:jpg|avif|webp)', seg)))
    s2 = re.sub(r'(>Photos</[^>]+>\s*<[^>]+>)(\d+)(<)', lambda m: m.group(1) + str(n) + m.group(3), s, count=1)
    if s2 != s: open(f, 'w').write(s2); print('photos', f, n)
