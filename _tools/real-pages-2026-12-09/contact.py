"""Contact Us (Sandy 9 Dec: finish the remaining pages; few words). The layout fix lives in mobile-fixes.css (the old
".ct" contract-band rule turned this page's .ct wrapper into a two-column grid). Here: drop the filler line and use
sentence case on the form heading. Idempotent."""
import os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
p = 'contact-us/index.html'; s0 = s = open(p, encoding='utf-8').read()
s = s.replace('We’re here to assist you every step of the way. Tell us about your unit', 'Tell us about your unit')
s = s.replace('>Tell Us About Your Project<', '>Tell us about your project<')
# Gate (one CTA, CTA on the first screen): a jump link to the form sits under the lede at every width, and the header
# button is hidden on this page (it would sit on screen next to the form's own button). The header button and sticky bar point at the
# form, and SXJS keeps one CTA on screen, as on the sector pages.
import ast
_MOB = ast.parse(open('_tools/mobile-2026-12-07/apply.py', encoding='utf-8').read())
SXJS = next(ast.literal_eval(n.value) for n in _MOB.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SXJS')
if 'id="ct-form"' not in s:
    s = s.replace('<section class="ct-brief"', '<section id="ct-form" class="ct-brief"', 1)
if 'ct-jump' not in s:
    s = s.replace('from design to the first patient.</p>', 'from design to the first patient.</p> <a class="btn btn-primary ct-jump" href="#ct-form" data-astro-cid-ge3fkc6m>Check My Unit</a>', 1)
s = re.sub(r'<style id="zs-ct">.*?</style>', '', s)
s = s.replace('</head>', '<style id="zs-ct">.ct-jump{display:inline-flex;margin-top:22px}.nav-cta .nav-btn{display:none!important}#ct-form{scroll-margin-top:96px}</style></head>', 1)
s = s.replace('href="/medico-website/contact-us/" data-astro-cid-dmqpwcec>Check My Unit', 'href="#ct-form" data-astro-cid-dmqpwcec>Check My Unit')
s = s.replace('href="/medico-website/contact-us/" data-astro-cid-sz7xmlte>Check My Unit', 'href="#ct-form" data-astro-cid-sz7xmlte>Check My Unit')
if SXJS not in s:
    s = s.replace('</body>', SXJS + '</body>', 1)
s = s.replace('<img class="ft-logo" src="/medico-website/brand/the-medico-group.png" alt=""', '<img class="ft-logo" src="/medico-website/brand/the-medico-group.png" alt="" aria-hidden="true"')
s = s.replace('<meta name="zs-gate" content="web">', '')
if 'name="zs-gate"' not in s:
    s = s.replace('</title>', '</title><meta name="zs-gate" content="landing-page-build">', 1)
if s != s0:
    open(p, 'w', encoding='utf-8').write(s); print(p, 'updated')
