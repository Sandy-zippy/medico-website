# Each sector page gets quotes that fit it (audit 9 Dec: every page showed the same two optometrists).
# Quotes are verbatim: old site testimonials (website/content/testimonials.md) and Google reviews
# confirmed on the Google Maps listing 5 Dec (landing/one-page-2026-12-01/claim-register.md). Re-runnable.
import re, html, os
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
C = 'data-astro-cid-aadlzisc'
Q = {
 'petreman': ('Team Medico completed a full build out of my 2600sf space from dirt floors to beautifully finished Optometry clinic and optical dispensary.',
   'I was very particular in the look, function, and materials that I wanted for my building. The final product met and exceeded my original vision in both aesthetics and function. Medico’s method of communication is excellent and he managed the trades extremely well. I highly recommend Team Medico and their talented, skilled, experienced team for anyone wanting quality work.',
   'Dr. Petreman', 'Origin Optometry'),
 'gupta': ('It was very nice to work with a group of individuals whose background is in the Optometry industry.',
   'The knowledge of equipment, space planning requirements and patient flow was outstanding. Team Medico knew exactly what we needed for our exam lanes, dispensary and how to maximize the use of our equipment. Knowing that our contractor knew the importance of this really made us feel comfortable and really made us trust Medico. We are more than pleased with the outcome of our clinic.',
   'Dr. Gupta, Optometrist', ''),
 'cy': ('Team Medico was easy to work with and very helpful during the entire process.',
   'They genuinely cared about our project and spent time and attention to ensure we had a beautiful, well-made clinic. They went above and beyond to pave as smooth a journey as possible for us.',
   'Dr. CY', ''),
 'sarai': ('I first met Dal for a second opinion on our design layout and he pointed out flaws which I wouldn’t have noticed until the project was done.', '', 'Ravinder Sarai', 'Google review'),
 'yuen': ('The architects were fabulous and handled the permitting without any delays.', '', 'Loretta Yuen', 'Google review'),
}
PAGES = {'index.html': ['petreman', 'yuen', 'sarai'], 'about-us/index.html': ['petreman', 'cy', 'sarai'],
 'medical-clinic/index.html': ['sarai', 'cy'], 'dental-clinic/index.html': ['cy', 'sarai'],
 'optometry-clinic/index.html': ['petreman', 'gupta'], 'pharmacy-clinic/index.html': ['sarai', 'cy'],
 'veterinary-clinic-construction/index.html': ['yuen', 'cy']}

def fig(k):
    head, more, who, sub = Q[k]
    words = ''.join(f'<span {C}>{html.escape(w)} </span>' for w in head.split())
    det = f' <details class="pf-more" {C}><summary {C}>Read the full note</summary><p {C}>{html.escape(more)}</p></details>' if more else ''
    cap = f'<b {C}>{who}</b>' + (f'<span {C}>{sub}</span>' if sub else '')
    return (f'<figure class="pf-q" {C}> <div class="pf-in" {C}> <blockquote {C}> <p class="pf-words" {C}>{words}</p>{det} </blockquote>'
            f' <figcaption {C}>{cap}</figcaption>  </div> </figure>')

for f, keys in PAGES.items():
    s = open(f, encoding='utf8').read()
    m = re.search(r'(<div class="pf-stage" style="--n:)\d+(" ' + C + r'><div class="pf-stick" ' + C + r'>)\s*(<figure class="pf-q".*?</figure>)\s*(<div class="pf-bar" aria-hidden="true" ' + C + r'>).*?(</div> </div></div>)', s, re.S)
    assert m, f
    bar = ''.join(f'<i {C}><b {C}></b></i>' for _ in keys)
    new = f'{m.group(1)}{len(keys)}{m.group(2)}  ' + ' '.join(fig(k) for k in keys) + f' {m.group(4)}{bar}{m.group(5)}'
    s = s[:m.start()] + new + s[m.end():]
    open(f, 'w', encoding='utf8').write(s)
    print(f, keys)

# Testimonials page: add the two Google reviews after Dr. CY
T = 'data-astro-cid-xdu2uauf'
f = 'testimonials/index.html'; s = open(f, encoding='utf8').read()
if 'id="q6"' not in s:
    def sec(i, tone, k):
        head, more, who, sub = Q[k]
        words = ''.join(f'<span class="w" {T}>{html.escape(w)} </span>' for w in head.split())
        return (f' <section id="q{i}" class="tm-q {tone}" aria-label="{who}" {T}> <div class="tm-stick wrap" {T}> <span class="tm-mark" aria-hidden="true" {T}>&ldquo;</span>'
                f' <figure class="tm-fig" {T}> <blockquote {T}> <p class="tm-head" {T}>{words}</p> </blockquote> <figcaption class="tm-who" {T}> <b {T}>{who}</b> <span class="tm-ic" {T}>{sub}</span> </figcaption> </figure> </div> </section>')
    end = s.find('</section>', s.find('id="q5"')) + len('</section>')
    s = s[:end] + sec(6, 'tone-royal', 'sarai') + sec(7, 'tone-grey', 'yuen') + s[end:]
    li = f'<li {T}><a href="#q5" {T}><b {T}>Dr. CY</b></a></li>'
    assert li in s
    s = s.replace(li, li + f'<li {T}><a href="#q6" {T}><b {T}>Ravinder Sarai</b><span class="tm-ic" {T}>Google review</span></a></li><li {T}><a href="#q7" {T}><b {T}>Loretta Yuen</b><span class="tm-ic" {T}>Google review</span></a></li>')
    open(f, 'w', encoding='utf8').write(s); print(f, 'added q6 q7')
