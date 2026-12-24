"""Rebuild the iHealth back-wall shelving in 3D from the solved camera, stock it, render 3 passes.
python3 scene.py OUTDIR SCALE SAMPLES SEED"""
import bpy, bmesh, math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import C, CFG, WALLS, to_world
from cam import proj
import packs
OUT, SC, SAMP, SEED = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
os.makedirs(OUT, exist_ok=True); TEX = OUT + '/tex'; os.makedirs(TEX, exist_ok=True)
rnd = random.Random(SEED)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
IW0, IH0 = CFG.get('size', [1440, 2160]); W, H = int(round(IW0 * SC)), int(round(IH0 * SC))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMP; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
sc.render.use_border = True; sc.render.use_crop_to_border = False
IW, IH = CFG.get('size', [1440, 2160])
bx0, by0, bx1, by1 = CFG['border']
sc.render.border_min_x, sc.render.border_max_x = bx0 / IW, bx1 / IW
sc.render.border_min_y, sc.render.border_max_y = 1 - by1 / IH, 1 - by0 / IH
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2

# ---- camera from the solved model (wall coords: X right along wall, Y into wall, Z up)
M = np.stack([C['eX'], C['eY'], C['eZ']], 1)             # cam coords of wall axes (columns)
pos = -M.T @ C['O']
xc, yc, zc = M.T @ np.array([1., 0, 0]), M.T @ np.array([0, 1., 0]), M.T @ np.array([0, 0, 1.])
from mathutils import Matrix, Vector
R = Matrix([[xc[i], -yc[i], -zc[i]] for i in range(3)])
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.matrix_world = Matrix.Translation(Vector(pos)) @ R.to_4x4()
cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = C['f'] * 36 / IW0
cd.shift_x = (IW0 / 2 - C['px']) / max(IW0, IH0); cd.shift_y = -(IH0 / 2 - C['py']) / max(IW0, IH0)
cd.clip_start = 0.1; cd.clip_end = 100
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view
for P in ([WALLS[0]['BAYS'][0]['x0'], 0, WALLS[0]['Zs'][0]], [WALLS[0]['BAYS'][-1]['x1'], WALLS[0]['D'], WALLS[0]['Zs'][-1]]):
    v = world_to_camera_view(sc, cam, Vector(P)); p = proj(C, P)[0]
    print('check', P, 'blender %.1f %.1f' % (v.x * IW0, (1 - v.y) * IH0), 'model %.1f %.1f' % tuple(p))

# ---- materials
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree
def tex_mat(name, path, rough=0.42, spec=0.4):
    m, nt = node_mat(name); bs = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Specular IOR Level'].default_value = spec
    return m
def flat_mat(name, col, rough=0.4, spec=0.45):
    m, nt = node_mat(name); bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = rough
    bs.inputs['Specular IOR Level'].default_value = spec; return m
def lin(c): return tuple(((v / 255) ** 2.2) for v in c)

WOOD_COL = tuple(CFG.get('wood_col', (0.50, 0.35, 0.21)))
wood, nt = node_mat('wood')
bs = nt.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*WOOD_COL, 1); bs.inputs['Roughness'].default_value = 0.6
hold = nt.nodes.new('ShaderNodeHoldout'); lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); nt.links.new(bs.outputs[0], mix.inputs[1]); nt.links.new(hold.outputs[0], mix.inputs[2])
outn = nt.nodes['Material Output']; nt.links.new(mix.outputs[0], outn.inputs['Surface'])
def wood_mode(mode):   # 'prod': holdout to camera, wood colour for light; else plain white diffuse
    if mode == 'prod':
        nt.links.new(mix.outputs[0], outn.inputs['Surface']); bs.inputs['Base Color'].default_value = (*WOOD_COL, 1)
    else:
        nt.links.new(bs.outputs[0], outn.inputs['Surface']); bs.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1)

def box(name, x0, x1, y0, y1, z0, z1, mat):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 + (v.co.x + .5) * (x1 - x0); v.co.y = y0 + (v.co.y + .5) * (y1 - y0); v.co.z = z0 + (v.co.z + .5) * (z1 - z0)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); o.data.materials.append(mat); sc.collection.objects.link(o); return o

def walls_geo():
    for wl in WALLS:
        A = Matrix(to_world(wl).tolist()); D, T, ALLZ, TOPZ, sp = wl['D'], wl['T'], wl['ALLZ'], wl['TOPZ'], wl['sp']
        ZLO, ZHI = ALLZ[-1] - sp - .1, TOPZ + .05
        objs = []
        for B in wl['BAYS']:
            bn = B['name']
            objs.append(box(bn + 'back', B['x0'] - .02, B['x1'] + .02, D, D + .02, ZLO, ZHI, wood))
            objs.append(box(bn + 'sideL', B['x0'] - .019, B['x0'], -.001, D, ZLO, ZHI, wood))
            objs.append(box(bn + 'sideR', B['x1'], B['x1'] + .019, -.001, D, ZLO, ZHI, wood))
            for k, z in enumerate(ALLZ):
                objs.append(box(bn + 'sh%d' % k, B['x0'], B['x1'], 0, D, z - T / 2, z + T / 2, wood))
            if wl['top']: objs.append(box(bn + 'top', B['x0'] - .02, B['x1'] + .02, -.03, D + .02, TOPZ, TOPZ + .04, wood))
        for o in objs: o.matrix_world = A @ o.matrix_world
walls_geo()
if CFG.get('floor', True):
    z0 = min((Vector(to_world(wl)[:3, 3]) + Vector((Matrix(to_world(wl).tolist()).to_3x3() @ Vector((0, 0, wl['ALLZ'][-1] - wl['sp'] - .1))))).z for wl in WALLS)
    box('floor', -8, 8, -8, 8, z0 - .02, z0, wood)

# ---- lights
def area(name, loc, target, size, energy, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size[0]; ld.shape = 'RECTANGLE'; ld.size_y = size[1]; ld.energy = energy; ld.color = col
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
for nm, (lo, tg, sz, en) in CFG['lights'].items(): area(nm, tuple(lo), tuple(tg), tuple(sz), en)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
wd.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.88, 0.85, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = CFG.get('world', 0.08)

# ---- SKUs
def uv_box(bm, w, d, h):
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            x, y, z = l.vert.co
            if abs(n.y) > .5: u, v = (x + w / 2) / w, z / h                     # front/back
            elif n.x > .5: u, v = y / d, z / h                                # right side
            elif n.x < -.5: u, v = 1 - y / d, z / h
            else: u, v = (x + w / 2) / w, 1 - y / d                           # top / bottom
            l[uv].uv = (u, v)
        f.material_index = 0 if n.y < -.5 else (2 if abs(n.z) > .5 else 1)
PS = max(wl['prod_scale'] for wl in WALLS)
def box_sku(i):
    w = rnd.choice([.045, .05, .055, .06, .065, .07, .08, .09, .1, .11]); h = rnd.uniform(.065, .17); d = rnd.choice([.02, .025, .03, .04, .05])
    if rnd.random() < .3: w, h = max(w, .07), min(h, .08)      # low wide cartons
    w, h, d = w * PS, h * PS, d * PS
    p = f'{TEX}/b{i}'; packs.box_faces(rnd, w, h, d, p)
    me = bpy.data.meshes.new('sku%d' % i); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= w; v.co.y = (v.co.y + .5) * d; v.co.z = (v.co.z + .5) * h
    bm.normal_update(); uv_box(bm, w, d, h)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.0007, segments=1, affect='EDGES')
    bm.to_mesh(me); bm.free()
    gl = rnd.uniform(.3, .5)
    for n in 'fst': me.materials.append(tex_mat(f'b{i}{n}', f'{p}_{n}.png', rough=gl))
    return dict(kind='box', me=me, w=w, d=d, h=h)
def bottle_sku(i):
    r = rnd.choice([.016, .019, .022, .026, .03, .035, .04]) * PS; hb = rnd.uniform(.05, .14) * PS
    amber = rnd.random() < .22
    p = f'{TEX}/l{i}'; packs.bottle_label(rnd, 2 * math.pi * r, hb * .62, p)
    me = bpy.data.meshes.new('skub%d' % i); bm = bmesh.new()
    seg = 40
    def ring(z, rr): return [bm.verts.new((rr * math.cos(2 * math.pi * k / seg), rr * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)]
    prof = [(0, r * .96), (.004, r), (hb * .78, r), (hb * .9, r * .92), (hb, r * .55), (hb + .001, r * .62)]
    rings = [ring(z, rr) for z, rr in prof]
    uvl = bm.loops.layers.uv.new()
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            f = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    # cap
    capr = r * .66; caph = rnd.uniform(.014, .024)
    c0 = ring(hb, capr); c1 = ring(hb + caph, capr)
    for k in range(seg): f = bm.faces.new((c0[k], c0[(k + 1) % seg], c1[(k + 1) % seg], c1[k])); f.material_index = 2
    f = bm.faces.new(c1); f.material_index = 2
    bm.normal_update()
    lz0, lz1 = hb * .14, hb * .76
    for f in bm.faces:
        cz = sum(v.co.z for v in f.verts) / len(f.verts)
        if f.material_index == 2: continue
        side = abs(f.normal.z) < .3
        f.material_index = 1 if (side and lz0 <= cz <= lz1) else 0
        for l in f.loops:
            ang = (math.atan2(l.vert.co.y, l.vert.co.x) / (2 * math.pi)) % 1.0
            l[uvl].uv = (ang, (l.vert.co.z - lz0) / (lz1 - lz0))
    # split label band: insert loops at label edges
    bm.to_mesh(me); bm.free()
    body = flat_mat(f'pl{i}', (0.22, 0.06, 0.01) if amber else (0.86, 0.86, 0.84), rough=.18 if amber else .38)
    me.materials.append(body); me.materials.append(tex_mat(f'lb{i}', p + '_l.png', rough=.5))
    me.materials.append(flat_mat(f'cp{i}', rnd.choice([(0.85, 0.85, 0.83), (0.85, 0.85, 0.83), (0.02, 0.02, 0.02), lin(rnd.choice(packs.ACC))]), rough=.45))
    for poly in me.polygons: poly.use_smooth = True
    return dict(kind='bottle', me=me, w=2 * r, d=2 * r, h=hb + caph, r=r)
SKUS = [box_sku(i) if rnd.random() < .6 else bottle_sku(i) for i in range(140)]
labmats = []
for i in range(14):
    packs.shelf_label(rnd, f'{TEX}/sl{i}.png'); labmats.append(tex_mat(f'sl{i}', f'{TEX}/sl{i}.png', rough=.55))
labme = []
for m in labmats:
    me = bpy.data.meshes.new('lab'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x + .5, l.vert.co.y + .5)
    for v in bm.verts: v.co.x, v.co.z, v.co.y = v.co.x * .05, v.co.y * .0175, 0
    bm.to_mesh(me); bm.free(); me.materials.append(m); labme.append(me)

# ---- stock the shelves
prods = []
def place(sku, X, Y, Z, rot, A):
    o = bpy.data.objects.new('p', sku['me']); sc.collection.objects.link(o)
    o.location = (X, Y, Z); o.rotation_euler = (0, 0, rot)
    if sku['kind'] == 'bottle': o.rotation_euler = (0, 0, rot + rnd.uniform(-1.2, 1.2) - math.pi / 2)
    if A is not None: o.matrix_world = A @ (Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4())
    prods.append(o)
for wi, wl in enumerate(WALLS):
  A = Matrix(to_world(wl).tolist()) if wi else None
  Cw, D, T, ALLZ, TOPZ = wl['C'], wl['D'], wl['T'], wl['ALLZ'], wl['TOPZ']; camZ = wl['eye']
  sclw = 1.0
  for B in wl['BAYS']:
    used = set()
    for k, z in enumerate(ALLZ):
        ztop = z + T / 2
        if ztop < B['zmin'] - .01 or ztop > B['zmax'] + .01: continue
        yimgs = proj(Cw, [[B['x0'], 0, ztop], [B['x1'], 0, ztop]])[:, 1]
        if yimgs.min() > by1 + 20 or yimgs.max() < by0 - 150: continue
        ceil_ = (ALLZ[k - 1] - T / 2) if k > 0 else TOPZ
        clear = ceil_ - ztop - wl['clear_extra']
        fits = [q for q in SKUS if q['h'] * sclw <= clear and q['d'] * sclw < D - .01]
        if len(fits) < 6: continue
        below = ztop < camZ - .05
        x = B['x0'] + rnd.uniform(.006, .02) * sclw
        while True:
            s = rnd.choice(fits)
            if id(s) in used and len(used) < len(fits) - 2: continue
            used.add(id(s)); n = rnd.choice([1, 1, 2, 2, 2, 3, 3, 4, 5])
            sw, sd, sh = s['w'] * sclw, s['d'] * sclw, s['h'] * sclw
            if rnd.random() < .04: x += rnd.uniform(.03, .1) * sclw; continue        # gap where stock has run down
            if wl['cfg'].get('labels', True):
                lo = bpy.data.objects.new('lab', rnd.choice(labme)); sc.collection.objects.link(lo)
                lo.location = (min(x + .027 * sclw, B['x1'] - .03 * sclw), -.0008, z)
                if A is not None: lo.matrix_world = A @ Matrix.Translation(lo.location)
                prods.append(lo)
            stack = 1 if s['kind'] == 'bottle' else (rnd.choice([1, 1, 1, 2]) if s['h'] < .09 else 1)
            stack = max(1, min(stack, int(clear / sh)))
            rows = (rnd.choice([2, 2, 3]) if below else rnd.choice([1, 2]))
            q = rnd.random(); gy = (rnd.uniform(.008, .02) if q < .6 else rnd.uniform(.03, .07) if q < .85 else rnd.uniform(.08, .14)) * sclw
            room = D - rows * (sd + .004) - .01
            gy = min(gy, room) if room > .008 else .008
            if room < .008: rows = max(1, int((D - .018) / (sd + .004)))
            done = False
            for j in range(n):
                g = rnd.uniform(.0015, .005) if s['kind'] == 'box' else rnd.uniform(.003, .008)
                if x + sw + g > B['x1'] - .004: done = True; break
                X = x + sw / 2
                yf = gy + rnd.uniform(-.004, .004)
                for rr in range(rows):
                    Y = yf + rr * (sd + .004) + (s['r'] * sclw if s['kind'] == 'bottle' else 0)
                    for st in range(stack if rr == 0 else 1):
                        place(s, X + rnd.uniform(-.001, .001), Y + rnd.uniform(-.002, .002), ztop + st * (sh + .0005),
                              rnd.uniform(-.05, .05), A)
                x += sw + g
            if done: break
print('objects', len(prods))

def render(mode, path):
    wood_mode(mode)
    for o in prods:
        o.hide_render = (mode == 'base'); o.visible_camera = (mode == 'prod')
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
render('prod', OUT + '/prod.png')
sc.cycles.samples = max(16, SAMP // 3)
render('shad', OUT + '/shad.png')
render('base', OUT + '/base.png')
print('done')
