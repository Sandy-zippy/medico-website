"""Round 2 of Dal's 19 Dec homepage changes (Sandy 20 Dec 10:42Z).
1. Remove the whole reviews part of the proof section (heading, All Testimonials link, quote stage). Clients logo band stays.
2. Every Coastal Care pharmacy photo on the homepage -> Optima banner (iCollab-Healthcare-01): tunnel card, rooms slide, contact-form Pharmacy shot.
3. Smile Plus -> new Real-ESRGAN x4 files (new names = no stale cache)."""
import re,sys
p='index.html'; h=open(p).read()
def fail(m): sys.exit('FAIL: '+m)
# 1 reviews
a=h.find('<div class="pf-head"'); b=h.find('<div class="pf-clients"')
if a<0 or b<0 or b<a: fail('proof markers')
h=h[:a]+h[b:]
h=h.replace('data-proof aria-labelledby="q-h"','data-proof aria-labelledby="cl-h"')
if 'What clinic owners say' in h or 'class="pf-stage"' in h: fail('reviews left')
# 2 coastal -> optima
CC='/img/2021/09/Coastal_care_pharmacy_06-1'; OP='/img/2025/06/iCollab-Healthcare-01'
n=h.count(CC)
h=h.replace(CC,OP)
h=h.replace('<b data-astro-cid-j7pv25f6>Coastal Care Pharmacy</b><span data-astro-cid-j7pv25f6>Surrey, BC</span>','<b data-astro-cid-j7pv25f6>Optima Pharmacy</b><span data-astro-cid-j7pv25f6>Surrey, BC, 1,450 sq ft</span>')
h=h.replace('href="/portfolio-2/coastal-care-pharmacy/"','href="/portfolio-2/optima-pharmacy-surrey-bc/"')
h=h.replace('alt="Coastal Care Pharmacy, finished interior"','alt="Optima Pharmacy, finished interior"')
W=lambda j,w:f'<span class="rm-w" data-astro-cid-rf3yeipv><span style="--j:{j}" data-astro-cid-rf3yeipv>{w}</span></span>'
old=W(0,'Coastal')+W(1,'Care')+W(2,'Pharmacy')
if old not in h: fail('rooms words')
h=h.replace(old,W(0,'Optima')+W(1,'Pharmacy'))
for bad in ['Coastal_care_pharmacy_06-1','Coastal Care Pharmacy</b>','coastal-care-pharmacy/"','>Coastal</span>']:
    if bad in h: fail('left: '+bad)
# 3 smile plus v2
S1='/img/2026/12/smile-plus/smile-plus-dentistry-surrey-'; S2='/img/2026/12/smile-plus/smile-plus-v2-'
k=h.count(S1)
if k<5: fail('smile count %d'%k)
h=h.replace(S1+'1800.avif 1800w',S1+'1800.avif 1800w, '+S1+'2400.avif 2400w')
h=h.replace(S1,S2)
open(p,'w').write(h); print('ok coastal refs',n,'smile refs',k)
# follow-up: no empty gap where the reviews were
h=open(p).read(); h=h.replace('.pf-clients[data-astro-cid-aadlzisc]{margin-top:var(--s-9)}','.pf-clients[data-astro-cid-aadlzisc]{margin-top:0}'); open(p,'w').write(h)
