"""Telehealth 'See it built': third grid cell becomes a fact card (facts from the two Babylon project pages). Idempotent."""
import re, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
f = os.path.join(R, 'telehealth-equipment-integration', 'index.html')
s = open(f).read()
s = re.sub(r'<!--th-start-->.*?<!--th-end-->', '', s, flags=re.S)
CARD = ('<!--th-start--><div class="th-note"><p class="th-k">Babylon by TELUS Health</p>'
 '<h3>Two clinics for a virtual-care brand.</h3><ul>'
 '<li><b>Vancouver, 900 sq ft.</b> Downtown, finished in the brand’s own colours, so patients who know it online know it in person.</li>'
 '<li><b>Victoria, 1,475 sq ft.</b> Our second clinic for them. Cedar Millwork, a living wall and lighting picked to calm.</li>'
 '<li><b>The same client, twice.</b> Vancouver came first. Victoria was their second clinic with us.</li>'
 '</ul></div><!--th-end-->')
i = s.find('<h2 id="seen-h"'); g = s.find('<div class="grid3"', i); e = s.find('</div> </div> </section>', g)
s = s[:e] + CARD + s[e:]
if 'zs-th' not in s:
    s = s.replace('</head>', '<style id="zs-th">.th-note{border:1px solid rgba(255,255,255,.14);border-radius:20px;padding:28px;color:#fff;background:rgba(255,255,255,.04);display:flex;flex-direction:column;justify-content:center}'
      '.th-k{margin:0 0 10px;font:600 .75rem/1.2 var(--display);letter-spacing:.1em;text-transform:uppercase;color:#7cc0f2}'
      '.th-note h3{margin:0 0 16px;font:700 1.35rem/1.2 var(--display);color:#fff}'
      '.th-note ul{list-style:none;margin:0;padding:0;display:grid;gap:14px}.th-note li{font-size:.98rem;line-height:1.5;color:rgba(255,255,255,.78)}.th-note li b{color:#fff;font-weight:600}@media(min-width:700px){html body .seen .grid3{grid-template-columns:repeat(3,minmax(0,1fr))!important}html body .seen .pcard{display:block;position:relative;min-height:100%}html body .seen .pcard picture{position:absolute;inset:0}html body .seen .pcard picture img{width:100%;height:100%;object-fit:cover}}@media(min-width:700px) and (max-width:1023px){.th-note{padding:20px}.th-note h3{font-size:1.1rem}.th-note li{font-size:.88rem}}</style></head>', 1)
open(f, 'w').write(s); print(s.count('th-start'))
# The two photos now fill the full card height (object-fit cover), so they paint ~512-560 px wide: say so in sizes.
s = open(f).read()
a = s.find('<h2 id="seen-h"'); b = s.find('</section>', a)
s = s[:a] + s[a:b].replace('sizes="(min-width: 1100px) 33vw, (min-width: 700px) 50vw, 100vw"', 'sizes="(min-width: 700px) 600px, 100vw"') + s[b:]
open(f, 'w').write(s)
