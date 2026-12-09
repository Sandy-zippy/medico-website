"""Small whole-site fixes (9 Dec): the Projects grid's hover-preview image had no src, which checkers count as a broken
image; give it a 1 px transparent placeholder (ProjectGrid's script swaps the src on hover)."""
import glob, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
GIF = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
for p in glob.glob('**/index.html', recursive=True):
    if p.startswith(('_', 'marketing')): continue
    s = open(p, encoding='utf-8').read()
    n = s.replace('<div class="pg-float" aria-hidden="true" data-astro-cid-2wkm2a2e><img alt="" data-astro-cid-2wkm2a2e>',
                  f'<div class="pg-float" aria-hidden="true" data-astro-cid-2wkm2a2e><img alt="" src="{GIF}" data-astro-cid-2wkm2a2e>')
    if n != s: open(p, 'w', encoding='utf-8').write(n); print(p)
