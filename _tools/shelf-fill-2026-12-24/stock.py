"""Pharmacy stock made in code (bpy + PIL): rows of boxes and bottles on a shelf, rendered front-on
with a transparent background, to be warped into empty shelf cells of real project photos.
No words on any pack: brand colour bands, panels, emblems only.
usage: python3 stock.py OUTDIR N_STRIPS [seed0]"""
import bpy, math, random, sys, os
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]; N = int(sys.argv[2]); S0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1
os.makedirs(OUT + '/tex', exist_ok=True)
W_M, H_M = 1.2, 0.34          # strip size in metres
PX = 1600                     # strip width in px
TILTS = {'lo': -12, 'mid': 0, 'hi': 14, 'top': 26}   # degrees camera looks down (+) / up (-)

ACC = [(22, 62, 128), (170, 28, 40), (18, 110, 70), (92, 48, 128), (214, 98, 24), (0, 120, 140),
       (212, 168, 30), (30, 44, 86), (150, 24, 90), (70, 140, 50), (44, 96, 170), (120, 124, 130),
       (200, 60, 60), (10, 90, 160)]
PALE = [(214, 230, 244), (222, 238, 222), (248, 236, 200), (250, 224, 204), (236, 226, 242), (226, 240, 240)]

def pack_tex(path, w, h, rnd, kind):
    W = 400; H = max(60, int(W * h / w))
    a = rnd.choice(ACC); b = rnd.choice(ACC)
    white = (246, 246, 244)
    q = rnd.random()
    base = white if q < 0.72 else rnd.choice(PALE) if q < 0.9 else a
    im = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(im)
    acc = a if base != a else white
    st = rnd.randint(0, 5)
    if st == 0:   # top band + emblem
        d.rectangle([0, 0, W, int(H * rnd.uniform(.18, .32))], fill=acc)
        r = int(min(W, H) * .16); cx, cy = int(W * .5), int(H * .62)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=b)
    elif st == 1:  # diagonal swoosh
        y0 = int(H * rnd.uniform(.45, .7))
        d.polygon([(0, y0), (W, y0 - int(H * .18)), (W, H), (0, H)], fill=acc)
        d.rectangle([int(W * .12), int(H * .12), int(W * .88), int(H * .3)], fill=b if base != b else white)
    elif st == 2:  # side bar + panel
        d.rectangle([0, 0, int(W * .22), H], fill=acc)
        d.rounded_rectangle([int(W * .32), int(H * .2), int(W * .9), int(H * .5)], 18, fill=b)
        d.rectangle([int(W * .32), int(H * .6), int(W * .9), int(H * .66)], fill=acc)
    elif st == 3:  # big colour block bottom
        d.rectangle([0, int(H * .55), W, H], fill=acc)
        d.ellipse([int(W * .35), int(H * .2), int(W * .65), int(H * .2) + int(W * .3)], fill=b)
    elif st == 4:  # two-tone split
        d.rectangle([0, 0, W, int(H * .5)], fill=acc)
        d.rounded_rectangle([int(W * .1), int(H * .58), int(W * .9), int(H * .8)], 14, fill=b)
    else:          # stripe + wide panel (no small pill marks: in pairs they read as eyes)
        d.rectangle([0, int(H * .14), W, int(H * .22)], fill=acc)
        d.rounded_rectangle([int(W * .12), int(H * .5), int(W * .88), int(H * .68)], 16, fill=b)
    if rnd.random() < .35:  # corner badge, one only, big enough to read as a seal
        d.ellipse([int(W * .7), int(H * .03), int(W * .7) + 90, int(H * .03) + 90], fill=rnd.choice(ACC))
    # fine print: hairline rows (read as small print at shelf distance, never as letters)
    ink = (235, 235, 235) if base == a else (96, 96, 102)
    y = int(H * rnd.uniform(.78, .86))
    for j in range(rnd.randint(3, 5)):   # a block of full-width lines reads as small print, never as a mouth
        if y > H - 8: break
        x0 = int(W * .1); x1 = int(W * (.9 if j < 2 else rnd.uniform(.72, .9)))
        d.line([x0, y, x1, y], fill=ink, width=2); y += 7
    if rnd.random() < .5:   # strength band across the face
        cy = int(H * rnd.uniform(.7, .74))
        d.rectangle([int(W * .1), cy, int(W * .9), cy + 16], fill=rnd.choice(ACC))
    # edge colour pixel for the other faces (bottom-right corner)
    d.rectangle([W - 6, H - 6, W, H], fill=base)
    import numpy as np
    a_ = np.asarray(im).astype(np.float32)
    a_ *= np.linspace(1.0, 0.93, H)[:, None, None]          # print gradient
    a_ += np.random.default_rng(rnd.randint(0, 1 << 30)).normal(0, 2.2, a_.shape)
    im = Image.fromarray(a_.clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))
    im.save(path); return base

def mat_img(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.45
    bs.inputs['Specular IOR Level'].default_value = 0.35
    return m

def mat_col(name, rgb, rough=.35, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*[(c / 255) ** 2.2 for c in rgb], 1)
    bs.inputs['Roughness'].default_value = rough
    if trans:
        bs.inputs['Transmission Weight'].default_value = trans
    return m

def add_box(x, w, h, d, mat):
    import bmesh
    me = bpy.data.meshes.new('box'); bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(x, 0, 0), (x + w, 0, 0), (x + w, 0, h), (x, 0, h),
                                    (x, d, 0), (x + w, d, 0), (x + w, d, h), (x, d, h)]]
    faces = [(0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)]
    uvl = bm.loops.layers.uv.new()
    for k, f in enumerate(faces):
        fc = bm.faces.new([v[i] for i in f])
        for li, lp in enumerate(fc.loops):
            if k == 0: lp[uvl].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][li]
            else: lp[uvl].uv = (0.995, 0.005)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('box', me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    mod = ob.modifiers.new('bv', 'BEVEL'); mod.width = 0.0012; mod.segments = 2
    return ob

def add_bottle(x, r, h, body, cap, label):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=h * .82, location=(x + r, r, h * .41))
    b = bpy.context.object; b.data.materials.append(body)
    bpy.ops.object.shade_smooth()
    m = b.modifiers.new('bv', 'BEVEL'); m.width = r * .25; m.segments = 4
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r * 1.004, depth=h * .42, location=(x + r, r, h * .38))
    l = bpy.context.object; l.data.materials.append(label); bpy.ops.object.shade_smooth()
    # rotate so the label's printed side faces the camera
    l.rotation_euler[2] = math.radians(90)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r * .62, depth=h * .18, location=(x + r, r, h * .91))
    c = bpy.context.object; c.data.materials.append(cap); bpy.ops.object.shade_smooth()
    m = c.modifiers.new('bv', 'BEVEL'); m.width = r * .08; m.segments = 2

def label_mat(name, path):
    # wrap image around the cylinder using object coords: u = angle, v = height
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .4
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sx.inputs[0])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'
    nt.links.new(sx.outputs['Y'], at.inputs[0]); nt.links.new(sx.outputs['X'], at.inputs[1])
    u = nt.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'
    nt.links.new(at.outputs[0], u.inputs[0]); u.inputs[1].default_value = 1 / math.pi; u.inputs[2].default_value = 0.5
    u2 = nt.nodes.new('ShaderNodeMath'); u2.operation = 'MULTIPLY'; u2.inputs[1].default_value = 1.6
    nt.links.new(u.outputs[0], u2.inputs[0])
    v = nt.nodes.new('ShaderNodeMath'); v.operation = 'MULTIPLY_ADD'
    nt.links.new(sx.outputs['Z'], v.inputs[0]); v.inputs[1].default_value = 1.0; v.inputs[2].default_value = 0.5
    cm = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(u2.outputs[0], cm.inputs[0]); nt.links.new(v.outputs[0], cm.inputs[1])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.extension = 'EXTEND'
    nt.links.new(cm.outputs[0], t.inputs[0]); nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    return m

def build(seed):
    rnd = random.Random(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 28; sc.cycles.use_denoising = True
    sc.cycles.device = 'CPU'; sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
    sc.render.resolution_x = PX; sc.render.resolution_y = int(PX * H_M / W_M); sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.9, 0.9, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.42
    ld = bpy.data.lights.new('top', 'AREA'); ld.energy = 95; ld.size = 2.2
    lo = bpy.data.objects.new('top', ld); sc.collection.objects.link(lo)
    lo.location = (0, -1.3, 1.6); lo.rotation_euler = (math.radians(40), 0, 0)
    # shelf (shadow catcher) + back
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.2, 0)); p = bpy.context.object
    p.scale = (3, 0.6, 1); p.is_shadow_catcher = True
    # holdout just under the shelf top: hides pack bottoms when the camera looks up
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.5005, -0.0015)); hp = bpy.context.object
    hp.scale = (3, 1.0, 1); hm = bpy.data.materials.new('hold'); hm.use_nodes = True
    hn = hm.node_tree; hn.nodes.remove(hn.nodes['Principled BSDF'])
    ho = hn.nodes.new('ShaderNodeHoldout'); hn.links.new(ho.outputs[0], hn.nodes['Material Output'].inputs[0])
    hp.data.materials.append(hm)
    # products, fronts on y=0, from x=-W/2
    x = -W_M / 2 - rnd.uniform(0, .04); k = 0
    style = rnd.random()
    while x < W_M / 2 + .02:
        k += 1
        kind = 'bottle' if rnd.random() < (0.45 if style < .5 else 0.2) else 'box'
        n = rnd.randint(2, 6)
        if kind == 'box':
            bw = rnd.uniform(.035, .11); bh = rnd.uniform(.07, .2); bd = rnd.uniform(.025, .07)
            if bh < bw: bh = bw * rnd.uniform(1.1, 1.8)
            tex = f'{OUT}/tex/s{seed}_{k}.png'; pack_tex(tex, bw, bh, rnd, 'box')
            m = mat_img(f'm{k}', tex)
            stack = bh < .1 and rnd.random() < .4
            for i in range(n):
                if x > W_M / 2 + .02: break
                add_box(x, bw, bh, bd, m)
                if stack: add_box(x, bw, bh, bd, m).location.z = bh + .0005
                x += bw + rnd.uniform(.001, .004)
        else:
            r = rnd.uniform(.018, .04); bh = rnd.uniform(max(.07, r * 2.4), .19)
            amber = rnd.random() < .25
            body = mat_col(f'b{k}', (120, 60, 20) if amber else (240, 240, 236), .25 if amber else .38)
            cap = mat_col(f'c{k}', rnd.choice([(245, 245, 245)] * 4 + [(235, 235, 230), (40, 40, 42)] + ACC[:6]), .4)
            tex = f'{OUT}/tex/s{seed}_{k}.png'; pack_tex(tex, 2 * math.pi * r * .6, bh * .42, rnd, 'label')
            lab = label_mat(f'l{k}', tex)
            for i in range(n):
                if x > W_M / 2 + .02: break
                add_bottle(x, r, bh, body, cap, lab); x += 2 * r + rnd.uniform(.001, .004)
        x += rnd.uniform(.004, .02)
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = W_M
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam

for s in range(S0, S0 + N):
    sc, cam = build(s)
    for name, t in TILTS.items():
        tr = math.radians(t)
        cam.rotation_euler = (math.pi / 2 - tr, 0, 0)
        bpy.context.view_layer.update()
        mw = cam.matrix_world; up = Vector(mw.col[1][:3]); fwd = -Vector(mw.col[2][:3])
        tgt = Vector((0, 0, 0)) + up * (H_M / 2 - 0.012)
        cam.location = tgt - fwd * 5
        sc.render.filepath = f'{OUT}/s{s:03d}_{name}.png'
        bpy.ops.render.render(write_still=True)
    print('done', s, flush=True)
