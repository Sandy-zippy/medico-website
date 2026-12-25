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
        'IH06': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-06', 'IH03': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-03',
        '879': 'img/2026/06/AME02879-HDR', '878': 'img/2026/06/AME02878-HDR', '887': 'img/2026/06/AME02887-HDR', '792': 'img/2026/06/AME02792-HDR', '850': 'img/2026/06/AME02850-HDR', '855': 'img/2026/06/AME02855-HDR', '939': 'img/2026/06/AME02939-HDR', 'IH14': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-14-staged', 'IH11': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-11', 'D22': 'img/2023/01/Divine-Pharmacy-Medical-Clinic-22', 'D24': 'img/2023/01/Divine-Pharmacy-Medical-Clinic-24', 'D25': 'img/2023/01/Divine-Pharmacy-Medical-Clinic-25', 'C09': 'img/2021/09/Coastal_care_pharmacy_09-1', 'IH07': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-07', 'IH10': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-10', '837': 'img/2026/06/AME02837-HDR', '828': 'img/2026/06/AME02828-HDR', 'VIDA': 'img/2026/11/vida/vida-medical-clinic-vancouver-corridor'}
import glob, re
for arg in sys.argv[1:]:
    k, src = arg.split('=', 1); b = JOBS[k]
    big = Image.open(src).convert('RGB')
    def at(w): return big if w == big.width else big.resize((w, round(big.height * w / big.width)), Image.LANCZOS)
    done = []
    for p in sorted(glob.glob(f'{R}/{b}-*.*')):                     # rewrite every size this base is served at
        m = re.fullmatch(re.escape(f'{R}/{b}-') + r'(\d+)\.(jpg|avif)', p)
        if not m: continue
        w = int(m.group(1))
        if w > big.width: continue
        at(w).save(p, quality=86 if m.group(2) == 'jpg' else 68, **({'optimize': True, 'progressive': True} if m.group(2) == 'jpg' else {}))
        done.append(os.path.basename(p))
    print(done)
    print('done', k, b, big.size)
