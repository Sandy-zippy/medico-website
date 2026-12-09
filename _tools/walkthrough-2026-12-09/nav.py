"""Sandy 9 Dec 8:26 PM IST header rulings, applied to every built page. Idempotent.
- Labs & Clean Rooms: the dropdown repeated the hub as "Pharmacy Clean Rooms" (same page). Removed.
- "More Services" (Marketing, Maintenance, All Services) repeated Construction/Design: replaced by
  top-level Maintenance and Marketing links.
- Contact Us is the only header button; Check My Unit stays as the in-page call to action.
"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website'
n = 0
for f in ROOT.rglob('*.html'):
    if '_tools' in f.parts or 'node_modules' in f.parts: continue
    s = o = f.read_text(errors='ignore')
    if 'nav-links' not in s: continue
    # desktop dropdown: duplicate hub link
    s = re.sub(r'<li[^>]*><a href="' + B + r'/pharmacy-clean-rooms/"[^>]*>Pharmacy Clean Rooms</a></li>', '', s)
    # desktop More Services -> two plain items
    s = re.sub(r'<li class="has-sub"([^>]*)> <a href="' + B + r'/services/"([^>]*)>More Services</a> <ul class="sub glass"[^>]*>.*?</ul> </li>',
               lambda m: f'<li class{m.group(1)}> <a href="{B}/maintenance/"{m.group(2)}>Maintenance</a>  </li><li class{m.group(1)}> <a href="{B}/marketing/"{m.group(2)}>Marketing</a>  </li>', s, flags=re.S)
    # header CTA: Contact Us only (keep nav-btn class for scripts)
    s = re.sub(r'<a class="nav-phone" href="' + B + r'/contact-us/"([^>]*)>Contact Us</a> <a class="btn btn-primary nav-btn" href="[^"]*"([^>]*)>Check My Unit</a>',
               lambda m: f'<a class="btn btn-primary nav-btn" href="{B}/contact-us/"{m.group(2)}>Contact Us</a>', s)
    # phone sheet
    s = re.sub(r'<a href="' + B + r'/pharmacy-clean-rooms/"[^>]*>Pharmacy Clean Rooms</a>(?=<a href="' + B + r'/pharmacy-clean-rooms/projects)', '', s)
    s = re.sub(r'<li[^>]*><a class="sh-top" href="' + B + r'/services/"[^>]*>More Services</a><span class="sh-sub"[^>]*>.*?</span></li>',
               f'<li><a class="sh-top" href="{B}/maintenance/">Maintenance</a></li><li><a class="sh-top" href="{B}/marketing/">Marketing</a></li>', s, flags=re.S)
    s = re.sub(r'(<div class="sh-cta"[^>]*><a class="btn btn-primary" href=")[^"]*("[^>]*>)Check My Unit</a> <a class="sheet-phone"[^>]*>Contact Us</a>(</div>)',
               lambda m: f'{m.group(1)}{B}/contact-us/{m.group(2)}Contact Us</a>{m.group(3)}', s)
    # breadcrumbs: one name for the hub
    s = re.sub(r'(<a href="' + B + r'/pharmacy-clean-rooms/"[^>]*>)Pharmacy Clean Rooms(</a>\s*<span aria-hidden)', r'\1Labs &amp; Clean Rooms\2', s)
    # Contact Us is a different action from the in-page Check My Unit: keep it visible always
    s = re.sub(r'<style id="zs-nav-contact">.*?</style>', '', s)
    s = s.replace('</head>', '<style id="zs-nav-contact">html body .nav-cta a.nav-btn{opacity:1!important;visibility:visible!important;pointer-events:auto!important;transform:none!important}</style></head>', 1)
    if s != o:
        f.write_text(s); n += 1
print('nav updated on', n, 'pages')
