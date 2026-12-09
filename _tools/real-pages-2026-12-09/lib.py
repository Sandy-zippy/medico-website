"""Shared parts for the pages finished after CSA Z8000 (Sandy 9 Dec 6:20 AM IST: "finish those pages also in as much
detail as we have finished the previous 3 pages").

The pattern Sandy approved on CSA Z8000 (9 Dec):
- banner = real Medico footage in a white frame over a drifting, tilted wall of real project photos (no 3D, no floor plans);
- below it, "what it means" articles whose rows each switch to their own real clip, tagged with the job;
- every clip has a WebM + MP4 + poster + animated WebP twin (phones in low-power mode get the WebP).
Imported by apply.py beside this file; run after construction, z8000, millwork-off and before clips-play.
"""
import glob, os, re
from PIL import Image

B = '/medico-website'
C = 'data-astro-cid-mjittxup'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SVC = open(os.path.join(ROOT, 'services/index.html'), encoding='utf-8').read()
PLUS = re.search(r'<svg\s+xmlns[^>]*class="sc-plus"\s*>.*?</svg>', SVC, re.S).group(0)
SV_STYLE = [m for m in re.findall(r'<style>.*?</style>', SVC, re.S) if 'mjittxup' in m][0]
CON_STYLE = re.search(r'<style id="zs-con-css">.*?</style>', open(os.path.join(ROOT, 'construction/index.html'), encoding='utf-8').read(), re.S).group(0)
EZ = 'cubic-bezier(.2,.8,.2,1)'


def pic(base, alt='', sizes='320px', bg='200,200,200'):
    ws = sorted(int(m.group(1)) for f in glob.glob(os.path.join(ROOT, base) + '-*.avif') if (m := re.fullmatch(re.escape(os.path.join(ROOT, base)) + r'-(\d+)\.avif', f)))
    js = [int(m.group(1)) for f in glob.glob(os.path.join(ROOT, base) + '-*.jpg') if (m := re.fullmatch(re.escape(os.path.join(ROOT, base)) + r'-(\d+)\.jpg', f))]
    jw = 1440 if 1440 in js else max(js)
    w, h = Image.open(os.path.join(ROOT, f'{base}-{jw}.jpg')).size
    ss = ', '.join(f'{B}/{base}-{x}.avif {x}w' for x in ws)
    return (f'<picture style="background:rgb({bg});"><source type="image/avif" srcset="{ss}" sizes="{sizes}">'
            f'<img src="{B}/{base}-{jw}.jpg" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture>')


def video(cls, src, k, alt, w, h, first=True):
    return (f'<video class="con-vid {cls}{" on" if first else ""}" data-k="{k}" data-anim="{src}/{k}.anim.webp" poster="{src}/{k}.webp" width="{w}" height="{h}" '
            + ('autoplay ' if first else '') + f'muted loop playsinline preload="{"auto" if first else "none"}" aria-label="{alt}" {C}>'
            f'<source src="{src}/{k}.webm" type="video/webm"><source src="{src}/{k}.mp4" type="video/mp4"></video>')


def hero(crumb, kick, h1, lede, src, k, alt, wall):
    cols = ''.join(f'<div class="zh-col" style="--d:{d}s" {C}>' + ''.join(pic(b) for b in wall[c::3]) + '</div>' for c, d in enumerate((46, 38, 52)))
    return (f'<section class="zh" aria-labelledby="zh-h1" data-dark {C}> <div class="zh-wall" aria-hidden="true" {C}><div class="zh-plane" {C}>{cols}</div></div> '
            f'<div class="wrap" {C}> <header class="zh-txt" {C}> '
            f'<nav aria-label="Breadcrumb" class="zh-crumbs" {C}><a href="{B}/" {C}>Home</a><span aria-hidden="true" {C}>/</span><span aria-current="page" {C}>{crumb}</span></nav> '
            f'<p class="zh-kick" {C}>{kick}</p> <h1 id="zh-h1" {C}>{h1}</h1> <p class="zh-lede" {C}>{lede}</p> '
            f'<div class="svh-ctas" {C}><a class="btn btn-primary" href="#consult" {C}>Check My Unit</a></div> </header> '
            f'<div class="zh-tilt" {C}><figure class="zh-media" {C}>{video("zh-v", src, k, alt, 720, 900)}</figure></div> </div> </section>')


def item(title, line, body, k):
    return (f'<details class="sc-item" data-clip="{k}" {C}> <summary {C}><span class="sc-t" {C}><b {C}>{title}</b><span {C}>{line}</span></span>{PLUS}</summary> '
            f'<div class="sc-body" {C}> <p {C}>{body}</p> </div> </details>')


def article(i, src, h, lead, rows):
    """rows: (title, line, body, clip key, clip alt)"""
    fig = f'<div class="rc-clips" {C}>' + ''.join(video('rc-v', src, k, alt, 720, 480, n == 0) for n, (_, _, _, k, alt) in enumerate(rows)) + '</div>'
    return (f'<article class="sc-ch" aria-labelledby="sc-h-{i}" {C}> <figure class="sc-doc rc-fig" {C}>{fig}</figure> '
            f'<div class="sc-col" {C}> <h3 id="sc-h-{i}" {C}>{h}</h3> <p class="sc-lead" {C}>{lead}</p> ' + ''.join(item(*r[:4]) for r in rows) + ' </div> </article>')


def scope(h2, sub, src, arts, cls=''):
    return (f'<section class="scope{cls}" aria-labelledby="scope-h" {C}> <div class="wrap" {C}> <header class="sc-head" {C}> '
            f'<h2 id="scope-h" {C}>{h2}</h2> <p {C}>{sub}</p> </header> <div class="sc-cols" {C}> '
            + ' '.join(article(i, src, *a) for i, a in enumerate(arts)) + ' </div> </div> </section>')


CSS = ('<style id="zs-real-css">'
       '.rc-clips{position:relative}.rc-clips .rc-v{display:none!important}.rc-clips .rc-v.on{display:block!important}'
       '.zh{position:relative;overflow:hidden;isolation:isolate;background:#040d1c;color:#fff;padding:clamp(112px,14vh,148px) 0 clamp(56px,8vh,96px)}'
       '.zh .wrap{position:relative;z-index:2;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(32px,5vw,72px);align-items:center}'
       '.zh-wall{position:absolute;inset:0 0 0 30%;z-index:0;pointer-events:none;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 34%);mask-image:linear-gradient(90deg,transparent 0,#000 34%)}'
       '.zh-plane{position:absolute;top:-38%;bottom:-38%;left:0;right:-12%;display:grid;grid-template-columns:repeat(3,1fr);gap:18px;opacity:.72;'
       'transform:perspective(1600px) rotateX(20deg) rotateY(-10deg) rotateZ(-12deg) translate3d(0,calc(var(--k,0)*-140px),0)}'
       '.zh-col{display:flex;flex-direction:column;gap:18px;animation:zh-col var(--d,40s) ease-in-out infinite alternate}.zh-col:nth-child(2){margin-top:-160px;animation-direction:alternate-reverse}'
       '.zh-col picture{display:block;aspect-ratio:3/2;border-radius:10px;overflow:hidden;box-shadow:0 12px 30px rgb(0 0 0/.35)}.zh-col img{display:block;width:100%;height:100%;object-fit:cover}'
       '@keyframes zh-col{to{transform:translateY(-34%)}}'
       '.zh:after{content:"";position:absolute;inset:auto 0 0;height:30%;z-index:1;pointer-events:none;background:linear-gradient(transparent,#040d1c)}'
       '.zh-crumbs{display:flex;gap:8px;font:500 13px/1 var(--body,Inter,sans-serif);color:rgb(255 255 255/.6);margin:0 0 22px}.zh-crumbs a{color:inherit;text-decoration:none}.zh-crumbs a:hover{color:#fff}'
       '.zh-kick{font:400 12px/1 var(--brand,Michroma,sans-serif);letter-spacing:.14em;text-transform:uppercase;color:#7fb3e6;margin:0 0 18px}'
       '.zh h1{font:700 clamp(34px,4.2vw,58px)/1.02 var(--display,Inter Tight,sans-serif);letter-spacing:-.035em;margin:0 0 20px;color:#fff;max-width:15ch;text-wrap:balance}'
       '.zh-lede{font:400 clamp(16px,1.3vw,19px)/1.55 var(--body,Inter,sans-serif);color:rgb(255 255 255/.78);max-width:46ch;margin:0 0 30px}'
       f'.zh-txt>*{{animation:zh-up .9s {EZ} both}}.zh-txt>:nth-child(2){{animation-delay:.08s}}.zh-txt>:nth-child(3){{animation-delay:.16s}}.zh-txt>:nth-child(4){{animation-delay:.26s}}.zh-txt>:nth-child(5){{animation-delay:.36s}}'
       '@keyframes zh-up{from{opacity:0;transform:translateY(26px)}}'
       '.zh-tilt{justify-self:end;width:min(100%,calc(66vh*.8),480px);perspective:1400px}'
       '.zh-media{margin:0;padding:10px;border-radius:24px;background:linear-gradient(150deg,#fff,#dfe7f1);box-shadow:0 40px 90px rgb(0 0 0/.55),0 0 0 1px rgb(255 255 255/.25);'
       'transform:rotateY(calc(-12deg*(1 - var(--k,0)))) rotateX(calc(4deg*(1 - var(--k,0))));transform-style:preserve-3d;'
       f'animation:zh-in 1.2s {EZ} .15s both,zh-float 7s ease-in-out 1.4s infinite alternate}}'
       '.zh .zh-media>*{display:block;width:100%!important;aspect-ratio:4/5!important;height:auto!important;object-fit:cover;border-radius:16px;background:#0b1a33}'
       '@keyframes zh-in{from{opacity:0;transform:rotateY(-34deg) rotateX(8deg) translate3d(60px,40px,-120px) scale(.9)}}'
       '@keyframes zh-float{to{translate:0 -12px}}'
       '@media(max-width:860px){.zh{padding-top:104px}.zh .wrap{grid-template-columns:1fr;gap:32px}.zh-tilt{justify-self:center;width:min(100%,420px)}'
       '.zh-wall{inset:auto 0 0 0;top:42%;-webkit-mask-image:linear-gradient(transparent,#000 22%);mask-image:linear-gradient(transparent,#000 22%)}.zh-plane{left:-30%;right:-30%;opacity:.6}'
       '.zh-media{transform:rotateY(calc(-8deg*(1 - var(--k,0))))}'
       # 9 Dec phone test: the framed clip made the banner 1.25 screens tall; cap it near 45% of the screen
       '.zh-tilt{width:min(100%,calc(44svh*.8),360px)}}'
       # and the first section under the banner starts closer (was 128 px of white)
       '.zh+.scope,.zh+section{padding-top:clamp(56px,7vw,88px)}'
       '@media(prefers-reduced-motion:reduce){.zh-col,.zh-txt>*,.zh-media{animation:none!important}.zh-plane,.zh-media{transform:none}}'
       '</style>')

JS = ('<script id="zs-real-js">(function(){'
      'function fb(x){if(x.tagName!=="VIDEO"||x.dataset.fb)return;x.dataset.fb=1;var i=new Image();i.src=x.dataset.anim;i.alt=x.getAttribute("aria-label")||"";i.className=x.className;i.dataset.k=x.dataset.k;i.width=x.width;i.height=x.height;x.pause();x.replaceWith(i)}'
      'function go(x){if(x.tagName!=="VIDEO")return;x.preload="auto";var e=x.querySelectorAll("source");e.length&&e[e.length-1].addEventListener("error",function(){fb(x)});var p=x.play();p&&p.catch(function(){fb(x)});setTimeout(function(){if(x.isConnected&&x.classList.contains("on")&&((x.paused&&x.currentTime===0)||x.networkState===3||(x.readyState<2&&x.networkState!==2)))fb(x)},3000)}'
      'document.querySelectorAll(".zh-v").forEach(function(x){new IntersectionObserver(function(e,o){if(e[0].isIntersecting){go(x);o.disconnect()}}).observe(x)});'
      'document.querySelectorAll(".rc-fig").forEach(function(f){var a=f.closest("article");'
      'function show(k){f.querySelectorAll(".rc-v").forEach(function(x){var on=x.dataset.k===k;x.classList.toggle("on",on);if(on)go(x);else if(x.tagName==="VIDEO")x.pause()})}'
      'new IntersectionObserver(function(e,o){if(e[0].isIntersecting){var c=f.querySelector(".rc-v.on");c&&go(c);o.disconnect()}}).observe(f);'
      'a.querySelectorAll("details[data-clip]").forEach(function(d){d.addEventListener("toggle",function(){if(d.open)show(d.dataset.clip)});'
      'd.querySelector("summary").addEventListener("mouseenter",function(){show(d.dataset.clip)})})});'
      'var h=document.querySelector(".zh");if(!h||matchMedia("(prefers-reduced-motion: reduce)").matches)return;var q=0;'
      'function u(){q=0;var k=Math.min(1,Math.max(0,scrollY/(h.offsetHeight*.8)));h.style.setProperty("--k",k.toFixed(3))}'
      'addEventListener("scroll",function(){q||(q=requestAnimationFrame(u))},{passive:true});u()})()</script>')


def install(s):
    """Add the shared styles and script once (idempotent)."""
    for pat in (r'<style id="zs-real-css">.*?</style>', r'<script id="zs-real-js">.*?</script>'):
        s = re.sub(pat, '', s, flags=re.S)
    if 'mjittxup' not in ''.join(re.findall(r'<style>.*?</style>', s, re.S)):
        s = s.replace('</head>', SV_STYLE + '</head>', 1)
    if 'id="zs-con-css"' not in s:
        s = s.replace('</head>', CON_STYLE + '</head>', 1)
    return s.replace('</head>', CSS + '</head>', 1).replace('</body>', JS + '</body>', 1)


def section_swap(s, cls, new):
    """Replace the first <section class="{cls}..."> ... </section> (no nested sections in these pages)."""
    i = s.find(f'<section class="{cls}')
    if i < 0:
        raise SystemExit(f'section {cls} not found')
    j = s.index('</section>', i) + len('</section>')
    return s[:i] + new + s[j:]
