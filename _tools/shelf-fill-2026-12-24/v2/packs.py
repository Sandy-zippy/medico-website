"""Pack artwork: real words only (generic drug names, strengths, counts, storage lines). No brand names."""
import random, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = '/usr/share/fonts/opentype/inter/'
def F(w, s): return ImageFont.truetype(FD + {'b': 'Inter-Bold.otf', 'sb': 'Inter-SemiBold.otf', 'r': 'Inter-Regular.otf', 'bl': 'Inter-Black.otf'}[w], max(6, int(s)))
DRUGS = ['Atorvastatin', 'Metformin', 'Ramipril', 'Amlodipine', 'Rosuvastatin', 'Levothyroxine', 'Pantoprazole', 'Sertraline',
         'Citalopram', 'Gabapentin', 'Lisinopril', 'Losartan', 'Metoprolol', 'Bisoprolol', 'Escitalopram', 'Omeprazole',
         'Simvastatin', 'Clopidogrel', 'Furosemide', 'Allopurinol', 'Tamsulosin', 'Donepezil', 'Quetiapine', 'Trazodone',
         'Venlafaxine', 'Montelukast', 'Candesartan', 'Perindopril', 'Telmisartan', 'Celecoxib', 'Ezetimibe', 'Lamotrigine',
         'Duloxetine', 'Mirtazapine', 'Finasteride', 'Apixaban', 'Gliclazide', 'Valsartan', 'Irbesartan', 'Nifedipine',
         'Diltiazem', 'Spironolactone', 'Fluoxetine', 'Paroxetine', 'Hydrochlorothiazide', 'Cetirizine', 'Folic Acid', 'Vitamin D3']
DOSE = {'Atorvastatin': ['10 mg', '20 mg', '40 mg'], 'Metformin': ['500 mg', '850 mg'], 'Ramipril': ['2.5 mg', '5 mg', '10 mg'],
 'Amlodipine': ['5 mg', '10 mg'], 'Rosuvastatin': ['5 mg', '10 mg', '20 mg'], 'Levothyroxine': ['50 mcg', '100 mcg'], 'Pantoprazole': ['40 mg'],
 'Sertraline': ['50 mg', '100 mg'], 'Citalopram': ['20 mg'], 'Gabapentin': ['300 mg', '100 mg'], 'Lisinopril': ['10 mg', '20 mg'], 'Losartan': ['50 mg', '100 mg'],
 'Metoprolol': ['25 mg', '50 mg'], 'Bisoprolol': ['5 mg'], 'Escitalopram': ['10 mg'], 'Omeprazole': ['20 mg'], 'Simvastatin': ['20 mg', '40 mg'],
 'Clopidogrel': ['75 mg'], 'Furosemide': ['20 mg', '40 mg'], 'Allopurinol': ['100 mg', '300 mg'], 'Tamsulosin': ['0.4 mg'], 'Donepezil': ['5 mg', '10 mg'],
 'Quetiapine': ['25 mg', '100 mg'], 'Trazodone': ['50 mg'], 'Venlafaxine': ['75 mg', '150 mg'], 'Montelukast': ['10 mg'], 'Candesartan': ['8 mg', '16 mg'],
 'Perindopril': ['4 mg'], 'Telmisartan': ['40 mg', '80 mg'], 'Celecoxib': ['200 mg'], 'Ezetimibe': ['10 mg'], 'Lamotrigine': ['100 mg'], 'Duloxetine': ['30 mg', '60 mg'],
 'Mirtazapine': ['15 mg', '30 mg'], 'Finasteride': ['5 mg'], 'Apixaban': ['5 mg', '2.5 mg'], 'Gliclazide': ['80 mg'], 'Valsartan': ['80 mg', '160 mg'],
 'Irbesartan': ['150 mg'], 'Nifedipine': ['30 mg'], 'Diltiazem': ['120 mg'], 'Spironolactone': ['25 mg'], 'Fluoxetine': ['20 mg'], 'Paroxetine': ['20 mg'],
 'Hydrochlorothiazide': ['25 mg'], 'Cetirizine': ['10 mg'], 'Folic Acid': ['1 mg'], 'Vitamin D3': ['1000 IU']}
OTC = {'Ibuprofen': ['200 mg', '400 mg'], 'Acetaminophen': ['325 mg', '500 mg'], 'Naproxen': ['220 mg'], 'Loratadine': ['10 mg'],
 'Cetirizine': ['10 mg'], 'Vitamin D3': ['1000 IU', '2500 IU'], 'Vitamin C': ['500 mg', '1000 mg'], 'Vitamin B12': ['1000 mcg'], 'Melatonin': ['3 mg', '5 mg'],
 'Magnesium': ['250 mg'], 'Calcium + D3': ['500 mg'], 'Omega-3': ['1000 mg'], 'Multivitamin': ['Adults 50+', 'Women', 'Men'], 'Iron': ['35 mg'],
 'Zinc': ['50 mg'], 'Probiotic': ['10 billion'], 'Glucosamine': ['500 mg'], 'Fexofenadine': ['120 mg'], 'Famotidine': ['20 mg'], 'Biotin': ['5000 mcg'],
 'Turmeric': ['500 mg'], 'Vitamin B Complex': ['50 mg'], 'Fish Oil': ['1200 mg'], 'Diphenhydramine': ['25 mg']}
if os.environ.get('PACK_SET') == 'otc':
    DOSE = OTC; DRUGS = list(OTC)
SUP = {'Nitrile Exam Gloves': (['Small', 'Medium', 'Large'], 'Powder-free', '100 gloves'),
       'Gauze Sponges': (['2 x 2 in', '4 x 4 in'], '8-ply, non-sterile', '200 sponges'),
       'Alcohol Prep Pads': (['Medium'], '70% isopropyl alcohol', '200 pads'),
       'Cotton Tipped Applicators': (['6 in'], 'Wooden handle', '1000 applicators'),
       'Tongue Depressors': (['Adult'], 'Wooden, non-sterile', '500 depressors'),
       'Adhesive Bandages': (['1 x 3 in'], 'Fabric', '100 bandages'),
       'Procedure Face Masks': (['ASTM Level 2'], 'Ear loop', '50 masks'),
       'Disposable Syringes': (['3 mL', '5 mL'], 'Luer lock', '100 syringes'),
       'Sterile Dressings': (['4 x 4 in'], 'Non-adherent', '100 dressings'),
       'Facial Tissue': (['2-ply'], 'Unscented', '100 tissues')}
# real carton sizes in metres (front width, height, depth) as they sit on a shelf
SUPDIM = {'Nitrile Exam Gloves': (.24, .065, .125), 'Gauze Sponges': (.11, .105, .21), 'Alcohol Prep Pads': (.21, .065, .11),
          'Cotton Tipped Applicators': (.165, .09, .125), 'Tongue Depressors': (.16, .09, .10), 'Adhesive Bandages': (.08, .14, .055),
          'Procedure Face Masks': (.19, .085, .10), 'Disposable Syringes': (.20, .095, .12), 'Sterile Dressings': (.11, .11, .11),
          'Facial Tissue': (.24, .09, .12)}
if os.environ.get('PACK_SET') == 'supply':
    DRUGS = list(SUP); DOSE = {k: v[0] for k, v in SUP.items()}
    DOSE['Hand Sanitizer'] = ['70% alcohol']; DOSE['Hand Soap'] = ['Unscented']
CAPS = {'Omega-3', 'Fish Oil', 'Probiotic', 'Turmeric', 'Gabapentin', 'Celecoxib', 'Duloxetine', 'Venlafaxine', 'Omeprazole', 'Tamsulosin'}
STR = ['5 mg', '10 mg', '20 mg', '25 mg', '40 mg', '50 mg', '100 mg', '250 mg', '500 mg', '850 mg', '1000 IU', '2.5 mg']
FORM = ['Tablets', 'Film-coated tablets', 'Capsules', 'Extended-release tablets', 'Tablets USP']
SMALL = ['Each tablet contains the active ingredient as listed.', 'Store at 15-30 C. Protect from light and moisture.',
         'Keep out of reach and sight of children.', 'Pharmacist: dispense with the patient information leaflet.',
         'Read the leaflet before use. Prescription drug.', 'Do not use if the seal is broken.']
if os.environ.get('PACK_SET') == 'otc':
    SMALL = ['Use only as directed. Read the label before use.', 'Store at 15-30 C in a dry place.', 'Keep out of reach of children.',
             'Do not use if the seal under the cap is broken.', 'Ask a pharmacist if you have questions.', 'Natural health product.']
if os.environ.get('PACK_SET') == 'supply':
    SMALL = ['Single use only. Do not reuse.', 'Store in a cool, dry place.', 'Do not use if the package is damaged.',
             'For professional use.', 'Keep away from direct sunlight.', 'Latex free.']
ACC = [(0, 94, 160), (0, 128, 96), (182, 32, 52), (226, 118, 20), (96, 48, 140), (0, 140, 170), (40, 60, 90),
       (200, 160, 0), (0, 104, 70), (150, 20, 90), (30, 110, 190), (210, 70, 40)]
INK = (34, 36, 44)

def tint(c, k): return tuple(int(255 - (255 - v) * k) for v in c)

def lines(d, x, y, w, sz, n, rnd, ink=INK):
    f = F('r', sz)
    pick = rnd.sample(SMALL, len(SMALL))                      # no line printed twice on one face
    for i in range(n):
        t = pick[i % len(pick)]; tw = d.textlength(t, font=f)
        while tw > w and ' ' in t: t = t.rsplit(' ', 1)[0]; tw = d.textlength(t, font=f)
        d.text((x, y), t, fill=ink, font=f); y += sz * 1.35
    return y

def fit(d, txt, font_kind, maxw, size):
    while size > 6 and d.textlength(txt, font=F(font_kind, size)) > maxw: size *= 0.92
    return F(font_kind, size), size

def box_faces(rnd, w, h, dpt, out, pxmm=8, drug=None):
    """front, side, top images for a carton w x h (front) x dpt (m)."""
    W, Hh, Dd = int(w * 1000 * pxmm), int(h * 1000 * pxmm), int(dpt * 1000 * pxmm)
    a = rnd.choice(ACC); b = rnd.choice(ACC)
    drug = drug or rnd.choice(DRUGS); st = rnd.choice(DOSE[drug]); form = 'Capsules' if drug in CAPS else rnd.choice(['Tablets', 'Film-coated tablets', 'Tablets USP']); cnt = rnd.choice([28, 30, 90, 100, 500, 30, 100])
    q = rnd.random()
    base = (250, 250, 248) if q < .62 else tint(a, .14) if q < .8 else tint(a, .85)
    style = rnd.randint(0, 3)
    def face(Wf, Hf, kind):
        im = Image.new('RGB', (Wf, Hf), base); d = ImageDraw.Draw(im)
        m = int(Wf * .07)
        if style == 0:   # colour band across the top
            d.rectangle([0, 0, Wf, int(Hf * .2)], fill=a)
        elif style == 1:  # colour band down the left edge
            d.rectangle([0, 0, int(Wf * .12), Hf], fill=a)
        elif style == 2:  # thin double rule + bottom block
            d.rectangle([0, int(Hf * .8), Wf, Hf], fill=a)
            d.rectangle([0, int(Hf * .76), Wf, int(Hf * .78)], fill=b)
        else:             # corner wedge
            d.polygon([(0, Hf), (0, int(Hf * .7)), (Wf, int(Hf * .9)), (Wf, Hf)], fill=a)
        if kind == 'top':
            return im
        x0 = m + (int(Wf * .12) if style == 1 else 0); tw = Wf - x0 - m
        y = int(Hf * (.27 if style == 0 else .1))
        ink = (255, 255, 255) if sum(base) < 450 else INK
        f, s = fit(d, drug, 'bl' if kind == 'front' else 'b', tw, Hf * .11); d.text((x0, y), drug, fill=ink, font=f); y += s * 1.25
        fs, s2 = fit(d, st, 'b', tw * .6, s * .9)
        bw = d.textlength(st, font=fs) + s2 * .6
        d.rounded_rectangle([x0, y, x0 + bw, y + s2 * 1.35], int(s2 * .25), fill=b)
        d.text((x0 + s2 * .3, y + s2 * .12), st, fill=(255, 255, 255), font=fs); y += s2 * 1.8
        fm = SUP[drug][1] if drug in SUP else form
        f3, s3 = fit(d, fm, 'sb', tw, s * .55); d.text((x0, y), fm, fill=INK, font=f3); y += s3 * 1.6
        ct = SUP[drug][2] if drug in SUP else '%d %s' % (cnt, 'capsules' if form == 'Capsules' else 'tablets')
        f4, s4 = fit(d, ct, 'sb', tw, s * .5); d.text((x0, y), ct, fill=(90, 92, 100), font=f4); y += s4 * 2
        lim = Hf * (.74 if style == 2 else .84 if style == 3 else .95)
        y = lines(d, x0, y, tw, max(7, Hf * .022), int(max(0, (lim - y) / (max(7, Hf * .022) * 1.35))), rnd)
        if kind == 'side':   # barcode on a white patch near the bottom
            bx, by = x0, int(Hf * .8)
            d.rectangle([bx - 6, by - 6, bx + 166, by + int(Hf * .08) + 6], fill=(252, 252, 250))
            for i in range(40):
                if rnd.random() < .6: d.rectangle([bx + i * 4, by, bx + i * 4 + rnd.choice([1, 2, 3]), by + int(Hf * .08)], fill=INK)
        return im
    fr = face(W, Hh, 'front'); sd = face(Dd, Hh, 'side'); tp = face(W, Dd, 'top')
    for im, n in ((fr, 'f'), (sd, 's'), (tp, 't')):
        im.filter(ImageFilter.GaussianBlur(0.6)).save(f'{out}_{n}.png')
    return base

def bottle_label(rnd, circ, h, out, pxmm=8):
    W, Hh = int(circ * 1000 * pxmm), int(h * 1000 * pxmm)
    a = rnd.choice(ACC); drug = rnd.choice(['Hand Sanitizer', 'Hand Soap'] if os.environ.get('PACK_SET') == 'supply' else DRUGS); st = rnd.choice(DOSE[drug])
    im = Image.new('RGB', (W, Hh), (252, 252, 250)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, int(Hh * .18)], fill=a); d.rectangle([0, int(Hh * .9), W, Hh], fill=a)
    x0 = int(W * .3); tw = int(W * .38)
    f, s = fit(d, drug, 'bl', tw, Hh * .16); d.text((x0, Hh * .24), drug, fill=INK, font=f)
    f2, s2 = fit(d, st, 'b', tw, s * .9); d.text((x0, Hh * .24 + s * 1.3), st, fill=a, font=f2)
    lines(d, x0, Hh * .24 + s * 1.3 + s2 * 1.5, tw, max(7, Hh * .045), 3, rnd)
    lines(d, int(W * .72), Hh * .25, int(W * .24), max(7, Hh * .04), 6, rnd)
    for i in range(30):
        if rnd.random() < .6: d.rectangle([int(W * .05) + i * 4, int(Hh * .3), int(W * .05) + i * 4 + 2, int(Hh * .62)], fill=INK)
    im.filter(ImageFilter.GaussianBlur(0.6)).save(out + '_l.png')
    return a

def shelf_label(rnd, out):
    im = Image.new('RGB', (480, 200), (250, 250, 247)); d = ImageDraw.Draw(im)
    dr = rnd.choice(DRUGS)
    d.text((14, 12), dr, fill=INK, font=F('b', 46))
    d.text((14, 70), rnd.choice(DOSE[dr]) + '  ' + rnd.choice(['30', '100', '90']) , fill=(70, 70, 80), font=F('sb', 34))
    for i in range(70):
        if rnd.random() < .6: d.rectangle([14 + i * 6, 130, 14 + i * 6 + rnd.choice([2, 3, 4]), 186], fill=INK)
    im.save(out)
