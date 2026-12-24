"""Wall models from a per-photo config (SHELF_CFG env var -> json).
A config holds one wall at top level, or a list "walls" sharing the camera (f, px, py).
Each wall: v1x, S, ref, refspacing, D, T, shelves, bays, optional top_y, flip (side wall on the left)."""
import json, os, numpy as np
from cam import make, proj, unproj_front
CFG = json.load(open(os.environ.get('SHELF_CFG', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cfg455.json'))))
k = CFG['cam']
def build(w):
    C = make(f=float(k['f']), px=float(k['px']), py=float(k['py']), v1x=float(w.get('v1x', k.get('v1x'))), S=float(w['S']),
             ref=tuple(map(float, w['ref'])), refspacing=float(w['refspacing']))
    if w.get('flip'):
        C['eX'] = -C['eX']; C['eY'] = -C['eY']
        z = C['O'][2]; C['O'] = np.array([(w['ref'][0] - C['px']) / C['f'] * z, (w['ref'][1] - C['py']) / C['f'] * z, z])
    if np.linalg.det(np.stack([C['eX'], C['eY'], C['eZ']], 1)) < 0: C['eX'] = -C['eX']   # keep wall axes right-handed
    D = float(w['D']); T = float(w.get('T', 0.019))
    col, ys = w['shelves']['x'], w['shelves']['y']
    Zs = [float(unproj_front(C, col, y)[2]) for y in ys]
    sp = (Zs[0] - Zs[-1]) / (len(Zs) - 1) if len(Zs) > 1 else float(w['S'])
    ALLZ = [Zs[0] + sp * i for i in range(w['shelves'].get('above', 0), 0, -1)] + Zs + [Zs[-1] - sp * i for i in range(1, w['shelves'].get('below', 0) + 1)]
    TOPZ = float(unproj_front(C, col, w['top_y'])[2]) if 'top_y' in w else ALLZ[0] + sp
    def edge(e):
        if 'front_x' in e:
            return float(unproj_front(C, e['front_x'], e.get('y', ys[len(ys) // 2]))[0])
        zr = Zs[len(Zs) // 2]; best = None
        for X in np.arange(-12, 12, 0.0005):
            if proj(C, [X, D, zr])[0, 0] >= e['back_x']: return float(X)
    BAYS = []
    for i, b in enumerate(w['bays']):
        a, c = edge(b['x0']), edge(b['x1'])
        BAYS.append(dict(name=w.get('name', 'w') + b.get('name', 'b%d' % i), x0=min(a, c), x1=max(a, c),
                         zmin=float(unproj_front(C, col, b['ymax'])[2]) if 'ymax' in b else -99,
                         zmax=float(unproj_front(C, col, b['ymin'])[2]) if 'ymin' in b else 99))
    M = np.stack([C['eX'], C['eY'], C['eZ']], 1)
    return dict(C=C, D=D, T=T, Zs=Zs, sp=sp, ALLZ=ALLZ, TOPZ=TOPZ, BAYS=BAYS, M=M, cfg=w,
                eye=float((-M.T @ C['O'])[2]), clear_extra=w.get('clear_extra', CFG.get('clear_extra', .025)),
                prod_scale=w.get('prod_scale', CFG.get('prod_scale', 1.0)), top=('top_y' in w))
WALLS = [build(w) for w in CFG['walls']] if 'walls' in CFG else [build(CFG)]
W0 = WALLS[0]
C, D, T, Zs, sp, ALLZ, TOPZ, BAYS = (W0[n] for n in ('C', 'D', 'T', 'Zs', 'sp', 'ALLZ', 'TOPZ', 'BAYS'))
def to_world(wl):
    """4x4 matrix: wall coords -> world (= first wall's coords)"""
    M0, O0 = W0['M'], W0['C']['O']
    R = M0.T @ wl['M']; t = M0.T @ (wl['C']['O'] - O0)
    A = np.eye(4); A[:3, :3] = R; A[:3, 3] = t; return A
