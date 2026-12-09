"""Sandy 9 Dec 8:26 PM IST: no videos in the internal sections of the individual pages; sharp real
photos that go with the copy. This turns every accordion clip stack (.rc-clips > video.rc-v[data-k])
into still photos with the same data-k (the row switcher keeps working), each with its "Room: Job" tag.

Where the clip was a slow camera move on one real photo, the still is that photo at full quality:
- sector pages: the 'img:' shot in real-pages-2026-12-09/clips.py
- Clean Room pages (lx-rN): the lxbody.py POOL photo, identified from the clip's label and poster.
Clips cut from reels are listed in REEL below with a hand-picked photo of the same room and job.
A page never shows the same photo twice in its rows; site-05 (a person in frame) is never used.
Idempotent; run LAST.   usage: python3 stills.py [page ...]
"""
import glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '_tools/real-pages-2026-12-09')); sys.path.insert(0, os.path.join(ROOT, '_tools/finish-2026-12-09'))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(ROOT)
from PIL import Image
import clips
from rowphotos import CSS
B = '/medico-website'

ALLC = {k: v for d in clips.CLIPS.values() for k, v in d.items()}

# lxbody POOL (copied: importing lxbody runs its setup)
L = 'img/2026/12/coastal-care-lab/'
LAB, HUM, CCP = 'Coastal Care Compounding Lab', 'Humble Compounding Pharmacy', 'Coastal Care Pharmacy'
POOL = {
 'site-01': (L + 'site-01', 'Clean room', LAB), 'site-02': (L + 'site-02', 'Clean room', LAB),
 'site-05': (L + 'site-05', 'Modular pod', LAB), 'site-06': (L + 'site-06', 'Lab', LAB), 'site-07': (L + 'site-07', 'Outside the pod', LAB),
 'site-08': (L + 'site-08', 'Ductwork', LAB), 'site-09': (L + 'site-09', 'Mezzanine', LAB), 'site-01c': (L + 'site-01c', 'Clean room', LAB),
 'hood': ('img/2026/06/AME02901-HDR', 'Compounding room', HUM), 'sink': ('img/2026/06/AME02909-HDR', 'Compounding room sink', HUM),
 'h2879': ('img/2026/06/AME02879-HDR', 'Dispensing counter', HUM), 'h2878': ('img/2026/06/AME02878-HDR', 'Pharmacist workstation', HUM),
 'ccwin': ('img/2021/09/Coastal_care_pharmacy_02-1', 'Compounding lab window', CCP), 'ccdisp': ('img/2021/09/Coastal_care_pharmacy_11-1', 'Dispensary', CCP),
 'cc10': ('img/2021/09/Coastal_care_pharmacy_10-1', 'Dispensary shelving', CCP), 'cc09': ('img/2021/09/Coastal_care_pharmacy_09-1', 'Dispensary counter', CCP),
 'cc04': ('img/2021/09/Coastal_care_pharmacy_04-1', 'Prescription drop-off', CCP),
}
NEVER = {'site-05'}
SPARE = ['site-07', 'site-01c', 'hood', 'sink', 'site-06', 'ccwin', 'site-02', 'site-01', 'h2878', 'h2879']

# Reel clips -> (photo base, tag). Filled per page after a visual pick.
REEL = {
 'med-recep': ('img/2023/05/pulse-medical-03', 'Reception: Pulse Medical Clinic'),
 'med-wait': ('img/2023/05/pulse-medical-05', 'Waiting room: Pulse Medical Clinic'),
 'med-exam': ('img/2023/05/pulse-medical-15', 'Exam room: Pulse Medical Clinic'),
 'med-priv': ('img/2025/06/iCollab-Healthcare-15', 'Frosted glass, doors that close: iCollab Healthcare'),
 'med-flow': ('img/2023/05/pulse-medical-09', 'Corridor to the exam rooms: Pulse Medical Clinic'),
 'med-staff': ('img/2025/06/iCollab-Healthcare-30', 'Staff kitchen: iCollab Healthcare'),
 'med-pharm': ('img/2023/05/pulse-medical-07', 'Pharmacy beside the clinic: Pulse Medical Clinic'),
 'opt-entry': ('img/2024/03/Mt-Pleasant-Optometry-01', 'Entrance: Mt. Pleasant Optometry'),
 'opt-recep': ('img/2024/03/Mt-Pleasant-Optometry-06', 'Front desk: Mt. Pleasant Optometry'),
 'opt-floor': ('img/2024/03/Mt-Pleasant-Optometry-07', 'Optical floor: Mt. Pleasant Optometry'),
 'opt-frames': ('img/2024/03/Mt-Pleasant-Optometry-08', 'Frame wall: Mt. Pleasant Optometry'),
 'opt-store': ('img/2024/03/Mt-Pleasant-Optometry-12', 'Display shelving: Mt. Pleasant Optometry'),
 'opt-cases': ('img/2022/11/Opto-mization-0026', 'Display cases: Opto-mization'),
 'opt-lane': ('img/2024/03/Mt-Pleasant-Optometry-22', 'Exam lane: Mt. Pleasant Optometry'),
 'opt-pretest': ('img/2024/03/Mt-Pleasant-Optometry-20', 'Pre-test room: Mt. Pleasant Optometry'),
 'phm-floor': ('img/2026/06/AME02808-HDR', 'Shop floor: Humble Compounding Pharmacy'),
 'phm-coffee': ('img/2026/02/Meadowcure-4', 'Coffee bar: Meadowcure Pharmacy + Coffee'),
 'phm-drop': ('img/2026/06/AME02836-HDR', 'Prescription counter: Humble Compounding Pharmacy'),
 'th-exam': ('img/2021/09/babylon_pure_04', 'Exam room: Babylon by TELUS Health'),
 'vet-recep': ('img/2023/08/paws-on-fraser-06', 'Reception: Paws on Fraser Veterinary Hospital'),
 'vet-front': ('img/2024/10/coquitlam-animal-hospital-03', 'Front desk: Coquitlam Animal Hospital'),
 'vet-exam': ('img/2023/08/paws-on-fraser-10', 'Exam room: Paws on Fraser Veterinary Hospital'),
 'vet-lab': ('img/2023/08/paws-on-fraser-24', 'Treatment and lab: Paws on Fraser Veterinary Hospital'),
 'z8k-sinks': ('img/2023/05/pulse-medical-10', 'Clinical sink and counter: Pulse Medical Clinic'),
 'con-mill': ('img/2023/05/pulse-medical-11', 'Exam room cabinets: Pulse Medical Clinic'),
 'z8k-wait': ('img/2021/09/Axis_care_clinic_03-1', 'Waiting area in view of the desk: Axis Primary Care'),
 'z8k-priv': ('img/2025/06/iCollab-Healthcare-15', 'Frosted glass, doors that close: iCollab Healthcare'),
 'z8k-air': ('img/2026/12/coastal-care-lab/site-08', 'Ductwork going in: Coastal Care Compounding Lab'),
 'z8k-pipe': ('maintenance/mnt-phase-two', 'Electrical rough-in: Origin Optometry phase two'),
 'z8k-reno': ('maintenance/mnt-origin-reception', 'Reception, open through phase two: Origin Optometry'),
 'z8k-plan': ('img/2021/09/Downloads', 'Construction drawing: exam rooms and clearances'),
 'z8k-comm': ('img/2021/08/Axis_care_clinic_04-1', 'Reception at handover: Axis Primary Care'),
 'z8k-om': ('img/2025/06/iCollab-Healthcare-10', 'Reception at handover: iCollab Healthcare'),
 'z8k-final': ('img/2021/09/Axis_care_clinic_10', 'Finished exam room: Axis Primary Care'),
}


def sizes(base):
    """(fmt, widths, jpg) for the best set of files a base has."""
    best = None
    for fmt in ('avif', 'webp', 'jpg'):
        ws = sorted({int(m.group(1)) for p in glob.glob(f'{base}-*.{fmt}') for m in [re.match(re.escape(base) + r'-(\d+)\.' + fmt + '$', p)] if m})
        if ws and (best is None or max(ws) > max(best[1]) or len(ws) > len(best[1])):
            best = (fmt, ws)
    jp = sorted(int(m.group(1)) for p in glob.glob(f'{base}-*.jpg') for m in [re.match(re.escape(base) + r'-(\d+)\.jpg$', p)] if m)
    assert best and jp, base
    j = max([w for w in jp if w <= 1440] or jp)
    return best[0], best[1], f'{base}-{j}.jpg'


def still(key, on, base, alt, tag):
    fmt, ws, jpg = sizes(base)
    w, h = Image.open(jpg).size
    src = ', '.join(f'{B}/{base}-{x}.{fmt} {x}w' for x in ws)
    alt = alt.replace('"', '&quot;')
    return (f'<span class="rc-v zs-rp{on}" data-k="{key}"><picture><source type="image/{fmt}" srcset="{src}" sizes="(min-width: 900px) 45vw, 100vw">'
            f'<img src="{B}/{jpg}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture>'
            f'<span class="zs-rp-t" aria-hidden="true">{tag}</span></span>')


def thumb(p):
    return Image.open(p).convert('L').resize((24, 16))


def diff(a, b):
    return sum(abs(x - y) for x, y in zip(a.getdata(), b.getdata()))


def lx_pick(page_dir, key, label, used):
    m = re.match(r'(.+?) at (.+?), slow camera move', label)
    room, job = m.group(1), m.group(2)
    cands = [k for k, v in POOL.items() if v[1] == room and v[2] == job]
    poster = os.path.join(page_dir, key + '.webp')
    if len(cands) > 1 and os.path.exists(poster):
        pt = thumb(poster)
        def score(k):
            fmt, ws, jpg = sizes(POOL[k][0]); im = Image.open(jpg).convert('L')
            W, H = im.size; c = im.crop((0, (H - W * 2 // 3) // 2, W, (H - W * 2 // 3) // 2 + W * 2 // 3)) if H > W * 2 // 3 else im
            return diff(pt, c.resize((24, 16)))
        cands.sort(key=score)
    pick = next((k for k in cands if k not in used and k not in NEVER), None)
    if pick is None:
        pick = next(k for k in SPARE if k not in used)
    return pick


def page(f):
    s = open(f).read()
    d = os.path.dirname(f)
    used = set(); n = 0
    def rep(m):
        nonlocal n
        cls, key, label = m.group(1), m.group(2), m.group(3)
        on = ' on' if cls.split()[-1] == 'on' else ''
        if key.startswith('lx-r'):
            k = lx_pick(d, key, label, used); used.add(k)
            base, room, job = POOL[k]
            tag = f'{room}: {job}'; alt = f'{room} at {job}'
        elif key in REEL:
            base, tag = REEL[key]; alt = tag.replace(': ', ' at ', 1)
        elif key in ALLC and ALLC[key][1][0][0].startswith('img:'):
            sh = ALLC[key][1][0]
            base = re.sub(r'-\d+\.jpg$', '', sh[0][4:]); tag = sh[4]; alt = tag.replace(': ', ' at ', 1)
        else:
            return m.group(0)
        if base in used and not key.startswith('lx-r'):
            print('  repeat photo', f, key, base)
        used.add(base); n += 1
        out = still(key, on, base, alt, tag)
        return out.replace('class="rc-v ', 'class="z8k-v ', 1) if cls.startswith('z8k') else out
    s2 = re.sub(r'<video class="con-vid ((?:rc|z8k)-v(?: on)?)" data-k="([^"]+)"[^>]*?aria-label="([^"]*)"[^>]*>.*?</video>', rep, s, flags=re.S)
    if n:
        s2 = re.sub(r'<style id="zs-rowphoto">.*?</style>', '', s2)
        s2 = s2.replace('</head>', CSS + '</head>', 1)
        open(f, 'w').write(s2)
    left = len(re.findall(r'<video class="con-vid (?:rc|z8k)-v', s2))
    print(f'{f}: {n} stills, {left} clips left')


if __name__ == '__main__':
    pages = sys.argv[1:] or sorted(p for p in glob.glob('**/index.html', recursive=True) if '_tools' not in p and 'marketing' not in p and not p.startswith('construction/'))
    for p in pages:
        if re.search(r'<video class="con-vid (?:rc|z8k)-v', open(p).read()):
            page(p)
