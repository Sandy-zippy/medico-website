"""Compounding lab pictures made in code (Sandy, 24 Dec: 'design new pictures with code').

A clean room modelled in Blender (bpy) and rendered with Cycles:
white wall panels, coved sheet-vinyl floor, HEPA diffusers and LED panels in the
ceiling, low-wall return grilles, stainless compounding hoods, a pass-through, a
flush window and an interlocked door. Several camera set-ups give different rooms.

    python3 cleanroom.py <view> <out.png> [samples]
views: hoods, hazardous, ante, hoodclose, pod
"""
import sys, math
import bpy
from mathutils import Vector

VIEW = sys.argv[1] if len(sys.argv) > 1 else 'hoods'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cr.png'
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 96

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
import os
RS = float(os.environ.get('RS', '1'))
sc.render.resolution_x, sc.render.resolution_y = int(1200 * RS), int(1600 * RS)
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = -1.3
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.93, 0.96, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.25


def mat(name, col, rough=0.5, metal=0.0, emit=None, estr=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
        b.inputs['IOR'].default_value = 1.45
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    return m


WHITE = mat('wall', (0.86, 0.88, 0.89), 0.35)
SEAM = mat('seam', (0.62, 0.65, 0.68), 0.5)
FLOOR = mat('floor', (0.3, 0.47, 0.66), 0.14)
CEIL = mat('ceil', (0.9, 0.91, 0.92), 0.6)
STEEL = mat('steel', (0.78, 0.79, 0.8), 0.22, 1.0)
DSTEEL = mat('dsteel', (0.55, 0.57, 0.6), 0.35, 1.0)
GLASS = mat('glass', (0.95, 0.98, 1.0), 0.0, trans=1.0)
LED = mat('led', (1, 1, 1), 0.5, emit=(1, 0.98, 0.95), estr=9)
HEPA = mat('hepa', (0.72, 0.74, 0.76), 0.45, 0.6)
GRILLE = mat('grille', (0.6, 0.62, 0.64), 0.5, 0.5)
DARK = mat('dark', (0.06, 0.07, 0.08), 0.4)
HOODW = mat('hoodw', (0.93, 0.93, 0.92), 0.3)
SCREEN = mat('screen', (0.05, 0.1, 0.12), 0.2, emit=(0.25, 0.85, 0.55), estr=2.5)
BEYOND = mat('beyond', (0.9, 0.92, 0.94), 0.5, emit=(0.93, 0.95, 0.97), estr=1.2)
SEAT = mat('seat', (0.08, 0.09, 0.1), 0.6)


def box(name, loc, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 3
    return o


def cyl(name, loc, r, h, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=24)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); return o


# ---- room: x 0..L, y 0..D, z 0..H
L, D, H = 5.4, 4.2, 2.75
T = 0.08
box('floor', (L / 2, D / 2, -0.02), (L + 1, D + 1, 0.04), FLOOR)
box('ceil', (L / 2, D / 2, H + 0.02), (L + 1, D + 1, 0.04), CEIL)
walls = {
    'back': ((L / 2, D + T / 2, H / 2), (L + 2 * T, T, H)),
    'left': ((-T / 2, D / 2, H / 2), (T, D, H)),
    'right': ((L + T / 2, D / 2, H / 2), (T, D, H)),
    'front': ((L / 2, -T / 2, H / 2), (L + 2 * T, T, H)),
}
W = {k: box(k, *v, WHITE) for k, v in walls.items()}


def cut(wall, loc, size):
    c = box('cut', loc, size, WHITE)
    m = W[wall].modifiers.new('cut', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'
    c.hide_render = True; c.hide_viewport = True


# floor cove: vinyl turned up the wall (a quarter-round strip + 10 cm upstand)
def cove(x0, y0, x1, y1, inward):
    ln = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ang = math.atan2(y1 - y0, x1 - x0)
    o = box('cove', (cx + inward[0] * 0.01, cy + inward[1] * 0.01, 0.06), (ln, 0.02, 0.12), FLOOR)
    o.rotation_euler[2] = ang
    q = cyl('covr', (cx + inward[0] * 0.03, cy + inward[1] * 0.03, 0.03), 0.03, ln, FLOOR, rot=(0, math.pi / 2, ang))


cove(0, D, L, D, (0, -1)); cove(0, 0, 0, D, (1, 0)); cove(L, 0, L, D, (-1, 0)); cove(0, 0, L, 0, (0, 1))

# wall panel seams every 1.2 m
for x in [1.2 * i for i in range(1, 5)]:
    box('s', (x, D - 0.004, H / 2 + 0.06), (0.006, 0.01, H - 0.12), SEAM)
    box('s', (x, 0.004, H / 2 + 0.06), (0.006, 0.01, H - 0.12), SEAM)
for y in [1.2 * i for i in range(1, 4)]:
    box('s', (0.004, y, H / 2 + 0.06), (0.01, 0.006, H - 0.12), SEAM)
    box('s', (L - 0.004, y, H / 2 + 0.06), (0.01, 0.006, H - 0.12), SEAM)

# ceiling: LED panels + HEPA diffusers (perforated face drawn as a grid of dots)
for (x, y) in [(1.5, 1.4), (3.9, 1.4), (1.5, 3.0), (3.9, 3.0)]:
    box('led', (x, y, H - 0.006), (0.6, 1.2, 0.012), LED)
    box('ledf', (x, y, H - 0.002), (0.64, 1.24, 0.006), DSTEEL)
for (x, y) in [(2.7, 1.0), (2.7, 3.3)]:
    box('hepaf', (x, y, H - 0.01), (0.66, 0.66, 0.02), STEEL)
    box('hepa', (x, y, H - 0.022), (0.58, 0.58, 0.01), HEPA)
    for i in range(9):
        box('hl', (x - 0.24 + i * 0.06, y, H - 0.028), (0.006, 0.56, 0.004), GRILLE)

# low-wall return grilles
for x in (0.6, 4.6):
    box('ret', (x, D - 0.045, 0.32), (0.5, 0.02, 0.3), GRILLE)
    for i in range(8):
        box('rl', (x, D - 0.058, 0.2 + i * 0.034), (0.46, 0.006, 0.01), DARK)


def hood(x, y, rot=0.0, w=1.25):
    """Compounding hood (biological safety cabinet) on its stand, against a wall."""
    parts = []
    d = 0.8
    parts.append(box('hs1', (-w / 2 + 0.03, 0, 1.375), (0.06, d, 0.55), HOODW))      # side
    parts.append(box('hs2', (w / 2 - 0.03, 0, 1.375), (0.06, d, 0.55), HOODW))       # side
    parts.append(box('hbk', (0, d / 2 - 0.03, 1.375), (w - 0.12, 0.06, 0.55), HOODW))             # back
    parts.append(box('hup', (0, 0, 1.86), (w, d, 0.42), HOODW, 0.02))                     # upper cabinet
    parts.append(box('hlo', (0, 0, 1.06), (w, d, 0.07), HOODW, 0.01))                     # base
    parts.append(box('hws', (0, 0.0, 1.105), (w - 0.14, d - 0.14, 0.02), STEEL))          # work surface
    parts.append(box('hin', (0, d / 2 - 0.07, 1.36), (w - 0.14, 0.02, 0.5), STEEL))       # interior back
    parts.append(box('hli', (0, 0.0, 1.635), (w - 0.2, 0.25, 0.01), LED))                 # interior light
    parts.append(box('grl', (0, -d / 2 + 0.06, 1.13), (w - 0.16, 0.08, 0.01), GRILLE))    # front grille
    g = box('sash', (0, -d / 2 - 0.01, 1.47), (w - 0.1, 0.012, 0.34), GLASS)
    g.rotation_euler[0] = math.radians(-8); parts.append(g)
    parts.append(box('sashf', (0, -d / 2 - 0.02, 1.64), (w - 0.08, 0.02, 0.03), DSTEEL))
    parts.append(box('top', (0, 0.02, 2.12), (w - 0.1, d - 0.1, 0.1), HOODW, 0.01))
    parts.append(box('panel', (w / 2 - 0.16, -d / 2 - 0.005, 1.9), (0.18, 0.01, 0.08), SCREEN))
    for sx in (-w / 2 + 0.05, w / 2 - 0.05):
        for sy in (-d / 2 + 0.06, d / 2 - 0.06):
            parts.append(box('leg', (sx, sy, 0.52), (0.04, 0.04, 1.02), STEEL))
    parts.append(box('rail', (0, -d / 2 + 0.06, 0.2), (w - 0.1, 0.03, 0.03), STEEL))
    parts.append(box('rail', (0, d / 2 - 0.06, 0.2), (w - 0.1, 0.03, 0.03), STEEL))
    for p in parts:
        v = Vector(p.location); c, s = math.cos(rot), math.sin(rot)
        p.location = (x + v.x * c - v.y * s, y + v.x * s + v.y * c, v.z)
        p.rotation_euler[2] += rot


def cart(x, y, rot=0.0):
    ps = []
    for z in (0.15, 0.55, 0.95):
        ps.append(box('sh', (0, 0, z), (0.9, 0.45, 0.025), STEEL))
    for sx in (-0.43, 0.43):
        for sy in (-0.2, 0.2):
            ps.append(cyl('post', (sx, sy, 0.5), 0.012, 1.0, STEEL))
            ps.append(cyl('wheel', (sx, sy, 0.04), 0.035, 0.03, DARK, rot=(math.pi / 2, 0, 0)))
    for p in ps:
        v = Vector(p.location); c, s = math.cos(rot), math.sin(rot)
        p.location = (x + v.x * c - v.y * s, y + v.x * s + v.y * c, v.z); p.rotation_euler[2] += rot


def stool(x, y):
    cyl('seat', (x, y, 0.62), 0.19, 0.08, SEAT)
    cyl('stem', (x, y, 0.35), 0.025, 0.5, STEEL)
    cyl('base', (x, y, 0.05), 0.21, 0.03, DARK)
    for a in range(5):
        t = a * 2 * math.pi / 5
        cyl('cast', (x + 0.19 * math.cos(t), y + 0.19 * math.sin(t), 0.025), 0.025, 0.02, DARK, rot=(math.pi / 2, 0, t))


def window_in(wall, cx, cz, w, h):
    """Flush double-glazed window, with a lit room beyond."""
    if wall in ('left', 'right'):
        xw = 0 if wall == 'left' else L
        cut(wall, (xw, cx, cz), (0.3, w, h))
        for (fy, fz, fw, fh) in ((cx, cz + h / 2 + 0.02, w + 0.08, 0.04), (cx, cz - h / 2 - 0.02, w + 0.08, 0.04),
                                 (cx - w / 2 - 0.02, cz, 0.04, h), (cx + w / 2 + 0.02, cz, 0.04, h)):
            box('frame', (xw + (0.01 if wall == 'left' else -0.01), fy, fz), (0.02, fw, fh), DSTEEL)
        box('gl', (xw, cx, cz), (0.01, w, h), GLASS)
        bx = xw - 1.2 if wall == 'left' else xw + 1.2
        box('beyond', (bx, cx, cz), (0.02, w + 1, h + 1), BEYOND)
    else:
        yw = D if wall == 'back' else 0
        cut(wall, (cx, yw, cz), (w, 0.3, h))
        for (fx, fz, fw, fh) in ((cx, cz + h / 2 + 0.02, w + 0.08, 0.04), (cx, cz - h / 2 - 0.02, w + 0.08, 0.04),
                                 (cx - w / 2 - 0.02, cz, 0.04, h), (cx + w / 2 + 0.02, cz, 0.04, h)):
            box('frame', (fx, yw - 0.01, fz), (fw, 0.02, fh), DSTEEL)
        box('gl', (cx, yw, cz), (w, 0.01, h), GLASS)
        if VIEW != 'pod':
            box('beyond', (cx, yw + 1.5, cz), (w + 1.5, 0.02, h + 1), BEYOND)


def door(wall, c, w=1.0):
    """Interlocked swing door with a vision panel, push plate and status light."""
    h = 2.13
    if wall in ('left', 'right'):
        xw = 0 if wall == 'left' else L; sgn = 1 if wall == 'left' else -1
        box('dframe', (xw + sgn * 0.015, c, h / 2 + 0.02), (0.03, w + 0.1, h + 0.08), DSTEEL)
        box('dleaf', (xw + sgn * 0.035, c, h / 2), (0.04, w, h), HOODW)
        box('dvis', (xw + sgn * 0.058, c, 1.45), (0.005, 0.26, 0.7), GLASS)
        box('dvf', (xw + sgn * 0.056, c, 1.45), (0.003, 0.3, 0.74), DSTEEL)
        box('plate', (xw + sgn * 0.06, c + w / 2 - 0.15, 1.05), (0.004, 0.1, 0.3), STEEL)
        box('kick', (xw + sgn * 0.058, c, 0.15), (0.004, w - 0.04, 0.3), STEEL)
        box('lamp', (xw + sgn * 0.01, c, h + 0.15), (0.03, 0.12, 0.06), SCREEN)
    else:
        yw = D if wall == 'back' else 0; sgn = -1 if wall == 'back' else 1
        box('dframe', (c, yw + sgn * 0.015, h / 2 + 0.02), (w + 0.1, 0.03, h + 0.08), DSTEEL)
        box('dleaf', (c, yw + sgn * 0.035, h / 2), (w, 0.04, h), HOODW)
        box('dvf', (c, yw + sgn * 0.056, 1.45), (0.3, 0.003, 0.74), DSTEEL)
        box('dvis', (c, yw + sgn * 0.058, 1.45), (0.26, 0.005, 0.7), BEYOND)
        box('plate', (c + w / 2 - 0.15, yw + sgn * 0.06, 1.05), (0.1, 0.004, 0.3), STEEL)
        box('kick', (c, yw + sgn * 0.058, 0.15), (w - 0.04, 0.004, 0.3), STEEL)
        box('lamp', (c, yw + sgn * 0.01, h + 0.15), (0.12, 0.03, 0.06), SCREEN)


def passthrough(wall, c, z=1.1):
    if wall == 'right':
        box('pt', (L - 0.02, c, z), (0.08, 0.6, 0.6), STEEL, 0.01)
        box('ptg', (L - 0.065, c, z), (0.01, 0.46, 0.46), GLASS)
        box('ptin', (L + 0.2, c, z), (0.4, 0.5, 0.5), BEYOND)
        box('pth', (L - 0.08, c + 0.2, z), (0.03, 0.03, 0.18), DSTEEL)
    else:
        yw = D
        box('pt', (c, yw - 0.02, z), (0.6, 0.08, 0.6), STEEL, 0.01)
        box('ptg', (c, yw - 0.065, z), (0.46, 0.01, 0.46), GLASS)
        box('pth', (c + 0.2, yw - 0.08, z), (0.03, 0.03, 0.18), DSTEEL)


def gauge(wall, c, z=1.75):
    """Room pressure monitor: small lit display beside the door."""
    if wall in ('left', 'right'):
        xw = 0 if wall == 'left' else L; sgn = 1 if wall == 'left' else -1
        box('gb', (xw + sgn * 0.02, c, z), (0.03, 0.16, 0.12), DSTEEL)
        box('gs', (xw + sgn * 0.036, c, z + 0.01), (0.004, 0.12, 0.06), SCREEN)
    else:
        yw = D if wall == 'back' else 0; sgn = -1 if wall == 'back' else 1
        box('gb', (c, yw + sgn * 0.02, z), (0.16, 0.03, 0.12), DSTEEL)
        box('gs', (c, yw + sgn * 0.036, z + 0.01), (0.12, 0.004, 0.06), SCREEN)


def sink(x, y):
    """Stainless hands-free scrub sink on the back wall."""
    box('basin', (x, y - 0.25, 0.86), (0.7, 0.45, 0.22), STEEL, 0.02)
    box('bin', (x, y - 0.25, 0.9), (0.6, 0.35, 0.18), DSTEEL)
    box('splash', (x, y - 0.03, 1.2), (0.72, 0.04, 0.5), STEEL)
    cyl('spout', (x, y - 0.12, 1.25), 0.014, 0.22, STEEL, rot=(math.pi / 2, 0, 0))
    box('knee', (x, y - 0.4, 0.55), (0.12, 0.04, 0.12), STEEL)
    box('soap', (x + 0.5, y - 0.05, 1.35), (0.12, 0.08, 0.22), HOODW)


def bench(x, y, l=1.5):
    box('bt', (x, y, 0.46), (l, 0.4, 0.04), STEEL)
    for sx in (-l / 2 + 0.1, l / 2 - 0.1):
        box('bl', (x + sx, y, 0.23), (0.04, 0.34, 0.44), STEEL)


def camera(loc, look, lens=20):
    cam = bpy.data.cameras.new('c'); cam.lens = lens; cam.sensor_width = 36
    o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o)
    d = Vector(look) - Vector(loc)
    o.location = loc; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = o
    cam.shift_y = 0.0


# soft fill so corners are not black (the LED panels carry the key light)
ld = bpy.data.lights.new('fill', 'AREA'); ld.energy = 120; ld.size = 4
lo = bpy.data.objects.new('fill', ld); sc.collection.objects.link(lo); lo.location = (L / 2, D / 2, H - 0.15)

if VIEW == 'hoods':          # sterile room, two hoods on the back wall, window on the right
    hood(1.5, D - 0.42); hood(3.0, D - 0.42)
    stool(1.45, D - 1.25); stool(3.05, D - 1.35)
    cart(4.6, D - 0.35)
    window_in('right', 1.6, 1.4, 1.4, 1.0)
    gauge('left', 1.0)
    camera((L - 0.7, 0.45, 1.45), (1.9, D - 0.4, 0.95), 22)
elif VIEW == 'hazardous':    # negative room: one hood, pass-through, door with monitor
    hood(2.0, D - 0.42)
    passthrough('back', 3.6)
    cart(0.6, D - 0.35)
    door('right', 1.4)
    gauge('right', 2.3)
    stool(2.05, D - 1.3)
    camera((0.45, 0.4, 1.55), (3.2, D - 0.8, 1.05), 19)
elif VIEW == 'ante':         # anteroom: scrub sink, gowning bench, door into the clean room
    sink(1.3, D)
    bench(3.6, 2.2, 1.6)
    door('back', 3.6)
    window_in('right', 1.5, 1.4, 1.2, 1.0)
    gauge('back', 4.35)
    box('shelf', (0.25, 1.6, 1.5), (0.4, 0.9, 0.03), STEEL)
    box('shelf2', (0.25, 1.6, 1.1), (0.4, 0.9, 0.03), STEEL)
    for i in range(5):
        box('gown', (0.25, 1.25 + i * 0.17, 1.56), (0.3, 0.14, 0.09), HOODW, 0.02)
    camera((L - 0.5, 0.45, 1.6), (2.0, D - 0.3, 1.0), 18)
elif VIEW == 'hoodclose':    # close on a hood: lit work zone, sash, stainless surface
    hood(2.0, D - 0.42); hood(3.45, D - 0.42)
    stool(2.6, D - 1.25)
    gauge('back', 4.6)
    box('tray', (1.85, D - 0.45, 1.125), (0.42, 0.3, 0.015), STEEL)
    for i, (bx, by) in enumerate([(1.72, D - 0.5), (1.8, D - 0.38), (1.9, D - 0.52), (2.0, D - 0.4)]):
        cyl('vial', (bx, by, 1.17), 0.028, 0.08, GLASS if i % 2 else HOODW)
        cyl('cap', (bx, by, 1.215), 0.02, 0.012, mat('cap%d' % i, (0.1, 0.35, 0.65) if i % 2 else (0.85, 0.85, 0.85), 0.4))
    box('bag', (2.3, D - 0.42, 1.19), (0.16, 0.03, 0.14), mat('bag', (0.9, 0.93, 0.95), 0.15, trans=0.6))
    camera((0.9, D - 1.9, 1.38), (2.25, D - 0.5, 1.3), 26)

elif VIEW == 'pod':          # Coastal Care 2026 pod: sterile room, hoods on the side wall, flush window and door to the next room
    hood(0.42, 1.55, math.pi / 2); hood(0.42, 3.0, math.pi / 2)
    stool(1.3, 1.6); stool(1.35, 3.05)
    window_in('back', 2.55, 1.45, 1.9, 1.1)
    door('back', 4.35)
    gauge('back', 3.75)
    passthrough('right', 2.2)
    cart(L - 0.35, 3.5, math.pi / 2)
    # the next room of the pod, seen through the window: its own hood, LED panel and back wall
    R2 = 3.0
    box('f2', (L / 2, D + R2 / 2, -0.02), (L, R2, 0.04), FLOOR)
    box('c2', (L / 2, D + R2 / 2, H + 0.02), (L, R2, 0.04), CEIL)
    box('w2', (L / 2, D + R2 + T / 2, H / 2), (L, T, H), WHITE)
    box('w2l', (-T / 2, D + R2 / 2, H / 2), (T, R2, H), WHITE)
    box('led2', (2.4, D + 1.4, H - 0.006), (0.6, 1.2, 0.012), LED)
    hood(2.3, D + R2 - 0.42)
    stool(2.0, D + 1.6)
    cove(0, D + R2, L, D + R2, (0, -1))
    camera((L - 0.5, 0.3, 1.55), (1.9, D - 0.2, 1.4), 19)

bpy.context.view_layer.update()
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('wrote', OUT)
