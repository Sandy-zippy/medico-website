"""Banners, round 3 (Sandy 9 Dec 7:24 PM IST: "you just placed that video on the page's banner, you did not merge it in
the background ... and didn't make it different for different pages"). Like Sandy's own Home, Services and About banners:
no box, no frame. The page's real footage and photos fill the banner and melt into the navy, and every page moves in
its own way (24 pages, 24 motions). Media: the page's own banner clip and its banner photos (minus photos its rows use).
Run after hero_hd.py / hero_css.py / lxbody.py, before clips-play. Idempotent (rebuilds from the stored media list)."""
import os, re, sys, glob, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '_tools/real-pages-2026-12-09')); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
os.chdir(ROOT)
from lib import B, C
from hero_hd import OVR

LX = 'pharmacy-clean-rooms/'
FAM = {
 'medical-clinic': 'bleed', 'dental-clinic': 'slats', 'optometry-clinic': 'lens', 'pharmacy-clinic': 'shelves',
 'veterinary-clinic-construction': 'diag', 'maintenance': 'time', 'csa-z8000-standard': 'plan',
 'telehealth-equipment-integration': 'split', LX + 'projects/coastal-care-compounding-lab': 'blinds', LX + 'guides': 'fan',
 LX + 'hazardous-compounding': 'air', LX + 'sterile-compounding': 'spot', LX + 'non-sterile-compounding-lab': 'tiles',
 LX + 'certification-commissioning': 'hex', LX + 'compounding-pharmacy-design-build': 'pan', LX + 'hospital-pharmacy': 'zoom',
 LX + 'modular-vs-built-in': 'halves', LX + 'guides/cleanroom-project-timeline': 'ticker',
 LX + 'guides/hospital-pharmacy-phasing': 'hblinds', LX + 'guides/napra-cleanroom-requirements': 'word',
 LX + 'guides/pharmacy-renovation-approval': 'drop', LX + 'guides/usp-797-vs-napra': 'versus',
 LX + 'projects/coastal-care-sterile-suite': 'type', LX + 'projects/humble-compounding': 'curtain',
}
WORD = {LX + 'guides/napra-cleanroom-requirements': 'NAPRA', LX + 'projects/coastal-care-sterile-suite': 'COASTAL<br>CARE'}
# Humble Compounding photos with empty shelves (taken before stocking): never in a banner
EMPTY = ('AME02792', 'AME02800', 'AME02808', 'AME02815', 'AME02816', 'AME02850', 'AME02855', 'AME02864', 'AME02887')
STORE = os.path.join(HERE, 'banner2_media.json')


def big(src):
    """Wall tile src -> the largest web JPG of that photo (<= 1440 wide where one exists)."""
    base = re.sub(r'-\d+\.(jpg|webp|avif)$', '', src.replace(B + '/', ''))
    c = []
    for f in glob.glob(base + '-*.jpg'):
        m = re.fullmatch(re.escape(base) + r'-(\d+)\.jpg', f)
        if m: c.append(int(m.group(1)))
    w = 1440 if 1440 in c else max(c)
    return f'{B}/{base}-{w}.jpg'


def media(page, s):
    """Page's banner video tag and its photos. Stored on first run (the wall is gone after that)."""
    db = json.load(open(STORE)) if os.path.exists(STORE) else {}
    if page in db:
        P = [x for x in db[page]['photos'] if not any(e in x for e in EMPTY)]
        if page.startswith(LX):  # no exam room (Humble's clinic) and no bare ductwork in a Clean Room banner
            P = [x for x in P if not any(e in x for e in ('AME02934', 'site-08', 'site-09'))]
        if page.startswith(LX) and P:  # Clean Room pages share one photo pool: each page leads with different photos
            o = list(FAM).index(page) * 3 % len(P); P = P[o:] + P[:o]
        if page == LX + 'guides':  # the fan reads best with the stocked, colourful shots up front
            first = ('pharmacy_03', 'pharmacy_07', 'pharmacy_08', 'pharmacy_05', 'pharmacy_09')
            P = sorted(P, key=lambda x: next((i for i, f in enumerate(first) if f in x), 9))
        return db[page]['video'], P
    i = s.find('<section class="zh'); j = s.find('</section>', i)
    h = s[i:j]
    v = re.search(r'<video class="con-vid zh-v[^"]*".*?</video>', h, re.S).group(0)
    wall = h[h.find('zh-wall'):h.find('<div class="wrap"')]
    ph = []
    for src in re.findall(r'<img src="([^"]+)"', wall):
        b = big(src)
        if b not in ph: ph.append(b)
    used = set(re.findall(r'(img/[^"\s]+?)-\d+\.(?:jpg|avif|webp)', s[j:]))  # photos the rest of the page shows
    if page.startswith(LX) and page != LX + 'guides' and 'coastal-care-compounding-lab' not in page:
        import lxbody
        from labsub_cfg import PAGES as LXP
        sub = page[len(LX):]; hero = set(LXP[sub][3])
        rooms = [k for k in lxbody.ORDER[:lxbody.NROOM] if k not in hero]; rest = [k for k in lxbody.ORDER[lxbody.NROOM:] if k not in hero]
        off = list(LXP).index(sub) * 2 % len(rooms); pool = rooms[off:] + rooms[:off] + rest
        nrows = len(re.findall(r'data-clip="lx-r\d+"', s))
        used |= {lxbody.POOL[k][0] for k in pool[:nrows]}
    keep = [p for p in ph if not any(u in p for u in used)]
    db[page] = {'video': v, 'photos': keep}
    json.dump(db, open(STORE, 'w'), indent=1)
    return v, keep


def img(u, cls='', eager=False):
    return f'<img src="{u}" alt="" class="{cls}" loading="{"eager" if eager else "lazy"}" decoding="async" {C}>'


def vid(v, extra=''):
    return v.replace('class="con-vid zh-v', f'class="con-vid zh-v zb-v{extra}', 1).replace(' width="720" height="900"', '')


def build_inner(fam, v, P, page):
    r = random.Random(page)
    P = P or []
    def p(i): return P[i % len(P)]
    if fam == 'bleed':
        return vid(v)
    if fam == 'lens':
        return f'<div class="lz">{vid(v)}</div><i class="rg rg1"></i><i class="rg rg2"></i><i class="rg rg3"></i>'
    if fam == 'hex':
        return (f'<div class="hx">{vid(v)}</div><svg class="hxo" viewBox="0 0 100 100" aria-hidden="true">'
                '<polygon points="50,2 92,26 92,74 50,98 8,74 8,26"/></svg><svg class="hxo hxo2" viewBox="0 0 100 100" aria-hidden="true">'
                '<polygon points="50,2 92,26 92,74 50,98 8,74 8,26"/></svg>')
    if fam == 'slats':
        cols = []
        for c in range(4):
            seq = [p(c * 3 + k) for k in range(4)]
            cols.append(f'<div class="sl" style="--d:{34 + c * 6}s">' + ''.join(img(u) for u in seq + seq) + '</div>')
        return ''.join(cols)
    if fam in ('shelves', 'ticker'):
        rows = []
        for rr in range(3):
            seq = [p(rr * 4 + k) for k in range(6)]
            rows.append(f'<div class="rw" style="--d:{70 + rr * 14}s">' + ''.join(img(u) for u in seq + seq) + '</div>')
        return f'<div class="rws">{"".join(rows)}</div>'
    if fam == 'diag':
        return (f'<div class="dg1">{img(p(0), eager=True)}</div><div class="dg2">{vid(v)}</div>'
                '<svg class="dge" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><line x1="34" y1="0" x2="10" y2="100"/></svg>')
    if fam == 'time':
        steps = [('Framing', 0), ('Rough-in', .37), ('Open through phase two', .67)]
        return (vid(v) + '<div class="ztl" data-steps="' + ','.join(str(t) for _, t in steps) + '">'
                + ''.join(f'<span>{n}</span>' for n, _ in steps) + '<i class="ztlb"><i></i></i></div>')
    if fam == 'plan':
        return (vid(v) + '<svg class="zpg" aria-hidden="true"><defs><pattern id="zbg" width="48" height="48" patternUnits="userSpaceOnUse">'
                '<path d="M48 0H0V48" fill="none"/></pattern></defs><rect width="100%" height="100%" fill="url(#zbg)"/></svg>'
                '<svg class="zpd" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M8 10H92M8 7V13M92 7V13M50 8.5V11.5"/>'
                '<path d="M95 14V90M93 14H97M93 90H97"/></svg><b class="pb pb1">A</b><b class="pb pb2">B</b><b class="pb pb3">1</b>')
    if fam == 'split':
        return (f'<div class="sp sp1">{vid(v)}</div><div class="sp sp2">' + ''.join(img(p(i), f'kb kb{i}', i == 0) for i in range(3)) + '</div>')
    if fam in ('blinds', 'hblinds'):
        n = 9; ph = [p(i) for i in range(4)]
        out = [f'<div class="bl0">{img(ph[0], eager=True)}</div>']
        for k, u in enumerate(ph[1:] + ph[:1]):
            bars = ''.join(f'<i style="--i:{b}"><img src="{u}" alt="" loading="lazy" decoding="async" {C}></i>' for b in range(n))
            out.append(f'<div class="bll" style="--k:{k}">{bars}</div>')
        return ''.join(out)
    if fam == 'fan':
        return ''.join(f'<div class="fc" style="--a:{a}deg;--i:{i}">{img(p(i), eager=i == 2)}</div>' for i, a in enumerate((-26, -13, 0, 13, 26)))
    if fam == 'air':
        streaks = ''.join(f'<i style="left:{r.uniform(2, 98):.1f}%;--d:{r.uniform(2.6, 5.2):.2f}s;--w:{r.uniform(-5, 0):.2f}s;--h:{r.randint(90, 220)}px"></i>' for _ in range(26))
        return vid(v) + f'<div class="air">{streaks}</div>'
    if fam == 'spot':
        return vid(v, ' zb-dim') + vid(v, ' zb-lit')
    if fam == 'tiles':
        t = []
        for k in range(6):
            t.append(f'<div class="tf" style="--k:{k}"><div class="tfi">{img(p(k), "f", k < 3)}{img(p(k + 6), "b")}</div></div>')
        return f'<div class="ztg">{"".join(t)}</div>'
    if fam == 'pan':
        seq = [p(i) for i in range(4)]
        return f'<div class="pn">{"".join(img(u, eager=i == 0) for i, u in enumerate(seq))}</div>'
    if fam == 'zoom':
        return ''.join(f'<div class="zm" style="--k:{k}">{img(p(k), eager=k == 0)}</div>' for k in range(4))
    if fam == 'halves':
        a, b = p(0), p(1)
        return f'<div class="hv hvb">{img(b)}</div><div class="hv hvt">{img(a, eager=True)}</div><div class="hv hvm">{img(a, eager=True)}</div><i class="hvl"></i>'
    if fam == 'word':
        return ''.join(f'<div class="wd" style="--k:{k}">{img(p(k), eager=k == 0)}</div>' for k in range(3)) + f'<b class="wdt">{WORD[page]}</b>'
    if fam == 'drop':
        return ''.join(f'<div class="dp" style="--k:{k};--r:{r.uniform(-9, 9):.1f}deg;--x:{r.uniform(-14, 14):.0f}%;--y:{r.uniform(-8, 8):.0f}%">{img(p(k), eager=k == 0)}</div>' for k in range(5))
    if fam == 'versus':
        a = [p(i) for i in range(0, 6, 2)]; b = [p(i) for i in range(1, 7, 2)]
        return (f'<div class="zvc zvc1">{"".join(img(u) for u in a + a)}</div><div class="zvc zvc2">{"".join(img(u) for u in b + b)}</div>'
                '<b class="vs">vs</b>')
    if fam == 'type':
        return f'<div class="ty0">{img(p(0), eager=True)}</div><b class="tyw" style="background-image:url({p(0)})">{WORD[page]}</b>'
    if fam == 'curtain':
        return ''.join(f'<div class="zct" style="--k:{k}">{img(p(k), eager=k == 0)}</div>' for k in range(4))
    raise SystemExit(fam)


def blinds_kf(fam):
    """Each layer grows its bars in, holds, and all vanish together at the loop point (the base photo is the same as the last)."""
    out = []
    for k in range(4):
        a = (22, 47, 72, 93)[k]; b = a + 4
        out.append(f'@keyframes zbbl{k}{{0%,{a}%{{transform:scale{"Y" if fam == "hblinds" else "X"}(0)}}{b}%,99.9%{{transform:none}}100%{{transform:scale{"Y" if fam == "hblinds" else "X"}(0)}}}}')
    return ''.join(out)


CSS = ('<style id="zs-zb">'
       # frame-free banner: the visual sits behind, melting into the navy from the left
       '.zh.zb-on{min-height:clamp(600px,88vh,880px);display:flex;align-items:center;padding:clamp(120px,15vh,160px) 0 clamp(64px,9vh,104px)}'
       '.zh.zb-on .wrap{display:block!important;position:relative;z-index:3;flex:0 0 auto;width:min(100% - 2 * var(--gutter,20px),var(--container,1240px))}.zh.zb-on .zh-txt{max-width:610px}'
       '.zh.zb-on:before{display:none!important}.zh.zb-on:after{z-index:2}'
       '.zb{position:absolute;top:0;bottom:0;left:34%;right:0;z-index:1;overflow:hidden;pointer-events:none;'
       '-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%);mask-image:linear-gradient(90deg,transparent 0,#000 30%)}'
       '.zb img,.zb video{display:block;width:100%;height:100%;object-fit:cover;max-width:none}'
       '.zb .zb-v{position:absolute;inset:0}'
       # bleed
       '.zb-bleed .zb-v{animation:zbPush 16s ease-in-out infinite alternate}@keyframes zbPush{from{transform:scale(1.02)}to{transform:scale(1.12) translateX(-3%)}}'
       # lens / hex
       '.zb-lens,.zb-hex{-webkit-mask-image:none;mask-image:none;left:46%}'
       '.lz,.hx{position:absolute;left:50%;top:52%;width:min(600px,68vh,86%);aspect-ratio:1;translate:-50% -50%;overflow:hidden}'
       '.lz{border-radius:50%;box-shadow:0 0 0 1px rgb(127 179 230/.35),0 0 120px 10px rgb(26 115 187/.35);animation:zbBr 10s ease-in-out infinite alternate}'
       '.lz .zb-v,.hx .zb-v{position:absolute;inset:0}@keyframes zbBr{from{scale:.94}to{scale:1.03}}'
       '.rg{position:absolute;left:50%;top:52%;aspect-ratio:1;translate:-50% -50%;border-radius:50%;border:1px solid rgb(127 179 230/.28)}'
       '.rg1{width:min(680px,77vh,97%)}.rg2{width:min(780px,88vh,111%);border-style:dashed;animation:zbSpin 60s linear infinite}.rg3{width:min(900px,101vh,128%);border-color:rgb(127 179 230/.12)}'
       '@keyframes zbSpin{to{rotate:360deg}}'
       '.hx{clip-path:polygon(50% 2%,92% 26%,92% 74%,50% 98%,8% 74%,8% 26%)}'
       '.hxo{position:absolute;left:50%;top:52%;width:min(680px,77vh,97%);translate:-50% -50%;fill:none;stroke:rgb(127 179 230/.4);stroke-width:.25;animation:zbSpin 80s linear infinite}'
       '.hxo2{width:min(800px,90vh,114%);stroke:rgb(127 179 230/.16);animation-direction:reverse}'
       # slats
       '.zb-slats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;padding-left:10%}'
       '.sl{display:flex;flex-direction:column;gap:14px;animation:zbUp var(--d) linear infinite}.sl:nth-child(2n){animation-direction:reverse;margin-top:-30%}'
       '.sl img{height:auto;aspect-ratio:3/4;border-radius:4px}@keyframes zbUp{to{transform:translateY(-50%)}}'
       # shelves / ticker
       '.zb-shelves,.zb-ticker{left:0;-webkit-mask-image:linear-gradient(90deg,transparent 0,rgb(0 0 0/.18) 34%,#000 62%);mask-image:linear-gradient(90deg,transparent 0,rgb(0 0 0/.18) 34%,#000 62%)}'
       '.rws{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;gap:16px}'
       '.rw{display:flex;gap:16px;width:max-content;animation:zbSide var(--d) linear infinite}.rw:nth-child(2){animation-direction:reverse}'
       '.rw img{width:clamp(220px,22vw,340px);height:auto;aspect-ratio:16/10;border-radius:4px}@keyframes zbSide{to{transform:translateX(-50%)}}'
       '.zb-ticker .rws{inset:-30% -20%;rotate:-11deg}.zb-ticker .rw img{width:clamp(260px,26vw,420px);aspect-ratio:3/2}'
       # diag
       '.zb-diag{left:28%;-webkit-mask-image:none;mask-image:none}'
       '.dg1,.dg2{position:absolute;inset:0}.dg2{clip-path:polygon(34% 0,100% 0,100% 100%,10% 100%)}.dg1{clip-path:polygon(16% 0,34% 0,10% 100%,-8% 100%);opacity:.45}'
       '.dg2 .zb-v{animation:zbPush 18s ease-in-out infinite alternate}.dg1 img{animation:zbPush 22s ease-in-out infinite alternate-reverse}'
       '.dge{position:absolute;inset:0;width:100%;height:100%}.dge line{stroke:#7fb3e6;stroke-width:2;vector-effect:non-scaling-stroke;stroke-dasharray:6 8;animation:zbDash 3s linear infinite}'
       '@keyframes zbDash{to{stroke-dashoffset:-28}}'
       # time
       '.ztl{position:absolute;left:24%;right:6%;bottom:9%;display:grid;grid-template-columns:repeat(3,1fr);gap:10px;z-index:2}'
       '.ztl span{font:600 15px/1.3 var(--display,Inter Tight,sans-serif);color:rgb(255 255 255/.7);text-shadow:0 1px 8px rgb(0 0 0/.6);padding-top:14px;transition:color .3s}.ztl span.on{color:#fff}'
       '.ztlb{position:absolute;left:0;right:0;top:0;height:3px;background:rgb(255 255 255/.22);border-radius:2px}.ztlb i{position:absolute;inset:0;transform-origin:0 50%;transform:scaleX(var(--p,0));background:#7fb3e6;border-radius:2px}'
       '.zb-time:after{content:"";position:absolute;inset:auto 0 0;height:40%;background:linear-gradient(transparent,rgb(4 13 28/.85))}'
       # plan
       '.zpg{position:absolute;inset:0;width:100%;height:100%}.zpg path{stroke:rgb(127 179 230/.22);stroke-width:1}'
       '.zpd{position:absolute;inset:0;width:100%;height:100%}.zpd path{fill:none;stroke:#cfe3f7;stroke-width:1.5;vector-effect:non-scaling-stroke;stroke-dasharray:400;stroke-dashoffset:400;animation:zbDraw 6s ease-in-out infinite alternate}'
       '@keyframes zbDraw{to{stroke-dashoffset:0}}'
       '.pb{position:absolute;width:30px;height:30px;border-radius:50%;border:1px solid #cfe3f7;color:#cfe3f7;font:500 12px/28px var(--brand,Michroma,sans-serif);text-align:center;background:rgb(4 13 28/.45)}'
       '.pb1{left:14%;top:4%}.pb2{left:72%;top:4%}.pb3{right:1.5%;top:46%}'
       '.zb-plan .zb-v{animation:zbPush 20s ease-in-out infinite alternate}'
       # split
       '.zb-split{display:grid;grid-template-columns:1.1fr .9fr;gap:12px;padding-left:6%}'
       '.sp{position:relative;overflow:hidden;border-radius:4px}.sp2{margin:12% 0 -12%}.sp2 img{position:absolute;inset:0;opacity:0;animation:zbKb 15s ease-in-out infinite}'
       '.sp2 .kb1{animation-delay:5s}.sp2 .kb2{animation-delay:10s}'
       '@keyframes zbKb{0%{opacity:0;transform:scale(1.12)}6%,33%{opacity:1}40%,100%{opacity:0;transform:scale(1)}}'
       # blinds
       '.bl0,.bll{position:absolute;inset:0}.bll{display:flex}.bll>i{position:relative;flex:1;overflow:hidden;transform:scaleX(0);transform-origin:0 50%;'
       'animation:var(--an) 20s cubic-bezier(.7,0,.2,1) infinite;animation-delay:calc(var(--i)*60ms)}'
       '.bll>i img{position:absolute;top:0;height:100%;width:900%;left:calc(var(--i)*-100%)}'
       '.zb-hblinds .bll{flex-direction:column}.zb-hblinds .bll>i{transform:scaleY(0);transform-origin:50% 0}'
       '.zb-hblinds .bll>i img{left:0;width:100%;height:900%;top:calc(var(--i)*-100%)}'
       + ''.join(f'.bll[style*="--k:{k}"]{{--an:zbbl{k}}}' for k in range(4)) +
       # fan
       '.zb-fan{-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 24%);mask-image:linear-gradient(90deg,transparent 0,#000 24%)}'
       '.fc{position:absolute;left:54%;bottom:-4%;width:min(30%,300px);aspect-ratio:3/4;transform-origin:50% 170%;translate:-50% 0;'
       'rotate:var(--a);animation:zbFan 9s ease-in-out infinite alternate;animation-delay:calc(var(--i)*-1.2s)}'
       '.fc img{border-radius:6px;box-shadow:0 30px 60px rgb(0 0 0/.5)}@keyframes zbFan{to{rotate:calc(var(--a)*1.18 + 3deg)}}'
       # air
       '.air{position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 58px,rgb(190 222 255/.07) 58px 59px)}'
       '.air i{position:absolute;top:-30%;width:1px;height:var(--h);background:linear-gradient(transparent,rgb(210 232 255/.75),transparent);'
       'animation:zbFall var(--d) linear infinite;animation-delay:var(--w)}@keyframes zbFall{to{transform:translateY(170vh)}}'
       # spot
       '@property --sx{syntax:"<percentage>";inherits:false;initial-value:30%}@property --sy{syntax:"<percentage>";inherits:false;initial-value:40%}'
       '.zb-dim{filter:brightness(.38)}.zb-lit{-webkit-mask-image:radial-gradient(circle min(240px,22vw) at var(--sx) var(--sy),#000 55%,transparent 100%);'
       'mask-image:radial-gradient(circle min(240px,22vw) at var(--sx) var(--sy),#000 55%,transparent 100%);animation:zbSpot 14s ease-in-out infinite}'
       '@keyframes zbSpot{0%{--sx:30%;--sy:35%}25%{--sx:68%;--sy:30%}50%{--sx:72%;--sy:70%}75%{--sx:36%;--sy:68%}100%{--sx:30%;--sy:35%}}'
       # tiles
       '.ztg{position:absolute;inset:-4% -4% -4% 8%;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(2,1fr);gap:12px;perspective:1400px}'
       '.tf{position:relative}.tfi{position:absolute;inset:0;transform-style:preserve-3d;animation:zbFlip 18s ease-in-out infinite;animation-delay:calc(var(--k)*1.5s)}'
       '.tfi img{position:absolute;inset:0;backface-visibility:hidden;border-radius:4px}.tfi .b{transform:rotateY(180deg)}'
       '@keyframes zbFlip{0%,40%{transform:none}50%,90%{transform:rotateY(180deg)}100%{transform:rotateY(360deg)}}'
       # pan
       '.pn{position:absolute;top:0;bottom:0;left:0;display:flex;gap:6px;width:240%;animation:zbPan 40s ease-in-out infinite alternate}.pn img{flex:1;min-width:0}'
       '@keyframes zbPan{to{transform:translateX(-58%)}}'
       # zoom
       '.zm{position:absolute;inset:0;opacity:0;animation:zbZoom 16s linear infinite;animation-delay:calc(var(--k)*4s - 16s)}'
       '@keyframes zbZoom{0%{opacity:0;transform:scale(.72)}6%{opacity:1}25%{opacity:1;transform:scale(1)}32%{opacity:0;transform:scale(1.22)}100%{opacity:0}}'
       '.zm img{border-radius:6px}'
       # halves
       '.hv{position:absolute;inset:0}.hvt{clip-path:inset(0 0 50% 0);animation:zbHvT 12s cubic-bezier(.7,0,.2,1) infinite}'
       '.hvm{clip-path:inset(50% 0 0 0);animation:zbHvB 12s cubic-bezier(.7,0,.2,1) infinite}'
       '@keyframes zbHvT{0%,30%{transform:none}45%,80%{transform:translateY(-52%)}95%,100%{transform:none}}@keyframes zbHvB{0%,30%{transform:none}45%,80%{transform:translateY(52%)}95%,100%{transform:none}}'
       '.hvl{position:absolute;left:0;right:0;top:50%;height:1px;background:#7fb3e6;box-shadow:0 0 14px #7fb3e6;animation:zbHvL 12s infinite}'
       '@keyframes zbHvL{0%,30%,95%,100%{opacity:1}36%,90%{opacity:0}}'
       # word
       '.wd{position:absolute;inset:0;opacity:0;animation:zbKb 18s ease-in-out infinite;animation-delay:calc(var(--k)*6s)}'
       '.wdt{position:absolute;right:-1%;bottom:-6%;font:900 clamp(120px,19vw,300px)/.8 var(--display,Inter Tight,sans-serif);letter-spacing:-.05em;'
       'color:rgb(255 255 255/.08);-webkit-text-stroke:2px rgb(207 227 247/.85);z-index:2;text-shadow:0 0 40px rgb(4 13 28/.5)}'
       # drop
       '.dp{position:absolute;left:22%;top:16%;width:min(66%,560px);aspect-ratio:4/3;opacity:0;rotate:var(--r);translate:var(--x) var(--y);'
       'animation:zbDrop 20s cubic-bezier(.2,.8,.2,1) infinite;animation-delay:calc(var(--k)*4s - 18s)}'
       '.dp img{border-radius:4px;box-shadow:0 24px 50px rgb(0 0 0/.55)}'
       '@keyframes zbDrop{0%{opacity:0;transform:translateY(-70%) scale(1.15)}6%{opacity:1;transform:none}80%{opacity:1;transform:none}92%,100%{opacity:0;transform:translateY(12%)}}'
       # versus
       '.zb-versus{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding-left:8%}'
       '.zvc{display:flex;flex-direction:column;gap:14px;animation:zbUp 40s linear infinite}.zvc2{animation-direction:reverse;margin-top:-50%}'
       '.zvc img{height:auto;aspect-ratio:4/5;border-radius:4px}'
       '.vs{position:absolute;left:calc(8% + (100% - 8%)/2);top:50%;translate:-50% -50%;width:64px;height:64px;border-radius:50%;background:#040d1c;'
       'color:#cfe3f7;font:400 15px/64px var(--brand,Michroma,sans-serif);text-align:center;box-shadow:0 0 0 1px rgb(127 179 230/.5);z-index:2}'
       # type
       '.ty0{position:absolute;inset:0;opacity:.13}.ty0 img{animation:zbPush 20s ease-in-out infinite alternate}'
       '.tyw{position:absolute;right:3%;top:50%;translate:0 -50%;text-align:right;font:900 clamp(96px,12vw,200px)/.86 var(--display,Inter Tight,sans-serif);letter-spacing:-.05em;'
       'color:transparent;-webkit-background-clip:text;background-clip:text;background-size:cover;background-position:0 50%;animation:zbTy 24s ease-in-out infinite alternate}'
       '@keyframes zbTy{to{background-position:100% 50%}}'
       # curtain
       '.zct{position:absolute;inset:0;transform:translateY(100%);animation:zbCt 16s cubic-bezier(.7,0,.2,1) infinite;animation-delay:calc(var(--k)*4s - 16s)}'
       '@keyframes zbCt{0%{transform:translateY(100%)}8%,25%{transform:none;filter:none}33%,100%{transform:translateY(-34%);filter:brightness(.4)}}'
       '.zct:nth-child(1){z-index:1}.zct:nth-child(2){z-index:2}.zct:nth-child(3){z-index:3}.zct:nth-child(4){z-index:4}'
       # job tag over the video, switched with each shot
       '.zt{position:absolute;right:4%;bottom:7%;z-index:3}.zt span{position:absolute;right:0;bottom:0;white-space:nowrap;opacity:0;transition:opacity .4s;background:#fff;color:#0b1a33;font:600 13px/1 var(--display,Inter Tight,sans-serif);padding:9px 12px;border-radius:3px;box-shadow:0 6px 18px rgb(0 0 0/.3)}.zt span.on{opacity:1}'
       # phones: the visual sits under the text, full width
       '@media(max-width:767px){.zh.zb-on{display:block;min-height:0;padding:104px 0 0}'
       '.zb{position:relative;left:auto;right:auto;top:auto;bottom:auto;height:min(96vw,460px);margin-top:34px;'
       '-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 22%);mask-image:linear-gradient(180deg,transparent 0,#000 22%)}'
       '.zb-diag .dg2{clip-path:polygon(22% 0,100% 0,100% 100%,0 100%)}.zb-split,.zb-slats,.zb-versus{padding-left:0}'
       '.ztl{left:5%;right:5%}.ztl span{font-size:11px}.wdt{font-size:28vw}.tyw{font-size:21vw;right:4%}.pb{display:none}.vs{left:50%}'
       '.dp{left:10%;width:78%}.fc{width:40%}.zt span{font-size:11px;padding:7px 9px}}'
       '@media(prefers-reduced-motion:reduce){.zb *{animation:none!important}.zb .wd:first-child,.zb .zm:first-child,.zb .zct:first-child,.zb .dp:first-child{opacity:1;transform:none}}'
       '</style>')

JS = ('<script id="zs-zb-js">(function(){document.querySelectorAll(".zb-time").forEach(function(z){var v=z.querySelector("video"),tl=z.querySelector(".ztl");'
      'if(!v||!tl)return;var st=tl.dataset.steps.split(",").map(Number),sp=tl.querySelectorAll("span"),b=tl.querySelector(".ztlb");'
      'function f(){var vv=z.querySelector("video");if(vv&&vv.duration){var p=vv.currentTime/vv.duration;b.style.setProperty("--p",p.toFixed(3));'
      'sp.forEach(function(s,i){s.classList.toggle("on",p>=st[i]&&(i==st.length-1||p<st[i+1]))})}requestAnimationFrame(f)}f()});'
      'var sp=document.querySelectorAll(".zb-spot video");if(sp.length==2){setInterval(function(){if(Math.abs(sp[0].currentTime-sp[1].currentTime)>.15)sp[1].currentTime=sp[0].currentTime},1000)}'
      'document.querySelectorAll(".zt").forEach(function(t){var z=t.closest(".zb"),sp=t.querySelectorAll("span"),n=sp.length;'
      'function g(){var v=z.querySelector("video");if(!v){sp.forEach(function(s){s.classList.remove("on")});return}if(v.duration){var p=v.currentTime/v.duration,i=Math.max(0,Math.min(n-1,Math.floor((p*8-.25)/2.5)));'
      'sp.forEach(function(s,k){s.classList.toggle("on",k==i)})}requestAnimationFrame(g)}sp[0].classList.add("on");g()});'
      '})()</script>')


VIDFAM = {'bleed', 'lens', 'hex', 'diag', 'plan', 'split', 'air', 'spot'}
import hero_hd
TAGS = {pg: [t.replace('Clean room', 'Clean Room') for _, _, t in hero_hd.spec(pg)[1]] for pg in FAM if pg != 'maintenance' and hero_hd.spec(pg)}


def build(page):
    p = f'{page}/index.html'; s0 = s = open(p, encoding='utf-8').read()
    fam = FAM[page]
    v, P = media(page, s)
    if page in OVR:  # aria-label follows the banner photos
        tags = [t for _, _, t in OVR[page][1]]
        v = re.sub(r'aria-label="[^"]*"', 'aria-label="Real Medico photos, slow camera moves: ' + '; '.join(tags).replace('"', '') + '"', v, count=1)
    i = s.find('<section class="zh'); j = s.find('</section>', i)
    h = s[i:j]
    # strip the old wall / framed clip / previous zb
    h = re.sub(r'<div class="zh-wall".*?(?=<div class="wrap")', '', h, flags=re.S)
    h = re.sub(r' ?<div class="zh-tilt".*?</figure></div>', '', h, flags=re.S)
    h = re.sub(r' ?<div class="zb zb-.*$', '', h, flags=re.S)
    h = h.replace('<section class="zh"', '<section class="zh zb-on"', 1)
    # the wrap's closing tag is the last </div> of h
    k = h.rstrip().rfind('</div>')
    inner = build_inner(fam, v, P, page)
    if fam in VIDFAM and page in TAGS:
        inner += '<b class="zt">' + ''.join(f'<span>{t}</span>' for t in TAGS[page]) + '</b>'
    h = h[:k + 6] + f' <div class="zb zb-{fam}" aria-hidden="true" {C}>{inner}</div> '
    s = s[:i] + h + s[j:]
    s = re.sub(r'<style id="zs-zhfix">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<style id="zs-zb">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="zs-zb-js">.*?</script>', '', s, flags=re.S)
    css = CSS.replace('</style>', (blinds_kf(fam) if fam in ('blinds', 'hblinds') else '') + '</style>')
    s = s.replace('</head>', css + '</head>', 1).replace('</body>', JS + '</body>', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); print(page, fam, len(P), 'photos', flush=True)


if __name__ == '__main__':
    for pg in sys.argv[1:] or FAM:
        build(pg)
