"""comp + mild unsharp, as the approved v3. python3 fin.py KEY RDIR SCALE OUT.jpg"""
import sys, os, subprocess, cv2, numpy as np
k, R, SC, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
env = dict(os.environ, SHELF_CFG=f'/tmp/sf/v2/cfg{k}.json', PHOTO=f'/tmp/sf/v2/hi_{k}.png')
subprocess.run(['python3', '/tmp/sf/v2/comp.py', R, SC, '/tmp/sf/v2/_c.jpg', '0.42', '0', os.environ.get('GAIN', '1.0')], env=env, check=True)
im = cv2.imread('/tmp/sf/v2/_c.jpg').astype(np.float32)
s = 1.6 * float(SC) / 1.7778
bl = cv2.GaussianBlur(im, (0, 0), s); out = np.clip(im + 0.6 * (im - bl), 0, 255)
cv2.imwrite(OUT, out.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
