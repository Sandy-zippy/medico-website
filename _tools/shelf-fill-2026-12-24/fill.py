"""Warp code-rendered stock rows (stock.py) into the empty shelf cells of a real photo.
Each shelving unit is described by its front plane: 4 point pairs (u,v) -> (x,y), u in columns,
v in shelf intervals (v grows downward), plus which cells to fill. The room is never changed:
only cell openings receive product, and wood shown in front of the products is kept.
usage: python3 fill.py spec.json out.jpg [--debug]"""
import json, sys, glob, random, math
import numpy as np, cv2

STOCK = '/tmp/sf/stock'; PX, W_M, H_M = 1600, 1.2, 0.34
PXM = PX / W_M

def homog(pairs):
    src = np.float32([p[0] for p in pairs]); dst = np.float32([p[1] for p in pairs])
    return cv2.getPerspectiveTransform(src, dst)

def load_strips():
    by = {}
    for f in sorted(glob.glob(STOCK + '/s*_*.png')):
        seed, tilt = f.split('/')[-1][:-4].split('_')
        by.setdefault(seed, {})[tilt] = f
    return [v for v in by.values() if len(v) == 4]

def main():
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; dbg = '--debug' in sys.argv
    img = cv2.imread(spec['src']).astype(np.float32)
    base = img.copy()
    strips = load_strips(); rnd = random.Random(spec.get('seed', 7))
    bag = []
    def pick():   # every row in the photo gets a different stock row until all are used
        if not bag:
            bag.extend(strips); rnd.shuffle(bag)
        return bag.pop()
    cache = {}
    def strip(f):
        if f not in cache:
            a = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32)
            cov = (a[..., 3] > 20).mean(1); dark = a[..., :3].mean(2).mean(1) < 25
            a[(cov > 0.9) & dark, :, 3] = 0           # shelf-edge line seen from below
            cov = (a[..., 3] > 20).mean(1)
            rows = np.where(cov > 0.12)[0]
            cache[f] = (a, float(rows.max() + 1) if len(rows) else a.shape[0] - 0.012 * PXM)
        return cache[f]
    acc = np.zeros(img.shape[:2] + (3,), np.float32); al = np.zeros(img.shape[:2], np.float32)
    dbgim = img.copy()
    for unit in spec['units']:
        if 'rects' in unit:   # near-frontal unit: cells as image boxes [x0, x1, y_base, y_top]
            ppm = unit['ppm']; hy = unit['horizon_y']; dist = unit['dist_m']; gain = unit.get('gain', 1.0)
            for x0c, x1c, yb, yt in unit['rects']:
                yb -= unit.get('sink', 0)
                ang = math.degrees(math.atan2((yb - hy) / ppm, dist))
                tilt = 'lo' if ang < -6 else 'mid' if ang < 7 else 'hi' if ang < 20 else 'top'
                sp = pick(); a, sbase = strip(sp[tilt])
                wpx = (x1c - x0c) / ppm * PXM; xs = rnd.uniform(0, max(1, PX - wpx))
                hgt = unit.get('fill', .8) * (yb - yt) / ppm
                sb = sbase; st_ = sb - hgt * PXM
                srcq = np.float32([[xs, st_], [xs + wpx, st_], [xs + wpx, sb], [xs, sb]])
                ht = hgt * ppm
                dstq = np.float32([[x0c, yb - ht], [x1c, yb - ht], [x1c, yb], [x0c, yb]])
                M = cv2.getPerspectiveTransform(srcq, dstq)
                wp = cv2.warpPerspective(a, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_AREA)
                mask = np.zeros(img.shape[:2], np.uint8); cv2.rectangle(mask, (int(x0c), int(yt)), (int(x1c), int(yb)), 1, -1)
                aa = wp[..., 3] / 255.0 * mask
                loc = float(base[mask.astype(bool)].mean())
                g = gain * np.clip(0.55 + 0.45 * loc / unit.get('ref', 170), 0.6, 1.08)
                acc = acc * (1 - aa[..., None]) + wp[..., :3] * g * aa[..., None]; al = al * (1 - aa) + aa
                if dbg: cv2.rectangle(dbgim, (int(x0c), int(yt)), (int(x1c), int(yb)), (0, 0, 255), 1)
            continue
        H = homog(unit['pts'])
        cw, ch = unit['cell_m']           # real cell width, height (m)
        gain = unit.get('gain', 1.0); fill = unit.get('fill', 0.8)
        hv = unit['horizon_v']; dist = unit['dist_m']
        cells = unit.get('cells')
        if not cells:
            cells = [[c, r] for c in unit['cols'] for r in unit['rows']]
        cu = unit.get('col_u', [[c, c + 1] for c in range(64)])
        if 'col_x' in unit:   # openings given as image x pairs (verticals stay vertical)
            Hi = np.linalg.inv(H); yy = unit.get('y_probe', img.shape[0] / 2)
            ux = lambda x: float(cv2.perspectiveTransform(np.float32([[[x, yy]]]), Hi)[0, 0, 0])
            cu = [[ux(a), ux(b)] for a, b in unit['col_x']]
        for c, r in cells:
            if [c, r] in unit.get('skip', []): continue
            u0, u1 = cu[c]; vb = r + 1 + unit.get('lip', 0.0)  # cell r sits on board r+1
            # pick a row, a tilt from the view angle, and an offset along it
            dz = (hv - vb) * ch                     # camera above shelf top (m)
            ang = math.degrees(math.atan2(dz, dist))
            tilt = 'lo' if ang < -6 else 'mid' if ang < 7 else 'hi' if ang < 20 else 'top'
            s = pick(); a, sbase = strip(s[tilt])
            wpx = (u1 - u0) * cw * PXM
            x0 = rnd.uniform(0, max(1, PX - wpx))
            hgt = min(fill, 0.98) * ch               # strip part to use (m)
            yb = sbase; yt = yb - hgt * PXM
            hv_ = hgt / ch
            srcq = np.float32([[x0, yt], [x0 + wpx, yt], [x0 + wpx, yb], [x0, yb]])
            uvq = np.float32([[u0, vb - hv_], [u1, vb - hv_], [u1, vb], [u0, vb]])
            dstq = cv2.perspectiveTransform(uvq[None], H)[0]
            M = cv2.getPerspectiveTransform(srcq, dstq)
            wp = cv2.warpPerspective(a, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_AREA if np.linalg.norm(dstq[1]-dstq[0]) < wpx else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            # clip to the cell opening (no spill onto stiles / boards)
            mask = np.zeros(img.shape[:2], np.uint8)
            cell = cv2.perspectiveTransform(np.float32([[u0, r + 1 - 1 + unit.get('top_gap', 0.06)], [u1, r + unit.get('top_gap', 0.06)], [u1, vb], [u0, vb]])[None], H)[0]
            cv2.fillConvexPoly(mask, cell.astype(np.int32), 1)
            aa = wp[..., 3] / 255.0 * mask
            # local light: sample the wood inside the cell in the original
            m2 = mask.astype(bool)
            loc = float(base[m2].mean()) if m2.any() else 180
            g = gain * np.clip(0.55 + 0.45 * loc / unit.get('ref', 170), 0.6, 1.08)
            col = wp[..., :3] * g
            acc = acc * (1 - aa[..., None]) + col * aa[..., None]
            al = al * (1 - aa) + aa
            if dbg:
                cv2.polylines(dbgim, [cell.astype(np.int32)], True, (0, 0, 255), 1)
                cv2.polylines(dbgim, [dstq.astype(np.int32)], True, (0, 255, 0), 1)
    acc = acc / np.maximum(al, 1e-3)[..., None]          # un-premultiply (no dark fringes)
    # match the photo: tame print colours, carry the room's real light falloff, tint, soften, grain
    tint = np.array(spec.get('tint', [1, 1, 1]), np.float32)
    lum = acc.mean(axis=2, keepdims=True)
    acc = lum + (acc - lum) * spec.get('sat', 0.78)                     # less saturated print
    acc = 128 + (acc - 128) * spec.get('contrast', 0.9)
    L = cv2.GaussianBlur(base.mean(axis=2), (0, 0), spec.get('light_sigma', 18))
    Lr = np.percentile(L[al > 0.5], 85) if (al > 0.5).any() else L.mean()
    shade = np.clip(L / Lr, 0.45, 1.05) ** spec.get('light_gamma', 0.55)
    acc *= shade[..., None]
    room = cv2.GaussianBlur(base, (0, 0), 40)
    acc = acc * (1 - spec.get('ambient', 0.08)) + room * spec.get('ambient', 0.08)  # bounce light
    acc *= tint
    soft = cv2.GaussianBlur(acc * al[..., None], (0, 0), spec.get('blur', 0.6)) / np.maximum(cv2.GaussianBlur(al, (0, 0), spec.get('blur', 0.6)), 1e-3)[..., None]
    al3 = cv2.GaussianBlur(al, (0, 0), 0.5)[..., None]
    grain = np.random.default_rng(3).normal(0, spec.get('grain', 2.0), img.shape).astype(np.float32)
    res = img * (1 - al3) + (soft + grain) * al3
    for poly in spec.get('keep', []):   # foreground objects stay exactly as shot
        km = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(km, [np.int32(poly)], 1)
        km = cv2.GaussianBlur(km.astype(np.float32), (0, 0), 0.8)[..., None]
        res = res * (1 - km) + img * km
    cv2.imwrite(out, res.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    if dbg: cv2.imwrite(out.replace('.jpg', '-dbg.jpg'), dbgim.clip(0, 255).astype(np.uint8))

main()
