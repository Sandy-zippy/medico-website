# Dal, 23 Dec call: item titles and room labels in Title Case, and no maintenance offer until he confirms it.
# Idempotent: python3 dal_titles.py   |  --check exits 1 if anything old is back.
import re,glob,os,sys,html
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')); CHECK='--check' in sys.argv
SMALL={'and','or','of','the','to','a','an','for','in','on','at','by','with','from','per','vs','sq','ft'}
MAIN=['index.html']+[p+'/index.html' for p in 'medical-clinic dental-clinic optometry-clinic pharmacy-clinic veterinary-clinic-construction telehealth-equipment-integration millwork csa-z8000-standard pharmacy-clean-rooms pharmacy-clean-rooms/projects/coastal-care-compounding-lab'.split()]
def cap(w): return w if w.lower() in SMALL and w.islower() else w[0].upper()+w[1:]
def title(t): W=t.split(' '); return ' '.join([W[0]]+[cap(w) if w else w for w in W[1:]])
def label(m):
    tag,attr,t=m[1],m[2],m[3]; raw=t.strip()
    if len(raw.split())<2 or raw.endswith('years') or raw[0].islower() or raw[-1] in '.?!:': return m[0]
    if tag=='span':
        a,c,b=t.partition(':')
        if c and b.startswith(' ') and len(a.split())<5: new=title(a)+c+b
        elif raw in ('What we check','Google review','Clinic millwork','Telehealth and equipment','What we make'): new=title(t)
        else: return m[0]
    elif tag=='li' and len(raw.split())>5: return m[0]
    else: new=title(t)
    return f'<{tag}{attr}>{new}</{tag}>'
bad=[]
def run(f,fn):
    s=open(f).read(); n=fn(s)
    if n!=s:
        bad.append(f)
        if not CHECK: open(f,'w').write(n); print('fixed',f)
def split(s,fn): # leave scripts, styles and drawings alone
    return ''.join(x if i%2 else fn(x) for i,x in enumerate(re.split(r'(<(?:script|style|svg)\b.*?</(?:script|style|svg)>)',s,flags=re.S)))
def main(x):
    x=x.replace('Ongoing support &amp; maintenance','Ongoing Support').replace('Ongoing support & maintenance','Ongoing Support')
    return re.sub(r'<(h3|h4|b|dt|li|summary|span)((?:\s[^>]*)?)>([^<]{4,60})</\1>',label,x)
ROOMS=re.compile(r'(<b\b[^>]*>)((?:Treatment|Waiting|Exam|Staff) (?:room|area)|Optical display)(</b>)')
for f in MAIN: run(f,lambda s:split(s,main))
for f in glob.glob('portfolio-2/*/index.html'): run(f,lambda s:ROOMS.sub(lambda m:m[1]+title(m[2])+m[3],s))
if CHECK and bad: print('OLD WORDING BACK',bad); sys.exit(1)
