"""Old WordPress Title Case headings (blog posts, project pages, policy pages) -> sentence case.
Category words keep capitals (gate rule); names, 'Check My Unit' and nav labels are left alone. Skips marketing/."""
import re, glob, collections, html, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
sys.path.insert(0, '_tools/real-pages-2026-12-09'); import labsub as L
L.PROPER |= {'Vancouver', 'Surrey', 'BC', 'British', 'Columbia', 'Victoria', 'Burnaby', 'Richmond', 'Coquitlam', 'Langley', 'Delta',
             'Calgary', 'Edmonton', 'Ontario', 'Medical', 'Dental', 'Optometry', 'Veterinary', 'Pharmacy', 'Physiotherapy',
             'Chiropractic', 'CSA', 'Z8000', 'Canada', 'Canadian', 'Medico', 'Google', 'Africa', 'I', 'Humble'}
L.PROPER.discard('Team'); L.PROPER.discard('Group')
SMALL = {'A', 'An', 'And', 'The', 'To', 'Of', 'In', 'For', 'On', 'With', 'Your', 'Our', 'My', 'Is', 'At', 'By', 'Vs', 'Or', '&'}
POST = [(' us ', ' US '), ('Level A, b and c', 'Level A, B and C'), ('Humble compounding', 'Humble Compounding'),
        ('Coastal care', 'Coastal Care'), ('COVID', 'COVID'), ('Covid-19', 'COVID-19'), ('-Based', '-based')]


def fixword(w):
    # possessives and hyphenated words: keep the capital where the stem is a proper word
    core = re.sub(r'^[^\w]+|[^\w’\'.]+$', '', w)
    stem = re.sub(r'[’\']s$', '', core)
    return stem in L.PROPER or any(p in L.PROPER for p in stem.split('-'))


def sent(t):
    m = re.match(r'^(\d+\.\s+)(.*)$', t)
    if m:  # "3. Create An Engaging Environment": the word after the number starts the sentence
        return m.group(1) + sent(m.group(2))
    out = L.sentence(t)
    ow, nw = t.split(' '), out.split(' ')
    if len(ow) == len(nw):
        nw = [o if fixword(o) and o != n else n for o, n in zip(ow, nw)]
        out = ' '.join(nw)
    for a, b in POST:
        out = out.replace(a, b)
    return out


names = set()
for p in glob.glob('portfolio-2/*/index.html'):
    s = open(p).read(); m = re.search(r'<title>([^<|]+)', s)
    if m: names.add(html.unescape(m.group(1)).split(',')[0].strip())
names |= {'The Medico Group', 'Check My Unit', 'My Health Centre', 'The Motion Lab', 'Team Medico', 'Jim Pattison', 'Goshen Pharmacy'}


def cands(s):
    s = re.sub(r'<(script|style|svg|head)[^>]*>.*?</\1>', '', s, flags=re.S)
    for t in re.findall(r'>([^<>]{6,160})<', s):
        u = html.unescape(t).strip(); ws = u.split()
        if (len(ws) >= 3 and any(w in SMALL for w in ws) and all(w[:1].isupper() or not w[:1].isalpha() for w in ws)
                and not any(n and n in u for n in names)):
            yield t.strip()


def main(dry=False):
    pages = [p for p in glob.glob('**/index.html', recursive=True) if not p.startswith(('_', 'marketing', 'node_modules'))]
    m, n = {}, collections.Counter()
    for p in pages:
        s = open(p, encoding='utf-8').read()
        for t in set(cands(s)):
            v = sent(t)
            if v != t: m[t] = v
    if dry:
        for t, v in sorted(m.items()): print(t, '=>', v)
        return
    for p in pages:
        s = open(p, encoding='utf-8').read(); i = s.find('<body'); body = s[i:]
        parts = re.split(r'(<(?:script|style|svg)[^>]*>.*?</(?:script|style|svg)>)', body, flags=re.S)
        for k in range(0, len(parts), 2):
            parts[k] = re.sub(r'>(\s*)([^<>]{6,160}?)(\s*)<',
                              lambda q: '>' + q.group(1) + m.get(q.group(2), q.group(2)) + q.group(3) + '<', parts[k])
        new = s[:i] + ''.join(parts)
        if new != s:
            open(p, 'w', encoding='utf-8').write(new); n[p] += 1
    print(len(m), 'headings,', len(n), 'pages')


if __name__ == '__main__':
    main('--dry' in sys.argv)
