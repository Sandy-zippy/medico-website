# Replace every size/format variant of each site image with the approved fill, same names + dims.
import csv, sys, glob, os, re
from PIL import Image, ImageOps
root, tool = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(os.path.join(tool, 'map.csv'))))
done, miss = 0, []
for r in rows:
    src = (r.get('source') or '').strip().lstrip('/')
    if not src or src.startswith('#') or 'UNMAPPED' in src.upper():
        miss.append(r['id']); continue
    src = re.sub(r'^medico-website/', '', src)
    vars_ = [p for p in glob.glob(os.path.join(root, src + '*'))
             if re.fullmatch(re.escape(os.path.basename(src)) + r'-(\d{3,4})\.(jpg|jpeg|avif|webp|png)', os.path.basename(p))]
    if not vars_:
        miss.append(r['id'] + ':novars'); continue
    im = ImageOps.exif_transpose(Image.open(os.path.join(tool, 'in', r['file']))).convert('RGB')
    for p in vars_:
        old = Image.open(p); w, h = old.size
        if abs(im.width / im.height - w / h) > 0.02:
            print('ASPECT', r['id'], p, im.size, (w, h))
        out = im.resize((w, h), Image.LANCZOS)
        ext = p.rsplit('.', 1)[1].lower()
        if ext in ('jpg', 'jpeg'): out.save(p, quality=85, optimize=True, progressive=True)
        elif ext == 'avif': out.save(p, quality=60)
        elif ext == 'webp': out.save(p, quality=82)
        else: out.save(p)
    done += 1
print('replaced', done, 'missing', miss)
