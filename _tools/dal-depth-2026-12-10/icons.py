#!/usr/bin/env python3
"""A pictogram on every "Built to the rules" card (sb-grid) on the clinic type pages and the Labs hub (Sandy 10 Dec:
people don't read, every section needs design elements). Idempotent. Run from the repo root, after sectorrules.py / labfill.py."""
import re
W, L, M, D = '#fff', '#bfe2fb', '#7cc0f0', '#0C4379'
def r(x, y, w, h, f=W, rx=2): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}"/>'
def c(x, y, rad, f=W): return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{f}"/>'
def p(d, f=W): return f'<path d="{d}" fill="{f}"/>'
CHK = '<path d="M17 24.500l5 5l9.500-11" fill="none" stroke="#1A73BB" stroke-width="3.500" stroke-linecap="round" stroke-linejoin="round"/>'
I = {
 'badge': c(24, 21, 12) + p('M17 30l-3 10l10-5l10 5l-3-10z', L) + '<path d="M18.500 21l4 4l7.500-8.500" fill="none" stroke="#1A73BB" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
 'level': r(10, 28, 7, 10, L) + r(20.500, 20, 7, 18, M) + r(31, 11, 7, 27),
 'person': c(24, 16, 7) + r(11, 26, 26, 13, W, 6.500) + r(21, 30, 6, 2.500, '#1A73BB', 1) + r(22.750, 28.250, 2.500, 6, '#1A73BB', 1),
 'team': c(15, 19, 5, L) + c(33, 19, 5, L) + c(24, 16, 6) + r(7, 27, 34, 12, L, 6) + r(14, 25, 20, 14, W, 7),
 'doc': r(13, 9, 22, 30, W, 3) + r(17, 15, 14, 2.500, '#1A73BB', 1) + r(17, 20.500, 14, 2.500, M, 1) + r(17, 26, 9, 2.500, M, 1) + c(29, 32, 4.500, D),
 'find': r(9, 11, 24, 20, L, 3) + r(13, 15, 7, 6, W, 1) + r(22, 15, 7, 12, W, 1) + c(30, 29, 8, W) + c(30, 29, 4.500, '#1A73BB') + '<rect x="35" y="33" width="4" height="9" rx="2" fill="#fff" transform="rotate(-45 37 37.500)"/>',
 'zones': r(9, 9, 14, 14, W, 3) + r(25, 9, 14, 14, L, 3) + r(9, 25, 14, 14, L, 3) + r(25, 25, 14, 14, M, 3),
 'oneway': r(7, 17, 9, 14, L) + r(32, 17, 9, 14, W) + p('M19 16l10 8l-10 8z'),
 'sink': r(8, 24, 32, 13, W, 4) + r(12, 27, 24, 6, M, 3) + r(22, 10, 4, 14, L, 2) + r(22, 10, 12, 4, L, 2) + r(30, 12, 4, 6, L, 2),
 'handsink': r(10, 26, 28, 11, W, 4) + r(22, 12, 4, 14, L, 2) + r(22, 12, 10, 4, L, 2) + c(30, 21, 2, W) + c(30, 25.500, 1.600, W),
 'counter': r(7, 15, 34, 5, W, 2) + r(10, 22, 13, 16, L, 2) + r(25, 22, 13, 16, L, 2) + r(19, 28, 2, 5, '#1A73BB', 1) + r(27, 28, 2, 5, '#1A73BB', 1),
 'shield': p('M24 8l13 5v10c0 8-5.500 13.500-13 17c-7.500-3.500-13-9-13-17V13z') + c(24, 23, 3.500, '#1A73BB') + p('M24 23l-6-7h12zM24 23l-6 7h12z', M) + c(24, 23, 2.200, '#1A73BB'),
 'eye': p('M6 24c5-8 11-11 18-11s13 3 18 11c-5 8-11 11-18 11S11 32 6 24z') + c(24, 24, 7, '#1A73BB') + c(24, 24, 3, L),
 'lane': r(7, 12, 34, 24, L, 3) + r(10, 15, 9, 18, W, 2) + r(12.500, 18, 4, 2.500, '#1A73BB', 1) + r(13, 22.500, 3, 2, '#1A73BB', 1) + r(13.500, 26, 2, 1.500, '#1A73BB', 1) + r(31, 22, 7, 9, W, 2) + r(22, 23, 7, 2, M, 1),
 'scan': r(8, 14, 32, 22, W, 4) + c(24, 25, 7, '#1A73BB') + c(24, 25, 3.500, L) + r(13, 10, 9, 5, L, 2) + c(35, 19, 1.800, M),
 'glasses': c(15, 26, 8, W) + c(33, 26, 8, W) + c(15, 26, 4.500, '#1A73BB') + c(33, 26, 4.500, '#1A73BB') + r(21, 24, 6, 3, W, 1.500) + r(5, 18, 4, 9, L, 2) + r(39, 18, 4, 9, L, 2),
 'lens': c(24, 25, 13, L) + c(24, 25, 8.500, W) + p('M24 18c3 4 4.500 6 4.500 8a4.500 4.500 0 0 1-9 0c0-2 1.500-4 4.500-8z', '#1A73BB'),
 'wheel': c(24, 24, 15, W) + c(24, 24, 9, '#1A73BB') + c(24, 24, 4, L) + r(5, 37, 38, 4, L, 2),
 'area': r(10, 10, 28, 28, L, 3) + r(10, 10, 9, 3, W, 1) + r(10, 10, 3, 9, W, 1) + r(29, 35, 9, 3, W, 1) + r(35, 29, 3, 9, W, 1) + r(18, 22, 12, 4, W, 2),
 'worktop': r(7, 18, 34, 6, W, 2) + r(10, 26, 28, 12, L, 2) + r(13, 11, 5, 7, M, 1) + r(20, 13, 8, 5, W, 1) + r(31, 10, 4, 8, M, 1),
 'dsink': r(7, 20, 34, 16, W, 4) + r(10, 23, 12, 10, M, 2) + r(26, 23, 12, 10, M, 2) + r(22, 9, 4, 12, L, 2) + r(16, 9, 16, 4, L, 2),
 'fridge': r(13, 7, 22, 34, W, 4) + r(13, 20, 22, 2, '#1A73BB', 0) + r(17, 11, 2.500, 6, M, 1) + r(17, 25, 2.500, 9, M, 1) + c(29, 13, 2, M),
 'door': r(12, 8, 24, 32, L, 3) + r(15, 11, 18, 29, W, 2) + c(29, 26, 2.200, '#1A73BB') + r(19, 15, 10, 6, M, 1),
 'shelf': r(8, 9, 32, 3, W, 1) + r(8, 22, 32, 3, W, 1) + r(8, 35, 32, 3, W, 1) + r(11, 13, 6, 9, L, 1) + r(19, 15, 5, 7, M, 1) + r(26, 13, 9, 9, L, 1) + r(12, 27, 9, 8, M, 1) + r(24, 26, 5, 9, L, 1) + r(31, 28, 6, 7, L, 1),
 'isolate': r(8, 10, 32, 28, L, 3) + r(11, 13, 12, 22, W, 2) + r(27, 13, 10, 22, M, 2) + r(23, 10, 4, 28, D, 0),
 'kennel': r(8, 10, 32, 28, W, 3) + ''.join(r(x, 13, 2.500, 22, '#1A73BB', 1) for x in (14, 20, 26, 32)) + r(8, 22, 32, 3, L, 0),
 'pos': r(15, 15, 18, 18, W, 3) + p('M24 5l5 7H19zM24 43l-5-7h10zM5 24l7-5v10zM43 24l-7 5V19z', L),
 'neg': r(15, 15, 18, 18, W, 3) + p('M24 13l-5-7h10zM24 35l5 7H19zM13 24l-7 5V19zM35 24l7-5v10z', M),
 'flask': p('M20 8h8v3h-1.500v9l9 15a3 3 0 0 1-2.600 4.500H15.100A3 3 0 0 1 12.500 35l9-15v-9H20z') + p('M17.500 30h13l3 5.500a1 1 0 0 1-.900 1.500H15.400a1 1 0 0 1-.900-1.500z', M),
 'nowater': p('M24 8c7 9 10 13.500 10 18a10 10 0 0 1-20 0c0-4.500 3-9 10-18z') + '<rect x="6" y="22" width="36" height="4.500" rx="2.250" fill="#0C4379" stroke="#1A73BB" stroke-width="1.500" transform="rotate(-40 24 24)"/>',
 'hood': r(9, 8, 30, 9, W, 2) + r(9, 19, 3.500, 14, L, 1) + r(35.500, 19, 3.500, 14, L, 1) + r(14, 19, 20, 9, M, 1) + r(7, 33, 34, 4, W, 1.500) + r(11, 37, 26, 4, L, 1),
 'gauge': p('M6 31a18 18 0 0 1 36 0z') + p('M12 31a12 12 0 0 1 24 0z', '#1A73BB') + '<rect x="22.500" y="15" width="3" height="16" rx="1.500" fill="#fff" transform="rotate(35 24 31)"/>' + c(24, 31, 3.500, L) + r(8, 34, 32, 4, L, 2),
}
MAP = {'Accredited before the first procedure': 'badge', 'The sedation sets the level': 'level', 'A physician leads it': 'person', 'A full design team': 'team', 'CSA standards from day one': 'doc', 'The site is checked first': 'find',
 'Sterilization in four zones': 'zones', 'One way, dirty to clean': 'oneway', 'A sink built for instruments': 'sink', 'Hand sinks at the doors': 'handsink', 'Counters that clean flat': 'counter', 'X-ray planned before walls': 'shield',
 'Pretest': 'eye', 'Exam lanes': 'lane', 'Imaging': 'scan', 'Frame wall and dispensing': 'glasses', 'Contact lens teaching': 'lens', 'Edging lab': 'wheel',
 'At least 160 sq ft': 'area', '30 sq ft of clear counter': 'worktop', 'A double stainless sink': 'dsink', 'A refrigerator': 'fridge', 'A private consultation area': 'door', 'Products close to the pharmacist': 'shelf',
 'Accredited before opening': 'badge', 'Approval to operate': 'doc', 'Private exam rooms': 'door', 'Isolation away from traffic': 'isolate', 'Kennel partitions': 'kennel', 'A sink in treatment': 'sink',
 'Sterile Clean Room': 'pos', 'Hazardous Clean Room': 'neg', 'Non-sterile rooms': 'flask', 'No water in the Clean Room': 'nowater', 'Hoods that run all day': 'hood', 'Tested twice a year': 'gauge'}
PAGES = ['medical-clinic', 'dental-clinic', 'optometry-clinic', 'pharmacy-clinic', 'veterinary-clinic-construction', 'pharmacy-clean-rooms']
def svg(k): return f'<svg class="sb-ic" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="12" fill="#1A73BB"/>{I[k]}</svg>'
for pg in PAGES:
    f = pg + '/index.html'; h = open(f, encoding='utf-8').read()
    h = re.sub(r'<svg class="sb-ic".*?</svg>', '', h, flags=re.S); n = 0
    def put(m):
        global n
        k = MAP.get(re.sub(r'<[^>]+>', '', m.group(3)).strip())
        if not k: return m.group(0)
        n += 1; return f'{m.group(1)}{svg(k)}{m.group(2)}<h3>{m.group(3)}</h3>'
    h = re.sub(r'(<li>)(<b>\d\d</b>)<h3>(.*?)</h3>', put, h)
    open(f, 'w', encoding='utf-8').write(h); print(pg, n)
