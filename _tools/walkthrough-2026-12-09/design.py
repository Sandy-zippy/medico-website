"""Sandy 9 Dec 8:26 PM IST: Design page internal sections get real pictures that match the copy,
not videos. Architectural design keeps its clip. Idempotent; run after clips-play.
- Planning: Medico's real V4 space plan ("The one shown went to a fourth version").
- Interior design: the real countertop finish board ("like the countertop options here").
- Engineering and permits: a real Medico permit drawing (exam rooms, washroom, clearances).
"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website'
P = {
 'des-plan': ('img/design/des-space-plan-v4', [480, 960, 1440, 2160], 'img/design/des-space-plan-v4-1440.jpg', 2160, 1440,
              "Medico's V4 space plan for a ten-exam-room medical clinic: exam rooms, reception, waiting and staff areas"),
 'des-int': ('img/2021/10/interior-design', [480, 960], 'img/2021/10/interior-design-960.jpg', 960, 737,
             'Medico finish board: countertop options side by side with the colour palette'),
 'des-eng': ('img/2021/09/Downloads', [480, 960, 1440, 2048, 2548], 'img/2021/09/Downloads-1440.jpg', 1440, 913,
             'Medico permit drawing: exam rooms, staff washroom, sinks and clearances dimensioned'),
}
f = ROOT / 'design/index.html'
s = f.read_text()
n = 0
for key, (base, ws, jpg, w, h, alt) in P.items():
    src = ', '.join(f'{B}/{base}-{x}.avif {x}w' for x in ws)
    pic = (f'<picture class="zs-desimg" style="background:#fff"><source type="image/avif" srcset="{src}" sizes="(min-width: 900px) 40vw, 100vw">'
           f'<img src="{B}/{jpg}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture>')
    s, k = re.subn(r'<video data-anim="' + B + r'/design/' + key + r'\.anim\.webp".*?</video>', pic, s, flags=re.S)
    n += k
if 'id="zs-desimg"' not in s:
    s = s.replace('</head>', '<style id="zs-desimg">.sc-doc .zs-desimg,.sc-doc .zs-desimg img{display:block;width:100%;height:auto!important;aspect-ratio:3/2;object-fit:contain;background:#fff}</style></head>', 1)
f.write_text(s)
print('design: videos replaced', n)
