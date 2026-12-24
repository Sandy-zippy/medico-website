import glob,re,html,os,json,collections
fs=[f for f in glob.glob('**/*.html',recursive=True) if not f.startswith(('_tools','node_'))]
T=collections.defaultdict(list);D=collections.defaultdict(list); red=[]
sm=open('sitemap.xml').read() if os.path.exists('sitemap.xml') else ''
sms=''.join(open(x).read() for x in glob.glob('sitemap*.xml')); locs=set(re.findall(r'<loc>([^<]+)',sms))
words=collections.Counter(); wp=collections.defaultdict(set); live=[]
def P(k,f,x=''): print(k,f,x)
for f in fs:
    s=open(f).read()
    url='https://themedicogroup.com/'+f.replace('index.html','')
    m=re.search(r'http-equiv="?refresh"?[^>]*url=([^">]+)',s,re.I)
    if m:
        red.append(f); t=m[1].split('#')[0].replace('https://themedicogroup.com','').strip('/')
        if not (os.path.exists((t+'/' if t else '')+'index.html') or os.path.exists(t)): P('REDIRECT BAD',f,m[1])
        if url in locs: P('REDIR IN SITEMAP',f)
        continue
    live.append(f)
    t=re.search(r'<title>(.*?)</title>',s,re.S); t=html.unescape(t[1]) if t else ''; T[t].append(f)
    d=re.search(r'<meta name="description" content="([^"]*)',s); d=html.unescape(d[1]) if d else ''; D[d].append(f)
    c=re.search(r'rel="canonical" href="([^"]+)',s)
    ni='noindex' in s[:6000]
    if not c: P('NO CANON',f)
    elif c[1]!=url: P('CANON',f,c[1])
    if not ni and url not in locs and '404' not in f: P('NOT IN SITEMAP',f)
    if ni and url in locs: P('NOINDEX IN SITEMAP',f)
    og=re.search(r'property="og:image" content="([^"]+)',s)
    if not og: P('NO OG IMG',f)
    if len(re.findall(r'<h1',s))!=1: P('H1s',f,len(re.findall('<h1',s)))
    ids=re.findall(r'<[^>]+\sid="([^"]+)"',re.sub(r'<script.*?</script>','',s,flags=re.S)); dup=[i for i,n in collections.Counter(ids).items() if n>1]
    if dup: P('DUP ID',f,dup[:5])
    for j in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>',s,re.S):
        try: json.loads(j)
        except Exception as e: P('BAD LD',f,e)
    for i in re.findall(r'<img[^>]*>',s):
        if 'alt=' not in i and ' alt' not in i: P('NO ALT',f,i[:100])
    b=re.sub(r'<(script|style|svg|noscript|template).*?</\1>',' ',s[s.find('<body'):],flags=re.S)
    tx=html.unescape(re.sub(r'<[^>]+>','\n',b))
    for w in ('undefined','NaN','lorem','TODO','[object','{{','&amp;amp','â€','Ã',' ,',' .\n','..\n','—','  the the ',' a a ',' to to '):
        for m in re.finditer(re.escape(w),tx):
            if w in(' .\n','..\n') and tx[max(0,m.start()-1)] in '.': continue
            P('TEXT '+repr(w),f,repr(tx[max(0,m.start()-30):m.end()+30])); break
    for m in re.finditer(r'\b(\w+)[ ]+\1\b',tx,re.I):
        if m[1].lower() not in('that','had') and not m[1].isdigit(): P('DOUBLE',f,repr(tx[max(0,m.start()-20):m.end()+20]))
    for w in re.findall(r"[A-Za-z][a-z']{3,}",tx): words[w]+=1; wp[w].add(f)
for t,p in T.items():
    if len(p)>1: P('SAME TITLE',t,p[:4])
for t,p in D.items():
    if len(p)>1: P('SAME DESC',t[:60],p[:4])
for l in locs:
    p=l.replace('https://themedicogroup.com/','')
    if not os.path.exists((p+'index.html') if (p=='' or p.endswith('/')) else p): P('SITEMAP DEAD',l)
print(len(live),'live',len(red),'redirects',len(locs),'in sitemap')
open('/tmp/words.txt','w').write('\n'.join(words)); json.dump({w:[words[w],sorted(wp[w])[:2]] for w in words},open('/tmp/words.json','w'))
