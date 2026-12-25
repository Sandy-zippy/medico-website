"""25 Dec proofread of every page: grammar, spelling, punctuation, small words in titles, Canadian spelling, full search descriptions.
rules.txt = "old => new" wording fixes, metas.txt = "page | search description".
python3 proofread.py           fix every page (safe to run again)
python3 proofread.py --check   exit 1 and list anything that slipped back"""
import re,glob,os,sys,html,json
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE,'../..'))
CHECK='--check' in sys.argv; SHOW='--show' in sys.argv; DRY=CHECK or SHOW
RULES=[]
for l in open(os.path.join(HERE,'rules.txt')):
    l=l.rstrip('\n')
    if ' =>' not in l: continue
    a,b=l.split(' =>',1); b=b[1:] if b.startswith(' ') else b
    p=re.escape(a).replace('\\ ',' ')
    p=p.replace('’',"(?:’|'|&#39;|&rsquo;)").replace('&','&(?:amp;)?').replace(' ',r'(?:\s|&nbsp;)+')
    if a[0].isalnum(): p=r'(?<![\w-])'+p
    if a[-1].isalnum(): p=p+r'(?![\w])'
    RULES.append((re.compile(p),b,a))
METAS=dict(l.rstrip('\n').split(' | ',1) for l in open(os.path.join(HERE,'metas.txt')) if ' | ' in l)
TOK=re.compile(r'<!--.*?-->|<(script|style|textarea)\b.*?</\1\s*>|<!?/?[a-zA-Z][^>]*>|[^<]+|<',re.S)
ATTR=re.compile(r'(\s(?:alt|placeholder|aria-label|title|content|data-alt|data-cap|data-title|data-label)=")([^"]*)(")')
SM='To The A An In Of For And Or At By On From With'.split()
SW=re.compile(r"(?<=[\w’'&%)] )("+'|'.join(SM)+r")(?= (?!\|)\S)")
def small(t):
    def r(m):
        w=m[1]; rest=t[m.end():].lstrip(); prev=t[:m.start()].split()[-1]
        if w=='The' and re.match(r'(Medico|Motion|Jim|College)\b',rest): return w
        if w=='A' and (prev in('Level','Levels','Vitamin','Type','Part') or not re.match(r'[A-Za-z]',rest)): return w
        if w=='In' and prev in('Check','Sign','Built','Drop','Walk'): return w
        return w.lower()
    return words(SW.sub(r,t),[],True)
def curly(t):
    t=re.sub(r"(?:&#39;|&rsquo;)","’",t)
    t=re.sub(r"(?<=[A-Za-z])'(?=[A-Za-z])","’",t); t=re.sub(r"(?<=s)'(?=\s)","’",t)
    t=re.sub(r'(?:&quot;|")(?=[A-Za-z0-9])(?<![0-9]")','“',t); t=re.sub(r'(?<=[A-Za-z.,!?%])(?:&quot;|")','”',t)
    if '“' in t or re.search(r'"-?\d',t):   # last straight marks beside a digit or bracket: open or close by what is still open
        o=0;r=''
        for ch in t:
            if ch=='"': ch='”' if o else '“'
            o=1 if ch=='“' else 0 if ch=='”' else o; r+=ch
        t=r
    return t
COL=re.compile(r'\b([Tt]he) college(?=[\s,.;:’\'&]|$)')
def words(t,log,esc=False):
    n=COL.sub(r'\1 College',t)
    if n!=t: log.append('the college'); t=n
    for p,b,a in RULES:
        def r(m):
            log.append(a); x=b
            return x.replace('&','&amp;') if esc and '&' in x else x
        t=p.sub(r,t)
    return t
bad=0; pages=0; seen={}
for f in sorted(glob.glob('**/*.html',recursive=True)):
    if f.startswith(('_','landing')): continue
    x=open(f,encoding='utf8').read()
    if 'http-equiv="refresh"' in x: continue
    log=[]; out=[]; stack=None; q=0
    slug=f[:-11] if f.endswith('/index.html') else ''
    for m in TOK.finditer(x):
        t=m[0]
        if t.startswith('<!--') or re.match(r'<(style|textarea)\b',t): out.append(t); continue
        if t.startswith('<script'):
            if 'ld+json' in t[:80]: t=words(t,log)
            out.append(t); continue
        if t.startswith('<') and len(t)>1:
            if re.match(r'<blockquote|<(p|div|q|span)[^>]*class="[^"]*(quote|tq|review)',t): q=1
            mm=re.match(r'<(/?)([a-zA-Z0-9]+)',t)
            if mm and mm[2]=='title': stack='title' if not mm[1] else None
            def at(mm):
                v=words(mm[2],log,True); s=v
                if re.search(r'(og|twitter):title',t) or ' alt=' in mm[1]: s=small(v)
                if s!=v: log.append('small: '+v)
                return mm[1]+s+mm[3]
            t=ATTR.sub(at,t); out.append(t); continue
        n=words(t,log,True); s=small(n)
        if s!=n: log.append('small: '+' '.join(n.split())[:110])
        c=curly(s)
        if c!=s: log.append('quotes: '+' '.join(s.split())[:80])
        out.append(c)
    y=''.join(out)
    if slug in METAS:
        d=html.escape(METAS[slug],quote=True)
        old=re.search(r'<meta[^>]*name="description"[^>]*content="([^"]*)"',y)
        if old:
            o=old[1]
            if o!=d: log.append('meta')
            y=re.sub(r'(<meta[^>]*(?:name|property)="(?:og:|twitter:)?description"[^>]*content=")[^"]*(")',lambda k:k[1]+d+k[2],y)
            jo=json.dumps(html.unescape(o),ensure_ascii=False)
            y=y.replace('"description":'+jo,'"description":'+json.dumps(METAS[slug],ensure_ascii=False))
        else: print('no description tag',f)
    if y!=x:
        pages+=1; bad+=len(log)
        if DRY:
            for l in log: seen.setdefault(l,[]).append(f[:-11])
        else: open(f,'w',encoding='utf8').write(y)
for f in('llms.txt','llms-full.txt'):
    x=open(f,encoding='utf8').read(); log=[]; y=words(x,log)
    if y!=x:
        pages+=1; bad+=len(log)
        if DRY: [seen.setdefault(l,[]).append(f+' '*11) for l in log]
        else: open(f,'w',encoding='utf8').write(y)
if DRY:
    for l,fs in sorted(seen.items()): print(len(fs),l,'|',fs[0] if len(fs)<3 else '')
    if SHOW:
        hit=set(seen); print('--- unused rules'); [print(a) for p,b,a in RULES if a not in hit]
print(bad,'fixes on',pages,'pages')
sys.exit(1 if CHECK and pages else 0)
