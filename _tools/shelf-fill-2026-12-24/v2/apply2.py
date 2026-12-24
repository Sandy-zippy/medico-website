"""24 Dec 2026, v2: write the 3D-stocked photos at every size the site serves.
Input: the finished composite at the largest size (fin.py output, F<key>.jpg), output: every size of the base.
python3 apply2.py KEY=/path/F.jpg ..."""
import os, sys
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
JOBS = {'452': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-05', '455': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-08',
        '416': 'img/2026/06/AME02800-HDR', '422': 'img/2026/06/AME02816-HDR', '262': 'img/2023/01/Divine-Pharmacy-Medical-Clinic-02',
        '459': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-12', '456': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-13',
        '290': 'img/2023/01/Divine-Pharmacy-Medical-Clinic-27', '291': 'img/2023/01/Divine-Pharmacy-Medical-Clinic-26',
        '815': 'img/2026/06/AME02815-HDR', '175': 'img/2023/01/Divine-Pharmacy-Medical-Clinic-03',
        '808': 'img/2026/06/AME02808-HDR', '823': 'img/2026/06/AME02823-HDR', '836': 'img/2026/06/AME02836-HDR',
        'IH06': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-06', 'IH03': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-03'}
for arg in sys.argv[1:]:
    k, src = arg.split('=', 1); b = JOBS[k]
    big = Image.open(src).convert('RGB')
    def at(w): return big if w == big.width else big.resize((w, round(big.height * w / big.width)), Image.LANCZOS)
    at(1440).save(f'{R}/{b}-1440.jpg', quality=86, optimize=True, progressive=True)
    for w in (480, 960, 1440, 2048, 2560):
        p = f'{R}/{b}-{w}.avif'
        if w > 1440 and not os.path.exists(p): continue
        at(w).save(p, quality=68)
    print('done', k, b, big.size)
