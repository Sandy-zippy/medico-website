// Whole-site check: node audit.js <base> <width> <shard> <shards> <outdir>
// Loads every page, scrolls to the end, reports: errors, failed files, broken pictures, videos that never play,
// sideways scroll, text left invisible, dead #links. Saves a tall screenshot of each page.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,base,W,k,K,out]=process.argv,w=+W,root=path.join(__dirname,'../..');
const pages=[];(function f(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name[0]=='.'||e.name[0]=='_'||e.name=='node_modules')continue;const p=path.join(d,e.name);if(e.isDirectory())f(p);else if(e.name.endsWith('.html')){const s=fs.readFileSync(p,'utf8');if(!/http-equiv="?refresh/i.test(s))pages.push('/'+path.relative(root,p).replace(/index\.html$/,''))}}})(root);
pages.sort();const q=pages.filter((_,i)=>i%K==k);
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const res=[];
for(const p of q){const c=await b.newContext({viewport:{width:w,height:w<800?844:900},isMobile:w<800,hasTouch:w<800,deviceScaleFactor:1});const g=await c.newPage();const bad=[];
g.on('pageerror',e=>bad.push('JS '+e.message.slice(0,140)));g.on('response',r=>{if(r.status()>=400)bad.push(r.status()+' '+r.url())});g.on('requestfailed',r=>{const e=r.failure().errorText;if(!/ABORTED/.test(e)&&r.url().startsWith(base))bad.push(e+' '+r.url())});
try{await g.goto(base+p,{waitUntil:'load',timeout:30000});
const H=await g.evaluate(()=>document.documentElement.scrollHeight);const step=Math.max(500,H/45);for(let y=0;y<H;y+=step){await g.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);await g.waitForTimeout(110)}await g.waitForTimeout(700);
const r=await g.evaluate(async()=>{const o=[];const vis=e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return r.width>2&&r.height>2&&c.display!='none'&&c.visibility!='hidden'};
const de=document.documentElement;if(de.scrollWidth>innerWidth+1||document.body.scrollWidth>innerWidth+1&&getComputedStyle(document.body).overflowX=='visible')o.push('SIDEWAYS '+de.scrollWidth);
for(const i of document.images)if(vis(i)&&i.complete&&!i.naturalWidth&&(i.currentSrc||i.src))o.push('BROKEN IMG '+(i.currentSrc||i.src));
for(const a of document.querySelectorAll('a[href^="#"]')){const h=a.getAttribute('href').slice(1);if(h&&!document.getElementById(decodeURIComponent(h)))o.push('DEAD #'+h)}
for(const v of document.querySelectorAll('video')){if(!v.autoplay&&!v.dataset.anim)continue;if(!vis(v))continue;v.scrollIntoView({block:'center',behavior:'instant'});const t=v.currentTime;await new Promise(r=>setTimeout(r,1500));if(v.isConnected&&v.currentTime==t)o.push('VIDEO STILL '+(v.currentSrc||'none').split('/').pop()+' rs'+v.readyState)}
if(!document.querySelector('h1'))o.push('NO H1');
const seen=new Set;for(const e of document.querySelectorAll('main h2,main h3,main p,main li')){const t=e.textContent.trim();if(!t||!vis(e)||e.closest('[aria-hidden=true],details:not([open])'))continue;if(e.children.length&&!/[^\s]/.test([...e.childNodes].filter(n=>n.nodeType==3).map(n=>n.data).join('')))continue;e.scrollIntoView({block:'center',behavior:'instant'});await new Promise(r=>requestAnimationFrame(r));let op=1;for(let x=e;x&&x!=document.body;x=x.parentElement)op*=+getComputedStyle(x).opacity;if(op<.15){await new Promise(r=>setTimeout(r,500));op=1;for(let x=e;x&&x!=document.body;x=x.parentElement)op*=+getComputedStyle(x).opacity;if(op<.15&&!seen.has(e.className)){seen.add(e.className);o.push('INVISIBLE '+(e.closest('section')||e).className.slice(0,30)+': '+t.slice(0,50))}}
const f=parseFloat(getComputedStyle(e).fontSize);if(f<11&&!seen.has('f'+e.className)){seen.add('f'+e.className);o.push('TINY '+f+' '+t.slice(0,40))}
const R=e.getBoundingClientRect();if(innerWidth<800&&(R.right>innerWidth+3||R.left<-3)&&!seen.has('c'+e.className)){let s=e.parentElement,sc=0;for(;s&&s!=document.body;s=s.parentElement){const ox=getComputedStyle(s).overflowX;if((ox=='auto'||ox=='scroll')||s.matches('.tix,.rooms,.walk,.wall,.tunnel,[data-ph]')){sc=1;break}}if(!sc&&e.scrollWidth){seen.add('c'+e.className);o.push('CUT '+(e.closest('section')||e).className.slice(0,30)+': '+t.slice(0,50))}}}
return o});bad.push(...r);
await g.evaluate(()=>scrollTo({top:0,behavior:'instant'}));await g.waitForTimeout(150);
}catch(e){bad.push('LOAD '+e.message.slice(0,120))}
res.push([p,[...new Set(bad)]]);fs.writeFileSync(`${out}/${w}-${k}.json`,JSON.stringify(res));await c.close()}
await b.close()})()
