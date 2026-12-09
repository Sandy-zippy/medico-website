"""Sandy 9 Dec: the Guides strip on the Labs & Clean Rooms hub "has spacing issues": it floated at the
right with an empty left half and didn't line up with the sections above. Now it is laid out like
every other section (heading left, list right, same divider and padding); stacked on phones. Idempotent.
"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
f = ROOT / 'pharmacy-clean-rooms/index.html'
s = f.read_text()
CSS = ('<style id="zs-labguides">.scope .lab-guides{max-width:none;margin:0;padding-block:clamp(40px,5vw,64px) 0;border-top:1px solid var(--line,#e3e8ef);'
       'display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);column-gap:var(--s-9,64px);align-items:start}'
       '.scope .lab-guides>h3{grid-column:1;grid-row:1/span 12;font:600 clamp(2rem,3.4vw,3rem)/1 var(--display);letter-spacing:-.035em;margin:0}'
       '.scope .lab-guides>:not(h3){grid-column:2}.scope .lab-guides>:not(h3):last-child{margin-top:20px}'
       '.scope .sc-cols>.sc-ch:last-child{padding-bottom:clamp(40px,5vw,64px)!important}@media(max-width:820px){.scope .lab-guides{display:block}.scope .lab-guides>h3{margin:0 0 16px}}</style>')
s = re.sub(r'<style id="zs-labguides">.*?</style>', '', s)
s = s.replace('</head>', CSS + '</head>', 1)
f.write_text(s)
print('lab guides layout set')
