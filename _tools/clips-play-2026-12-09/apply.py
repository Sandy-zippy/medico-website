"""Make section clips play on every phone (9 Dec 2026).

iPhones in Low Power Mode refuse to autoplay <video>, and some browsers cannot
play WebM, so the page sat on posters. Each clip gets an animated-WebP twin
(<name>.anim.webp beside it); if the video has not started 3 s after it comes
into view, the twin replaces it. Animated images play in Low Power Mode.
Idempotent: run after the page apply scripts.
"""
import re
PAGES = ['construction/index.html', 'design/index.html', 'pharmacy-clean-rooms/index.html']
JS = ('<script id="zs-clipfb-js">(function(){'
      'function fb(x){if(x.dataset.fb)return;x.dataset.fb=1;var i=new Image();i.src=x.dataset.anim;i.alt=x.getAttribute("aria-label")||"";'
      'i.className=x.className;i.width=x.width||720;i.height=x.height||480;i.decoding="async";x.pause();x.replaceWith(i)}'
      'document.querySelectorAll("video[data-anim]").forEach(function(x){'
      'new IntersectionObserver(function(e,o){if(!e[0].isIntersecting)return;o.disconnect();var e=x.querySelectorAll("source");e.length&&e[e.length-1].addEventListener("error",function(){fb(x)});var p=x.play();p&&p.catch(function(){fb(x)});'
      'setTimeout(function(){if(x.isConnected&&(x.paused||x.networkState===3||(x.readyState<2&&x.networkState!==2)))fb(x)},3000)},{rootMargin:"100px"}).observe(x)})})()</script>')
for p in PAGES:
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<script id="zs-clipfb-js">.*?</script>', '', s, flags=re.S)
    def tag(m):
        t = m.group(0)
        if 'data-anim=' in t: return t
        src = re.search(r'poster="([^"]+)\.webp"', t).group(1)
        return t.replace('<video ', f'<video data-anim="{src}.anim.webp" ', 1)
    s = re.sub(r'<video [^>]*>', tag, s)
    s = s.replace('</body>', JS + '</body>', 1)
    open(p, 'w', encoding='utf-8').write(s)
    print(p, s.count('data-anim='))
