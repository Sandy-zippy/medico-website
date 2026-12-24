"""Coastal Care Compounding Lab, December 2026, made in code (Dal 23 Dec: 'clean up this picture').

The stage the job is at: the Clean Room pod is standing, and above it the new
mezzanine steel, the spiral duct trunks with their drops into the pod roof, the
hood exhaust stacks and the air handler on the reinforced mezzanine.
Modelled in Blender (bpy) and rendered with Cycles.

    python3 mezz.py <out.png> [samples]      (RS=1.2 env for 1440x1920)
"""
import sys, os, math
import bpy
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/mezz.png'
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 96
RS = float(os.environ.get('RS', '1'))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = int(1200 * RS), int(1600 * RS)
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = -1.5
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.82, 0.85, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.08


def mat(name, col, rough=0.5, metal=0.0, emit=None, estr=0.0, bump=0.0, bscale=40.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


GALV = mat('galv', (0.72, 0.74, 0.76), 0.32, 1.0, bump=0.08, bscale=120)
SPIRAL = mat('spiral', (0.58, 0.6, 0.62), 0.38, 1.0)
PRIMER = mat('primer', (0.24, 0.26, 0.28), 0.55, 0.2)
PODW = mat('podw', (0.76, 0.77, 0.78), 0.45)
SEAM = mat('seam', (0.6, 0.62, 0.64), 0.5)
DECK = mat('deck', (0.17, 0.17, 0.18), 0.8, bump=0.15, bscale=8)
JOIST = mat('joist', (0.32, 0.33, 0.35), 0.6, 0.3)
CONC = mat('conc', (0.62, 0.61, 0.59), 0.85, bump=0.1, bscale=6)
AHU = mat('ahu', (0.8, 0.81, 0.8), 0.4, 0.1)
AHUD = mat('ahud', (0.55, 0.57, 0.58), 0.4, 0.3)
LED = mat('led', (1, 1, 1), 0.5, emit=(1, 0.97, 0.93), estr=14)
GRATE = mat('grate', (0.4, 0.42, 0.44), 0.5, 0.6)
YEL = mat('yel', (0.85, 0.65, 0.1), 0.5)
BLUE = mat('blue', (0.1, 0.25, 0.6), 0.5)
STEEL = mat('steel', (0.8, 0.81, 0.82), 0.2, 1.0)
DARK = mat('dark', (0.05, 0.05, 0.06), 0.5)


def box(name, loc, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 2
    return o


def cyl(name, loc, r, h, m, rot=(0, 0, 0), v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); return o


def pipe(pts, r, m=GALV, bend=None):
    """Spiral duct along a polyline, every corner bent round (radius 1.5 r), with spiral seams."""
    bend = bend or 1.5 * r
    P = [Vector(p) for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u, w = (a - b).normalized(), (c - b).normalized()
        t1, t2 = b + u * bend, b + w * bend
        for k in range(9):          # quadratic arc through the corner
            s = k / 8
            out.append((1 - s) ** 2 * t1 + 2 * (1 - s) * s * b + s * s * t2)
    out.append(P[-1])
    cu = bpy.data.curves.new('duct', 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(out) - 1)
    for i, p in enumerate(out): sp.points[i].co = (*p, 1)
    cu.bevel_depth = r; cu.bevel_resolution = 8; cu.use_fill_caps = True
    o = bpy.data.objects.new('duct', cu); sc.collection.objects.link(o); o.data.materials.append(m)
    # spiral lock seams: thin rings every 0.3 m along straight runs
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; L = (b - a).length; d = (b - a).normalized()
        n = int((L - 2 * bend) / 0.3)
        for k in range(1, n):
            c = a + d * (bend + k * 0.3)
            bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.002, minor_radius=0.004, location=c,
                                             major_segments=32, minor_segments=6)
            t = bpy.context.object; t.data.materials.append(SPIRAL)
            t.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


# ---- the unit: pod roof at z=0 spreading away (+y), mezzanine deck above at z=3.6
box('podroof', (0, 5, -0.05), (9, 12, 0.1), PODW)
for x in [-3.6 + 1.2 * i for i in range(7)]:
    box('ps', (x, 5, 0.002), (0.012, 12, 0.004), SEAM)
for y in [0.2 + 1.2 * i for i in range(10)]:
    box('ps', (0, y, 0.002), (9, 0.012, 0.004), SEAM)
box('backwall', (0, 10.2, 2.0), (12, 0.3, 5.0), CONC)
box('leftwall', (-4.6, 5, 1.6), (0.3, 12, 5.0), CONC)
box('rightwall', (4.6, 5, 1.6), (0.3, 12, 5.0), CONC)
for x in [-3.0 + 1.5 * i for i in range(5)]:
    box('tilt', (x + 0.75, 10.04, 1.6), (0.01, 0.02, 5.0), DARK)
box('deck', (0, 5, 4.12), (12, 14, 0.05), DECK)
for x in [-4.5 + 0.3 * i for i in range(31)]:
    box('rib', (x, 5, 4.06), (0.08, 14, 0.07), DECK)
for y in [1.0 + 1.6 * i for i in range(6)]:                 # steel joists under the deck
    box('jt', (0, y, 3.97), (9.2, 0.1, 0.03), JOIST)
    box('jw', (0, y, 3.8), (9.2, 0.012, 0.32), JOIST)
    box('jb', (0, y, 3.63), (9.2, 0.1, 0.03), JOIST)
# LED strip lights under the joists
for (x, y) in [(-2.4, 2.0), (1.2, 2.0), (-2.4, 5.2), (1.2, 5.2), (-0.6, 8.0), (2.8, 8.0)]:
    box('ledh', (x, y, 3.45), (1.25, 0.16, 0.05), STEEL)
    box('led', (x, y, 3.422), (1.18, 0.11, 0.01), LED)
    ld = bpy.data.lights.new('l', 'AREA'); ld.energy = 140; ld.size = 1.2; ld.shape = 'RECTANGLE'; ld.size_y = 0.2
    lo = bpy.data.objects.new('l', ld); sc.collection.objects.link(lo); lo.location = (x, y, 3.40)

# ---- the new mezzanine steel (foreground): a W-beam across the frame on two columns
def wbeam(x0, x1, y, ztop, dpt=0.46, fl=0.2, m=PRIMER):
    L = x1 - x0; cx = (x0 + x1) / 2
    box('wtf', (cx, y, ztop - 0.01), (L, fl, 0.02), m, 0.003)
    box('wbf', (cx, y, ztop - dpt + 0.01), (L, fl, 0.02), m, 0.003)
    box('wweb', (cx, y, ztop - dpt / 2), (L, 0.012, dpt - 0.04), m)
wbeam(-4.4, 4.4, 1.05, 0.62)
for x in (-3.2, 3.0):
    box('col', (x, 1.05, -0.4), (0.2, 0.2, 1.6), PRIMER)
    box('cap', (x, 1.05, 0.165), (0.3, 0.3, 0.02), PRIMER)
wbeam(-4.4, 4.4, 6.9, 0.25, 0.36, 0.17)                    # second line of new steel further back
# grating platform at the right on the new steel, the air handler on it
box('grate', (3.1, 4.3, 0.62), (2.4, 4.6, 0.04), GRATE)
for y in [2.2 + 0.09 * i for i in range(46)]:
    box('gb', (3.1, y, 0.645), (2.4, 0.008, 0.01), DARK)
for (x, y) in [(1.95, 2.1), (1.95, 6.5), (4.3, 6.5)]:
    box('gcol', (x, y, 0.29), (0.12, 0.12, 0.62), PRIMER)
# the air handler: casing, access doors with hinges and latches, filter section, supply plenum
ax, ay, az = 3.15, 4.4, 0.64
box('ahu', (ax, ay, az + 0.85), (1.7, 3.2, 1.7), AHU, 0.01)
box('ahub', (ax, ay, az + 0.05), (1.78, 3.28, 0.1), AHUD)
for i, (y0, y1) in enumerate([(2.95, 3.85), (3.95, 4.85), (4.95, 5.85)]):
    box('door', (ax - 0.852, (y0 + y1) / 2, az + 0.85), (0.01, y1 - y0, 1.45), AHU, 0.004)
    for z in (0.35, 1.3):
        box('hinge', (ax - 0.862, y1 - 0.04, az + z), (0.02, 0.03, 0.12), AHUD)
    box('latch', (ax - 0.865, y0 + 0.08, az + 0.85), (0.03, 0.04, 0.16), DARK)
box('plate', (ax - 0.858, 3.4, az + 1.45), (0.004, 0.24, 0.12), STEEL)
pipe([(ax - 0.6, ay - 1.6, az + 1.2), (ax - 0.6, ay - 2.2, az + 1.2), (ax - 0.6, ay - 2.2, 2.9),
      (-3.2, ay - 2.2, 2.9)], 0.3)
                         # supply trunk out of the unit, across the frame
pipe([(ax + 0.2, ay + 1.6, az + 1.3), (ax + 0.2, ay + 2.6, az + 1.3), (ax + 0.2, ay + 2.6, 3.05),
      (ax + 0.2, 9.4, 3.05)], 0.26)                         # return trunk to the back
# condensate and refrigerant lines from the unit (insulated, neat)
for k, zz in enumerate((0.95, 1.05)):
    pipe([(ax + 0.86, 3.2 + 0.1 * k, az + zz), (ax + 1.2, 3.2 + 0.1 * k, az + zz), (ax + 1.2, 3.2 + 0.1 * k, 3.0)],
         0.025, DARK, 0.06)

# supply branches off the trunk, dropping to the HEPA housings on the pod roof
for x in (-2.4, -0.9, 0.6):
    pipe([(x, ay - 2.2, 2.9), (x, ay - 1.2, 2.9), (x, ay - 1.2, 1.4), (x, ay + 0.9, 1.4), (x, ay + 0.9, 0.33)], 0.16)
    box('hepa', (x, ay + 0.9, 0.17), (0.72, 0.72, 0.34), PODW, 0.01)
    box('hepac', (x, ay + 0.9, 0.345), (0.3, 0.3, 0.03), GALV)
# a second run to the far rooms
pipe([(-3.2, ay - 2.2, 2.9), (-3.6, ay - 2.2, 2.9), (-3.6, 8.2, 2.9), (-1.2, 8.2, 2.9), (-1.2, 8.2, 0.3)], 0.22)
box('hepa2', (-1.2, 8.2, 0.15), (0.8, 0.8, 0.3), PODW, 0.01)
pipe([(-3.6, 6.4, 2.9), (-2.4, 6.4, 2.9), (-2.4, 6.4, 0.3)], 0.15)
box('hepa3', (-2.4, 6.4, 0.15), (0.66, 0.66, 0.3), PODW, 0.01)
# hood exhaust: stainless stacks up from the pod roof to the roof fans, with dampers
for (x, y) in [(-0.2, 7.4), (1.4, 8.6)]:
    cyl('ex', (x, y, 1.8), 0.13, 3.6, STEEL)
    cyl('dmp', (x, y, 1.0), 0.15, 0.16, AHUD)
    box('act', (x + 0.17, y, 1.0), (0.12, 0.1, 0.14), DARK)
    box('ehb', (x, y, 0.08), (0.5, 0.5, 0.16), PODW, 0.01)
# the pod's roof hatch and a tidy cable tray, the sprinkler main
box('hatch', (1.6, 3.4, 0.03), (0.9, 0.9, 0.06), PODW, 0.01)
box('hatchh', (1.6, 3.0, 0.08), (0.3, 0.03, 0.03), YEL)
box('tray', (0, 9.6, 2.2), (8.8, 0.3, 0.06), GALV)
for x in [-4.2 + 0.6 * i for i in range(15)]:
    box('tr', (x, 9.6, 2.24), (0.02, 0.3, 0.06), GALV)
cyl('sprk', (0, 9.3, 3.55), 0.05, 8.8, mat('red', (0.6, 0.06, 0.05), 0.4), rot=(0, math.pi / 2, 0))
for x in (-2.5, 0, 2.5):
    cyl('spd', (x, 9.3, 3.35), 0.02, 0.4, mat('red2', (0.6, 0.06, 0.05), 0.4))
# a pallet jack's worth of order: two labelled-free boxes of duct fittings stacked square near the wall
box('crate', (-3.7, 9.4, 0.25), (0.9, 0.6, 0.5), mat('card', (0.55, 0.42, 0.28), 0.8))
box('crate2', (-3.7, 9.4, 0.62), (0.7, 0.5, 0.24), mat('card2', (0.6, 0.47, 0.32), 0.8))

# the mezzanine we stand on: new concrete topping on the deck, the W-beam is its edge
box('mz', (0, -1.0, 0.6), (9.0, 4.0, 0.06), mat('mzc', (0.2, 0.2, 0.2), 0.7, bump=0.3, bscale=14))
for x in (-3.0, -1.0, 1.0, 3.0):
    box('mzj', (x, -1.0, 0.632), (0.01, 4.0, 0.004), DARK)
box('mzedge', (0, 0.94, 0.6), (9.0, 0.04, 0.07), YEL)
# camera: standing on the new mezzanine steel line, looking over the pod roof
cam = bpy.data.cameras.new('c'); cam.lens = 20; cam.sensor_width = 36
o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o)
loc = Vector((-0.5, -1.2, 2.35)); look = Vector((0.4, 6.0, 1.0))
o.location = loc; o.rotation_euler = (look - loc).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
fl = bpy.data.lights.new('fill', 'AREA'); fl.energy = 160; fl.size = 5
fo = bpy.data.objects.new('fill', fl); sc.collection.objects.link(fo); fo.location = (0, -1.0, 2.6)
fo.rotation_euler = (math.radians(70), 0, 0)

bpy.context.view_layer.update()
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('wrote', OUT)
