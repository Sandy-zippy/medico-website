import numpy as np
W, H = 1440, 2160
def make(f=4300.0, px=720.0, py=528.0, v1x=-5513.0, S=0.305, ref=(405, 528), refspacing=181.0):
    u1 = v1x - px
    eX = np.array([-u1, 0, -f]); eX /= np.linalg.norm(eX)      # along wall, to the right (toward camera)
    eY = np.array([f, 0, -u1]); eY /= np.linalg.norm(eY)       # into the wall
    if eY[2] < 0: eY = -eY
    eZ = np.array([0, -1.0, 0])
    # O = front plane point seen at ref pixel, distance from local vertical scale
    z = f * S / refspacing
    O = np.array([(ref[0] - px) / f * z, (ref[1] - py) / f * z, z])
    # the ray hits the front plane: adjust O along ray so that local vertical scale is right (z is camera depth)
    return dict(f=f, px=px, py=py, eX=eX, eY=eY, eZ=eZ, O=O)
def proj(c, P):
    P = np.atleast_2d(P)
    M = np.stack([c['eX'], c['eY'], c['eZ']], 1)
    Q = c['O'][None] + P @ M.T
    return np.stack([c['px'] + c['f'] * Q[:, 0] / Q[:, 2], c['py'] + c['f'] * Q[:, 1] / Q[:, 2]], 1)
def unproj_front(c, x, y, Y=0.0):
    """image pixel -> wall coords on plane Y (depth)"""
    M = np.stack([c['eX'], c['eY'], c['eZ']], 1)
    d = np.array([(x - c['px']) / c['f'], (y - c['py']) / c['f'], 1.0])
    # point = t*d ; wall coords = M^T (t d - O); need Yw = Y
    a = M.T @ d; b = M.T @ c['O']
    t = (Y + b[1]) / a[1]
    return a * t - b
