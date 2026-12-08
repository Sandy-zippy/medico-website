"""Draws the CSA Z8000 page's plan sheet with ezdxf (open-source CAD library) from vida-plan.json, the same data the 3D
model (_astro/z8k-clinic.js) is built on. Writes vida-plan.dxf (CAD file) and a PNG/WebP sheet for the page.
Run: python3 sheet.py <outdir>"""
import json, math, sys, os
import ezdxf
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1] if len(sys.argv) > 1 else HERE
d = json.load(open(os.path.join(HERE, 'vida-plan.json'))); K = d['scale_m_per_px']
P = lambda u, v: (u * K, -v * K)
doc = ezdxf.new('R2018', setup=True); doc.units = ezdxf.units.M; msp = doc.modelspace()
for n, c in [('WALL', 7), ('DOOR', 8), ('TEXT', 7), ('DIM', 8), ('Z8000', 3), ('FIXT', 8)]: doc.layers.add(n, color=c)
WT = 0.15
for u1, v1, u2, v2 in d['walls']:
    a, b = P(u1, v1), P(u2, v2); L = math.dist(a, b); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -dy * WT / 2, dx * WT / 2
    a2, b2 = (a[0] - dx * WT / 2, a[1] - dy * WT / 2), (b[0] + dx * WT / 2, b[1] + dy * WT / 2)
    pts = [(a2[0] + nx, a2[1] + ny), (b2[0] + nx, b2[1] + ny), (b2[0] - nx, b2[1] - ny), (a2[0] - nx, a2[1] - ny)]
    h = msp.add_hatch(color=7, dxfattribs={'layer': 'WALL'}); h.paths.add_polyline_path(pts, is_closed=True)
for hu, hv, eu, ev, su, sv in d['doors']:
    h, e = P(hu, hv), P(eu, ev); w = math.dist(h, e); s = (su, -sv)
    tip = (h[0] + s[0] * w, h[1] + s[1] * w); msp.add_line(h, tip, dxfattribs={'layer': 'DOOR', 'lineweight': 35})
    a0 = math.degrees(math.atan2(e[1] - h[1], e[0] - h[0])); a1 = math.degrees(math.atan2(tip[1] - h[1], tip[0] - h[0]))
    lo, hi = (a0, a1) if (a1 - a0) % 360 < 180 else (a1, a0)
    msp.add_arc(h, w, lo, hi, dxfattribs={'layer': 'DOOR'})
for u, v in d['sinks']:
    msp.add_circle(P(u, v), 0.17, dxfattribs={'layer': 'Z8000', 'color': 3, 'lineweight': 50}); msp.add_circle(P(u, v), 0.05, dxfattribs={'layer': 'Z8000', 'color': 3})
msp.add_circle(P(170, 560), 0.75, dxfattribs={'layer': 'Z8000', 'color': 5, 'linetype': 'DASHED', 'lineweight': 35})  # turning circle, accessible washroom
for n, u, v in d['rooms']:
    msp.add_text(n.upper(), height=0.15, dxfattribs={'layer': 'TEXT', 'style': 'OpenSans'}).set_placement(P(u, v), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    if n in d['sizes']: msp.add_text(d['sizes'][n], height=0.1, dxfattribs={'layer': 'TEXT', 'style': 'OpenSans'}).set_placement((P(u, v)[0], P(u, v)[1] - 0.21), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
# fixtures from the same data the 3D uses: exam tables, counters, chairs, tables
for u, v, along in d['beds']:
    c = P(u, v); w, l = (0.66, 1.78) if along else (1.78, 0.66)
    msp.add_lwpolyline([(c[0] - w / 2, c[1] - l / 2), (c[0] + w / 2, c[1] - l / 2), (c[0] + w / 2, c[1] + l / 2), (c[0] - w / 2, c[1] + l / 2)], close=True, dxfattribs={'layer': 'FIXT'})
for u1, v1, u2, v2 in d['counters']:
    a, b = P(u1, v1), P(u2, v2); L = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / L * 0.3, (b[0] - a[0]) / L * 0.3
    msp.add_lwpolyline([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], close=True, dxfattribs={'layer': 'FIXT'})
for u, v, r in d['chairs']:
    c = P(u, v); msp.add_circle(c, 0.21, dxfattribs={'layer': 'FIXT'})
for u, v, w, l in d['tables']:
    c = P(u, v); msp.add_lwpolyline([(c[0] - l / 2, c[1] - w / 2), (c[0] + l / 2, c[1] - w / 2), (c[0] + l / 2, c[1] + w / 2), (c[0] - l / 2, c[1] + w / 2)], close=True, dxfattribs={'layer': 'FIXT'})
doc.saveas(os.path.join(out, 'vida-plan.dxf'))
U0, V0, CW, CH = 36, 156, 812, 1350  # the crop the 3D floor uses (see _astro/z8k-clinic.js)
for name, bg, fg in [('sheet-dark', '#0b1a2e', '#e8eef5'), ('sheet-light', '#ece6dc', '#16324f')]:
    fig = plt.figure(figsize=(CW / 100, CH / 100), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(bg); fig.patch.set_facecolor(bg)
    cfg = Configuration(background_policy=BackgroundPolicy.CUSTOM, custom_bg_color=bg, color_policy=ColorPolicy.CUSTOM, custom_fg_color=fg, lineweight_scaling=1.2)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(msp, finalize=True)
    fig.set_size_inches(CW / 100, CH / 100); ax.set_position([0, 0, 1, 1]); ax.set_aspect('auto'); ax.set_xlim(U0 * K, (U0 + CW) * K); ax.set_ylim(-(V0 + CH) * K, -V0 * K)
    fig.savefig(os.path.join(out, name + '.png'), dpi=200, facecolor=bg); plt.close(fig)
print('ok', out)
