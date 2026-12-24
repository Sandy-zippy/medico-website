import sys; sys.path.insert(0,sys.argv[1])
from wk import *
S=sys.argv[1]; base=sys.argv[2]; pages=sys.argv[3:]
d=start(6)
for p in pages:
    d.get(base+p); time.sleep(2)
    n=d.execute_script("return document.querySelectorAll('video').length")
    for i in range(n):
        d.execute_script("window.__v=window.__v||[...document.querySelectorAll('video')];const x=__v[arguments[0]];window.scrollTo({top:0,behavior:'instant'});x.scrollIntoView({block:'center',behavior:'instant'})",i)
        L=[]
        for t in (1,2,3,3):
            time.sleep(t); L.append(d.execute_script("const x=__v[arguments[0]];return [x.isConnected,x.paused,+x.currentTime.toFixed(2),x.readyState,x.networkState,(x.currentSrc||'').split('/').pop(),x.error&&x.error.message,Math.round(x.getBoundingClientRect().width)]",i))
        print(p,i,L[0],L[-1],flush=True); d.save_screenshot(f'{S}/v{p.strip("/").replace("/","_")}-{i}.png')
    print(d.execute_script('return window.__e'))
d.quit()
