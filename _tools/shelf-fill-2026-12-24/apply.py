"""24 Dec 2026: put the shelf-filled photos on the site at every size.
Source = the real photo from commit 28cfed4c (before the 8 Dec AI fill). The 1440 frame is filled by fill.py;
2048/2560 keep the real high-res photo and take only the filled shelf area, scaled up.
Run: python3 stock.py /tmp/sf/stock 18 10 ; python3 apply.py"""
import os, subprocess, io, json
import numpy as np, cv2
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '..', '..'))
JOBS = {'452': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-05', '455': 'img/2024/08/iHealth-45619-Yale-Rd-Chilliwack-08',
        '416': 'img/2026/06/AME02800-HDR', '422': 'img/2026/06/AME02816-HDR'}
def old(path):
    return Image.open(io.BytesIO(subprocess.run(['git', '-C', R, 'show', '28cfed4c:' + path], capture_output=True, check=True).stdout)).convert('RGB')
W = '/tmp/sf/apply'; os.makedirs(W, exist_ok=True)
for k, b in JOBS.items():
    o = old(b + '-1440.jpg'); o.save(f'{W}/orig_{k}.jpg', quality=97)
    sp = json.load(open(f'{H}/specs/{k}.json')); sp['src'] = f'{W}/orig_{k}.jpg'
    json.dump(sp, open(f'{W}/{k}.json', 'w'))
    subprocess.run(['python3', f'{H}/fill.py', f'{W}/{k}.json', f'{W}/t{k}.jpg'], check=True)
    f = Image.open(f'{W}/t{k}.jpg').convert('RGB')
    a, c = np.asarray(o).astype(np.float32), np.asarray(f).astype(np.float32)
    m = (cv2.GaussianBlur(np.abs(a - c).max(2), (0, 0), 2) > 5).astype(np.uint8)
    m = cv2.dilate(m, np.ones((9, 9), np.uint8)).astype(np.float32)
    f.save(f'{R}/{b}-1440.jpg', quality=86, optimize=True, progressive=True)
    for w in (480, 960, 1440):
        f.resize((w, round(f.height * w / f.width)), Image.LANCZOS).save(f'{R}/{b}-{w}.avif', quality=68)
    for w in (2048, 2560):
        p = f'{b}-{w}.avif'
        if not os.path.exists(f'{R}/{p}'): continue
        big = old(p); bs = big.size
        up = np.asarray(f.resize(bs, Image.LANCZOS)).astype(np.float32)
        mm = cv2.GaussianBlur(cv2.resize(m, bs, interpolation=cv2.INTER_LINEAR), (0, 0), 1.5)[..., None]
        out = np.asarray(big).astype(np.float32) * (1 - mm) + up * mm
        Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(f'{R}/{p}', quality=68)
    print('done', k, b, int(m.mean() * 100), '% of frame filled')
