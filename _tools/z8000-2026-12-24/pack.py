"""PNG plans -> /img/2026/12/z8000/<name>-{480,960,1440}.avif + -1440.jpg"""
import os, glob
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
D = os.path.join(ROOT, 'img/2026/12/z8000'); os.makedirs(D, exist_ok=True)
for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'out/png/*.png'))):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGB')
    for w in (480, 960, 1440):
        r = im if w == 1440 else im.resize((w, w * 3 // 4), Image.LANCZOS)
        r.save(f'{D}/{n}-{w}.avif', quality=70)
    im.save(f'{D}/{n}-1440.jpg', quality=86, optimize=True, progressive=True)
print(len(os.listdir(D)))
