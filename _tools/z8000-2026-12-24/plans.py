"""CSA Z8000 page, 24 Dec: plan diagrams for each specialty clinic type.

Each plan is a simple floor plan drawn in code. Each variant highlights the rooms
and adds the marks one detail line talks about. Output: SVG files in out/svg,
rendered to PNG by render.js, then to avif/jpg by pack.py.
"""
import re, os, json, html

OUT = os.path.join(os.path.dirname(__file__), 'out', 'svg')
os.makedirs(OUT, exist_ok=True)
W, H = 1440, 1080
OY = 130  # plan area starts below the header band

INK = '#0d1b2e'; NAVY = '#0c4379'; BLUE = '#1a73bb'; MUTED = '#5d6877'
WALL = '#24364d'; HL = '#dcebf8'; HL2 = '#bcd9f2'; COR = '#eef2f6'; LEAD = '#7a8796'


SMALL = set('and or nor but of the a an to for in on at by with from per vs as'.split())


def esc(s):
    """Every word drawn on a plan starts with a capital (Dal, 25 Dec), small words apart."""
    ws = s.split(' ')
    ws = [w if w in ('and', 'or') or (w in SMALL and i and not ws[i - 1].endswith(':') and i < len(ws) - 1)
          else re.sub(r'(^|-)([a-z])', lambda m: m[1] + m[2].upper(), w) for i, w in enumerate(ws)]
    return html.escape(' '.join(ws), quote=True)


def room(r, hl):
    x, y, w, h = r['x'], r['y'] + OY, r['w'], r['h']
    on = r['id'] in hl
    kind = r.get('kind', 'room')
    fill = COR if kind == 'cor' else '#ffffff'
    if on:
        fill = HL
    sw = 6 if on else 5
    st = BLUE if on else WALL
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>'
    lab = r.get('label', '')
    if lab:
        lx = x + w / 2; ly = y + h / 2 + r.get('ly', 0)
        col = NAVY if on else (MUTED if kind == 'cor' else INK)
        fs = r.get('fs', 34)
        lines = lab.split('|')
        y0 = ly - (len(lines) - 1) * fs * 0.6
        for i, t in enumerate(lines):
            s += (f'<text x="{lx}" y="{y0 + i * fs * 1.2}" text-anchor="middle" dominant-baseline="middle" '
                  f'font-size="{fs}" font-weight="{700 if on else 600}" fill="{col}">{esc(t)}</text>')
    return s


def mark(m):
    t = m['t']; x = m.get('x', 0); y = m.get('y', 0) + OY
    if t in ('plus', 'minus'):
        sym = '+' if t == 'plus' else '\u2212'
        return (f'<circle cx="{x}" cy="{y}" r="30" fill="{BLUE}"/>'
                f'<text x="{x}" y="{y + 2}" text-anchor="middle" dominant-baseline="middle" font-size="46" '
                f'font-weight="700" fill="#fff">{sym}</text>')
    if t == 'dot':
        return f'<circle cx="{x}" cy="{y}" r="11" fill="{BLUE}" stroke="#fff" stroke-width="4"/>'
    if t == 'chair':
        return (f'<rect x="{x - 26}" y="{y - 40}" width="52" height="80" rx="14" fill="#fff" stroke="{WALL}" stroke-width="4"/>'
                f'<rect x="{x - 18}" y="{y - 40}" width="36" height="18" rx="6" fill="{WALL}"/>')
    if t == 'chairhl':
        return (f'<rect x="{x - 26}" y="{y - 40}" width="52" height="80" rx="14" fill="#fff" stroke="{BLUE}" stroke-width="5"/>'
                f'<rect x="{x - 18}" y="{y - 40}" width="36" height="18" rx="6" fill="{BLUE}"/>')
    if t == 'table':
        w = m.get('w', 70); h = m.get('h', 190)
        return f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{WALL}" stroke-width="4"/>'
    if t == 'bench':
        w = m.get('w', 120); h = m.get('h', 44)
        st = BLUE if m.get('hl') else WALL
        return f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{st}" stroke-width="4"/>'
    if t == 'light':
        return (f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="{BLUE}" stroke-width="6"/>'
                f'<circle cx="{x}" cy="{y}" r="16" fill="{BLUE}"/>')
    if t == 'sink':
        return (f'<rect x="{x - 34}" y="{y - 22}" width="68" height="44" rx="8" fill="#fff" stroke="{BLUE}" stroke-width="5"/>'
                f'<circle cx="{x}" cy="{y}" r="8" fill="{BLUE}"/>')
    if t == 'box':  # small labelled tag
        w = m.get('w', 200)
        return (f'<rect x="{x - w / 2}" y="{y - 26}" width="{w}" height="52" rx="26" fill="{BLUE}"/>'
                f'<text x="{x}" y="{y + 2}" text-anchor="middle" dominant-baseline="middle" font-size="26" '
                f'font-weight="700" fill="#fff">{esc(m["s"])}</text>')
    if t == 'note':
        return (f'<text x="{x}" y="{y}" text-anchor="{m.get("a", "middle")}" dominant-baseline="middle" '
                f'font-size="{m.get("fs", 26)}" font-weight="600" fill="{m.get("c", BLUE)}">{esc(m["s"])}</text>')
    if t == 'lead':  # shielded wall, drawn as a thick hatched band
        x2 = m['x2']; y2 = m['y2'] + OY
        return (f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{BLUE}" stroke-width="22" stroke-linecap="square"/>'
                f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="#fff" stroke-width="22" stroke-dasharray="4 10" stroke-linecap="butt"/>')
    if t == 'dash':  # hoarding / RF cage outline
        return (f'<rect x="{x}" y="{y}" width="{m["w"]}" height="{m["h"]}" fill="none" stroke="{BLUE}" '
                f'stroke-width="8" stroke-dasharray="26 14"/>')
    if t == 'arrow':
        pts = [(p[0], p[1] + OY) for p in m['p']]
        d = 'M' + ' L'.join(f'{a},{b}' for a, b in pts)
        dash = ' stroke-dasharray="18 12"' if m.get('dashed') else ''
        return (f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="7" stroke-linecap="round" '
                f'stroke-linejoin="round"{dash} marker-end="url(#ah)"/>')
    if t == 'line':
        pts = [(p[0], p[1] + OY) for p in m['p']]
        d = 'M' + ' L'.join(f'{a},{b}' for a, b in pts)
        return f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="6" stroke-dasharray="3 12" stroke-linecap="round"/>'
    if t == 'zone':  # tinted zone label chip
        return (f'<rect x="{x - 54}" y="{y - 30}" width="108" height="60" rx="30" fill="{m.get("c", BLUE)}"/>'
                f'<text x="{x}" y="{y + 2}" text-anchor="middle" dominant-baseline="middle" font-size="28" '
                f'font-weight="700" fill="#fff">{esc(m["s"])}</text>')
    if t == 'fill':  # tint a rectangle (zones)
        return (f'<rect x="{x}" y="{y}" width="{m["w"]}" height="{m["h"]}" fill="{m["c"]}" opacity="{m.get("o", 1)}"/>')
    raise ValueError(t)


def svg(plan, var):
    hl = set(var.get('hl', []))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
             f'font-family="Inter Tight, Inter, system-ui, sans-serif">',
             f'<defs><marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
             f'<path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker></defs>',
             f'<rect width="{W}" height="{H}" fill="#f7f9fb"/>']
    # header band
    parts.append(f'<text x="60" y="58" font-size="26" font-weight="700" letter-spacing="3" fill="{MUTED}">'
                 f'{esc(plan["kicker"].upper())}</text>')
    parts.append(f'<text x="60" y="102" font-size="40" font-weight="700" fill="{INK}">{esc(var["title"])}</text>')
    parts.append(f'<text x="{W - 60}" y="58" text-anchor="end" font-size="24" font-weight="600" fill="{MUTED}">'
                 f'Plan Diagram, Not to Scale</text>')
    for m in var.get('under', []):
        parts.append(mark(m))
    for r in plan['rooms']:
        parts.append(room(r, hl))
    for m in plan.get('fixed', []) + var.get('marks', []):
        parts.append(mark(m))
    parts.append('</svg>')
    return ''.join(parts)


# ---------------------------------------------------------------- plans
P = {}

P['surg'] = dict(kicker='Outpatient surgical centre', rooms=[
    dict(id='or1', x=60, y=20, w=400, h=380, label='Operating|Room 1', ly=-120),
    dict(id='or2', x=480, y=20, w=400, h=380, label='Operating|Room 2', ly=-120),
    dict(id='core', x=900, y=20, w=220, h=380, label='Sterile|Core', fs=30),
    dict(id='mdr', x=1140, y=20, w=240, h=380, label='Device|Reprocessing', fs=30),
    dict(id='cor', x=60, y=420, w=1320, h=100, label='Restricted corridor', kind='cor', fs=28),
    dict(id='chg', x=60, y=540, w=220, h=380, label='Change|Rooms', fs=30),
    dict(id='pre', x=300, y=540, w=300, h=380, label='Pre-Op', fs=32),
    dict(id='rec', x=620, y=540, w=460, h=380, label='Recovery', ly=-110),
    dict(id='wait', x=1100, y=540, w=280, h=380, label='Waiting|and Desk', fs=30),
], fixed=[dict(t='table', x=260, y=290, w=200, h=70), dict(t='table', x=680, y=290, w=200, h=70)])

P['endo'] = dict(kicker='Endoscopy suite', rooms=[
    dict(id='p1', x=60, y=20, w=420, h=420, label='Procedure|Room 1', ly=-120),
    dict(id='p2', x=500, y=20, w=420, h=420, label='Procedure|Room 2', ly=-120),
    dict(id='dirty', x=940, y=20, w=210, h=420, label='Dirty|Side', fs=32, ly=-100),
    dict(id='clean', x=1170, y=20, w=210, h=420, label='Clean|Side', fs=32, ly=-100),
    dict(id='cor', x=60, y=460, w=1320, h=100, label='Corridor', kind='cor', fs=28),
    dict(id='rec', x=60, y=580, w=620, h=340, label='Recovery Bays', ly=-110),
    dict(id='ns', x=700, y=580, w=220, h=340, label='Nurses|Station', fs=30),
    dict(id='wait', x=940, y=580, w=440, h=340, label='Waiting and Desk', fs=30),
], fixed=[dict(t='table', x=300, y=290, w=180, h=70), dict(t='table', x=740, y=290, w=180, h=70)])

P['ivf'] = dict(kicker='Fertility and IVF clinic', rooms=[
    dict(id='lab', x=60, y=20, w=560, h=420, label='Embryology|Lab'),
    dict(id='ret', x=640, y=20, w=400, h=420, label='Egg|Retrieval'),
    dict(id='andro', x=1060, y=20, w=320, h=200, label='Andrology Lab', fs=28),
    dict(id='cryo', x=1060, y=240, w=320, h=200, label='Cryostorage', fs=30, ly=-20),
    dict(id='cor', x=60, y=460, w=1320, h=100, label='Corridor', kind='cor', fs=28),
    dict(id='col1', x=60, y=580, w=230, h=340, label='Collection|Room', fs=28),
    dict(id='col2', x=310, y=580, w=230, h=340, label='Collection|Room', fs=28),
    dict(id='rec', x=560, y=580, w=380, h=340, label='Recovery', fs=32),
    dict(id='con', x=960, y=580, w=200, h=340, label='Consult', fs=28),
    dict(id='wait', x=1180, y=580, w=200, h=340, label='Waiting', fs=28),
])

stations = [(170, 140), (330, 140), (490, 140), (650, 140), (810, 140), (970, 140),
            (170, 470), (330, 470), (490, 470), (650, 470), (810, 470), (970, 470)]
P['dial'] = dict(kicker='Dialysis and infusion clinic', rooms=[
    dict(id='floor', x=60, y=20, w=1000, h=560, label=''),
    dict(id='ns', x=420, y=250, w=280, h=120, label='Nurses Station', fs=28),
    dict(id='ro', x=1080, y=20, w=300, h=270, label='Water|Treatment', fs=30),
    dict(id='med', x=1080, y=310, w=300, h=270, label='Clean|Medication', fs=30),
    dict(id='cor', x=60, y=600, w=1320, h=100, label='Corridor', kind='cor', fs=28),
    dict(id='wait', x=60, y=720, w=520, h=200, label='Waiting and Desk', fs=30),
    dict(id='wc', x=600, y=720, w=300, h=200, label='Washrooms', fs=28),
    dict(id='staff', x=920, y=720, w=460, h=200, label='Staff and Storage', fs=28),
], fixed=[dict(t='chair', x=a, y=b) for a, b in stations])

P['img'] = dict(kicker='Diagnostic imaging, MRI and CT', rooms=[
    dict(id='xr', x=60, y=20, w=340, h=440, label='X-Ray', ly=-140),
    dict(id='ct', x=420, y=20, w=380, h=440, label='CT', ly=-140),
    dict(id='mri', x=820, y=20, w=560, h=440, label='MRI|Magnet Room', ly=-130),
    dict(id='z1', x=60, y=580, w=340, h=340, label='Waiting', fs=32),
    dict(id='z2', x=420, y=580, w=380, h=340, label='Screening|and Change', fs=30),
    dict(id='ctrl', x=820, y=580, w=300, h=340, label='MRI|Control', fs=30),
    dict(id='eq', x=1140, y=580, w=240, h=340, label='Equipment', fs=28),
    dict(id='cor', x=60, y=480, w=1320, h=80, label='Corridor', kind='cor', fs=26),
])

P['proc'] = dict(kicker='Day procedures under local anaesthesia', rooms=[
    dict(id='pr', x=60, y=20, w=420, h=420, label='Procedure|Room', ly=-130),
    dict(id='hair', x=500, y=20, w=540, h=420, label='Hair Transplant|Suite', ly=-130),
    dict(id='flu', x=1060, y=20, w=320, h=420, label='Image-Guided|Injections', fs=28, ly=-130),
    dict(id='cor', x=60, y=460, w=1320, h=100, label='Corridor', kind='cor', fs=28),
    dict(id='mdr', x=60, y=580, w=300, h=340, label='Instrument|Reprocessing', fs=28),
    dict(id='rest', x=380, y=580, w=420, h=340, label='Rest and Recovery', fs=30),
    dict(id='con', x=820, y=580, w=240, h=340, label='Consult', fs=30),
    dict(id='wait', x=1080, y=580, w=300, h=340, label='Waiting', fs=30),
], fixed=[dict(t='table', x=270, y=260, w=200, h=70), dict(t='table', x=700, y=250, w=200, h=70),
          dict(t='table', x=1220, y=270, w=170, h=60)])

P['urg'] = dict(kicker='Urgent care and hospital work', rooms=[
    dict(id='iso', x=60, y=20, w=300, h=360, label='Isolation|Room', fs=30),
    dict(id='ante', x=380, y=20, w=170, h=360, label='Ante-|room', fs=28),
    dict(id='ex1', x=570, y=20, w=240, h=360, label='Exam', fs=30),
    dict(id='ex2', x=830, y=20, w=240, h=360, label='Exam', fs=30),
    dict(id='tr', x=1090, y=20, w=290, h=360, label='Treatment', fs=30),
    dict(id='cor', x=60, y=400, w=1320, h=120, label='Stretcher-width corridor', kind='cor', fs=28),
    dict(id='tri', x=60, y=540, w=280, h=380, label='Triage', fs=32),
    dict(id='desk', x=360, y=540, w=280, h=380, label='Desk', fs=32),
    dict(id='wait', x=660, y=540, w=440, h=380, label='Waiting', fs=32),
    dict(id='amb', x=1120, y=540, w=260, h=380, label='Ambulance|Entry', fs=30),
])

# ---------------------------------------------------------------- variants
V = {}
V['surg'] = {
    'rooms': dict(title='Operating and procedure rooms', hl=['or1', 'or2']),
    'zones': dict(title='Restricted, semi-restricted and public zones', hl=['or1', 'or2', 'core', 'cor'], marks=[
        dict(t='box', x=1240, y=860, s='Public', w=150),
        dict(t='box', x=180, y=860, s='Semi-restricted', w=230),
        dict(t='box', x=1010, y=300, s='Restricted', w=200),
        dict(t='arrow', p=[(170, 600), (170, 500)]),
    ]),
    'air': dict(title='Positive pressure in the operating rooms', hl=['or1', 'or2'], marks=[
        dict(t='plus', x=120, y=80), dict(t='plus', x=540, y=80),
        dict(t='arrow', p=[(160, 340), (160, 450)]), dict(t='arrow', p=[(580, 340), (580, 450)]),
        dict(t='note', x=470, y=-12 + 0, s='', c=BLUE),
    ]),
    'gas': dict(title='Oxygen, medical air and suction at the wall', hl=['or1', 'or2', 'rec'], marks=[
        *[dict(t='dot', x=a, y=40) for a in (200, 240, 280, 620, 660, 700)],
        *[dict(t='dot', x=a, y=900) for a in (700, 760, 820, 880, 940, 1000)],
        dict(t='box', x=1200, y=470, s='Zone valves + alarm', w=300),
    ]),
    'recovery': dict(title='Recovery bays in view of the nurses', hl=['rec'], marks=[
        *[dict(t='table', x=a, y=820, w=60, h=150) for a in (690, 790, 890, 990)],
        dict(t='bench', x=850, y=690, w=260, h=50, hl=True),
        dict(t='note', x=850, y=690, s='Nurses', fs=24),
        dict(t='arrow', p=[(850, 720), (690, 740)]), dict(t='arrow', p=[(850, 720), (990, 740)]),
    ]),
}
V['endo'] = {
    'rooms': dict(title='Procedure rooms with room for the tower', hl=['p1', 'p2'], marks=[
        dict(t='bench', x=130, y=290, w=90, h=90, hl=True), dict(t='bench', x=570, y=290, w=90, h=90, hl=True),
        dict(t='note', x=130, y=360, s='Tower', fs=22), dict(t='note', x=570, y=360, s='Tower', fs=22),
    ]),
    'reprocessing': dict(title='Scopes move one way, dirty to clean', hl=['dirty', 'clean'], marks=[
        dict(t='minus', x=985, y=400), dict(t='plus', x=1210, y=400),
        dict(t='arrow', p=[(300, 540), (1045, 540), (1045, 420)]),
        dict(t='arrow', p=[(1090, 250), (1230, 250)]),
        dict(t='sink', x=1080, y=310), dict(t='bench', x=1315, y=310, w=90, h=150, hl=True),
        dict(t='note', x=1315, y=410, s='Drying', fs=22),
    ]),
    'recovery': dict(title='Recovery bays in view of the nurses', hl=['rec', 'ns'], marks=[
        *[dict(t='table', x=a, y=820, w=60, h=150) for a in (140, 260, 380, 500, 620)],
        dict(t='arrow', p=[(700, 700), (520, 700)]),
    ]),
}
V['ivf'] = {
    'lab': dict(title='Embryology lab: filtered air, positive pressure', hl=['lab'], marks=[
        dict(t='plus', x=120, y=80), dict(t='box', x=430, y=80, s='HEPA air', w=170),
        dict(t='bench', x=200, y=370, w=200, h=60), dict(t='bench', x=460, y=370, w=200, h=60),
        dict(t='arrow', p=[(340, 400), (340, 500)]),
    ]),
    'retrieval': dict(title='Retrieval room through the wall from the lab', hl=['lab', 'ret'], marks=[
        dict(t='box', x=630, y=230, s='Pass-through', w=210),
        dict(t='table', x=840, y=330, w=180, h=70),
    ]),
    'cryo': dict(title='Cryostorage with exhaust and oxygen alarms', hl=['cryo'], marks=[
        dict(t='box', x=1220, y=400, s='O\u2082 alarm', w=160),
        dict(t='arrow', p=[(1110, 300), (1110, 255)]),
        dict(t='note', x=1130, y=280, s='Exhaust', fs=22, a='start'),
    ]),
    'collection': dict(title='Private collection rooms by the andrology lab', hl=['col1', 'col2', 'andro'], marks=[
        dict(t='arrow', p=[(300, 590), (300, 540), (1350, 540), (1350, 230)], dashed=True),
    ]),
}
V['dial'] = {
    'stations': dict(title='Every chair in view of the nurses station', hl=['floor', 'ns'], marks=[
        *[dict(t='chairhl', x=a, y=b) for a, b in stations],
        *[dict(t='arrow', p=[(560, 250 if b < 300 else 370), (a, b + (55 if b < 300 else -55))]) for a, b in stations[1:5] + stations[7:11]],
        *[dict(t='sink', x=a, y=310) for a in (250, 890)],
    ]),
    'water': dict(title='Treated water and a drain at every dialysis chair', hl=['ro'], marks=[
        dict(t='line', p=[(1080, 85), (90, 85), (90, 560), (1050, 560), (1050, 85)]),
        *[dict(t='dot', x=a, y=85) for a, b in stations[:6]],
        *[dict(t='dot', x=a, y=560) for a, b in stations[6:]],
        dict(t='box', x=1230, y=210, s='RO loop', w=150),
    ]),
    'med': dict(title='A clean room for preparing infusions', hl=['med'], marks=[
        dict(t='sink', x=1140, y=530), dict(t='bench', x=1290, y=530, w=150, h=50, hl=True),
    ]),
}
V['img'] = {
    'shield': dict(title='Shielded walls for X-ray and CT', hl=['xr', 'ct'], marks=[
        dict(t='lead', x=60, y=20, x2=800, y2=20), dict(t='lead', x=60, y=20, x2=60, y2=460),
        dict(t='lead', x=400, y=20, x2=400, y2=460), dict(t='lead', x=800, y=20, x2=800, y2=460),
        dict(t='lead', x=60, y=460, x2=800, y2=460),
        dict(t='table', x=230, y=320, w=220, h=80), dict(t='table', x=610, y=320, w=240, h=80),
    ]),
    'zones': dict(title='Four MRI safety zones, one controlled way in', hl=['z1', 'z2', 'ctrl', 'mri'], marks=[
        dict(t='zone', x=330, y=860, s='I', c='#8fb8dd'), dict(t='zone', x=720, y=860, s='II', c='#5d9bd0'),
        dict(t='zone', x=1050, y=860, s='III', c=BLUE), dict(t='zone', x=1310, y=400, s='IV', c=NAVY),
        dict(t='arrow', p=[(400, 750), (420, 750)]), dict(t='arrow', p=[(800, 750), (820, 750)]),
        dict(t='arrow', p=[(970, 580), (970, 470)]),
    ]),
    'mri': dict(title='RF-shielded magnet room with a quench vent', hl=['mri', 'eq'], marks=[
        dict(t='dash', x=840, y=40, w=520, h=400),
        dict(t='bench', x=1060, y=320, w=170, h=170, hl=True), dict(t='table', x=1220, y=320, w=200, h=70),
        dict(t='arrow', p=[(1330, 400), (1330, 230)]),
        dict(t='box', x=1230, y=200, s='Quench vent', w=200),
    ]),
}
V['proc'] = {
    'room': dict(title='Light, sink and power where the work is', hl=['pr'], marks=[
        dict(t='light', x=270, y=260), dict(t='sink', x=120, y=390),
        *[dict(t='dot', x=a, y=40) for a in (160, 200, 340, 380)],
    ]),
    'hair': dict(title='Room for the chair, the team and graft prep', hl=['hair'], marks=[
        *[dict(t='bench', x=a, y=360, w=120, h=50, hl=True) for a in (620, 770, 920)],
        dict(t='note', x=770, y=410, s='Graft prep stations', fs=22),
    ]),
    'fluoro': dict(title='Shielded room for the C-arm', hl=['flu'], marks=[
        dict(t='lead', x=1060, y=20, x2=1380, y2=20), dict(t='lead', x=1060, y=20, x2=1060, y2=440),
        dict(t='lead', x=1380, y=20, x2=1380, y2=440), dict(t='lead', x=1060, y=440, x2=1380, y2=440),
    ]),
    'mdr': dict(title='Instruments cleaned and sterilized on site', hl=['mdr'], marks=[
        dict(t='arrow', p=[(100, 840), (320, 840)]),
        dict(t='note', x=210, y=880, s='Dirty to clean', fs=22),
    ]),
}
V['urg'] = {
    'triage': dict(title='Triage at the door, in sight of the desk', hl=['tri', 'desk'], marks=[
        dict(t='arrow', p=[(360, 730), (300, 730)]),
        dict(t='arrow', p=[(640, 730), (700, 730)]),
    ]),
    'iso': dict(title='Negative-pressure isolation room with an anteroom', hl=['iso', 'ante'], marks=[
        dict(t='minus', x=120, y=80),
        dict(t='arrow', p=[(465, 420 - 20), (465, 300)]), dict(t='arrow', p=[(380, 200), (300, 200)]),
    ]),
    'stretcher': dict(title='Doors and corridors sized for a stretcher', hl=['cor', 'amb', 'tr'], marks=[
        dict(t='arrow', p=[(1150, 890), (1150, 460), (1200, 385)]),
    ]),
    'hosp': dict(title='Working inside a hospital: sealed and filtered', hl=['ex1', 'ex2'], marks=[
        dict(t='dash', x=555, y=5, w=530, h=390),
        dict(t='minus', x=630, y=80),
        dict(t='box', x=1170, y=460, s='Hoarding + negative air', w=380),
    ]),
}

if __name__ == '__main__':
    names = []
    for k, plan in P.items():
        for vk, var in V[k].items():
            n = f'z8k-{k}-{vk}'
            open(os.path.join(OUT, n + '.svg'), 'w').write(svg(plan, var))
            names.append(n)
    json.dump(names, open(os.path.join(OUT, 'names.json'), 'w'))
    print(len(names), 'svgs')
