"""Sandy 9 Dec: Maintenance "the background clip is shitting everything up... Remove videos. We would be
doing static." The banner clip (a 720 px reel blown up to full width) becomes a sharp still of a
finished Medico reception, with no timeline. Row clips are swapped by rowphotos.py (run that too).
Idempotent; run after banner2 and clips-play.
"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website'
base = 'img/2024/03/Mt-Pleasant-Optometry-13-1'
f = ROOT / 'maintenance/index.html'
s = f.read_text()
src = ', '.join(f'{B}/{base}-{w}.avif {w}w' for w in (960, 1440, 2048, 2560))
pic = (f'<picture class="zb-v on"><source type="image/avif" srcset="{src}" sizes="100vw">'
       f'<img src="{B}/{base}-1440.jpg" alt="" width="1440" height="960" loading="eager" decoding="async" style="object-position:40% 55%"></picture>'
       f'<span class="zts" style="position:absolute;right:4%;bottom:7%;z-index:3;font:500 13px/1 var(--display);color:rgb(255 255 255/.8)">Reception: Mt. Pleasant Optometry</span>')
s = s.replace('<span class="zt">Reception: Mt. Pleasant Optometry</span>', pic.split('</picture>')[1])
s, n = re.subn(r'<video class="con-vid zh-v zb-v on" data-k="mnt-hero".*?</video><div class="ztl".*?</i></i></div>', pic, s, flags=re.S)
f.write_text(s)
print('maintenance banner -> still:', n, '| videos left:', s.count('<video'))
