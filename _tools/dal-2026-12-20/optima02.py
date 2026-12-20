"""Sandy 20 Dec 11:37Z: the Optima banner = the aisle shot with racks left and right = iCollab-Healthcare-02.
Swap 01 -> 02 in every spot that used to show Coastal Care (tunnel, tix Pharmacy, rooms, contact form). Wall tile untouched."""
import re,sys
p='index.html';h=open(p).read()
secs=['<section class="tunnel','<section class="tix','<section class="rooms','<section class="cf']
n=0
for s in secs:
    a=h.find(s); b=h.find('</section>',a)
    if a<0: sys.exit('no '+s)
    part=h[a:b]; c=part.count('iCollab-Healthcare-01-')
    if c==0: sys.exit('no 01 in '+s)
    n+=c; h=h[:a]+part.replace('iCollab-Healthcare-01-','iCollab-Healthcare-02-')+h[b:]
# background tint for those pictures
h=h.replace('background:rgb(216,224,220);"><source type="image/avif" srcset="/img/2025/06/iCollab-Healthcare-02','background:rgb(175,177,174);"><source type="image/avif" srcset="/img/2025/06/iCollab-Healthcare-02')
open(p,'w').write(h);print('swapped',n,'left 01:',h.count('iCollab-Healthcare-01-480'))
