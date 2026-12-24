"""Composite the 3 passes onto the photo. python3 comp.py RDIR SCALE out.jpg [alb] [blur] [gain]"""
import sys, numpy as np, cv2
R, SC, OUTF = sys.argv[1], float(sys.argv[2]), sys.argv[3]
ALB = float(sys.argv[4]) if len(sys.argv) > 4 else 0.42
BLUR = float(sys.argv[5]) if len(sys.argv) > 5 else 1.1
GAIN = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
def lin(a): return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)
import os, json
CF = json.load(open(os.environ.get('SHELF_CFG', '/tmp/sf/v2/cfg455.json')))
IW0, IH0 = CF.get('size', [1440, 2160])
ALB = CF.get('alb', ALB)
ph = cv2.imread(os.environ.get('PHOTO', CF['photo']))[..., ::-1].astype(np.float32) / 255
H, W = int(round(IH0 * SC)), int(round(IW0 * SC))
if ph.shape[0] != H: ph = cv2.resize(ph, (W, H), interpolation=cv2.INTER_AREA)
P = lin(ph)
def rd(n):
    a = cv2.imread(f'{R}/{n}.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
    a = a[..., [2, 1, 0, 3]]
    if a.shape[0] != H: a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    return a
pr, sh, bs = rd('prod'), rd('shad'), rd('base')
# occluders in front of the shelving (island, its lower shelf, counter), drawn in 1440 coords
occ = np.zeros((IH0, IW0), np.uint8)
polys = CF.get('occ', [])
for p in polys: cv2.fillPoly(occ, [np.array(p, np.int32)], 255)
occ = cv2.resize(occ, (W, H)).astype(np.float32) / 255
occ = cv2.GaussianBlur(occ, (0, 0), 1.0 * SC * 2)[..., None]
lum = lambda a: (a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722)
wood = (bs[..., 3] > .99) & (occ[..., 0] < .01)
# light transfer: real/model ratio measured on the empty wood, spread smoothly
L = lum(P); E = lum(bs[..., :3]) / 0.8
g = np.where(wood, np.clip(L / np.maximum(ALB * E, 1e-4), 0, 3.0), 0).astype(np.float32)
sg = 28 * SC * 2
num = cv2.GaussianBlur(g * wood, (0, 0), sg); den = cv2.GaussianBlur(wood.astype(np.float32), (0, 0), sg)
g = (num / np.maximum(den, 1e-3))[..., None] * GAIN
# shadows/occlusion the packs throw on the wood
S = np.where((bs[..., 3:] > .5) & (lum(bs[..., :3])[..., None] > .004), np.clip(lum(sh[..., :3]) / np.maximum(lum(bs[..., :3]), 1e-4), 0, 1.0)[..., None], 1.0)
S = cv2.GaussianBlur(S, (0, 0), .6 * SC * 2)[..., None] if S.ndim == 2 else cv2.GaussianBlur(S[..., 0], (0, 0), .6 * SC * 2)[..., None]
base = P * S
a = pr[..., 3:]; rgb = pr[..., :3] * g * np.array([1.0, 0.975, 0.93], np.float32)
m_ = rgb.mean(2, keepdims=True); rgb = np.clip(m_ + (rgb - m_) * 1.08, 0, None); rgb = rgb ** 1.06 * 1.0                         # PNG is straight alpha -> premultiply
pm = rgb * a
if BLUR > 0:
    pm = cv2.GaussianBlur(pm, (0, 0), BLUR * SC * 2); a = cv2.GaussianBlur(a, (0, 0), BLUR * SC * 2)[..., None]
out = pm + base * (1 - a)
# grain like the photo's
rng = np.random.default_rng(1); n = rng.normal(0, .006, out.shape[:2])[..., None]
out = out + n * a * np.clip(lum(out)[..., None] / 0.15, 0.15, 1.0)          # grain fades in dark cubbies (linear-space noise is loud there)
out = out * (1 - occ) + P * occ
cv2.imwrite(OUTF, (srgb(out)[..., ::-1] * 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('g median', float(np.median(g[a[..., 0] > .5])) if (a > .5).any() else 0)
