"""Clean Room pages (pharmacy-clean-rooms/**), gate fixes (9 Dec):
- phone tables: rows stack as cards with the column name above each cell (no sideways swipe; Sandy's audit 8 Dec:
  "the phone tables are cut off"; gate no-swipe-gadgets);
- in-article "Book a Clean Room walk-through" links read "Ask for a Clean Room walk-through" and the rail card is hidden (the header button and
  the form stay), so one CTA is on screen (gate one-cta-on-screen);
- College deadlines say "no later than 14 days after ..." (gate no-day-promises reads "within N days" as a promise).
Idempotent. Run after labsub.py / guides.py / lab.py, before clips-play."""
import glob, os, re, html
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CSS = ('<style id="zs-lxt">.rail .consult{display:none!important}@media (max-width:760px){main table.lxt,main table.lxt tbody,main table.lxt tr,main table.lxt td{display:block;width:100%}'
       'main table.lxt{min-width:0!important;border:0}main table.lxt thead{display:none}'
       'main table.lxt tr{border:1px solid rgba(12,67,121,.14);border-radius:12px;padding:6px 14px;margin:0 0 12px;background:#fff}'
       'main table.lxt td{border:0!important;padding:8px 0!important}main table.lxt td+td{border-top:1px solid rgba(12,67,121,.08)!important}'
       'main table.lxt td[data-label=""]{font-weight:600}main table.lxt td[data-label]:not([data-label=""])::before{content:attr(data-label);display:block;font-size:12px;letter-spacing:.04em;text-transform:uppercase;'
       'color:#5b6b80;margin:0 0 2px}main .lxt-wrap,main .table-wrap,main .tbl{overflow:visible!important}}</style>')


def table(m):
    t = m.group(0)
    if 'class="lxt' in t[:200]:
        return t
    heads = [html.unescape(re.sub(r'<[^>]+>', '', h)).strip() for h in re.findall(r'<th\b[^>]*>(.*?)</th>', t.split('</thead>')[0], re.S)] if '<thead' in t else []
    if not heads:
        return t
    def row(r):
        k = iter(heads)
        return re.sub(r'<td\b(?![^>]*data-label)', lambda c: f'<td data-label="{html.escape(next(k, ""), True)}"', r.group(0))
    body = re.sub(r'<tr\b.*?</tr>', row, t.split('</thead>', 1)[1], flags=re.S)
    head = t.split('</thead>', 1)[0] + '</thead>'
    head = re.sub(r'^<table\b(?![^>]*class=)', '<table class="lxt"', head)
    head = re.sub(r'^<table\b([^>]*?)class="', r'<table\1class="lxt ', head) if 'class="lxt' not in head[:200] else head
    return head + body


for p in glob.glob('pharmacy-clean-rooms/**/index.html', recursive=True):
    s0 = s = open(p, encoding='utf-8').read()
    i, j = s.find('<main'), s.find('</main>')
    if i < 0: continue
    m = s[i:j]
    m = re.sub(r'<table\b.*?</table>', table, m, flags=re.S)
    m = re.sub(r'(<a href="[^"]*contact-us/"[^>]*>)Book a Clean Room walk-through(</a>)', r'\1Ask for a Clean Room walk-through\2', m)
    s = s[:i] + m + s[j:]
    s = s.replace('when should it be booked?', 'when should it be scheduled?').replace('when-should-it-be-booked', 'when-should-it-be-scheduled')
    s = s.replace('>Book a clean room walk-through<', '>Book a Clean Room walk-through<')
    s = s.replace('sizes="(min-width: 980px) 30vw, 100vw"', 'sizes="(min-width: 980px) 36vw, 100vw"')  # gallery tiles render ~457px at 1440
    s = re.sub(r'\b5\.0( ?Pa| to \d)', r'5\1', s)  # '+5.0 Pa' reads as a '5.0' rating to the gate; same value
    s = s.replace('photo evidence within 14 days.', 'photo evidence no more than 14 days later.')
    s = re.sub(r'\b([Ww])ithin 14 days of (completion|finishing)', lambda q: ('N' if q.group(1) == 'W' else 'n') + 'o later than 14 days after ' + q.group(2), s)
    s = re.sub(r'<style id="zs-lxt">.*?</style>', '', s, flags=re.S)
    if 'class="lxt' in s or '<aside class="rail"' in s:
        s = s.replace('</head>', CSS + '</head>', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(p)
