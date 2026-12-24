const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,W,H,k,K,out]=process.argv,w=+W,h=+H,root='/home/user/medico-website';
const pages=[];(function f(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.name[0]=='.'||e.name[0]=='_')continue;const p=path.join(d,e.name);if(e.isDirectory())f(p);else if(e.name=='index.html'&&!/http-equiv="?refresh/i.test(fs.readFileSync(p,'utf8')))pages.push('/'+path.relative(root,p).replace(/index\.html$/,''))}})(root);
pages.sort();(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const res=[];const T=w<1000;
const c=await b.newContext({viewport:{width:w,height:h},isMobile:T,hasTouch:T,deviceScaleFactor:1});
for(const p of pages.filter((_,i)=>i%K==k)){const g=await c.newPage();const bad=[];g.on('pageerror',e=>bad.push('JS '+e.message.slice(0,100)));
try{await g.goto('http://localhost:8123'+p,{waitUntil:'load',timeout:30000});const Hh=await g.evaluate(()=>document.documentElement.scrollHeight);
const st=Math.max(h*.8,Hh/40);for(let y=0;y<Hh;y+=st){await g.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);await g.waitForTimeout(140);
const r=await g.evaluate(()=>{const o=[],V=[];const op=e=>{let v=1;for(let x=e;x&&x!=document.body;x=x.parentElement){const c=getComputedStyle(x);if(c.visibility=='hidden'||c.display=='none')return 0;v*=+c.opacity}return v};
const sec=e=>((e.closest('section,footer,header')||e).className+'').replace(/ (tone|in|live|js)\S*/g,'').slice(0,24);
if(document.documentElement.scrollWidth>innerWidth+1)o.push('SIDEWAYS '+document.documentElement.scrollWidth);
const tw=document.createTreeWalker(document.body,4);let n;while(n=tw.nextNode()){const t=n.data.trim();if(t.length<3)continue;const e=n.parentElement;if(e.closest('script,style,noscript,[aria-hidden=true],svg,.sr-only,select,textarea'))continue;const R=document.createRange();R.selectNodeContents(n);const q=R.getBoundingClientRect();if(q.width<4||q.height<4||q.bottom<90||q.top>innerHeight)continue;
const cx=Math.min(innerWidth-2,Math.max(1,q.left+Math.min(q.width/2,30))),cy=q.top+q.height/2;if(op(e)<.5)continue;
const cs=getComputedStyle(e);if((cs.clip!='auto'||q.width<5))continue;
// clipped by own box
let b=e;for(let i=0;i<3&&b;i++,b=b.parentElement){const s=getComputedStyle(b);if(s.overflow!='visible'&&s.overflow!='clip visible'&&s.display!='inline'){const B=b.getBoundingClientRect();if(B.height>4&&(q.right>B.right+3||q.bottom>B.bottom+4)&&s.overflowX!='auto'&&s.overflowX!='scroll'&&!/transform/.test(s.willChange)){o.push('CLIPPED '+sec(e)+': '+t.slice(0,45))}break}}
V.push([q,e,t])}
for(let i=0;i<V.length;i++)for(let j=i+1;j<V.length;j++){const [a,x,s]=V[i],[c,y,t]=V[j];if(x.contains(y)||y.contains(x))continue;const ox=Math.min(a.right,c.right)-Math.max(a.left,c.left),oy=Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top);if(ox>6&&oy>Math.min(a.height,c.height)*.35){const px=Math.max(a.left,c.left)+ox/2,py=Math.max(a.top,c.top)+oy/2;const h1=document.elementsFromPoint(px,py);if(px<0||px>innerWidth||py<0||py>innerHeight)continue;const ia=h1.indexOf(x),ic=h1.indexOf(y);if(ia<0||ic<0)continue;
let cov=0;for(const m of h1.slice(0,Math.max(ia,ic))){if(m==x||m==y)continue;const bg=getComputedStyle(m);if(/^rgb\(/.test(bg.backgroundColor)&&!m.contains(ia>ic?x:y)||m.tagName=='IMG')cov=1}
if(!cov&&!x.closest('header')&&!y.closest('header'))o.push('OVERLAP '+sec(x)+': '+s.slice(0,28)+' <> '+t.slice(0,28))}}
for(const i of document.images){const q=i.getBoundingClientRect();if(q.width<40||!i.naturalWidth||q.bottom<0||q.top>innerHeight||op(i)<.5)continue;const f=getComputedStyle(i).objectFit;const ra=q.width/q.height/(i.naturalWidth/i.naturalHeight);if(f=='fill'&&(ra>1.06||ra<.94)&&getComputedStyle(i).transform=='none')o.push('STRETCHED '+ra.toFixed(2)+' '+i.currentSrc.split('/').pop());}
return o});bad.push(...r)}}catch(e){bad.push('LOAD '+e.message.slice(0,90))}
res.push([p,[...new Set(bad)]]);fs.writeFileSync(`${out}/g${w}-${k}.json`,JSON.stringify(res));await g.close()}
await b.close()})()
