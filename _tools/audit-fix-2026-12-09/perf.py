# First-load speed: start every script the page will need at once instead of one after another,
# preload the body font, and give the header a 10 KB logo instead of the 87 KB PNG. Re-runnable.
import subprocess, re
A = '/medico-website/_astro/'
BASE = ['index.Bvu9zNsI.js', 'ScrollTrigger.7Zy99s9Q.js', 'lenis.7TJaRi4W.js', 'preload-helper.DY2Kp7Un.js']
SCENES = ['scenes.58XKSPjG.js']
BUILD = ['build3d.oGFksA7D.js', 'three.module.BIpL_u75.js', 'BufferGeometryUtils.BsaRa83R.js']
HERO = ['herobuild.DXVteGhL.js', 'three.module.BIpL_u75.js', 'BufferGeometryUtils.BsaRa83R.js', 'RoomEnvironment.DTAE0OLq.js']
SCENE_MARKS = ['data-build', 'data-rail', 'data-walk', 'data-cwall', 'data-tunnel', 'data-words', 'data-hero3d', 'data-index', 'data-rooms', 'data-proof']
LOGO_OLD = '<img src="/medico-website/brand/the-medico-group.png" alt="The Medico Group" width="1171" height="269" data-astro-cid-dmqpwcec>'
LOGO_NEW = ('<img src="/medico-website/brand/the-medico-group-480.webp" srcset="/medico-website/brand/the-medico-group-480.webp 480w, '
            '/medico-website/brand/the-medico-group-960.webp 960w" sizes="196px" alt="The Medico Group" width="1171" height="269" '
            'fetchpriority="high" data-astro-cid-dmqpwcec>')
TIGHT = '<link rel="preload" href="/medico-website/fonts/intertight.woff2" as="font" type="font/woff2" crossorigin>'
n = 0
for f in subprocess.check_output(['git', 'ls-files', '*.html']).decode().split():
    if f.startswith('_tools'): continue
    s = open(f).read(); o = s
    if '_astro/Base.astro' not in s: continue
    s = re.sub(r'<!-- zs-perf -->.*?<!-- /zs-perf -->', '', s, flags=re.S)
    mods = list(BASE)
    if any(m in s for m in SCENE_MARKS): mods += SCENES
    # build3d is lazy (scenes.js imports it ~1600px before the section): only preload when the hero 3D needs three.js anyway
    if 'data-build' in s and 'data-hero3d' in s: mods += BUILD
    if 'data-hero3d' in s: mods += HERO
    mods = list(dict.fromkeys(mods))
    block = '<!-- zs-perf -->' + '<link rel="preload" href="/medico-website/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>' + \
            ''.join(f'<link rel="modulepreload" href="{A}{m}">' for m in mods) + '<!-- /zs-perf -->'
    assert s.count(TIGHT) == 1, f
    s = s.replace(TIGHT, TIGHT + block)
    s = s.replace(LOGO_OLD, LOGO_NEW)
    if s != o: open(f, 'w').write(s); n += 1
print('pages patched', n)
