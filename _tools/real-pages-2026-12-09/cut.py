# Cuts the real Medico clips for the pages in apply.py from Medico's own Instagram reels (raw files on the assets branch
# assets/construction-footage-2026-12-08, _footage/raw/). 720 px wide crops of the 720x1280 reel, so nothing is upscaled;
# crops sit clear of reel captions and the MEDICO watermark. Every shot carries a white tag naming the job.
# Usage: python3 cut.py <page> [clip ...]
import subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips import CLIPS
R = '/tmp/claude-0/ftg/_footage/raw/'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
F = [l.split(':')[0] for l in subprocess.run(['fc-list'], capture_output=True, text=True).stdout.splitlines() if 'Inter-' in l and ('SemiBold.otf' in l or 'Medium.otf' in l)][0]
def esc(t): return t.replace(':', '\\:').replace("'", '’').replace(',', '\\,')
def run(c): subprocess.run(c, check=True)
page = sys.argv[1]; want = sys.argv[2:]
O = f'/tmp/claude-0/clips/{page}/'; os.makedirs(O, exist_ok=True)
for name, (hgt, shots) in CLIPS[page].items():
    if want and name not in want: continue
    parts = []
    for i, (src, ss, du, y, tag) in enumerate(shots):
        out = f'{O}{name}-{i}.mp4'
        vf = (f"scale=720:1280,crop=720:{hgt}:0:{y},setsar=1,fps=30,drawtext=fontfile={F}:text='{esc(tag)}':x=16:y=h-th-20:"
              f"fontsize={22 if hgt > 600 else 21}:fontcolor=0x0b1a33:box=1:boxcolor=white@0.94:boxborderw=8")
        run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(ss), '-t', str(du), '-i', R + src + '.mp4', '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out]); parts.append(out)
    open(f'{O}{name}.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    n = f'{O}{name}'
    run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', n + '.txt', '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', n + '.mp4'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', n + '.mp4', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '36', '-row-mt', '1', n + '.webm'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '0.4', '-i', n + '.mp4', '-frames:v', '1', '-c:v', 'libwebp', '-q:v', '82', n + '.webp'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', n + '.webm', '-vf', 'fps=15,scale=720:-2:flags=lanczos', '-c:v', 'libwebp', '-lossless', '0', '-q:v', '50', '-compression_level', '6', '-loop', '0', '-an', n + '.anim.webp'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', n + '.mp4', '-vf', 'fps=2,scale=200:-1,tile=8x1', '-frames:v', '1', n + '-sheet.jpg'])
    for ext in ('mp4', 'webm', 'webp', 'anim.webp'):
        run(['cp', f'{n}.{ext}', os.path.join(ROOT, page, f'{name}.{ext}')])
    print(name, 'ok', flush=True)
