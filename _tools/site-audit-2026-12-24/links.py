import re,glob,os,html,urllib.parse as U,collections
bad=collections.defaultdict(set)
def ok(u,page):
    u=html.unescape(u.strip())
    if not u or re.match(r'(mailto|tel|data|javascript|blob|sms|about):',u) : return True
    if u.startswith('#'): return True
    p=U.urlparse(U.urljoin('https://themedicogroup.com/'+page.replace('index.html',''),u))
    if p.netloc!='themedicogroup.com': return True
    f=U.unquote(p.path).lstrip('/')
    if f=='' : return True
    if os.path.isdir(f): 
        t=f.rstrip('/')+'/index.html'
        if not os.path.exists(t): return False
        if p.fragment and p.fragment not in ids(t): return False
        if not u.split('#')[0].split('?')[0].endswith('/'): slash[u].add(page)
        return True
    return os.path.isfile(f)
C={}
def ids(t):
    if t not in C: C[t]=set(re.findall(r'\sid="?([^"\s>]+)',open(t).read()))
    return C[t]
slash=collections.defaultdict(set); n=0; ext=collections.Counter()
for f in glob.glob('**/*.html',recursive=True):
    if f.startswith(('_tools','node_')): continue
    s=open(f).read()
    L=re.findall(r'\s(?:href|src|poster|data-src|data-bgp|content)="([^"]+)"',s)
    L=[x for x in L if not (' ' in x and not x.startswith('/'))]
    for m in re.findall(r'\s(?:srcset|imagesrcset|data-srcset)="([^"]+)"',s): L+= [x.strip().split(' ')[0] for x in re.split(r',\s+',m)]
    L+=re.findall(r'url\(["\']?([^"\')]+)',s)
    for u in L:
        if u.startswith('http') and 'themedicogroup.com' not in u: ext[u]+=1; continue
        if not re.match(r'(https://themedicogroup|/|#|\.)',u): continue
        n+=1
        if u.startswith('#') and len(u)>1 and U.unquote(u[1:]) not in ids(f) and 'href="'+u in s: bad[u].add(f)
        elif not ok(u,f): bad[u].add(f)
print(n,'checked');
for u,p in bad.items(): print('BAD',u,len(p),sorted(p)[:3])
print('noslash',[(u,len(p)) for u,p in slash.items()][:10])
open('/tmp/claude-0/-home-user/3a7213c3-071d-5ac0-8f3c-575c56e0a446/scratchpad/ext.txt','w').write('\n'.join(f'{c} {u}' for u,c in ext.most_common()))
print(len(ext)); print('\n'.join(f'{c} {u[:130]}' for u,c in ext.most_common(45)))
