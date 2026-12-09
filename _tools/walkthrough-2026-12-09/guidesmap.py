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
num = 0
for name, href, guides in GROUPS:
    items = ''
    for h, t, d in guides:
        num += 1
        items += (f'<li><a class="gm-a" href="{h}"><i>{num:02d}</i><span class="gm-t"><b>{t}</b><span>{d}</span></span>'
                  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></li>')
    rows.append(f'<article class="gm-g"><a class="gm-for" href="{href}"><small>Service</small>{name}</a><ul>{items}</ul></article>')
new = ('<section class="gi"><div class="wrap"><h2 id="guides">Guides by service</h2>'
       '<p class="gm-lead">Every guide sits under the Clean Room service it explains. Start with your service, then read the guide.</p>'
       '<div class="gm-grid">' + ''.join(rows) + '</div></div></section>')
s, n = re.subn(r'<section class="gi"><div class="wrap"><h2 id="guides">.*?</section>', new, s, count=1, flags=re.S)
assert n == 1, 'guides section not found'

i = s.find('<section class="zh'); j = s.find('</section>', i)
h = s[i:j]
old = re.findall(r'<img src="(' + B + r'/img/2021/09/Coastal_care_pharmacy_[^"]+)"', h)
for k, u in enumerate(old):
    assert (ROOT / FAN[k]).exists(), FAN[k]
    h = h.replace(f'<img src="{u}"', f'<img src="{B}/{FAN[k]}"', 1)
s = s[:i] + h + s[j:]

CSS = ('<style id="zs-guidesmap">.gi{padding-block:clamp(56px,7vw,104px)}.gi .wrap{max-width:1200px}'
       '.gi h2{margin:0 0 10px}.gi .gm-lead{margin:0 0 clamp(28px,3.5vw,48px);color:var(--ink-2,#5b6675);max-width:58ch;font-size:1.05rem;line-height:1.6}'
       '.gi .gm-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(16px,2vw,24px)}'
       '.gi .gm-g{background:#f4f7fb;border:1px solid #e3e9f1;border-radius:18px;padding:clamp(22px,2.4vw,32px);display:flex;flex-direction:column}'
       '.gi .gm-for{display:block;font:600 clamp(1.15rem,1.6vw,1.4rem)/1.25 var(--display);color:var(--ink,#0b1a33);text-decoration:none;padding-bottom:18px;border-bottom:1px solid #dfe6ef}'
       '.gi .gm-for small{display:block;font:400 .7rem/1.4 Michroma,var(--display),sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#1A73BB;margin-bottom:8px}'
       '.gi .gm-for:hover{color:#1A73BB}.gi .gm-g ul{list-style:none;margin:0;padding:0;border:0}.gi .gm-g li{border:0;margin:0}'
       '.gi .gm-a{display:grid;grid-template-columns:auto 1fr auto;gap:14px;align-items:start;padding:18px 0 4px;color:inherit;text-decoration:none}'
       '.gi .gm-g li+li .gm-a{border-top:1px solid #e6ecf3;margin-top:14px}'
       '.gi .gm-a i{font:600 .8rem/1.9 var(--display);font-style:normal;color:#1A73BB}'
       '.gi .gm-t b{display:block;font:600 1.05rem/1.35 var(--display);color:var(--ink,#0b1a33)}.gi .gm-t span{display:block;margin-top:4px;color:var(--ink-2,#5b6675);font-size:.95rem;line-height:1.5}'
       '.gi .gm-a svg{width:20px;height:20px;margin-top:3px;fill:none;stroke:#1A73BB;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;transition:transform .2s}'
       '.gi .gm-a:hover b{color:#1A73BB}.gi .gm-a:hover svg{transform:translateX(4px)}'
       '@media(max-width:820px){.gi .gm-grid{grid-template-columns:1fr}}</style>')
s = re.sub(r'<style id="zs-guidesmap">.*?</style>', '', s)
s = s.replace('</head>', CSS + '</head>', 1)
f.write_text(s)
print('guides grouped by service; banner photos swapped:', len(old))
