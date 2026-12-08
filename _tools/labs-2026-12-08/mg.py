"""Motion graphics for the Labs & Clean Rooms accordion (Sandy 8 Dec 9:52 PM IST: no static images in the sections).
Medico's reels have no compounding-room footage, so each section gets an animated diagram with tags instead.
Inline SVG + CSS keyframes (stops under prefers-reduced-motion). 720x480, same frame as the site clips."""
NAVY, INK, BLUE, AMBER, GREEN = '#0b1a33', '#13243b', '#2f86d8', '#e0861c', '#17936a'
FONT = "font-family:Inter,'Helvetica Neue',Arial,sans-serif"

CSS = ('.mg{display:block;width:100%;height:auto;background:#eef3f9}.mg text{' + FONT + '}'
       '.mg .fall{animation:mgFall 2.6s linear infinite}.mg .out{animation:mgOut 1.5s linear infinite}.mg .in{animation:mgIn 1.5s linear infinite}'
       '.mg .up{animation:mgUp 1.9s linear infinite}.mg .pn{animation:mgPn 9s ease-out infinite both}.mg .row{animation:mgRow 9s ease-out infinite both}'
       '.mg .bar{transform-box:fill-box;transform-origin:left center;animation:mgBar 9s ease-out infinite both}.mg .tk{transform-box:fill-box;transform-origin:center;animation:mgTk 9s ease-out infinite both}'
       '.mg .spin{transform-box:fill-box;transform-origin:center;animation:mgSpin 6s linear infinite}'
       '@keyframes mgFall{0%{transform:translateY(0);opacity:0}15%,80%{opacity:.85}100%{transform:translateY(205px);opacity:0}}'
       '@keyframes mgOut{0%{transform:translateX(-14px);opacity:0}35%{opacity:1}100%{transform:translateX(40px);opacity:0}}'
       '@keyframes mgIn{0%{transform:translateX(14px);opacity:0}35%{opacity:1}100%{transform:translateX(-40px);opacity:0}}'
       '@keyframes mgUp{0%{transform:translateY(0);opacity:0}15%,75%{opacity:.9}100%{transform:translateY(-230px);opacity:0}}'
       '@keyframes mgPn{0%{opacity:0;transform:translateY(-26px)}9%{opacity:1;transform:none}88%{opacity:1;transform:none}100%{opacity:0;transform:none}}'
       '@keyframes mgRow{0%{opacity:0}6%{opacity:1}90%{opacity:1}100%{opacity:0}}'
       '@keyframes mgBar{0%{transform:scaleX(0)}10%{transform:scaleX(1)}90%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}'
       '@keyframes mgTk{0%{transform:scale(0);opacity:0}6%{transform:scale(1.25);opacity:1}9%{transform:scale(1)}90%{opacity:1}100%{opacity:0;transform:scale(1)}}'
       '@keyframes mgSpin{to{transform:rotate(360deg)}}'
       '@media(prefers-reduced-motion:reduce){.mg *{animation:none!important}}')

def tag(x, y, t, col=INK, anchor='start'):
    w = 8.6 * len(t) + 22
    x0 = x if anchor == 'start' else x - w
    return (f'<rect x="{x0}" y="{y}" width="{w:.0f}" height="34" rx="4" fill="#fff" fill-opacity=".95"/>'
            f'<text x="{x0 + 11}" y="{y + 22}" font-size="16" font-weight="600" fill="{col}">{t}</text>')

def chev(x, y, col, cls, d):
    p = f'M{x - 7},{y - 9} L{x + 3},{y} L{x - 7},{y + 9}' if cls == 'out' else f'M{x + 7},{y - 9} L{x - 3},{y} L{x + 7},{y + 9}'
    return f'<path class="{cls}" d="{p}" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" style="animation-delay:{d}s"/>'

def svg(label, body):
    return f'<svg class="mg" viewBox="0 0 720 480" width="720" height="480" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'

def hepa(x, w=60, y=120):
    return f'<rect x="{x}" y="{y}" width="{w}" height="12" fill="#fff" stroke="{INK}" stroke-width="1.5"/>' + ''.join(f'<line x1="{x + k}" y1="{y + 2}" x2="{x + k}" y2="{y + 10}" stroke="{INK}" stroke-opacity=".45"/>' for k in range(5, w, 6))

def dots(xs, y0, col, n=5, cls='fall', dur=2.6):
    out = ''
    for j, x in enumerate(xs):
        for i in range(n):
            out += f'<circle class="{cls}" cx="{x + (i * 13) % 50}" cy="{y0}" r="3.2" fill="{col}" style="animation-delay:-{(i * 0.53 + j * 0.31) % dur:.2f}s"/>'
    return out

# 0. sterile vs hazardous
def sterile_hazardous():
    b = '<rect width="720" height="480" fill="#eef3f9"/>'
    b += f'<rect x="20" y="82" width="680" height="16" fill="{NAVY}"/><rect x="20" y="380" width="680" height="16" fill="{NAVY}"/>'
    b += '<rect x="40" y="132" width="290" height="248" fill="#dcebfb"/><rect x="390" y="132" width="290" height="248" fill="#fbe7d2"/><rect x="330" y="132" width="60" height="248" fill="#e8edf3"/>'
    for x in (40, 680): b += f'<rect x="{x - 4}" y="98" width="8" height="282" fill="{INK}"/>'
    b += f'<rect x="326" y="98" width="8" height="182" fill="{INK}"/><rect x="386" y="98" width="8" height="182" fill="{INK}"/>'
    b += f'<line x1="40" y1="132" x2="680" y2="132" stroke="{INK}" stroke-opacity=".35" stroke-dasharray="6 5"/>'
    b += hepa(90) + hepa(200) + hepa(440, 50)
    b += dots([92, 202], 140, BLUE) + dots([442], 140, BLUE, 4)
    b += ''.join(chev(345, y, BLUE, 'out', -i * 0.5) for i, y in enumerate((300, 330, 360)))
    b += ''.join(chev(375, y, AMBER, 'in', -i * 0.5) for i, y in enumerate((300, 330, 360)))
    # hazardous cabinet + exhaust through the roof
    b += f'<rect x="560" y="236" width="96" height="70" fill="#fff6ec" stroke="{INK}" stroke-width="2"/><rect x="552" y="306" width="112" height="8" fill="#c9d3df" stroke="{INK}"/><rect x="566" y="314" width="84" height="66" fill="#eef1f5" stroke="{INK}"/>'
    b += f'<rect x="597" y="30" width="22" height="206" fill="#efe2d2" stroke="{INK}" stroke-width="1.5"/>'
    b += ''.join(f'<circle class="up" cx="{604 + (i % 3) * 4}" cy="228" r="3.2" fill="{AMBER}" style="animation-delay:-{i * 0.27:.2f}s"/>' for i in range(7))
    b += f'<rect x="658" y="340" width="10" height="28" fill="#9fb3c8"/><rect x="52" y="340" width="10" height="28" fill="#9fb3c8"/>'
    b += f'<text x="56" y="160" font-size="15" font-weight="700" fill="{INK}">Sterile clean room</text><text x="56" y="180" font-size="13" font-weight="600" fill="#43607f">ISO 7 · HEPA supply</text>'
    b += f'<text x="406" y="160" font-size="15" font-weight="700" fill="{INK}">Hazardous clean room</text><text x="406" y="180" font-size="13" font-weight="600" fill="#8a5a1c">30+ air changes an hour</text>'
    b += f'<text x="360" y="124" font-size="12" font-weight="700" fill="#e9eef5" text-anchor="middle">ANTEROOM</text>'
    b += f'<rect x="230" y="200" width="84" height="30" rx="15" fill="{BLUE}"/><text x="272" y="220" font-size="15" font-weight="800" fill="#fff" text-anchor="middle">+20 Pa</text>'
    b += f'<rect x="440" y="200" width="84" height="30" rx="15" fill="{AMBER}"/><text x="482" y="220" font-size="15" font-weight="800" fill="#fff" text-anchor="middle">−15 Pa</text>'
    b += f'<text x="608" y="22" font-size="12" font-weight="800" fill="{AMBER}" text-anchor="middle">EXHAUST OUTSIDE</text>'
    b += tag(24, 426, 'Sterile: clean air pushes out', INK) + tag(696, 426, 'Hazardous: held in, sent outside', INK, 'end')
    return svg('Diagram: a sterile clean room at positive pressure pushes clean air out through its door, while a hazardous clean room at negative pressure draws air in and exhausts it outside', b)

# 1. compounding labs: rooms and pod panels set in place
def labs():
    b = '<rect width="720" height="480" fill="#eef3f9"/>'
    b += f'<rect x="40" y="40" width="640" height="330" fill="#fff" stroke="{INK}" stroke-width="6"/>'
    rooms = [('Gowning', 46, 46, 150, 150, '#dcebfb', 0.4), ('Anteroom', 196, 46, 130, 150, '#cfe3f8', 0.9), ('Sterile clean room', 326, 46, 200, 150, '#bcd9f6', 1.4),
             ('Hazardous', 526, 46, 148, 150, '#fbe7d2', 1.9), ('Level A', 46, 196, 190, 168, '#e9e3f3', 2.6), ('Level B', 236, 196, 190, 168, '#e3dbf0', 3.0), ('Level C', 426, 196, 248, 168, '#f6e3dc', 3.4)]
    for n, x, y, w, h, f, d in rooms:
        b += (f'<g class="pn" style="animation-delay:{d - 0.4:.1f}s"><rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" fill="{f}" stroke="{INK}" stroke-width="3"/>'
              f'<text x="{x + w / 2}" y="{y + h / 2 + 5}" font-size="15" font-weight="700" fill="{INK}" text-anchor="middle">{n}</text></g>')
    b += f'<g class="pn" style="animation-delay:1.9s"><rect x="192" y="42" width="488" height="158" fill="none" stroke="{BLUE}" stroke-width="3" stroke-dasharray="10 6"/><text x="672" y="64" font-size="12" font-weight="800" fill="{BLUE}" text-anchor="end">MODULAR POD</text></g>'
    b += f'<g class="pn" style="animation-delay:3.6s"><text x="360" y="232" font-size="12" font-weight="800" fill="#7a5fb0" text-anchor="middle">NON-STERILE</text></g>'
    b += tag(24, 412, 'Sterile rooms in a factory-built pod') + tag(696, 412, 'Non-sterile Level A, B and C', INK, 'end')
    return svg('Diagram: a compounding lab assembling room by room: gowning, anteroom, sterile and hazardous clean rooms inside a modular pod, and non-sterile Level A, B and C rooms', b)

# 2. certification: tests tick through, then the six-month cycle
def certification():
    b = '<rect width="720" height="480" fill="#eef3f9"/>'
    b += f'<rect x="40" y="40" width="400" height="330" rx="10" fill="#fff" stroke="{INK}" stroke-opacity=".15"/>'
    b += f'<text x="64" y="80" font-size="13" font-weight="800" fill="#43607f">CERTIFICATION REPORT</text>'
    tests = ['Particle counts: ISO 7 and ISO 5', 'Hood airflow and smoke pattern', 'Room pressures', 'HEPA filter leak test', 'Air changes per hour']
    for i, t in enumerate(tests):
        y = 112 + i * 50; d = 0.3 + i * 0.9
        b += f'<text x="64" y="{y}" font-size="15" font-weight="600" fill="{INK}" class="row" style="animation-delay:{d - 0.2:.1f}s">{t}</text>'
        b += f'<rect x="64" y="{y + 10}" width="300" height="8" rx="4" fill="#e3e9f0"/><rect class="bar" x="64" y="{y + 10}" width="300" height="8" rx="4" fill="{BLUE}" style="animation-delay:{d:.1f}s"/>'
        b += f'<g class="tk" style="animation-delay:{d + 0.7:.1f}s"><circle cx="400" cy="{y + 4}" r="14" fill="{GREEN}"/><path d="M393,{y + 4} l5,5 l10,-11" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></g>'
    b += f'<g class="tk" style="animation-delay:5.2s"><g transform="rotate(-8 580 160)"><rect x="482" y="126" width="196" height="68" rx="6" fill="none" stroke="{GREEN}" stroke-width="5"/><text x="580" y="170" font-size="26" font-weight="800" fill="{GREEN}" text-anchor="middle">CERTIFIED</text></g></g>'
    b += f'<g transform="translate(580 290)"><circle r="58" fill="none" stroke="#d6dee8" stroke-width="10"/><circle class="spin" r="58" fill="none" stroke="{BLUE}" stroke-width="10" stroke-dasharray="90 275" stroke-linecap="round"/>'
    b += f'<text y="-4" font-size="30" font-weight="800" fill="{INK}" text-anchor="middle">6</text><text y="18" font-size="13" font-weight="700" fill="#43607f" text-anchor="middle">MONTHS</text></g>'
    b += tag(24, 412, 'Tested before the first preparation') + tag(696, 412, 'Then every six months', INK, 'end')
    return svg('Diagram: a certification report where particle counts, hood airflow, room pressures, HEPA leak tests and air changes each pass, then the rooms are certified and retested every six months', b)

# 3. CSA Z8000: planning, design and construction sheets, each checked against the standard
def z8000():
    b = '<rect width="720" height="480" fill="#eef3f9"/>'
    sheets = [('Planning', 'Rooms and sizes', 0.3), ('Design', 'Air, finishes, layout', 1.6), ('Construction', 'Built and commissioned', 2.9)]
    for i, (n, sub, d) in enumerate(sheets):
        x = 46 + i * 214
        b += (f'<g class="pn" style="animation-delay:{d:.1f}s"><rect x="{x}" y="56" width="196" height="270" fill="#fff" stroke="{INK}" stroke-width="2"/>'
              f'<rect x="{x}" y="286" width="196" height="40" fill="#f4f6f9" stroke="{INK}" stroke-width="2"/>'
              f'<text x="{x + 12}" y="311" font-size="15" font-weight="800" fill="{INK}">{n}</text><text x="{x + 186}" y="311" font-size="11" font-weight="600" fill="#43607f" text-anchor="end">{sub}</text>')
        if i == 0:
            b += ''.join(f'<rect x="{x + 16 + c * 58}" y="{76 + r * 64}" width="52" height="58" fill="{"#dcebfb" if r < 2 else "#fbe7d2"}" stroke="{INK}" stroke-width="1.5"/>' for r in range(3) for c in range(3))
        elif i == 1:
            b += f'<rect x="{x + 16}" y="76" width="164" height="190" fill="#f4f8fc" stroke="{INK}" stroke-width="1.5"/>' + ''.join(f'<rect x="{x + 30 + k * 50}" y="80" width="36" height="9" fill="#fff" stroke="{INK}"/>' for k in range(3))
            b += ''.join(f'<path d="M{x + 48 + k * 50},100 v120" stroke="{BLUE}" stroke-width="3" stroke-dasharray="6 8" class="fall" style="animation-duration:3.2s;animation-delay:-{k * 0.8:.1f}s"/>' for k in range(3))
        else:
            b += ''.join(f'<rect x="{x + 18 + k * 28}" y="96" width="10" height="170" fill="#c9d3df" stroke="{INK}"/>' for k in range(6)) + f'<rect x="{x + 16}" y="80" width="164" height="12" fill="{INK}"/>'
        b += f'</g><g class="tk" style="animation-delay:{d + 0.9:.1f}s"><circle cx="{x + 180}" cy="56" r="18" fill="{GREEN}"/><path d="M{x + 171},56 l6,6 l12,-13" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>'
    b += tag(24, 412, 'CSA Z8000: the healthcare facility standard') + tag(696, 412, 'Planning, design and construction', INK, 'end')
    return svg('Diagram: planning, design and construction drawing sheets, each checked off against CSA Z8000, the Canadian standard for healthcare facilities', b)

MG = [sterile_hazardous, labs, certification, z8000]
