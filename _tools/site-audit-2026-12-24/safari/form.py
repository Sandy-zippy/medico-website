import sys; sys.path.insert(0,sys.argv[1])
from wk import *
from selenium.webdriver.common.by import By
S=sys.argv[1]; d=start(8); i=0
def shot():
    global i; d.save_screenshot(f'{S}/ws/fn-{i:02d}.png'); i+=1
for p in ('/contact-us/','/dental-clinic/','/marketing/','/equipment/'):
    d.get('http://localhost:8124'+p); time.sleep(2); f=d.find_element(By.CSS_SELECTOR,'main form')
    ex=lambda j,*a:d.execute_script(j,f,*a)
    d.execute_script("sessionStorage.removeItem('snt');const o=window.fetch;window.fetch=function(u,i){if(i&&i.method=='POST')sessionStorage.setItem('snt',String(u).slice(0,40)+' '+i.body);return o.apply(this,arguments)}")
    def click(sel):
        b=ex("return [...arguments[0].querySelectorAll(arguments[1])].filter(x=>x.offsetParent)[0]",sel); d.execute_script("arguments[0].scrollIntoView({block:'center',behavior:'instant'})",b); time.sleep(.5); b.click(); time.sleep(1)
    note=lambda:ex("return [...arguments[0].querySelectorAll('[role=status],[aria-live]')].map(x=>x.textContent.trim()).join('|')")
    def fill(n,v): e=ex("return arguments[0].elements[arguments[1]]",n); e.clear(); e.send_keys(v)
    multi=ex("return !!arguments[0].querySelector('[data-cf-next]')")
    if not multi: click('[type=submit]'); print(p,'empty:',note(),d.execute_script('return scrollY')); shot()
    ex("const l=(arguments[0].querySelector('input[type=radio]')?arguments[0]:document).querySelectorAll('input[type=radio]')[1];(l.labels[0]||l).click()"); time.sleep(.4)
    if multi: click('[data-cf-next]')
    fill('name','Test Person'); fill('email','test@example.com'); fill('phone','123'); click('[data-cf-next]' if multi else '[type=submit]'); print(p,'123:',note(),d.execute_script('return document.activeElement.name')); shot()
    fill('phone','604 555 0199')
    if multi: click('[data-cf-next]')
    fill('comments','Test only'); click('[type=submit]'); time.sleep(2.5); print(p,'->',d.current_url,(d.execute_script("return sessionStorage.getItem('snt')") or '')[:420]); shot()
d.quit()
