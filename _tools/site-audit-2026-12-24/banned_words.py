import json,re,glob
from bs4 import BeautifulSoup as B
C=json.load(open('/mnt/project-files/claude-setup/checks-system/landing-page-build/gates/clients/medico.json'))
R=next(v for k,v in C.items() if isinstance(v,list) and any(isinstance(x,dict) and x.get('id')=='category-capitals' for x in v))
for f in sorted(glob.glob('**/index.html',recursive=True)):
    if f.startswith('_'): continue
    d=B(open(f).read(),'html.parser')
    for t in d(['script','style','noscript']): t.decompose()
    x=re.sub(r'\s+',' ',d.body.get_text(' ')) if d.body else ''
    for r in R:
        for m in list(re.finditer(r['re'],x))[:4]:
            print(f,'|',r['id'],'|',x[max(0,m.start()-40):m.end()+25])
