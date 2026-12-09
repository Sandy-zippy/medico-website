"""Projects category banners: the moving photo wall shows only that category's own clinics.

Picks projects whose type is exactly the category (falls back to projects whose FIRST type is the
category, then any listed project), takes their preview photos, and lays them out as 6 looping
columns of small (480 px) images so the wall moves smoothly. Idempotent.
"""
import re, glob, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
NAMES = {'chiro': 'Chiro', 'dental-clinic': 'Dental Clinic', 'med-spa': 'Med Spa', 'medical-clinic': 'Medical Clinic',
         'medical-lab': 'Medical Lab', 'optometry-clinic': 'Optometry Clinic', 'pediatrics': 'Pediatrics',
         'pharmacy': 'Pharmacy', 'physio': 'Physiotherapy', 'veterinary': 'Veterinary'}
ITEM = re.compile(r'<div class="pg-it"[^>]*data-pv="([^"]*)".*?<span class="pg-name"[^>]*><span[^>]*>([^<]*)</span></span> <span class="pg-type"[^>]*>([^<]*)</span>', re.S)
WALL = re.compile(r'(<div class="pfw-plane"[^>]*>)(.*?)(</div>\s*</div>\s*<div class="pfh-scrim")', re.S)
CSS = ('<style id="zs-projwall">.pfw-run{will-change:transform;backface-visibility:hidden;transform:translateZ(0)}'
       '.pfw-ph{backface-visibility:hidden}</style>')


def tile(base, cid):
    a = f'/medico-website{base}-480.avif'
    j = next((f'/medico-website{base}-{w}.jpg' for w in (480, 900, 960, 1440) if os.path.exists(f'.{base}-{w}.jpg')), a)
    return (f'<span class="pfw-ph" {cid}><picture><source type="image/avif" srcset="{a}">'
            f'<img src="{j}" alt="" width="480" height="360" loading="eager" decoding="async"></picture></span>')


def run():
    for f in sorted(glob.glob('portfolio-category/*/index.html')):
        slug = f.split('/')[1]
        if slug not in NAMES:
            continue
        s = open(f).read()
        m = WALL.search(s)
        if not m:
            continue
        name = NAMES[slug]
        its = [(pv, n, [t.strip() for t in html.unescape(ty).split(',')]) for pv, n, ty in ITEM.findall(s)]
        pick = [i for i in its if i[2] == [name]] or [i for i in its if i[2][0] == name] or its
        imgs = []
        for pv, _, _ in pick:
            for p in pv.split('|'):
                b = re.sub(r'-(480|960|1440)\.avif$', '', p)
                if b not in imgs and os.path.exists(f'.{b}-480.avif'):
                    imgs.append(b)
        if not imgs:
            continue
        cid = re.search(r'(data-astro-cid-[a-z0-9]+)', m.group(1)).group(1) + '=""'
        cols = []
        for c in range(6):
            seq = [imgs[(c * 5 + k) % len(imgs)] for k in range(5)]
            if len(imgs) > 5:  # rotate so neighbouring columns differ
                seq = [imgs[(c * 3 + k * 7) % len(imgs)] for k in range(5)]
            body = ''.join(tile(b, cid) for b in seq)
            cols.append(f'<div class="pfw-col" style="--c:{c};--t:{46 + c * 4}s" {cid}><div class="pfw-run" {cid}>{body}{body}</div></div>')
        s = s[:m.start(2)] + ''.join(cols) + s[m.end(2):]
        if 'id="zs-projwall"' not in s:
            s = s.replace('</head>', CSS + '</head>', 1)
        open(f, 'w').write(s)
        print(slug, len(pick), 'projects', len(imgs), 'photos', [p[1] for p in pick][:8])


SWAP_JS = """<script id="zs-wallswap">(()=>{const W=document.querySelector('.pfw-plane');if(!W)return;
const runs=[...W.querySelectorAll('.pfw-run')],orig=runs.map(r=>r.innerHTML),cid=(runs[0].getAttributeNames().find(a=>a.startsWith('data-astro-cid'))||'');
const its=[...document.querySelectorAll('.pg-it[data-types][data-pv]')].map(e=>({t:e.dataset.types.split(' '),pv:e.dataset.pv.split('|')}));
const B='/medico-website',OK=__OK__;
function pick(f){let a=its.filter(i=>i.t.length==1&&i.t[0]==f);if(!a.length)a=its.filter(i=>i.t[0]==f);if(!a.length)a=its.filter(i=>i.t.includes(f));
const im=[];a.forEach(i=>i.pv.forEach(p=>{const b=p.replace(/-(480|960|1440)\\.avif$/,'');if(!im.includes(b)&&OK.includes(b))im.push(b)}));return im}
function tile(b){return `<span class="pfw-ph" ${cid}><picture><source type="image/avif" srcset="${B}${b}-480.avif"><img src="${B}${b}-480.avif" alt="" width="480" height="360" loading="eager" decoding="async"></picture></span>`}
function set(f){W.style.transition='opacity .35s';W.style.opacity='0';setTimeout(()=>{
if(f=='all'){runs.forEach((r,i)=>r.innerHTML=orig[i])}else{const im=pick(f);if(!im.length){W.style.opacity='1';return}
runs.forEach((r,c)=>{const seq=[];for(let k=0;k<5;k++)seq.push(im[(im.length>5?(c*3+k*7):(c*5+k))%im.length]);const h=seq.map(tile).join('');r.innerHTML=h+h})}
W.style.opacity='1'},350)}
document.addEventListener('click',e=>{const b=e.target.closest('button.chip[data-f]');if(b)set(b.dataset.f)});})();</script>"""


def run_all():
    f = 'portfolio/index.html'
    s = open(f).read()
    import re as _re
    s = _re.sub(r'<script id="zs-wallswap">.*?</script>', '', s, flags=_re.S)
    import json
    ok = sorted({re.sub(r'-(480|960|1440)\.avif$', '', p) for pv in re.findall(r'data-pv="([^"]*)"', s) for p in pv.split('|')})
    ok = [b for b in ok if os.path.exists(f'.{b}-480.avif')]
    s = s.replace('</body>', SWAP_JS.replace('__OK__', json.dumps(ok)) + '</body>', 1)
    open(f, 'w').write(s)
    print('portfolio: wall follows the filter chips')


if __name__ == '__main__':
    run()
    run_all()
