"""Maintenance page: tell the browser the true photo width so it picks a sharp file (was stretched 3-8%). Safe to re-run."""
import pathlib
p = pathlib.Path(__file__).resolve().parents[2] / 'maintenance/index.html'
s = o = p.read_text()
for n in ('Origin-71', 'Origin-48'):
    s = s.replace(f'srcset="/img/2021/09/{n}-480.avif 480w">',
                  f'srcset="/img/2021/09/{n}-480.avif 480w, /img/2021/09/{n}-800.avif 800w" sizes="(min-width: 900px) 50vw, 110vw">')
i = s.find('legend-physiotherapy-04-480.avif 480w')
j = s.find('>', i)
s = s[:i] + s[i:j].replace('45vw, 100vw', '52vw, 110vw') + s[j:]
if s != o: p.write_text(s)
print('changed' if s != o else 'nothing to do')
