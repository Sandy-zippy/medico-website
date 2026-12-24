// Every header page at 360/390/820/1440: no sideways scroll, no errors; phone scenes on at phone size and off elsewhere.
// node _tools/phone-2026-12-24/check.js <base url> [widths]
const {chromium}=require('playwright');const [,,base='http://localhost:8123',ws='360,390,820,1440']=process.argv;
const P=['','construction/','design/','pharmacy-clean-rooms/','csa-z8000-standard/','services/','millwork/','marketing/','telehealth-equipment-integration/','portfolio/','about-us/','contact-us/','medical-clinic/','dental-clinic/','optometry-clinic/','pharmacy-clinic/','veterinary-clinic-construction/','testimonials/','blog/'];
(async()=>{const b=await chromium.launch();let bad=0;const jobs=ws.split(',').flatMap(w=>P.map(p=>[+w,p]));
const run=async()=>{for(let j;j=jobs.shift();){const [w,p]=j,c=await b.newContext({viewport:{width:w,height:w<768?700:900},isMobile:w<768,hasTouch:w<1000});const g=await c.newPage(),e=[];
g.on('pageerror',x=>e.push(x.message.slice(0,90)));g.on('response',r=>{if(r.status()>=400&&r.url().startsWith(base))e.push(r.status()+' '+r.url())});
await g.goto(base+'/'+p,{waitUntil:'domcontentloaded'});await g.waitForTimeout(1500);
const r=await g.evaluate(()=>({sw:document.documentElement.scrollWidth,ph:document.documentElement.classList.contains('ph')}));
if(r.sw>w+1)e.push('sideways '+r.sw);if(r.ph!==(p===''&&w<768))e.push('phone scenes '+r.ph);
if(e.length){bad++;console.log('FAIL',w,p||'home',[...new Set(e)].join(' | '))}await c.close()}};
await Promise.all([1,2,3,4,5,6].map(run));await b.close();console.log(bad?bad+' failed':'all clean');process.exit(bad?1:0)})();
