"""Sandy 9 Dec: "Clean room guides... if it's an SEO play, it needs to be done properly. If they're sub
pages, it needs to be mapped to those sub pages." And: "not sure what you are showing in these cards in
the banner" (the fan showed retail Coastal Care Pharmacy photos on a Clean Room page).

1. Guides index: each guide now sits under the service page it supports, with a link to that page
   (hub -> service -> guide, and guide <- service already link both ways in the bodies).
2. Guides banner fan: real Clean Room / compounding photos only (Humble hood room + Coastal Care lab).
Idempotent; run after banner2 and clips-play.
"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website'
X = B + '/pharmacy-clean-rooms/'
G = X + 'guides/'

GROUPS = [
    ('Sterile compounding rooms', X + 'sterile-compounding/', [
        (G + 'napra-cleanroom-requirements/', 'NAPRA Clean Room requirements', 'ISO classes, air changes, pressures, exhaust and certification, in plain terms.'),
        (G + 'usp-797-vs-napra/', 'USP 797 vs NAPRA', 'Which Clean Room rules apply in Canada.'),
    ]),
    ('Compounding Pharmacy design-build', X + 'compounding-pharmacy-design-build/', [
        (G + 'pharmacy-renovation-approval/', 'CPBC renovation approval', 'The College’s change-of-layout steps for Clean Rooms and labs.'),
    ]),
    ('Certification and commissioning', X + 'certification-commissioning/', [
        (G + 'cleanroom-project-timeline/', 'How long a Clean Room takes', 'Design, College approval, long-lead items and certification.'),
    ]),
    ('Hospital Pharmacy upgrades', X + 'hospital-pharmacy/', [
        (G + 'hospital-pharmacy-phasing/', 'Hospital Pharmacy phasing', 'How to keep compounding during a NAPRA upgrade.'),
        (B + '/csa-z8000-standard/', 'CSA Z8000 for Pharmacies', 'What the healthcare facility standard asks of a Pharmacy.'),
    ]),
]

FAN = ['img/2026/06/AME02901-HDR-1440.jpg', 'img/2026/12/coastal-care-lab/site-01-1440.jpg', 'img/2026/12/coastal-care-lab/site-02-1440.jpg',
       'img/2026/12/coastal-care-lab/site-07-1320.jpg', 'img/2026/12/coastal-care-lab/site-06-960.jpg']

f = ROOT / 'pharmacy-clean-rooms/guides/index.html'
s = f.read_text()

rows = []
for name, href, guides in GROUPS:
    items = ''.join(f'<li><a class="gi-a" href="{h}"><b>{t}</b><span>{d}</span></a></li>' for h, t, d in guides)
    rows.append(f'<div class="gm-g"><p class="gm-for">For <a href="{href}">{name}</a></p><ul>{items}</ul></div>')
new = ('<section class="gi"><div class="wrap"><h2 id="guides">Guides by service</h2>'
       '<p class="gm-lead">Each guide answers the questions behind one of our Clean Room services.</p>' + ''.join(rows) + '</div></section>')
s, n = re.subn(r'<section class="gi"><div class="wrap"><h2 id="guides">.*?</section>', new, s, count=1, flags=re.S)
assert n == 1, 'guides section not found'

i = s.find('<section class="zh'); j = s.find('</section>', i)
h = s[i:j]
old = re.findall(r'<img src="(' + B + r'/img/2021/09/Coastal_care_pharmacy_[^"]+)"', h)
for k, u in enumerate(old):
    assert (ROOT / FAN[k]).exists(), FAN[k]
    h = h.replace(f'<img src="{u}"', f'<img src="{B}/{FAN[k]}"', 1)
s = s[:i] + h + s[j:]

CSS = ('<style id="zs-guidesmap">.gi .gm-lead{margin:0 0 clamp(24px,3vw,40px);color:var(--ink-2,#5b6675);max-width:56ch}'
       '.gi .gm-g{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);column-gap:var(--s-9,64px);padding-block:22px;border-top:1px solid var(--line,#e3e8ef)}'
       '.gi .gm-g ul{margin:0;padding:0;list-style:none;border-top:0}.gi .gm-g li:last-child{border-bottom:0}.gi .gm-g .gi-a{padding-top:0}.gi .gm-g li+li .gi-a{padding-top:16px}.gi .gm-for{margin:0;font:600 1rem/1.3 var(--display);color:var(--ink,#0b1b2e)}'
       '.gi .gm-for a{color:inherit;text-decoration:underline;text-underline-offset:4px;text-decoration-color:var(--primary,#1A73BB)}'
       '@media(max-width:820px){.gi .gm-g{display:block}.gi .gm-for{margin-bottom:8px}}</style>')
s = re.sub(r'<style id="zs-guidesmap">.*?</style>', '', s)
s = s.replace('</head>', CSS + '</head>', 1)
f.write_text(s)
print('guides grouped by service; banner photos swapped:', len(old))
