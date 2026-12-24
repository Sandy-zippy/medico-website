"""Cornerstone page: add 8 graded photos from the Dec 2026 shoot to "Closer in". Safe to re-run."""
import pathlib
R = pathlib.Path(__file__).resolve().parents[2]
P = R / 'portfolio-2/cornerstone-pediatric-langley-bc/index.html'
S = R / 'sitemap.xml'
C = 'data-astro-cid-46fmlofg'
NEW = [(16, '168,168,168', 'exam room with a full-height window and exam table'),
       (17, '184,184,168', 'exam room with a desk and blue exam table'),
       (18, '184,184,184', 'corner exam room with wall-mounted diagnostic set'),
       (19, '184,168,168', 'corridor window beside an exam room'),
       (20, '168,168,168', 'exam room desk and seating by the window'),
       (21, '168,168,152', 'corridor and exam room side by side'),
       (22, '184,184,168', 'exam room with a desk and exam table'),
       (23, '184,168,168', 'corridor with the weighing station')]
GRID = [('1', '2 / span 5'), ('0.4', '8 / span 5'), ('1.4', '1 / span 5'), ('0.7', '6 / span 5'),
        ('1', '3 / span 5'), ('0.4', '9 / span 4'), ('1.4', '1 / span 6'), ('0.7', '7 / span 6')]
s = P.read_text()
if 'img/2026/12/Cornerstone' in s:
    raise SystemExit('nothing to do')
out = ''
for (n, bg, alt), (sp, gc) in zip(NEW, GRID):
    b = f'/img/2026/12/Cornerstone-Pediatric-{n}'
    ss = ', '.join(f'{b}-{w}.avif {w}w' for w in (480, 960, 1440, 2048, 2400))
    out += (f'<figure class="lt-item" data-speed="{sp}" style="--gc:{gc}" {C}> <a href="{b}-2400.avif" data-lb data-cursor="view" '
            f'aria-label="Open photo {n} of 23" style="max-width:min(1600px, calc(70svh * 1.5))" {C}> <picture class style="background:rgb({bg});">'
            f'<source type="image/avif" srcset="{ss}" sizes="(min-width: 1025px) 520px, 86vw"><img src="{b}-1440.jpg" alt="Cornerstone Pediatric, {alt}" '
            f'width="2400" height="1600" loading="lazy" decoding="async" fetchpriority="auto"></picture> </a> </figure>')
def sub(s, a, b, n=1):
    assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)
s = s.replace(' of 15"', ' of 23"')
s = sub(s, f'<dt {C}>Photos</dt><dd {C}>15</dd>', f'<dt {C}>Photos</dt><dd {C}>23</dd>')
i = s.index('alt="Cornerstone Pediatric, photo 15"'); i = s.index('</figure>', i) + 9
P.write_text(s[:i] + out + s[i:])
m = S.read_text()
i = m.index('/portfolio-2/cornerstone-pediatric-langley-bc/</loc>'); j = m.index('</url>', i); k = m.rindex('</image:image>', i, j) + 14
S.write_text(m[:k] + ''.join(f'<image:image><image:loc>https://themedicogroup.com/img/2026/12/Cornerstone-Pediatric-{n}-1440.jpg</image:loc></image:image>' for n, *_ in NEW) + m[k:])
print('added', len(NEW))
