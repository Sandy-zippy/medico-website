"""Swap the build-site lab shots for the clean rooms made in code (cleanroom.py). Idempotent.

Sandy 24 Dec: compounding lab pictures look like garbage; clean them or design new ones with code.
Out: site-01c (person behind hazy glass), site-01-clean (same, through a pod window),
site-02 (narrow site corridor with a red chair and a framed certificate).
In:  cr-hoods, cr-hoodclose, cr-hazardous, cr-ante (renders), no picture twice on a page.
Kept: the Coastal Care Compounding Lab project page and the portfolio, which show the real build.
"""
import os, re, glob, subprocess
from PIL import Image

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(os.path.dirname(__file__), 'out')
IMG = '/img/2026/12/lab-cg/'
os.makedirs(R + IMG, exist_ok=True)

NEW = {
    'cr-hoods': ('Two compounding hoods in a sterile Clean Room', 'Sterile Clean Room'),
    'cr-hazardous': ('Hazardous compounding room with a hood and a pass-through', 'Hazardous compounding room'),
    'cr-ante': ('Anteroom with a scrub sink, gowning bench and the door into the Clean Room', 'Anteroom'),
    'cr-hoodclose': ('Lit work zone of a compounding hood', 'Compounding hood'),
}
OLD = ('coastal-care-lab/site-01c-', 'coastal-care-lab/site-01-clean-', 'coastal-care-lab/site-02-')
SKIP = ('pharmacy-clean-rooms/projects/coastal-care-compounding-lab/', 'portfolio/')


def pack():
    for n in NEW:
        im = Image.open(f'{OUT}/{n}.png').convert('RGB')
        for w in (480, 960, 1200):
            r = im if w == 1200 else im.resize((w, w * 4 // 3), Image.LANCZOS)
            r.save(f'{R}{IMG}{n}-{w}.avif', quality=68)
        im.save(f'{R}{IMG}{n}-1200.jpg', quality=86, optimize=True, progressive=True)


def picture(n, sizes):
    alt = NEW[n][0]
    return (f'<picture><source type="image/avif" srcset="{IMG}{n}-480.avif 480w, {IMG}{n}-960.avif 960w, '
            f'{IMG}{n}-1200.avif 1200w" sizes="{sizes}"><img src="{IMG}{n}-1200.jpg" alt="{alt}" width="1200" '
            f'height="1600" loading="lazy" decoding="async"></picture>')


def pick(h, prefer):
    used = {n for n in NEW if f'{IMG}{n}-' in h}
    for n in prefer:
        if n not in used:
            return n
    return None


def wire():
    changed = []
    for f in sorted(glob.glob(R + '/**/index.html', recursive=True)):
        rel = os.path.relpath(f, R)
        if any(rel.startswith(s) for s in SKIP):
            continue
        h = open(f).read(); h0 = h
        prefer = ['cr-hoods', 'cr-ante', 'cr-hoodclose', 'cr-hazardous']
        if 'hazardous' in rel:
            prefer = ['cr-hazardous', 'cr-hoods', 'cr-ante', 'cr-hoodclose']
        # 1. reel picture spans
        def span(m):
            body = m.group(0)
            if not any(o in body for o in OLD):
                return body
            n = pick(hh[0], prefer)
            if not n:
                return body
            sizes = re.search(r'sizes="([^"]*)"', body).group(1)
            body = re.sub(r'<picture>.*?</picture>', picture(n, sizes), body, flags=re.S)
            body = re.sub(r'(<span class="zs-rp-t" aria-hidden="true">)[^<]*', r'\g<1>' + NEW[n][1], body)
            hh[0] = hh[0] + f'{IMG}{n}-'  # mark used
            return body
        hh = [h]
        h = re.sub(r'<span class="rc-v zs-rp[^"]*" data-k="[^"]+"><picture>.*?</picture>(?:<span class="zs-rp-t"[^>]*>[^<]*</span>)?</span>',
                   span, h, flags=re.S)
        # 2. single figure on the Labs page
        m = re.search(r'<span class="zs-rp" style="display:block"><picture><source type="image/webp" srcset="/img/2026/12/coastal-care-lab/site-01-clean-.*?</picture>', h, re.S)
        if m:
            n = pick(h, prefer)
            h = h.replace(m.group(0), '<span class="zs-rp" style="display:block">' + picture(n, '(min-width: 900px) 720px, 100vw'))
        # 3. decorative hero tiles (alt="")
        for o in OLD:
            for m in list(re.finditer(r'<img src="/img/2026/12/' + re.escape(o) + r'[0-9]+\.jpg" alt=""', h)):
                if 'coastal-care-sterile-suite' in rel:   # real project: use its own clean photo
                    h = h.replace(m.group(0), '<img src="/img/2021/09/Coastal_care_pharmacy_02-1-1440.jpg" alt=""', 1)
                    continue
                n = pick(h, prefer) or 'cr-hoods'
                h = h.replace(m.group(0), f'<img src="{IMG}{n}-1200.jpg" alt=""', 1)
        h = h.replace('background-image:url(/img/2026/12/coastal-care-lab/site-02-1440.jpg)',
                      'background-image:url(/img/2021/09/Coastal_care_pharmacy_02-1-1440.jpg)')
        if h != h0:
            open(f, 'w').write(h); changed.append(rel)
    return changed


def heroes():
    """Hero loops on Sterile Compounding and Certification: slow push-in on a render."""
    for d, n in (('pharmacy-clean-rooms/sterile-compounding', 'cr-hoodclose'),
                 ('pharmacy-clean-rooms/certification-commissioning', 'cr-ante')):
        d = os.path.join(R, d)
        W, H = Image.open(d + '/lx-hero.webp').size
        im = Image.open(f'{OUT}/{n}.png').convert('RGB'); w, h = im.size
        ch = int(w * H / W); y = (h - ch) // 2; im = im.crop((0, y, w, y + ch))
        src = f'{OUT}/{n}-hero.png'; im.resize((W * 2, H * 2), Image.LANCZOS).save(src)
        im.resize((W, H), Image.LANCZOS).save(d + '/lx-hero.webp', quality=82)
        zp = f"zoompan=z='1+0.08*on/239':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=240:s={W}x{H}:fps=30"
        run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
        run('-loop', '1', '-i', src, '-vf', zp, '-frames:v', '240', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
            '-crf', '22', '-preset', 'slow', '-movflags', '+faststart', '-an', d + '/lx-hero.mp4')
        run('-i', d + '/lx-hero.mp4', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '36', '-row-mt', '1', '-an', d + '/lx-hero.webm')
        run('-i', d + '/lx-hero.mp4', '-vf', 'fps=15,scale=720:-2', '-c:v', 'libwebp', '-quality', '70', '-loop', '0', '-an',
            d + '/lx-hero.anim.webp')
        f = d + '/index.html'; s = open(f).read()
        s = re.sub(r'(class="[^"]*lx-hero"[^>]*aria-label=")[^"]*"', r'\g<1>Clean Room modelled in 3D, slow camera move"', s)
        s = re.sub(r'(aria-label=")Real Medico photos, slow camera moves: [^"]*Coastal Care Compounding Lab[^"]*"',
                   r'\g<1>Clean Room modelled in 3D, slow camera move"', s)
        open(f, 'w').write(s)


if __name__ == '__main__':
    pack()
    print('\n'.join(wire()))
    heroes()


def hero_captions():
    for f, c in (('pharmacy-clean-rooms/sterile-compounding/index.html', 'Compounding hood'),
                 ('pharmacy-clean-rooms/certification-commissioning/index.html', 'Anteroom')):
        f = os.path.join(R, f); h = open(f).read()
        open(f, 'w').write(re.sub(r'<b class="zt">.*?</b>', '<b class="zt">' + ('<span>%s</span>' % c) * 3 + '</b>', h, count=1, flags=re.S))
