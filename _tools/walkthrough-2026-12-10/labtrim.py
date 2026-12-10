"""Sandy 10 Dec note: Compounding Lab page drops 'Three things to know before you build'
and 'Questions about this lab' (plus the FAQPage schema that mirrored it). Idempotent."""
import re
P='pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html'
h=open(P).read(); n0=len(h)
for cls in ('lx-lessons','lx-faq'):
    m=re.search(r'\s*<section class="%s"[\s\S]*?</section>'%cls,h)
    if m: h=h[:m.start()]+h[m.end():]
h=re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"FAQPage"[\s\S]*?</script>','',h)
open(P,'w').write(h); print('removed',n0-len(h),'chars')
