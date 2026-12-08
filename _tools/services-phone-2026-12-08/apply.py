"""Services page: run the scroll-built 3D on phones too (Sandy, 8 Dec 8:46 PM IST: the banner motion
was missing on mobile). Until now the scene only started at 768px and wider, so phones got seven
still pictures. Phones now get the same scene: model on top, step text and tags below, then the door
opens onto the finished clinic. Desktop is unchanged.

Run on the built pages after the other _tools/*/apply.py scripts. Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
JS = ROOT / '_astro/services.astro_astro_type_script_index_1_lang.DpCb0hTB.js'
UNIT = ROOT / '_astro/svc-unit.Do8Xh8L3.js'
PAGE = ROOT / 'services/index.html'
done = []

def sub(path, old, new, what):
    s = path.read_text()
    if new in s: return
    if s.count(old) != 1: sys.exit(f'{path.name}: anchor for "{what}" not found once')
    path.write_text(s.replace(old, new)); done.append(what)

# 1. The unit: optional vertical view offset and a zoom setter (both default to the old behaviour).
sub(UNIT, 'function e0(e,t,o=0){V=e,U=t,c.setSize(e,t,!1),M.aspect=e/t,o?M.setViewOffset(e,t,-o,0,e,t):M.clearViewOffset(),M.updateProjectionMatrix()}',
          'function e0(e,t,o=0,y=0){V=e,U=t,c.setSize(e,t,!1),M.aspect=e/t,o||y?M.setViewOffset(e,t,-o,y,e,t):M.clearViewOffset(),M.updateProjectionMatrix()}', 'unit view offset')
sub(UNIT, 'return{set:M0,render:y0,resize:e0,project:g0,doorRect:F0,still:O0,dispose:V0}',
          'return{set:M0,render:y0,resize:e0,project:g0,doorRect:F0,still:O0,dispose:V0,setZoom:e=>{$=e}}', 'unit zoom')
# 2. The scroll driver: start on every width; on phones frame the model high and keep tags in the text block.
sub(JS, 'matchMedia("(min-width: 768px) and (prefers-reduced-motion: no-preference)")', 'matchMedia("(prefers-reduced-motion: no-preference)")', 'start on phones')
sub(JS, 'n.resize(a,g,a*(a>=1024?.2:.14)),H(z)}', 'a<768?(n.setZoom?.(.95),n.resize(a,g,0,g*.17)):(n.setZoom?.(1),n.resize(a,g,a*(a>=1024?.2:.14))),H(z)}', 'phone framing')
sub(JS, 'e.g.style.opacity=l.toFixed(3),l<=0)return;', 'e.g.style.opacity=a<768?0:l.toFixed(3),l<=0||a<768)return;', 'phone tags')
# 3. Phone layout.
X = '.js .sv:not(.sv-static)'
CSS = ('<style id="zs-svc-phone">@media(max-width:767px)and (prefers-reduced-motion:no-preference){'
 f'{X}{{height:760svh!important;padding:0!important}}'
 f'{X} .sv-stick{{position:sticky!important;top:0;height:100svh!important;max-width:none!important;padding:0!important;margin:0!important;overflow:hidden}}'
 f'{X} .sv-stick:after{{content:"";position:absolute;left:0;right:0;bottom:0;height:58%;z-index:2;pointer-events:none;background:linear-gradient(rgb(7 13 20 / 0),rgb(7 13 20 / .94) 42%)}}'
 f'{X} .sv-cv{{display:block!important;position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .9s}}'
 '.js .sv.is-ready .sv-cv{opacity:1}'
 f'{X} .sv-lead,{X} .sv-rail,{X} .sv-still,{X} .sv-cue{{display:none!important}}'
 f'{X} .sv-hero{{position:absolute!important;z-index:3;left:var(--gutter,20px);right:var(--gutter,20px);top:auto!important;bottom:max(28px,5svh);max-width:none!important;margin:0!important;opacity:var(--hero,1);visibility:var(--hero-v,visible);transform:translateY(calc((1 - var(--hero,1)) * -30px))!important}}'
 f'{X} .sv-ch{{position:absolute!important;z-index:3;left:var(--gutter,20px);right:var(--gutter,20px);bottom:max(24px,4svh);margin:0!important;padding:0!important;display:block!important;pointer-events:none}}'
 f'{X} .sv-txt{{position:static!important;width:auto!important;opacity:var(--o,0);visibility:var(--v,hidden);transform:translateY(calc((1 - var(--o,0)) * 20px))!important}}'
 f'{X} .sv-ch h2{{font-size:clamp(1.7rem,7.6vw,2.2rem)!important;margin:0 0 6px!important}}'
 f'{X} .sv-labs{{display:grid!important;grid-template-columns:1fr 1fr;gap:8px;margin:14px 0 0!important;padding:0!important;border:0!important}}'
 f'{X} .sv-lab{{position:static!important;transform:none!important;width:auto!important;margin:0!important;padding:9px 10px!important;border:1px solid rgb(124 192 240 / .35)!important;border-radius:8px;background:rgb(11 18 24 / .86)!important;opacity:var(--o,0);visibility:var(--v,hidden)}}'
 f'{X} .sv-lab b{{font-size:.82rem!important}}{X} .sv-lab span{{font-size:.72rem!important;line-height:1.35!important}}'
 f'{X} .sv-done{{position:absolute!important;inset:0;z-index:5;margin:0!important;visibility:var(--v,hidden)}}'
 f'{X} .sv-done-a{{height:100%;border-radius:0!important}}'
 f'{X} .sv-done-pic,{X} .sv-done-pic img{{width:100%;height:100%!important;aspect-ratio:auto!important}}'
 f'{X} .sv-done-pic img{{transform:scale(var(--z,1.15))}}'
 f'{X} .sv-done figcaption{{padding:30svh var(--gutter,20px) 6svh!important;opacity:var(--cap,0)}}'
 '}</style>')
s = PAGE.read_text()
if 'id="zs-svc-phone"' not in s:
    if s.count('</head>') != 1: sys.exit('services: </head> not found once')
    PAGE.write_text(s.replace('</head>', CSS + '</head>')); done.append('phone CSS')
print('services phone:', ', '.join(done) or 'already applied')
