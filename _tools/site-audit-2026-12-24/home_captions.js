const {chromium}=require('playwright');(async()=>{const base=process.argv[2];const b=await chromium.launch();
for(const [w,h,m] of [process.argv[4].split(",").map(Number)]){const c=await b.newContext({viewport:{width:w,height:h},isMobile:!!m,hasTouch:!!m});const p=await c.newPage();await p.goto(base,{waitUntil:'load'});await p.waitForTimeout(1200);
const g=async()=>p.evaluate(()=>{const e=document.querySelector('[data-rooms]').getBoundingClientRect();return [e.top+scrollY,e.height]});
let [t,H]=await g();let bad=0,both=0,n=0,seen=new Set();for(let i=0;i<=70;i++){[t,H]=await g();await p.evaluate(y=>scrollTo(0,y),t+(H-h)*i/70);await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{const o=[];document.querySelectorAll('[data-rooms] .rm-slide').forEach((s,i)=>{if(getComputedStyle(s).visibility=='hidden')return;const m=s.querySelector('.rm-meta');if(+getComputedStyle(m).opacity<.3)return;o.push([i,s.classList.contains('up'),m.textContent.trim()])});return o});n++;
r.forEach(x=>{seen.add(x[0]);if(!x[1])bad++});if(r.length>1)both++;
if(w==390&&(i==14||i==13||i==15))await p.screenshot({path:process.argv[3]+i+'.png'})}
console.log(w,'stops',n,'caption without its own name',bad,'two captions',both,'clinics whose caption was seen',seen.size,'of',await p.locator('[data-rooms] .rm-slide').count());await c.close()}
await b.close()})()
