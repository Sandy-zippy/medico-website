"""Home 'Find a clinic like yours': chips under the line link to each clinic type's projects. Idempotent."""
import re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
f = os.path.join(R, 'index.html'); s = open(f).read()
s = re.sub(r'<!--hf-start-->.*?<!--hf-end-->', '', s, flags=re.S)
C = [('Medical', 'medical-clinic'), ('Dental', 'dental-clinic'), ('Optometry', 'optometry-clinic'), ('Pharmacy', 'pharmacy'), ('Veterinary', 'veterinary'), ('Physiotherapy', 'physio')]
chips = '<!--hf-start--><nav class="hf-chips" aria-label="Projects by clinic type">' + ''.join(
    '<a href="/medico-website/portfolio-category/%s/">%s</a>' % (u, n) for n, u in C) + '<a href="/medico-website/portfolio/">All projects</a></nav><!--hf-end-->'
i = s.find('<h2 id="find-h"'); e = s.find('</p>', i) + 4
s = s[:e] + chips + s[e:]
if 'zs-hf' not in s:
    s = s.replace('</head>', '<style id="zs-hf">.hf-chips{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:22px}'
      '.hf-chips a{padding:9px 16px;border-radius:999px;border:1px solid rgba(11,26,51,.16);background:rgba(255,255,255,.85);font:600 .9rem/1 var(--display);color:#0b1a33;text-decoration:none;transition:background .2s,color .2s}'
      '.hf-chips a:hover{background:#1A73BB;color:#fff;border-color:#1A73BB}.hf-chips a:last-child{background:#0b1a33;color:#fff;border-color:#0b1a33}@media(max-width:640px){.hf-chips{gap:6px}.hf-chips a{padding:7px 11px;font-size:.8rem}}</style></head>', 1)
open(f, 'w').write(s); print(s.count('hf-start'))
