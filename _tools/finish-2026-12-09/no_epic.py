"""EPIC Veterinary Hospital is never shown (gate never-show rule; site-wide removal recommended on the 9 Dec card, Sandy then
asked to finish the whole site). Project cards and list rows go; photo tiles get another vet clinic's photo not already on
that page; blog figures get that clinic's photo and caption; the EPIC page redirects to the Projects page. Idempotent."""
import os, re, glob, json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
B = '/medico-website'
EP = 'epic-veterinary'
POOL = [  # (image base, project slug, caption)
    ('img/2026/05/Woodland-veterinary-04', 'woodland-veterinary-clinic-vancouver-bc', 'Woodland Veterinary Clinic, Vancouver'),
    ('img/2023/08/paws-on-fraser-04', 'paws-on-fraser-veterinary-hospital-vancouver-bc', 'Paws on Fraser Veterinary Hospital, Vancouver'),
    ('img/2024/10/coquitlam-animal-hospital-22', 'coquitlam-animal-hospital-bc', 'Coquitlam Animal Hospital, Coquitlam'),
    ('img/2023/02/Marine-and-Fraser-Veterinary-Clinic-05', 'marine-drive-vet-clinic', 'Marine Drive Vet Clinic, Vancouver'),
    ('img/2026/05/Woodland-veterinary-07', 'woodland-veterinary-clinic-vancouver-bc', 'Woodland Veterinary Clinic, Vancouver'),
    ('img/2023/08/paws-on-fraser-07', 'paws-on-fraser-veterinary-hospital-vancouver-bc', 'Paws on Fraser Veterinary Hospital, Vancouver'),
    ('img/2024/10/coquitlam-animal-hospital-10', 'coquitlam-animal-hospital-bc', 'Coquitlam Animal Hospital, Coquitlam'),
    ('img/2026/05/Woodland-veterinary-10', 'woodland-veterinary-clinic-vancouver-bc', 'Woodland Veterinary Clinic, Vancouver'),
]
POOL = [p for p in POOL if os.path.exists(p[0] + '-1440.jpg')]


def block(s, i, tag):
    """Start/end of the <tag> element that opens at i (balanced)."""
    d, j = 0, i
    for m in re.finditer(rf'<{tag}\b|</{tag}>', s[i:]):
        d += -1 if m.group(0).startswith('</') else 1
        if d == 0:
            return i, i + m.end()
    raise ValueError(tag)


def drop_cards(s):
    while True:
        k = s.find('data-vt="pf-epic-veterinary-hospital-richmond-bc"')
        if k < 0:
            return s
        a = s.rfind('<div class="pg-it"', 0, k)
        if a < 0 or s.find('>', a) < k:  # the data-vt must sit on the card's own tag
            return s
        a, e = block(s, a, 'div')
        s = s[:a] + s[e:]


def pick(s, used):
    for p in POOL:
        if p[0] not in s and p[0] not in used:
            used.add(p[0]); return p
    return POOL[0]


def dims(base):
    from PIL import Image
    return Image.open(base + '-1440.jpg').size


def picture(base, alt, sizes, eager):
    srcset = ', '.join(f'{B}/{base}-{w}.avif {w}w' for w in (480, 960, 1440, 2048, 2560) if os.path.exists(f'{base}-{w}.avif'))
    src = f'<source type="image/avif" srcset="{srcset}" sizes="{sizes}">' if srcset else ''
    load = 'loading="eager" decoding="sync" fetchpriority="high"' if eager else 'loading="lazy" decoding="async" fetchpriority="auto"'
    return f'<picture class style="background:rgb(200,200,200);">{src}<img src="{B}/{base}-1440.jpg" alt="{alt}" width="{dims(base)[0]}" height="{dims(base)[1]}" {load}></picture>'


def swap_pictures(s):
    used = set()
    out, pos = [], 0
    for m in re.finditer(r'<picture\b', s):
        if m.start() < pos:
            continue
        a, e = block(s, m.start(), 'picture')
        seg = s[a:e]
        if EP not in seg:
            continue
        base, slug, cap = pick(s, used)
        alt = re.search(r'alt="([^"]*)"', seg)
        alt = (cap.split(',')[0] + ', finished interior') if alt and alt.group(1) else ''
        sz = re.search(r'sizes="([^"]*)"', seg)
        new = picture(base, alt, sz.group(1) if sz else '100vw', 'fetchpriority="high"' in seg)
        out.append((a, e, new, slug, cap))
        pos = e
    for a, e, new, slug, cap in reversed(out):
        s = s[:a] + new + s[e:]
        # a caption/link right after this figure picture names the clinic
        b = max(0, a - 300)  # a figure's link can wrap the picture, and its caption follows it
        tail = s[b:a + 3000]
        t2 = tail.replace('/portfolio-2/epic-veterinary-hospital-richmond-bc/', f'/portfolio-2/{slug}/').replace('EPIC Veterinary Hospital, Richmond', cap)
        s = s[:b] + t2 + s[a + 3000:]
    return s


def next_link(s):
    """A project page whose "Next project" is EPIC points to EPIC's own next project instead."""
    if 'class="nx-a" href="/medico-website/portfolio-2/epic-veterinary' not in s:
        return s
    ep = NEXT
    i = ep.find('<a class="nx-a"'); a, e = block(ep, i, 'a')
    j = s.find('<a class="nx-a"'); a2, e2 = block(s, j, 'a')
    return s[:a2] + ep[a:e] + s[e2:]


def json_ld(s):
    return re.sub(r',?\{"@type":"CreativeWork","name":"EPIC Veterinary Hospital[^}]*\}', '', s)


REDIRECT = ('<!DOCTYPE html><html lang="en-CA"><head><meta charset="utf-8"><title>Projects | The Medico Group</title>'
            '<meta name="robots" content="noindex"><link rel="canonical" href="https://www.medicoconstruction.com/portfolio/">'
            '<meta http-equiv="refresh" content="0; url=/medico-website/portfolio/"></head><body>'
            '<p><a href="/medico-website/portfolio/">Projects</a></p></body></html>')


NEXT = ''


def main():
    global NEXT
    ep_page = 'portfolio-2/epic-veterinary-hospital-richmond-bc/index.html'
    import subprocess  # the EPIC page's own "Next project" link, from git (the file itself becomes a redirect)
    NEXT = subprocess.run(['git', 'show', 'c96baad:' + ep_page], capture_output=True, text=True).stdout
    pages = [p for p in glob.glob('**/index.html', recursive=True) if not p.startswith(('_', 'node_modules', 'marketing/'))]
    for p in sorted(pages):
        if p == ep_page:
            continue
        s0 = s = open(p, encoding='utf-8').read()
        if EP not in s and 'EPIC Vet' not in s and 'E.P.I.C' not in s:
            continue
        s = next_link(s)
        s = drop_cards(s)
        s = json_ld(s)
        s = swap_pictures(s)
        s = s.replace('6 Veterinary projects, finished.', '5 Veterinary projects, finished.')
        s = s.replace(' Read more about modern and contemporary Veterinary Hospital we designed for our client E.P.I.C Veterinary Hospital, Richmond, BC', '')
        if s != s0:
            open(p, 'w', encoding='utf-8').write(s); print('updated', p)
    for f in ('sitemap.xml',):
        s0 = s = open(f, encoding='utf-8').read()
        s = re.sub(r'<url>(?:(?!</url>).)*epic-veterinary-hospital-richmond-bc(?:(?!</url>).)*</url>\n?', '', s, flags=re.S)
        s = re.sub(r'<image:image><image:loc>[^<]*epic-veterinary[^<]*</image:loc>(?:<image:caption>[^<]*</image:caption>)?</image:image>', '', s)
        if s != s0: open(f, 'w', encoding='utf-8').write(s); print('updated', f)
    for f in ('llms.txt', 'llms-full.txt'):
        s0 = s = open(f, encoding='utf-8').read()
        s = re.sub(r'## EPIC Veterinary Hospital.*?(?=\n## |\Z)', '', s, flags=re.S)
        s = '\n'.join(l for l in s.split('\n') if 'epic-veterinary' not in l and 'EPIC Vet' not in l)
        s = re.sub(r' ?Read more about modern and contemporary (?:Veterinary|Vet) Hospital we designed for our client E\.P\.I\.C Veterinary Hospital, Richmond, BC\.?', '', s)
        if s != s0: open(f, 'w', encoding='utf-8').write(s); print('updated', f)
    if open(ep_page, encoding='utf-8').read() != REDIRECT:
        open(ep_page, 'w', encoding='utf-8').write(REDIRECT); print('redirect', ep_page)


if __name__ == '__main__':
    main()
