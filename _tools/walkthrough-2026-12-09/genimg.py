"""Wire the generated lab images (gen-lab-images-2026-12-09) into the Labs pages. Idempotent."""
import re, glob, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = '/medico-website/img/2026/12/coastal-care-lab/'
G = B + 'gen/'

def pic_src(n):
    return {'avif': ', '.join(f'{G}{n}-{w}.avif {w}w' for w in (480, 960, 1440)),
            'jpg': f'{G}{n}-1440.jpg'}

# 1. Compounding Lab hero blinds
f = os.path.join(R, 'pharmacy-clean-rooms/projects/coastal-care-compounding-lab/index.html')
s = open(f).read()
i = s.find('class="zb zb-blinds"'); j = s.find('</section>', i)
blk = s[i:j].replace(B + 'site-02-1440.jpg', G + 'lab-hero-1440.jpg')
# the blinds cycle shows only the finished-lab images (no site-mess photos)
KS = {'0': 'lab-pod', '1': 'guides-banner', '2': 'lab-hero', '3': 'lab-pod'}
def lay(m):
    return re.sub(r'src="[^"]*"', 'src="%s%s-1440.jpg"' % (G, KS[m.group(1)]), m.group(0))
blk = re.sub(r'<div class="bll" style="--k:(\d)">.*?</div>', lay, blk, flags=re.S)
s = s[:i] + blk + s[j:]
open(f, 'w').write(s)

# 2. Guides banner: one wide image instead of the fan
f = os.path.join(R, 'pharmacy-clean-rooms/guides/index.html')
s = open(f).read()
m = re.search(r'<div class="zb zb-fan".*?</div></div>', s, re.S)
if m:
    p = pic_src('guides-banner')
    one = ('<div class="zb zb-one" aria-hidden="true"><picture><source type="image/avif" srcset="%s" sizes="66vw">'
           '<img src="%s" alt="" loading="eager" decoding="async" width="1440" height="810"></picture></div>') % (p['avif'], p['jpg'])
    s = s[:m.start()] + one + s[m.end():]
css = '<style id="zs-genimg">.zb-one picture,.zb-one img{display:block;width:100%;height:100%;object-fit:cover}</style>'
if 'zs-genimg' not in s:
    s = s.replace('</head>', css + '</head>', 1)
open(f, 'w').write(s)

# 3. Form photo on every Labs page: the Pharmacy shot becomes the lab anteroom
p = pic_src('lab-ante')
n = 0
for f in glob.glob(os.path.join(R, 'pharmacy-clean-rooms/**/index.html'), recursive=True):
    s = open(f).read()
    def fix(m):
        fig = m.group(0)
        fig = re.sub(r'(<source type="image/avif" srcset=")[^"]*Coastal_care_pharmacy_06-1[^"]*"', r'\g<1>' + p['avif'] + '"', fig)
        fig = re.sub(r'(<source type="image/webp" srcset=")[^"]*Coastal_care_pharmacy_06-1[^"]*"', '', fig)
        fig = re.sub(r'src="[^"]*Coastal_care_pharmacy_06-1[^"]*"', 'src="%s"' % p['jpg'], fig)
        fig = fig.replace('width="1440" height="960"', 'width="1440" height="810"')
        return fig
    t = re.sub(r'<figure class="cf-shot[^"]*" data-k="Pharmacy".*?</figure>', fix, s, flags=re.S)
    if t != s:
        open(f, 'w').write(t); n += 1
print('form photo swapped on', n, 'pages')
