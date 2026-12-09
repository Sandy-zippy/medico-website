"""Banner clips, sharp (Sandy 9 Dec 6:06 PM IST: "this is how shitty the banner is looking"). The old banner loops were
720 px crops of Instagram reels shown in a ~480 px frame on retina screens, so they looked soft. These are slow camera
moves on the full-size real photos (2560 px sources where they exist), rendered at up to 1080x1350, with a crisp tag.
Photos are only cropped and moved, never altered. Same file names as before (<key>.webm/.mp4/.webp/.anim.webp), so the
page HTML does not change.
Usage: python3 hero_hd.py [page ...]"""
import os, re, glob, subprocess, sys, tempfile
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '_tools/real-pages-2026-12-09'))
from clips import CLIPS
F = [l.split(':')[0] for l in subprocess.run(['fc-list'], capture_output=True, text=True).stdout.splitlines()
     if 'Inter-' in l and 'SemiBold.otf' in l][0]

# Banners that were reel footage: now three real photos of the same kind of job (project named in each tag).
M1, M2, M3 = (.5, 1.0, 1.08, .45, .55, .5, .5), (.5, 1.08, 1.0, .5, .5, .45, .55), (.5, 1.0, 1.08, .5, .5, .55, .45)
OVR = {
 'csa-z8000-standard': ('z8k-hero', [('img/2025/06/iCollab-Healthcare-10', M1, 'Reception: iCollab Healthcare'),
                                     ('img/2025/06/iCollab-Healthcare-24-1', M2, 'Treatment room: iCollab Healthcare'),
                                     ('img/2021/09/babylon_pure_04-1', M3, 'Exam room: Babylon by TELUS Health')]),
 'telehealth-equipment-integration': ('th-hero', [('img/2021/09/babylon_pure_16-1', M1, 'Reception: Babylon by TELUS Health'),
                                     ('img/2021/09/babylon_pure_13-1', M2, 'Waiting area: Babylon by TELUS Health'),
                                     ('img/2021/09/Telus-Victoria-24-copy', M3, 'Exam room: Babylon by TELUS Health, Victoria')]),
 'medical-clinic': ('med-hero', [('img/2025/06/iCollab-Healthcare-12', M1, 'Reception: iCollab Healthcare'),
                                   ('img/2021/09/Axis_care_clinic_10', M2, 'Exam room: Axis Primary Care'),
                                   ('img/2025/06/iCollab-Healthcare-07', M3, 'Waiting area: iCollab Healthcare')]),
 'optometry-clinic': ('opt-hero', [('img/2024/03/Mt-Pleasant-Optometry-07', M1, 'Optical floor: Mt Pleasant Optometry'),
                                   ('img/2024/03/Mt-Pleasant-Optometry-14', M2, 'Reception: Mt Pleasant Optometry'),
                                   ('img/2024/10/Surrey-Ophthalmic-Surgeons-White-Rock-07', M3, 'Exam lane: Surrey Ophthalmic Surgeons')]),
 'pharmacy-clinic': ('phm-hero', [('img/2026/02/Meadowcure-3', M1, 'Dispensary counter: Meadowcure Pharmacy + Coffee'),
                                  ('img/2026/02/Meadowcure-7', M2, 'Pharmacy counter: Meadowcure Pharmacy + Coffee'),
                                  ('img/2021/09/Coastal_care_pharmacy_10', M3, 'Shelving: Coastal Care Pharmacy')]),
 # hazardous: the site's bare-ductwork photo read as a mess in a banner; finished rooms instead
 'pharmacy-clean-rooms/hazardous-compounding': ('lx-hero', [('img/2026/06/AME02901-HDR', M1, 'Compounding room: Humble Compounding Pharmacy'),
                                  ('img/2026/06/AME02823-HDR', M2, 'Pharmacy floor: Humble Compounding Pharmacy'),
                                  ('img/2026/06/AME02828-HDR', M3, 'Dispensary: Humble Compounding Pharmacy')]),
 'veterinary-clinic-construction': ('vet-hero', [('img/2024/10/coquitlam-animal-hospital-03', M1, 'Reception: Coquitlam Animal Hospital'),
                                  ('img/2023/08/paws-on-fraser-10', M2, 'Exam room: Paws on Fraser Veterinary Hospital'),
                                  ('img/2024/10/coquitlam-animal-hospital-20', M3, 'Surgery: Coquitlam Animal Hospital')]),
}


# Dental's largest photos are 683 px wide (all that exists): render at that width so the frame isn't 480 px
FLOOR = {'dental-clinic': 680}
# Frame-free banners (banner2.py) show the job tag in HTML, so these clips carry no burned-in tag
NOTAG = os.environ.get('NOTAG') == '1'
REEL_OK = {'maintenance'}  # Origin phase-two story exists only as reel footage; photos are 800 px


def best(base):
    """Largest source of a photo: 2560/2048 AVIF, else the biggest JPG."""
    c = []
    for f in glob.glob(os.path.join(ROOT, base) + '-*'):
        m = re.fullmatch(re.escape(os.path.join(ROOT, base)) + r'-(\d+)\.(avif|jpg|webp)', f)
        if m: c.append((int(m.group(1)), m.group(2) != 'avif', f))
    return max(c)[2]


def spec(page):
    if page in OVR:
        return OVR[page]
    for k, (h, shots) in CLIPS[page].items():
        if k.endswith('-hero'):
            if not all(s[0].startswith('img:') for s in shots):
                assert page in REEL_OK, f'{page}: reel shots in banner, add an OVR entry'
                return None
            return k, [(re.sub(r'-\d+\.(jpg|webp)$', '', s[0][4:]), s[1], s[4]) for s in shots]


def esc(t): return t.replace(':', '\\:').replace("'", '’').replace(',', '\\,')
def run(c): subprocess.run(c, check=True)


def render(page):
    key, shots = spec(page)
    O = tempfile.mkdtemp(prefix='hd-'); parts = []
    for i, (base, mv, tag) in enumerate(shots):
        src = best(base); im = Image.open(src).convert('RGB'); w, h = im.size
        p = f'{O}/src{i}.png'; im.save(p)
        cw, ch = (round(h * .8), h) if w / h > .8 else (w, round(w / .8))
        ow = max(min(1080, cw), FLOOR.get(page, 0)); ow -= ow % 2; oh = round(ow * 1.25); oh -= oh % 2; s = ow / 1080
        cx, z0, z1, x0, x1, y0, y1 = mv; n = 90; t = f'on/{n - 1}'
        txt = (f"drawtext=fontfile={F}:text='{esc(tag)}':x={round(30 * s)}:y=h-th-{round(34 * s)}:fontsize={round(38 * s)}:"
               f"fontcolor=0x0b1a33:box=1:boxcolor=white@0.95:boxborderw={round(15 * s)}")
        if NOTAG: txt = 'null'
        vf = (f"crop={cw}:{ch}:{round((w - cw) * cx)}:{round((h - ch) / 2)},scale={ow * 2}:{oh * 2}:flags=lanczos,"
              f"zoompan=z='{z0}+({z1 - z0})*{t}':x='(iw-iw/zoom)*({x0}+({x1 - x0})*{t})':y='(ih-ih/zoom)*({y0}+({y1 - y0})*{t})':d={n}:s={ow}x{oh}:fps=30,"
              f"setsar=1,{txt}")
        out = f'{O}/s{i}.mp4'
        run(['ffmpeg', '-loglevel', 'error', '-y', '-i', p, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out])
        parts.append((out, ow, oh))
    W = min(x[1] for x in parts); H = min(x[2] for x in parts)
    # cross-fade the shots (0.5 s) instead of hard cuts
    ins = sum((['-i', x[0]] for x in parts), []); fc = ''.join(f'[{i}:v]scale={W}:{H},setsar=1[v{i}];' for i in range(len(parts)))
    last = 'v0'; off = 0
    for i in range(1, len(parts)):
        off += 3 - .5; fc += f'[{last}][v{i}]xfade=transition=fade:duration=0.5:offset={off}[x{i}];'; last = f'x{i}'
    n = f'{O}/{key}'
    run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', fc.rstrip(';'), '-map', f'[{last}]', '-c:v', 'libx264', '-crf', '20',
         '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', n + '.mp4'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', n + '.mp4', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '30', '-row-mt', '1', n + '.webm'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '0.3', '-i', n + '.mp4', '-frames:v', '1', '-c:v', 'libwebp', '-q:v', '86', n + '.webp'])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', n + '.mp4', '-vf', 'fps=15,scale=720:-2:flags=lanczos', '-c:v', 'libwebp', '-lossless', '0',
         '-q:v', '60', '-compression_level', '6', '-loop', '0', '-an', n + '.anim.webp'])
    for ext in ('mp4', 'webm', 'webp', 'anim.webp'):
        run(['cp', f'{n}.{ext}', os.path.join(ROOT, page, f'{key}.{ext}')])
    run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '1.2', '-i', n + '.mp4', '-frames:v', '1', '-q:v', '3', f'/tmp/claude-0/hd-{page.replace("/", "_")}.jpg'])
    print(page, key, f'{W}x{H}', flush=True)


if __name__ == '__main__':
    for pg in sys.argv[1:] or [p for p in CLIPS if spec(p)] :
        render(pg)
