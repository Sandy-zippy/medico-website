"""Put the shelf-filled photos back in the galleries the 24 Dec audit took them out of.
Each item comes back from the page as it was before commit 09bdf7f3, at its old place
(before the next item of the same kind that is still there). Idempotent."""
import os, re, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(R)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
IH = 'iHealth-45619-Yale-Rd-Chilliwack-'
BACK = {'portfolio-2/ihealth-pharmacy-clinic-construction-chilliwack/index.html': [IH + '05', IH + '08'],
        'portfolio-2/humble-compounding-pharmacy-langley-bc/index.html': ['AME02800-HDR', 'AME02816-HDR'],
        'portfolio-2/divine-pharmacy-and-medical-clinic-burnaby/index.html': ['Divine-Pharmacy-Medical-Clinic-02']}
ITEM = [('<li class="room"', '</li>'), ('<figure class="lt-item"', '</figure>'), ('<li class="sh-it"', '</li>')]
BASE = re.compile(r'/img/[^"\s,]+?/([^/"\s,]+?)-(?:480|960|1440|2048|2560)\.(?:avif|jpg|webp)')
NUM = re.compile(r'aria-label="Open photo (\d+) of \d+"')

def items(s):
    out = []
    for k, (op, cl) in enumerate(ITEM):
        i = 0
        while (i := s.find(op, i)) >= 0:
            j = s.find(cl, i) + len(cl); out.append((i, j, k, BASE.search(s[i:j]).group(1))); i = j
    return sorted(out)

for f, bases in BACK.items():
    old = subprocess.run(['git', 'show', '09bdf7f3^:' + f], capture_output=True, text=True, check=True).stdout
    s = open(f).read()
    oi = items(old); oldnum = {b: int(NUM.search(old[i:j]).group(1)) for i, j, k, b in oi if NUM.search(old[i:j])}
    for b in bases:
        if b in {x[3] for x in items(s)}: continue
        n = [x for x in oi if x[3] == b][0]
        blk = old[n[0]:n[1]]
        cur = {x[3]: x for x in items(s)}
        nxt = [x for x in oi if x[0] > n[0] and x[2] == n[2] and x[3] in cur]
        at = cur[nxt[0][3]][0] if nxt else [x for x in items(s) if x[2] == n[2]][-1][1]
        s = s[:at] + blk + s[at:]; print('back', f, b)
    # number every item by its place in the old page, then close the gaps
    def setnum(s):
        res, last = [], 0
        for i, j, k, b in items(s):
            blk = s[i:j]
            if b in oldnum:
                blk = NUM.sub('aria-label="Open photo %d of 99"' % oldnum[b], blk)
                blk = re.sub(r'(alt="[^"]*?, photo )(\d+)"', lambda m: m.group(1) + str(oldnum[b]) + '"', blk)
            res.append(s[last:i] + blk); last = j
        return ''.join(res) + s[last:]
    s = setnum(s)
    import fix_helpers as H
    s = H.renumber(s); s = H.dedupe_pv(s)
    a = s.find('<header class="cs-open'); z = s.find('<section class="cs-rel')
    seg = re.sub(r'<script.*?</script>', '', s[a:z], flags=re.S)
    n = len(set(re.findall(r'/img/[^"\s,]+?/([^/"\s,]+?)-\d+\.(?:jpg|avif|webp)', seg)))
    s = re.sub(r'(>Photos</[^>]+>\s*<[^>]+>)(\d+)(<)', lambda m: m.group(1) + str(n) + m.group(3), s, count=1)
    open(f, 'w').write(s); print('photos', f, n)
