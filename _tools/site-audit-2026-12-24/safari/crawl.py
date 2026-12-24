import sys,json,io; sys.path.insert(0,sys.argv[1])
from wk import *
k,n=int(sys.argv[2]),int(sys.argv[3]); S=sys.argv[1]
pages=open(S+'/pages.txt').read().split()[k::n]
SHOT=set(open(S+'/shot.txt').read().split()); d=None; out=open(f'{S}/wk-{k}.jsonl','a')
done={json.loads(l)['p'] for l in open(f'{S}/wk-{k}.jsonl')}
JS='''const v=[...document.querySelectorAll('video')].filter(x=>{const r=x.getBoundingClientRect();return r.width>40&&r.height>40&&r.top<innerHeight*.75&&r.bottom>innerHeight*.25&&getComputedStyle(x).visibility!='hidden'});
const im=[...document.images].filter(x=>{const r=x.getBoundingClientRect();return r.width>30&&r.top<innerHeight&&r.bottom>0&&x.complete&&!x.naturalWidth}).map(x=>x.currentSrc||x.src);
return {y:scrollY,H:document.documentElement.scrollHeight,sw:document.documentElement.scrollWidth-innerWidth,im,v:v.map(x=>[(x.currentSrc||x.src||'').split('/').pop(),x.paused,x.currentTime,x.readyState,x.error&&x.error.code])}'''
for p in pages:
    if p in done: continue
    t0=time.time()
    try:
        if d is None: d=start(k); d.set_page_load_timeout(40)
        d.get('http://localhost:8124'+p); time.sleep(1.2)
        r={'p':p,'im':[], 'v':{}, 'sw':0,'n':0}; slug=p.strip('/').replace('/','_') or 'home'
        y=0
        while r['n']<45:
            d.execute_script('window.scrollTo({top:arguments[0],behavior:"instant"})',y); time.sleep(.35)
            s=d.execute_script(JS)
            if p in SHOT or y==0: d.save_screenshot(f'{S}/ws/{slug}-{r["n"]:02d}.png')
            r['sw']=max(r['sw'],s['sw']); r['im']+=[i for i in s['im'] if i not in r['im']]
            for a in s['v']:
                b=r['v'].setdefault(a[0],[a[1],a[2],a[3],a[4],0]); b[4]+=1
                if a[2]!=b[1]: b[1]=a[2]; b.append('moved') if 'moved' not in b else 0
                b[0],b[2],b[3]=a[1],a[3],a[4]
            r['n']+=1
            if s['y']+820>=s['H']-2: break
            y+=700
        r['H']=s['H']; r['e']=d.execute_script('return window.__e'); r['t']=round(time.time()-t0,1)
    except Exception as ex:
        r={'p':p,'X':repr(ex)[:200]}
        try: d.quit()
        except Exception: pass
        d=None
    out.write(json.dumps(r)+'\n'); out.flush()
if d: d.quit()
