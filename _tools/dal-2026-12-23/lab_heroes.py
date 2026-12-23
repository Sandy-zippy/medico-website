"""Clean hero loops for the Labs pages whose hero showed a messy build site: slow push-in on a clean Clean Room image."""
import subprocess, os, sys
from PIL import Image
X = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/ph/labs/'
J = [('pharmacy-clean-rooms/certification-commissioning', 'img/2026/12/coastal-care-lab/site-01-clean-1440.jpg', .5),
     ('pharmacy-clean-rooms/hospital-pharmacy', X + 'guides-banner-x2.png', .6),
     ('pharmacy-clean-rooms/guides/hospital-pharmacy-phasing', X + 'lab-hero-x2.png', .6),
     ('pharmacy-clean-rooms/modular-vs-built-in', X + 'lab-pod-x2.png', .55)]
for d, src, cx in J:
    W, H = Image.open(d + '/lx-hero.webp').size
    im = Image.open(src).convert('RGB'); w, h = im.size; r = W / H
    if w / h > r: cw = int(h * r); x = int(min(max(cx * w - cw / 2, 0), w - cw)); im = im.crop((x, 0, x + cw, h))
    else: ch = int(w / r); y = (h - ch) // 2; im = im.crop((0, y, w, y + ch))
    big = im.resize((W * 2, H * 2), Image.LANCZOS); big.save('/tmp/hero_src.png')
    im.resize((W, H), Image.LANCZOS).save(d + '/lx-hero.webp', quality=82)
    zp = f"zoompan=z='1+0.08*on/239':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=240:s={W}x{H}:fps=30"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', '/tmp/hero_src.png', '-vf', zp, '-frames:v', '240', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '22', '-preset', 'slow', '-movflags', '+faststart', '-an', d + '/lx-hero.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/lx-hero.mp4', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '36', '-row-mt', '1', '-an', d + '/lx-hero.webm'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/lx-hero.mp4', '-vf', 'fps=15,scale=720:-2', '-c:v', 'libwebp', '-quality', '70', '-loop', '0', '-an', d + '/lx-hero.anim.webp'], check=True)
    print(d, W, H, [os.path.getsize(d + '/lx-hero.' + e) for e in ('mp4', 'webm', 'anim.webp', 'webp')])
