# Sitemap = every live page, no redirects; clean-room breadcrumb target; canonical; typo. Idempotent: python3 seo_fixes.py
import re,glob,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
def sub(f,a,b):
    s=open(f).read()
    if a in s: open(f,'w').write(s.replace(a,b)); print('fixed',f)
sub('pharmacy-clean-rooms/guides/index.html','https://sandy-zippy.github.io/pharmacy-clean-rooms/','https://themedicogroup.com/pharmacy-clean-rooms/')
f='pharmacy-clean-rooms/index.html'; s=open(f).read()
if 'id="projects"' not in s:
    i=s.index('con-six-c" href="/pharmacy-clean-rooms/projects/'); j=s.rfind('<figure',0,i); k=s.rfind('<div',0,i)
    a=max(j,k); t=s[a:]; s=s[:a]+re.sub(r'^<(figure|div)',r'<\1 id="projects" style="scroll-margin-top:110px"',t,count=1); open(f,'w').write(s); print('fixed',f)
sub('portfolio-2/metrotown-optometry/index.html','a luminated sign','an illuminated sign')
base='https://themedicogroup.com/'; live=[]
for p in glob.glob('**/index.html',recursive=True):
    if p.startswith(('_','node_')): continue
    s=open(p).read()
    if re.search(r'http-equiv="?refresh',s,re.I) or re.search(r'name="robots" content="[^"]*noindex',s): continue
    live.append(base+p[:-len('index.html')])
x=open('sitemap.xml').read(); have=re.findall(r'<url>.*?</url>',x,re.S); loc=lambda u:re.search('<loc>([^<]+)',u)[1]
keep=[u for u in have if loc(u) in live]; seen={loc(u) for u in keep}
new=[f'<url><loc>{l}</loc></url>' for l in sorted(live) if l not in seen]
y=x[:x.index('<url>')]+'\n'.join(keep+new)+'\n</urlset>\n'
if len(new) or len(keep)!=len(have): open('sitemap.xml','w').write(y); print('sitemap: added',len(new),'removed',len(have)-len(keep))
