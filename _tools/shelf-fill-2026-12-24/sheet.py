"""Before/after sheet: real photo (28cfed4c) left, filled photo on the site right."""
import sys
from PIL import Image, ImageDraw, ImageFont
W = '/tmp/sf/apply'; out = sys.argv[1]
rows = [('452', 'iHealth Chilliwack, dispensary'), ('416', 'Humble Langley, front counter'),
        ('422', 'Humble Langley, pickup counter'), ('455', 'iHealth Chilliwack, back wall')]
TW = 900; pad = 24; head = 46
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
except Exception: F = ImageFont.load_default()
tiles = []
for k, name in rows:
    a = Image.open(f'{W}/orig_{k}.jpg'); b = Image.open(f'{W}/t{k}.jpg')
    h = round(a.height * TW / a.width)
    if h > 1000: a = a.crop((0, 0, a.width, round(a.width * 1000 / TW))); b = b.crop((0, 0, b.width, a.height)); h = 1000
    tiles.append((name, a.resize((TW, h), Image.LANCZOS), b.resize((TW, h), Image.LANCZOS)))
H = sum(t[1].height + head + pad for t in tiles) + 70
S = Image.new('RGB', (TW * 2 + pad * 3, H), (245, 244, 240)); d = ImageDraw.Draw(S)
d.text((pad, 20), 'BEFORE  (real photo, empty shelves)', fill=(90, 90, 90), font=F)
d.text((TW + pad * 2, 20), 'AFTER  (stock made in 3D code, no fake words)', fill=(20, 110, 60), font=F)
y = 70
for name, a, b in tiles:
    d.text((pad, y + 8), name, fill=(30, 30, 30), font=F); y += head
    S.paste(a, (pad, y)); S.paste(b, (TW + pad * 2, y)); y += a.height + pad
S.save(out, quality=88)
