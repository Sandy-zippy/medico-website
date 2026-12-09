"""Maintenance page (Sandy 9 Dec 9 PM IST): more substance in each row; remove the black
"We already have your drawings" band, the white "About maintenance" FAQ and the "See it built" band.
Idempotent; run after maintenance.py."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(ROOT, 'maintenance/index.html')

ROWS = {
    'mnt-phase': ('Phase two next door', 'Grow next door while the clinic stays open.',
                  'We built Origin Optometry in Nanaimo ten years ago. Phase two is going up next door while the clinic keeps seeing patients. When it is done, one wall comes out and the two halves become one.',
                  ['A phasing plan that keeps patients coming in', 'Its own permit for the new space', 'The tie-in planned around your schedule']),
    'mnt-rooms': ('New rooms', 'More exam rooms, without closing.',
                  'When the schedule is full and the rooms are not, we add exam rooms, move walls or turn storage into treatment space. Each new room is checked for sinks, power, data and air before we draw it, so it works on day one.',
                  ['Exam and treatment rooms', 'New or moved walls and doors', 'Sinks, power and data to each room']),
    'mnt-fix': ('Repairs after opening', 'Wear, damage and the things that break.',
                'Doors that stop latching, scuffed walls, worn counters, a leak under the sink, a light that keeps flickering. We built the clinic, so we know what is behind each wall and how it went together.',
                ['Doors, hardware and locks', 'Walls, floors and ceiling tiles', 'Plumbing and lighting fixes']),
    'mnt-reno': ('Small renovations', 'A fresh look for reception and exam rooms.',
                 'New flooring, paint and wall finishes, reception and exam room millwork, and LED lighting. We stage the work room by room or after hours, so you keep seeing patients while it happens.',
                 ['Flooring, paint and wall finishes', 'Reception and exam room millwork', 'LED lighting upgrades']),
    'mnt-trades': ('Trades and permits', 'One call covers every trade.',
                   'Electrical, plumbing, Mechanical and fire sprinkler work all run through us, with licensed trades. If the work needs a building permit, we prepare the drawings, apply for it and book the inspections.',
                   ['Licensed electrical, plumbing and Mechanical trades', 'Permit drawings and applications', 'Inspections booked and closed out']),
}

CSS = ('<style id="zs-mnt2">.scope .sc-body ul{margin:12px 0 4px;padding:0;list-style:none;display:grid;gap:8px}'
       '.scope .sc-body li{position:relative;padding-left:22px;font-size:.95rem;line-height:1.5;color:var(--ink,#0b1a33)}'
       '.scope .sc-body li::before{content:"";position:absolute;left:2px;top:.55em;width:10px;height:6px;border-left:2px solid #1A73BB;border-bottom:2px solid #1A73BB;transform:rotate(-45deg)}'
       '.scope .sc-body p{line-height:1.6}</style>')


def run():
    s = open(F).read()
    for k, (title, sub, body, items) in ROWS.items():
        pat = re.compile(r'(<details class="sc-item" data-clip="' + k + r'"[^>]*>\s*<summary[^>]*><span class="sc-t"[^>]*><b[^>]*>)[^<]*(</b><span[^>]*>)[^<]*(</span>.*?<div class="sc-body"[^>]*>).*?(</div>\s*</details>)', re.S)
        li = ''.join(f'<li>{x}</li>' for x in items)
        s, n = pat.subn(lambda m: f'{m.group(1)}{title}{m.group(2)}{sub}{m.group(3)} <p>{body}</p><ul>{li}</ul> {m.group(4)}', s, count=1)
        assert n == 1, k
    # drop the three bands Sandy asked to remove
    for cls in ('sv night', 'sv ', 'seen night'):
        s = re.sub(r'<section class="' + cls + r'"[^>]*>.*?</section>', '', s, count=1, flags=re.S)
    s = s.replace('Small fixes to the next phase of your clinic. Open any line for the detail.',
                  'From a door that will not latch to the next phase of your clinic. Open any line to see what is included.')
    s = re.sub(r'<style id="zs-mnt2">.*?</style>', '', s)
    s = s.replace('</head>', CSS + '</head>', 1)
    open(F, 'w').write(s)


if __name__ == '__main__':
    run()
