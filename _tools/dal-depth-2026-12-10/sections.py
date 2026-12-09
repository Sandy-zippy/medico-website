#!/usr/bin/env python3
"""Design elements on the last text-only sections (Sandy 10 Dec): material swatches on the Millwork comparison, a site photo
beside the Compounding Lab questions, pictogram tiles on its "Keep reading". Idempotent. Run from the repo root, last."""
import re, importlib.util, os
spec = importlib.util.spec_from_file_location('ic', os.path.join(os.path.dirname(__file__), 'icons.py'))
# icons.py rewrites pages on import, which is what we want it to have done already; reuse its drawings
ic = importlib.util.module_from_spec(spec); spec.loader.exec_module(ic)

# Millwork: a swatch on every material line
f = 'millwork/index.html'; h = open(f, encoding='utf-8').read()
h = re.sub(r'<i class="mw-sw[^"]*"></i>', '', h)
def sw(block, cls):
    n = [0]
    def one(m): n[0] += 1; return f'<li><i class="mw-sw mw-{cls}{n[0]}"></i>'
    return re.sub(r'<li>', one, block)
h = re.sub(r'(<div class="was">.*?</div>)', lambda m: sw(m.group(1), 'w'), h, count=1, flags=re.S)
h = re.sub(r'(<div class="now">.*?</div>)', lambda m: sw(m.group(1), 'n'), h, count=1, flags=re.S)
open(f, 'w', encoding='utf-8').write(h); print('millwork swatches', h.count('mw-sw'))

# Compounding Lab: photo beside the questions, tiles on keep reading
f = 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html'; h = open(f, encoding='utf-8').read()
h = re.sub(r'<figure class="lx-faq-ph">.*?</figure>', '', h, flags=re.S)
PH = ('<figure class="lx-faq-ph"><img src="/medico-website/img/2026/12/coastal-care-lab/site-06-960.jpg" srcset="/medico-website/img/2026/12/coastal-care-lab/site-06-480.jpg 480w, /medico-website/img/2026/12/coastal-care-lab/site-06-960.jpg 960w" sizes="(min-width:900px) 380px, 92vw" width="960" height="1109" loading="lazy" decoding="async" alt="Lab equipment and a powder hood on site at the Coastal Care Compounding Lab"><figcaption>On site at Coastal Care</figcaption></figure>')
h = re.sub(r'(<p class="lx-faq-cta">.*?</p>)', lambda m: m.group(1) + PH, h, count=1, flags=re.S)
h = re.sub(r'<svg class="sb-ic".*?</svg>', '', h, flags=re.S)
KEYS = {'coastal-care-sterile-suite': 'pos', 'modular-vs-built-in': 'zones', 'compounding-pharmacy-design-build': 'team', 'non-sterile-compounding-lab': 'flask', 'hazardous-compounding': 'neg'}
def tile(m):
    k = next((v for s, v in KEYS.items() if s in m.group(1)), None)
    return f'<li><a href="{m.group(1)}">{ic.svg(k) if k else ""}'
h = re.sub(r'<li><a href="(/medico-website/pharmacy-clean-rooms/[^"]+)">', tile, h)
if 'dal-depth.css' not in h: print('WARN no css')
open(f, 'w', encoding='utf-8').write(h); print('lab', h.count('lx-faq-ph'), h.count('sb-ic'))
