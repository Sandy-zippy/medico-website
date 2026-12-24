import sys,json; sys.path.insert(0,sys.argv[1])
from wk import *
S=sys.argv[1]; k,n=int(sys.argv[2]),int(sys.argv[3]); pages=open(S+'/'+sys.argv[4]).read().split()[k::n]
PRE='''document.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(a&&!a.getAttribute('href').startsWith('#'))e.preventDefault()},true);
window.__m=0;new MutationObserver(l=>{__m+=l.length}).observe(document.documentElement,{subtree:true,childList:true,attributes:true,characterData:true});
window.__b=[...document.querySelectorAll('button,summary,[role=button],[role=tab],a[href^="#"],input[type=radio],input[type=checkbox],select')];return __b.length'''
ONE='''const x=__b[arguments[0]],done=arguments[1];if(!x.isConnected)return done(null);const r=x.getBoundingClientRect(),cs=getComputedStyle(x);
const nm=(x.tagName+' '+(x.getAttribute('aria-label')||x.innerText||x.name||'')).trim().replace(/\\s+/g,' ').slice(0,60);
if(x.type=='submit')return done(null);if(!x.offsetParent&&cs.position!='fixed')return done(['hidden',nm]);
x.scrollIntoView({block:'center',behavior:'instant'});setTimeout(()=>{const q=x.getBoundingClientRect();const hit=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);const cov=hit&&!x.contains(hit)&&!hit.contains(x)&&!(x.labels&&[...x.labels].some(l=>l.contains(hit)))?(hit.tagName+'.'+hit.className):'';
const m0=__m,y0=scrollY,o0=document.querySelectorAll('details[open]').length,ch=x.checked;const sl=x.closest('details')&&x.tagName=='SUMMARY'?x.closest('details').open:null;x.click();
setTimeout(()=>done([__m-m0||Math.abs(scrollY-y0)>4||(x.checked!==ch)||(sl!==null&&x.closest('details').open!==sl)?'ok':'DEAD',nm,cov,Math.round(q.width)+'x'+Math.round(q.height)]),260)},120)'''
d=start(10+k); d.set_script_timeout(8); d.set_page_load_timeout(40); out=open(f'{S}/tap-{k}.jsonl','w')
for p in pages:
    try:
        d.get('http://localhost:8124'+p); time.sleep(1.5); c=d.execute_script(PRE); R=[]
        for i in range(c):
            r=d.execute_async_script(ONE,i)
            if r: R.append(r)
        out.write(json.dumps({'p':p,'n':c,'ok':sum(r[0]=='ok' for r in R),'dead':[r for r in R if r[0]=='DEAD'],'cov':[r for r in R if len(r)>2 and r[2]],'small':[r[1:] for r in R if len(r)>3 and int(r[3].split('x')[1])<24 and r[1][:5]!='INPUT'],'e':d.execute_script('return __e')})+'\n')
    except Exception as ex: out.write(json.dumps({'p':p,'X':repr(ex)[:200]})+'\n'); 
    out.flush()
d.quit()
