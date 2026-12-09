# Dal's six project pages: room captions as alt text, a visible caption on each
# "Walk through" photo, and a "Rooms in this clinic" line. Re-runnable.
import json, re, html, os
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
caps = json.load(open(os.path.join(os.path.dirname(__file__), 'six-captions.json')))
for slug, d in caps.items():
    p = os.path.join(ROOT, 'portfolio-2', slug, 'index.html')
    s = open(p).read()
    by_src = {ph['src']: ph for ph in d['photos']}
    n_alt = 0
    def alt(m):
        global n_alt
        ph = by_src.get(m.group(1))
        if not ph: return m.group(0)
        n_alt += 1
        return f'<img src="{m.group(1)}" alt="{html.escape(ph["room"] + ": " + ph["caption"])}"'
    s = re.sub(r'<img src="([^"]+)" alt="[^"]*"', alt, s)
    # visible caption on each walk-through photo
    s = re.sub(r'<span class="room-cap"[^>]*>.*?</span>', '', s)
    def cap(m):
        ph = by_src.get(m.group(2))
        if not ph: return m.group(0)
        return m.group(0) + f'<span class="room-cap" aria-hidden="true"><b>{html.escape(ph["room"])}</b>{html.escape(ph["caption"])}</span>'
    s = re.sub(r'(<a class="room-in"[^>]*>.*?<img src="([^"]+)".*?</a>)', cap, s, flags=re.S)
    # rooms list under the "Walk through." heading
    s = re.sub(r'<p class="rooms-list"[^>]*>.*?</p>', '', s)
    rooms = ', '.join(d['rooms_summary'])
    s = s.replace('Walk through.</h2>', f'Walk through.</h2><p class="rooms-list">Rooms in this clinic: {html.escape(rooms)}</p>', 1)
    open(p, 'w').write(s)
    print(slug, 'alts', n_alt, '/', len(d['photos']), 'caps', s.count('class="room-cap"'), 'list', s.count('class="rooms-list"'))
