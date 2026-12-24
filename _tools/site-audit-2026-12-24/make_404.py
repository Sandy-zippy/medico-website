#!/usr/bin/env python3
"""Builds /404.html (shown by GitHub Pages for any wrong address) from the privacy page's header and footer. Safe to rerun."""
import re,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
s=open('privacy-policy/index.html',encoding='utf-8',newline='').read()
T='Page not found | The Medico Group'; D='That page is not here. See our projects, our services, or contact The Medico Group.'
s=re.sub(r'<title>.*?</title>','<title>%s</title>'%T,s,1,re.S)
s=re.sub(r'<link rel="canonical"[^>]*>','',s); s=re.sub(r'<meta property="og:url"[^>]*>','',s); s=re.sub(r'<meta name="robots"[^>]*>','',s)
s=re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*','\\g<1>'+D,s)
s=re.sub(r'(<meta property="og:title" content=")[^"]*','\\g<1>'+T,s)
s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
s=s.replace('</title>','</title><meta name="robots" content="noindex">',1)
css='''<style>.nf{position:relative;isolation:isolate;display:grid;align-items:end;min-height:100svh;background:#020a16;color:#fff;overflow:hidden}
.nf picture,.nf img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}
.nf::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(rgb(2 10 22/.35),rgb(2 10 22/.55) 45%,rgb(2 10 22/.94))}
.nf .wrap{padding-block:180px clamp(48px,8vh,96px)}
.nf h1{color:#fff;font-size:clamp(2.6rem,6.4vw,5.4rem);line-height:1;letter-spacing:-.04em;max-width:14ch;text-wrap:balance}
.nf p{margin-top:18px;color:rgb(255 255 255/.86);font-size:1.125rem;line-height:1.5;max-width:44ch}
.nf ul{list-style:none;margin:32px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:12px}
.nf li a{display:inline-flex;align-items:center;min-height:48px;padding:0 24px;border-radius:999px;border:1px solid rgb(255 255 255/.45);color:#fff;font-weight:600;text-decoration:none;transition:background-color .2s}
.nf li a:hover{background:rgb(255 255 255/.14)}.nf li:first-child a{background:#1f6fbf;border-color:#1f6fbf}.nf li:first-child a:hover{background:#185a9d}</style>'''
pic='/img/2026/11/goshen/goshen-port-moody-04053-'
main='''<main id="main"><section class="nf" data-dark aria-labelledby="nf-h"><picture><source type="image/avif" srcset="%s" sizes="(max-width: 767px) 130vh, 100vw"><img src="%s1440.jpg" alt="Goshen Pharmacy &amp; Medical Clinic: front desk and sign" style="object-position:35.5%% 50%%"></picture><div class="wrap"><h1 id="nf-h">We can’t find that page.</h1><p>The address may be mistyped, or the page may have moved. Try one of these instead.</p><ul><li><a href="/">Go to Home</a></li><li><a href="/portfolio/">Our Projects</a></li><li><a href="/services/">Our Services</a></li><li><a href="/contact-us/">Contact Us</a></li></ul></div></section></main>'''
w=[x for x in (480,960,1440,2048,2560) if os.path.exists('.%s%d.avif'%(pic,x))]
main=main%(', '.join('%s%d.avif %dw'%(pic,x,x) for x in w),pic)
s=re.sub(r'<main\b.*?</main>',lambda m:css+main,s,1,re.S)
open('404.html','w',encoding='utf-8',newline='').write(s); print(len(s),w)
