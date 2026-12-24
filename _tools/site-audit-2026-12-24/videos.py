"""Clips play on every phone. Idempotent. Run after any script that rewrites these pages.
Construction: light phone file, loads only when you reach it. All clips: MP4 first (hardware decoded on iPhones), restart when scrolled back."""
import re,glob
JS='''(function(){var S=matchMedia("(max-width:767px)").matches;function fb(x){if(x.dataset.fb)return;x.dataset.fb=1;var i=new Image();i.alt=x.getAttribute("aria-label")||"";i.className=x.className;i.width=x.width||720;i.height=x.height||480;i.decoding="async";if(x.poster){i.style.backgroundImage="url("+x.poster+")";i.style.backgroundSize="cover";i.style.backgroundPosition="center"}i.src=S&&x.dataset.animSm||x.dataset.anim;x.pause();x.replaceWith(i)}document.querySelectorAll("video[data-anim]").forEach(function(x){var seen=false,t=0;x.muted=true;var s=x.querySelectorAll("source");s.length&&s[s.length-1].addEventListener("error",function(){fb(x)});function go(){if(!seen||!x.isConnected||x.dataset.fb||!x.paused)return;var p=x.play();p&&p.catch(function(r){if(r&&r.name==="NotAllowedError"&&seen)fb(x)})}new IntersectionObserver(function(e,o){if(!e[e.length-1].isIntersecting)return;o.disconnect();if(x.preload!=="auto"){x.preload="auto";x.load()}},{rootMargin:"600px"}).observe(x);x.addEventListener("canplay",go);document.addEventListener("visibilitychange",go);new IntersectionObserver(function(e){seen=e[e.length-1].isIntersecting;clearTimeout(t);if(!seen){x.pause();return}go();t=setTimeout(function(){if(!seen||!x.isConnected)return;if(x.networkState===3||(x.paused&&x.readyState>=2))fb(x)},4000)},{threshold:.1}).observe(x)})})()'''
for f in glob.glob('**/index.html',recursive=True):
    if f[0]=='_': continue
    s=o=open(f).read()
    if 'id="zs-clipfb-js"' not in s: continue
    s=re.sub(r'(<script id="zs-clipfb-js">).*?(</script>)',lambda m:m[1]+JS+m[2],s,flags=re.S)
    def v(m):
        x=m[0]; src=re.findall(r'<source [^>]*>',x); webm=[a for a in src if 'webm' in a]; mp4=[a for a in src if 'mp4' in a and '-sm.' not in a]
        for a in src: x=x.replace(a,'',1)
        h=re.search(r'/construction/(con-\w+)-hd\.mp4',m[0]); sm=''
        if h:
            sm=f'<source src="/construction/{h[1]}-sm.mp4" type="video/mp4" media="(max-width: 767px)">'
            x=x.replace(' autoplay','').replace('preload="auto"','preload="none"')
            if 'data-anim-sm' not in x: x=x.replace('<video ',f'<video data-anim-sm="/construction/{h[1]}-sm.anim.webp" ',1)
        i=x.index('>')+1
        return x[:i]+sm+''.join(mp4+webm)+x[i:]
    s=re.sub(r'<video data-anim.*?</video>',v,s,flags=re.S)
    if s!=o: open(f,'w').write(s); print(f)
# Every clip on the site: MP4 before WebM (iPhones decode it in hardware), and the still picture sits behind it so it is never a grey box.
for f in glob.glob('**/index.html',recursive=True):
    if f[0]=='_' or f.startswith('marketing'): continue
    s=o=open(f,encoding='utf-8',newline='').read()
    def v(m):
        x=m[0]; src=re.findall(r'<source [^>]*>',x)
        if src and any('mp4' in a for a in src):
            i=x.index(src[0]); y=x
            for a in src: y=y.replace(a,'',1)
            x=y[:i]+''.join([a for a in src if 'mp4' in a]+[a for a in src if 'mp4' not in a])+y[i:]
        tag=x[:x.index('>')+1]; p=re.search(r'poster="([^"]+)"',tag)
        if p and 'data-bgp' not in tag:
            bg=f'background:url({p[1]}) center/cover no-repeat'
            t=re.sub(r'style="',f'data-bgp style="{bg};',tag,count=1) if ' style="' in tag else tag[:-1]+f' data-bgp style="{bg}">'
            x=t+x[len(tag):]
        return x
    s=re.sub(r'<video\b.*?</video>',v,s,flags=re.S)
    if s!=o: open(f,'w',encoding='utf-8',newline='').write(s); print('mp4 first / still behind:',f)
