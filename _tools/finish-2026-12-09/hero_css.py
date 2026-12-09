"""Banner polish on every page with the framed-clip banner (.zh), Sandy 9 Dec 6:06 PM IST ("shitty banner"):
- the frame sits flat and straight (no 3D tilt, which skewed the clip and its tag and softened it); a slow float only;
- the photo wall is calmer and kept off the text (dimmer, starts right of the copy, darker fade);
- less empty space under the banner. Idempotent; run after every script that writes the banner."""
import glob, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CSS = ('<style id="zs-zhfix">'
       '.zh{padding-bottom:clamp(40px,6vh,72px)!important}'
       '.zh-wall{inset:0 0 0 38%!important;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 40%)!important;mask-image:linear-gradient(90deg,transparent 0,#000 40%)!important}'
       '.zh-lede{text-wrap:pretty}.zh-plane{opacity:.38!important;filter:saturate(.85)}'
       '.zh:before{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;background:linear-gradient(90deg,#040d1c 0,#040d1cee 34%,#040d1c66 62%,#040d1c99 100%)}'
       '.zh-tilt{perspective:none!important;width:min(100%,calc(64vh*.8),460px)!important}'
       '.zh-media{transform:none!important;animation:zh-in2 1s cubic-bezier(.2,.8,.2,1) .1s both,zh-float2 8s ease-in-out 1.2s infinite alternate!important;'
       'padding:8px!important;border-radius:22px!important;background:#fff!important;box-shadow:0 30px 70px rgb(0 0 0/.5),0 0 0 1px rgb(255 255 255/.18)!important}'
       '.zh .zh-media>*{border-radius:15px!important}'
       '@keyframes zh-in2{from{opacity:0;transform:translateY(28px)}}@keyframes zh-float2{to{transform:translateY(-8px)}}'
       '@media (max-width:767px){.zh-wall{inset:auto 0 0 0!important;top:40%!important;-webkit-mask-image:linear-gradient(transparent,#000 30%)!important;mask-image:linear-gradient(transparent,#000 30%)!important}'
       '.zh:before{background:linear-gradient(180deg,#040d1c 0,#040d1cee 45%,#040d1c88 100%)}.zh-tilt{width:min(100%,calc(46svh*.8),340px)!important}}'
       '@media (prefers-reduced-motion:reduce){.zh-media{animation:none!important}}'
       '</style>')
n = 0
for p in glob.glob('**/index.html', recursive=True):
    if p.startswith(('_', 'marketing')): continue
    s = open(p, encoding='utf-8').read()
    if '<section class="zh"' not in s: continue
    t = re.sub(r'<style id="zs-zhfix">.*?</style>', '', s, flags=re.S).replace('</head>', CSS + '</head>', 1)
    if t != s: open(p, 'w', encoding='utf-8').write(t); n += 1
print(n, 'pages')
