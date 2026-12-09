"""Category words keep their capitals in visible text (Sandy's rule): Clean Room(s), Compounding Lab(s).
Text nodes only, outside script/style. Idempotent. Run after lab.py/guides.py, before clips-play."""
import re, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
PAGES = ['pharmacy-clean-rooms/index.html', 'pharmacy-clean-rooms/guides/index.html',
         'pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html']
W = re.compile(r'\b([Cc]lean) (rooms?)\b|\b([Cc]ompounding) (labs?)\b')
fix = lambda m: (f'Clean {m.group(2).capitalize()}' if m.group(1) else f'Compounding {m.group(4).capitalize()}')
for p in PAGES:
    s0 = s = open(p, encoding='utf-8').read()
    parts = re.split(r'(<(?:script|style)\b.*?</(?:script|style)>)', s, flags=re.S)
    s = ''.join(x if x.startswith(('<script', '<style')) else re.sub(r'>([^<]+)<', lambda m: '>' + W.sub(fix, m.group(1)) + '<', x) for x in parts)
    if s != s0: open(p, 'w', encoding='utf-8').write(s); print(p)
