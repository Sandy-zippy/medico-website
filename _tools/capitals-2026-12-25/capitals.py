"""Dal (23 Dec) and Sandy (25 Dec): every title, list line, label, button and caption starts each word with a capital.
Only running copy (paragraphs, article text, client quotes, sources, chat mock-ups) stays in sentence case.
python3 capitals.py           fix every page (safe to run again)
python3 capitals.py --check   exit 1 and list anything that slipped back
python3 capitals.py --roles   show which kinds of text are treated as titles and which as running copy"""
import re,glob,os,sys,html,collections
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE,'../..'))
CHECK='--check' in sys.argv; ROLES='--roles' in sys.argv
SMALL=set()  # Sandy, 25 Dec 18:27Z: every word in headings and subheadings starts with a capital, "To", "The" and "And" too
KEEP=set('h qathet sq ft pm am pa mm cm cfm Opto-mization iHealth iCollab e.g. i.e. et al'.split())
VOID=set('img br input source meta link hr wbr area base col embed track param'.split())
INLINE=set('span a b strong em i small sup sub mark u time cite abbr q'.split())
HEAD=set('h1 h2 h3 h4 h5 h6 summary button dt th legend label option title figcaption'.split())
# kinds of text decided by hand: True = title, False = running copy. Everything else is decided by length (see role()).
exec(open(os.path.join(HERE,'roles.py')).read())
TOK=re.compile(r'<!--.*?-->|<(script|style|svg|noscript|textarea)\b.*?</\1\s*>|<!?/?[a-zA-Z][^>]*>|[^<]+|<',re.S)
class El:
    __slots__=('tag','cls','par','own','txt','q')
    def __init__(s,tag,cls,par): s.tag,s.cls,s.par,s.own,s.txt,s.q=tag,cls,par,False,[],False
def parse(h):
    toks=[m.group(0) for m in TOK.finditer(h)]; cur=root=El('root','',None); T=[]
    for i,t in enumerate(toks):
        if t.startswith('<!') or re.match(r'<(script|style|svg|noscript|textarea)\b',t): continue
        m=re.match(r'<(/?)([a-zA-Z][\w-]*)',t)
        if m:
            tag=m[2].lower()
            if m[1]:
                e=cur
                while e and e.tag!=tag: e=e.par
                if e: cur=e.par
            elif tag not in VOID and not t.endswith('/>'):
                c=re.search(r'\bclass="([^"]*)"',t); cur=El(tag,(c[1].split() or [''])[0] if c else '',cur)
        elif t.strip():
            cur.own=True; T.append((i,cur))
    return toks,T
def unit(e):
    # the element whose whole text is one line of copy
    x=e
    while x.par:
        if x.par.cls=='sc-t': return x
        if x.tag in HEAD: return x
        x=x.par
    while e.tag in INLINE and e.par and (e.par.own or (e.cls in WORD)): e=e.par
    return e
def key(e):
    if e.cls: return e.tag+'.'+e.cls
    p=e.par; return f'{e.tag} <{p.tag}.{p.cls}' if p else e.tag
def anc(e):
    while e: yield e; e=e.par
def cap1(w):
    m=re.match(r'^([^A-Za-zÀ-ÿ]*)(.*)$',w,re.S); return m[1]+m[2][:1].upper()+m[2][1:] if m[2] else w
def word(w,first,last):
    core=re.sub(r'^[^\w]+|[^\w.]+$','',w); bare=core.rstrip('.')
    if not core or core in KEEP or bare in KEEP or '@' in w or re.search(r'\w\.(com|org|ca|net|gov)\b',w) or re.match(r'^[-+]?\d|^[vs]\.?\d',core): 
        return re.sub(r'(?<=\d-)[a-z]',lambda m:m[0].upper(),w) if re.match(r'^\d+-[a-z]',core) else w
    if first and last and bare in SMALL: return w
    if bare in SMALL and not first and not last and not (bare in('in','on','by') and w.endswith(',')): return w
    parts=re.split(r'([-/\u2011])',w); return ''.join(p if (p in SMALL and i and i<len(parts)-1) else cap1(p) for i,p in enumerate(parts))
def titlecase(pieces):
    # pieces: raw html text pieces of one line, in order
    full=[]; 
    for pi,p in enumerate(pieces):
        for m in re.finditer(r'(?:&[a-zA-Z#0-9]+;|[^\s&]|&)+',p): full.append((pi,m.start(),m.end(),m[0]))
    out=[list() for _ in pieces]; brk=True; n=len(full)
    for k,(pi,s,e,w) in enumerate(full):
        prev=full[k-1] if k else None
        u=re.sub(r'&(?:rsquo|#39|#x27|apos);','’',w)
        ent=re.match(r'^&(amp|middot|nbsp|ndash|mdash|times|rarr|larr|bull);$',w)
        if ent or (re.fullmatch(r'[mh][).,]*',w) and prev and prev[3][-1:].isdigit()) or w.strip('(,').lower() in('s.','ss.') or (w=='in.' and prev and prev[3][-1:].isdigit()): nw=w
        else:
            nw=re.sub(r'^((?:&[a-z#0-9]+;|[^\w&])*)(.*)$',lambda m:m[1]+word(m[2],brk,k==n-1 or re.search(r'[.?!]$',m[2])),w,flags=re.S)
        out[pi].append((s,e,nw)); brk=bool(re.search(r'[.?!:](?:&[a-z]+;|["”’)])*$',w)) and not w.lower() in('vs.','st.','dr.') or w in('·','|','/','&middot;','–','—')
    res=[]
    for p,o in zip(pieces,out):
        r='';q=0
        for s,e,nw in o: r+=p[q:s]+nw; q=e
        res.append(r+p[q:])
    return res
def files():
    for f in sorted(glob.glob('**/index.html',recursive=True)+glob.glob('*.html')):
        if f.startswith('_') : continue
        h=open(f,encoding='utf-8').read()
        if 'http-equiv="refresh"' in h[:3000]: continue
        yield f,h
def lines(h):
    toks,T=parse(h); G=collections.OrderedDict()
    for i,e in T: u=unit(e); G.setdefault(id(u),(u,[]))[1].append(i)
    return toks,list(G.values())
def frozen(u): return any(x.cls in FROZEN or x.tag in('blockquote','address') or key(x) in FROZEN for x in anc(u))
def lead(toks,i): return i and re.match(r'<(b|strong)\b',toks[i-1]) is not None
def label(toks,i): return i and re.match(r'<a\b[^>]*class="link"|<strong\b(?=[^>]*>[^<]{3,30}:$)',toks[i-1]+(toks[i].rstrip() if toks[i-1].startswith('<strong') else '')) is not None
def main():
    pages=list(files()); st=collections.defaultdict(list); P={}; SIB=collections.defaultdict(list); TXT={}; SUB=collections.defaultdict(list)
    dot=lambda t: re.sub(r'(^\d+|\b(?:Mt|Dr|St|in|s))\. ',r'\1 ',t)
    short=lambda t,n: len(t.split())<=n and not re.search(r'[.?!] \w',dot(t)) and not re.match(r'(Yes|No|Not|Usually)\b[ ,.]',t)
    for f,h in pages:
        toks,L=lines(h); P[f]=(h,toks,L)
        for u,idx in L:
            t=re.sub(r'\s+',' ',html.unescape(''.join(toks[i] for i in idx))).strip(); st[key(u)].append(t); TXT[id(u)]=t
            if u.tag=='li': SIB[id(u.par)].append(t)
            u.q=f
            if key(u)=='span <span.sc-t': SUB[f].append(t)
    def role(u):
        k=key(u)
        # the line under each accordion title is a subheading on every page
        if k=='span <span.sc-t': return True
        if k in('p <header.sc-head','p <div.wrap'): return len(TXT[id(u)].split())<=40
        if u.tag=='dd' and any(x.cls=='dd-dl' for x in anc(u)) or k=='p <div.' and any(x.cls=='eq-list' for x in anc(u)): return True
        if u.tag=='td' and re.search('["“]',TXT[id(u)]): return False
        if u.tag not in HEAD and any(x.cls=='prose' for x in anc(u)): return False
        if k in FORCE and FORCE[k]: return True
        if frozen(u): return False
        if k in FORCE: return False
        if any(x.tag in HEAD for x in anc(u)): return True
        s=set(st[k]); 
        if sum(short(t,11) for t in s)>=.85*len(s): return True
        # a list is all titles or all sentences; any other kind goes line by line
        return all(short(t,18 if u.par.tag=='ol' else 12) for t in SIB[id(u.par)]) if u.tag=='li' else short(TXT[id(u)],6 if u.tag=='dd' else 12)
    if ROLES:
        seen={}
        for f in P:
            for u,idx in P[f][2]: seen.setdefault(key(u),[u,f,0]); seen[key(u)][2]+=1
        for k,(u,f,n) in sorted(seen.items(),key=lambda x:(role(x[1][0]),-x[1][2])):
            ex=sorted((t for t in set(st[k]) if re.search(r'(^|\s)[a-z]{3,}',t)),key=len)
            if ex: print('TITLE' if role(u) else 'copy ',n,k,'|',ex[0][:60],'|',ex[-1][:110],'|',f.replace('/index.html',''))
        return
    bad=collections.OrderedDict()
    for f,(h,toks,L) in P.items():
        ch=False
        for u,idx in L:
            first=False
            if not role(u):
                # a bold label that opens a line of running copy ("Privacy: ...") is a title too
                for i in idx:  # a link or "Label:" inside running copy
                    if label(toks,i) and not frozen(u):
                        t=titlecase([toks[i]])[0]
                        if t!=toks[i]: ch=True; bad.setdefault((key(u),toks[i],t),[]).append(f); toks[i]=t
                b=[i for i in idx if lead(toks,i)] if not frozen(u) else []
                if b and b[0]==idx[0] and len(''.join(toks[i] for i in b[:1]).split())<=9: idx=b[:1]
                elif u.tag in('li','td','dd','p') and not frozen(u) and key(u)!='p.job-s' and re.match(r'\s*[a-z]',toks[idx[0]]) and re.match(r'\s*(\S+)',toks[idx[0]])[1] not in KEEP|{'mm','cm'}:
                    idx=idx[:1]; first=True
                else: continue
            old=[toks[i] for i in idx]; new=[re.sub(r'[a-z]',lambda m:m[0].upper(),old[0],count=1)] if first else titlecase(old)
            if new!=old:
                ch=True; bad.setdefault((key(u),re.sub(r'\s+',' ',''.join(old)).strip(),re.sub(r'\s+',' ',''.join(new)).strip()),[]).append(f)
                for i,t in zip(idx,new): toks[i]=t
        # labels the page shows from its data: table labels on phones, 3D room names, picture captions, form hints
        n=''.join(toks)
        def at(m):
            t=titlecase([m[3]])[0]
            if t!=m[3]: bad.setdefault((m[1],m[3],t),[]).append(f)
            return m[1]+m[2]+t+m[4]
        n2=re.sub(r'\b(data-(?:label|name|cap|ab|alt-cap)=|placeholder=)(")([^"<>]*)(")',at,n)
        n2=re.sub(r'(<meta[^>]*(?:og|twitter):title"[^>]*content=)(")([^"]*)(")',at,n2)
        n2=re.sub(r'(<text\b[^>]*)(>)([^<]+)(</text>)',at,n2)  # words inside drawings
        if n2!=n:
            ch=True; toks=[n2]
        if ch and not CHECK:
            n=''.join(toks); assert re.sub(r'[A-Za-z]','',n)==re.sub(r'[A-Za-z]','',h) and n.lower()==h.lower(),f
            open(f,'w',encoding='utf-8').write(n)
    for f,words in JS.items():
        h=n=open(f,encoding='utf-8').read()
        for w in words:
            t=titlecase([w])[0]
            for q,e in ("''",'""','``','><'):
                def sw(m):
                    if m[0]!=q+t+e: bad.setdefault((f,m[0],t),[]).append(f)
                    return q+t+e
                n=re.sub(re.escape(q+w+e),sw,n,flags=re.I)
        if n!=h and not CHECK: open(f,'w',encoding='utf-8').write(n)
    for (k,o,n),fs in bad.items(): print(f'{len(fs)}\t{k}\t{o}\t{n}')
    print(len(bad),'lines',len({x for v in bad.values() for x in v}),'pages')
    if CHECK and bad: sys.exit(1)
main()
