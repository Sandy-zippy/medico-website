import sys, cv2, numpy as np, math, os
from model import WALLS
from cam import proj
img = cv2.imread(sys.argv[1]); out = sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3].split(',')); sc = float(sys.argv[4])
for wl in WALLS:
    C = wl['C']; D = wl['D']; tl = wl['cfg']['shelves'].get('tilt')
    for k, z in enumerate(wl['ALLZ']):
        t = math.radians(float(tl[k])) if tl and k < len(tl) else 0
        for B in wl['BAYS']:
            P = [[B['x0'], 0, z], [B['x1'], 0, z], [B['x1'], D * math.cos(t), z + D * math.sin(t)], [B['x0'], D * math.cos(t), z + D * math.sin(t)]]
            q = [tuple(int(round(v)) for v in np.asarray(proj(C, p)).reshape(-1)[:2]) for p in P]
            cv2.line(img, q[0], q[1], (0, 0, 255), 1); cv2.line(img, q[2], q[3], (255, 0, 0), 1)
            cv2.line(img, q[0], q[3], (0, 200, 0), 1); cv2.line(img, q[1], q[2], (0, 200, 0), 1)
c = img[y0:y1, x0:x1]; c = cv2.resize(c, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
cv2.imwrite(out, c)
