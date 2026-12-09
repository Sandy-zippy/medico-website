"""Sandy 9 Dec 8:26 PM IST: "I don't want you to pick videos for these internal sections."
Swaps a section's row video (<video data-anim=".../<key>.anim.webp">...</video>) for a sharp real
photo that matches the row's words, with a small caption tag. Idempotent; run LAST (after clips-play).

usage: python3 rowphotos.py            (all pages in CFG)
CFG: page -> list of (video key, image base, widths, (fmt per width), jpg fallback, w, h, alt, tag, object-position)
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = '/medico-website'
L = 'img/2026/12/coastal-care-lab/'
H = 'img/2026/06/'

CFG = {
 'pharmacy-clean-rooms/index.html': [
  ('lab-ster', H + 'AME02901-HDR', [480, 960, 1440], 'avif', H + 'AME02901-HDR-1440.jpg', 1440, 1800,
   'Hazardous compounding room with its hood, Humble Compounding, Langley', 'Hazardous room: Humble Compounding', '50% 62%'),
  ('lab-pod', L + 'site-01', [480, 960, 1440], 'webp', L + 'site-01-1440.jpg', 1440, 1920,
   'Clean Room seen through the viewing window, Coastal Care Compounding Lab, Surrey', 'Clean Room: Coastal Care Compounding Lab', '50% 45%'),
  ('lab-cert', L + 'site-06', [480, 960], 'webp', L + 'site-06-960.jpg', 960, 1109,
   'Compounding hood and lab equipment set up for testing, Coastal Care Compounding Lab, Surrey', 'Hood and lab: Coastal Care Compounding Lab', '55% 62%'),
  ('lab-z8k', H + 'AME02934-HDR', [480, 960, 1440, 2048], 'avif', H + 'AME02934-HDR-1440.jpg', 1440, 958,
   'Clinic room with exam table, sink and wall diagnostics in a combined Pharmacy and clinic, Humble, Langley', 'Clinic room: Humble Pharmacy and clinic', '50% 55%'),
 ],
}

# Accordion clip stacks (.rc-clips > video.rc-v[data-k]): each clip becomes a still photo with the same
# data-k, so the per-row switcher keeps working. key -> (base, widths, fmt, jpg, w, h, alt, tag, pos)
M = 'maintenance/'
RC = {
 'maintenance/index.html': {
  'mnt-phase': (M + 'mnt-phase-two', [720], 'webp', M + 'mnt-phase-two-720.jpg', 720, 1280,
                'Phase two rough-in next door to Origin Optometry, Nanaimo', 'Phase two rough-in: Origin Optometry', '50% 40%'),
  'mnt-rooms': ('img/2021/09/Axis_care_clinic_10', [480, 960, 1440, 2048], 'avif', 'img/2021/09/Axis_care_clinic_10-1440.jpg', 1440, 960,
                'Exam room at Axis Primary Care', 'Exam room: Axis Primary Care', '50% 50%'),
  'mnt-fix': ('img/2022/08/legend-physiotherapy-04', [480, 960, 1440, 2048], 'avif', 'img/2022/08/legend-physiotherapy-04-1440.jpg', 1440, 960,
              'Treatment room at Legend Physiotherapy and Wellness', 'Treatment room: Legend Physiotherapy', '50% 50%'),
  'mnt-reno': ('img/2023/11/Integra-Eyecare-Centre-31', [480, 960, 1440, 2048], 'avif', 'img/2023/11/Integra-Eyecare-Centre-31-1440.jpg', 1440, 960,
               'Exam room millwork at Integra Eyecare Centre', 'Exam room millwork: Integra Eyecare Centre', '50% 50%'),
  'mnt-trades': ('img/2024/04/White-Rock-Optometry-02', [480, 960, 1440, 2048], 'avif', 'img/2024/04/White-Rock-Optometry-02-1440.jpg', 1440, 960,
                 'Reception at White Rock Optometry', 'Reception: White Rock Optometry', '50% 50%'),
 },
}


def rc_still(key, on, base, ws, fmt, jpg, w, h, alt, tag, pos):
    src = ', '.join(f'{B}/{base}-{x}.{fmt} {x}w' for x in ws)
    return (f'<span class="rc-v zs-rp{on}" data-k="{key}"><picture><source type="image/{fmt}" srcset="{src}" sizes="(min-width: 900px) 45vw, 100vw">'
            f'<img src="{B}/{jpg}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async" style="object-position:{pos}"></picture>'
            f'<span class="zs-rp-t" aria-hidden="true">{tag}</span></span>')


def run_rc(cfg=RC):
    for page, rows in cfg.items():
        f = ROOT / page
        s = f.read_text()
        n = 0
        for key, a in rows.items():
            assert all((ROOT / f'{a[0]}-{x}.{a[2]}').exists() for x in a[1]), (page, key)
            assert (ROOT / a[3]).exists(), a[3]
            def rep(m):
                return rc_still(key, ' on' if ' on"' in m.group(1) + '"' or m.group(1).endswith(' on') else '', *a)
            s, k = re.subn(r'<video class="con-vid (rc-v(?: on)?)" data-k="' + re.escape(key) + r'".*?</video>', rep, s, flags=re.S)
            n += k
        s = re.sub(r'<style id="zs-rowphoto">.*?</style>', '', s)
        s = s.replace('</head>', CSS + '</head>', 1)
        f.write_text(s)
        print(page, 'clip stack -> stills:', n)


CSS = ('<style id="zs-rowphoto">.zs-rp{position:relative;margin:0}.zs-rp picture,.zs-rp img{display:block;width:100%;height:auto!important;'
       'aspect-ratio:4/3!important;object-fit:cover!important;border-radius:inherit}.zs-rp .zs-rp-t{position:absolute;left:12px;bottom:12px;font:600 12px/1 var(--display,Inter Tight,sans-serif);'
       'color:#0b1b2e;background:#ffffffeb;padding:7px 11px;border-radius:999px;box-shadow:0 1px 2px #0b3a731f;max-width:calc(100% - 24px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}</style>')


def pic(base, ws, fmt, jpg, w, h, alt, tag, pos):
    src = ', '.join(f'{B}/{base}-{x}.{fmt} {x}w' for x in ws)
    return (f'<span class="zs-rp" style="display:block"><picture><source type="image/{fmt}" srcset="{src}" sizes="(min-width: 900px) 45vw, 100vw">'
            f'<img src="{B}/{jpg}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async" style="object-position:{pos}"></picture>'
            f'<span class="zs-rp-t" aria-hidden="true">{tag}</span></span>')


def run(cfg=CFG):
    for page, rows in cfg.items():
        f = ROOT / page
        s = f.read_text()
        n = 0
        for key, *a in rows:
            for b, ws, fmt, jpg in [(a[0], a[1], a[2], a[3])]:
                assert all((ROOT / f'{b}-{x}.{fmt}').exists() for x in ws), (page, key, b)
                assert (ROOT / jpg).exists(), jpg
            s, k = re.subn(r'<video data-anim="' + B + r'/[^"]*/' + re.escape(key) + r'\.anim\.webp".*?</video>', pic(*a), s, flags=re.S)
            n += k
        s = re.sub(r'<style id="zs-rowphoto">.*?</style>', '', s)
        s = s.replace('</head>', CSS + '</head>', 1)
        f.write_text(s)
        print(page, 'videos -> photos:', n)


if __name__ == '__main__':
    run()
    run_rc()
