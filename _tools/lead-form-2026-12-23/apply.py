"""Website form goes live (Sandy, 23 Dec 2026): every form sends to the leads sheet through /lead-form.js, then opens
/form-submitted/. Also: hidden spam-trap field, visitor's first name on the thank-you page, thank-you page out of Google.
Idempotent."""
import glob, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NOTE = 'Preview site: this form is in test mode and sends nothing.'
TRAP = '<input name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">'
TEST = re.compile(r'if\((\w)\.dataset\.preview==="1"\)\{(\w)\.textContent="Test mode: the form works, nothing was sent\.";return\}location\.href="/form-submitted/"')
n = 0
for p in sorted(glob.glob('**/index.html', recursive=True)):
    s0 = s = open(p, encoding='utf-8').read()
    if 'data-cf-form' in s or 'data-lead' in s:
        s = s.replace(' data-preview="1"', '').replace(NOTE, '')
        s = TEST.sub(r'window.medicoLead(\1,\2)', s)
        s = re.sub(r'(<form class="(?:lead|cf-form)"[^>]*>)(?!<input name="website")', lambda m: m[1] + TRAP, s)
        if '/lead-form.js' not in s:
            s = s.replace('</head>', '<script src="/lead-form.js" defer></script></head>', 1)
    if p == 'form-submitted/index.html':
        if 'name="robots"' not in s:
            s = s.replace('</title>', '</title><meta name="robots" content="noindex">', 1)
        if 'zs-thanks' not in s:
            s = s.replace('</body>', '''<script id="zs-thanks">(()=>{const f=()=>{const el=document.querySelector('#ty-h1 .ty-l > span');if(!el)return;try{const n=(JSON.parse(sessionStorage.getItem('medico_thanks')||'{}').first||'').trim();if(/^[\\p{L}'’-]{2,14}$/u.test(n))el.textContent='Thank you, '+n[0].toUpperCase()+n.slice(1)+'.'}catch(e){}};f();document.addEventListener('astro:page-load',f)})()</script></body>''', 1)
        if 'zs-ty-clip' not in s:  # tails of y and p were cut off in the headline
            s = s.replace('</head>', '<style id="zs-ty-clip">html body .ty-h1 .ty-l{padding-bottom:.2em;margin-bottom:-.14em}</style></head>', 1)
    if s != s0:
        open(p, 'w', encoding='utf-8').write(s); n += 1
s = open('sitemap.xml', encoding='utf-8').read()
s = re.sub(r'<url><loc>https://themedicogroup\.com/form-submitted/</loc></url>\n?', '', s)
open('sitemap.xml', 'w', encoding='utf-8').write(s)
left = [p for p in glob.glob('**/index.html', recursive=True) if re.search(r'data-preview="1"|test mode|Test mode', open(p, encoding='utf-8').read())]
print(n, 'pages updated; still in test mode:', left)
