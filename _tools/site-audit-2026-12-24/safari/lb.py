import sys; sys.path.insert(0,sys.argv[1])
from wk import *
from selenium.webdriver.common.by import By
S=sys.argv[1]; d=start(9); i=0
d.get('http://localhost:8124/img/2026/06/AME02879-HDR-480.avif'); time.sleep(1); print(d.execute_script("return [document.images.length,document.images[0]&&document.images[0].naturalWidth]"))
Q="const v=[...document.querySelectorAll('button')].filter(b=>/Previous|Next photo|Close/.test(b.getAttribute('aria-label')||b.innerText));return [v.map(b=>[(b.getAttribute('aria-label')||b.innerText),JSON.stringify(b.getBoundingClientRect().toJSON()).slice(0,70),b.offsetParent!==null]),[...document.querySelectorAll('dialog')].map(x=>x.open+x.className),__e]"
for p in ('/portfolio-2/optima-pharmacy-surrey-bc/',):
    d.get('http://localhost:8124'+p); time.sleep(2); print(p,d.execute_script(Q))
    im=d.execute_script("const x=document.querySelector('.lt-item,.lt button,.arc button,.arc a');x.scrollIntoView({block:'center',behavior:'instant'});return x"); time.sleep(1.2); print(im.tag_name,im.get_attribute('class')); im.click(); time.sleep(1.5); d.save_screenshot(f'{S}/ws/lb-0{i}.png'); i+=1
    print(d.execute_script(Q))
    for n in ('Next photo','Next photo','Previous photo','Close'):
        b=d.execute_script("return [...document.querySelectorAll('button')].filter(b=>(b.getAttribute('aria-label')||b.innerText).includes(arguments[0]))[0]",n)
        try: b.click()
        except Exception as e: print(n,repr(e)[:150])
        time.sleep(1); d.save_screenshot(f'{S}/ws/lb-0{i}.png'); i+=1
    print(d.execute_script('return __e'))
d.quit()
