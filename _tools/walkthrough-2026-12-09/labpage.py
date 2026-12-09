"""Sandy 9 Dec: the Coastal Care Compounding Lab page's banner showed Coastal Care PHARMACY photos
(the 2020 retail Pharmacy job). A Compounding Lab is not a Pharmacy: the banner now shows only the
lab's own site photos. site-05 has a person in it and site-01/06/09 are used lower on the page, so the
banner uses site-02, 07, 08 and the 01c crop. Idempotent; run after banner2 and clips-play.
"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website/'
L = B + 'img/2026/12/coastal-care-lab/'
SWAP = {
    'img/2021/09/Coastal_care_pharmacy_09-1-1440.jpg': 'site-02-1440.jpg',
    'img/2021/09/Coastal_care_pharmacy_02-1-1440.jpg': 'site-07-1320.jpg',
    'img/2021/09/Coastal_care_pharmacy_10-1-1440.jpg': 'site-08-1200.jpg',
    'img/2021/09/Coastal_care_pharmacy_07-1-1440.jpg': 'site-01c-840.jpg',
}
f = ROOT / 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html'
s = f.read_text()
i = s.find('<section class="zh'); j = s.find('</section>', i)
h = s[i:j]
n = 0
for a, b in SWAP.items():
    assert (ROOT / ('img/2026/12/coastal-care-lab/' + b)).exists(), b
    n += h.count(B + a)
    h = h.replace(B + a, L + b)
s = s[:i] + h + s[j:]
s = re.sub(r'(<p class="zh-kick"[^>]*>)Pharmacy Clean Rooms', r'\1Compounding Lab', s)
f.write_text(s)
print('lab banner photos swapped:', n)
