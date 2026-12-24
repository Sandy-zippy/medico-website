import os,glob,re,csv,subprocess,json
R='/home/user/medico-website'; os.chdir(R)
names = """175 Divine-Pharmacy-Medical-Clinic-03
261 Divine-Pharmacy-Medical-Clinic-07
262 Divine-Pharmacy-Medical-Clinic-02
263 Divine-Pharmacy-Medical-Clinic-01
264 Divine-Pharmacy-Medical-Clinic-30
265 Divine-Pharmacy-Medical-Clinic-06
266 Divine-Pharmacy-Medical-Clinic-05
267 Divine-Pharmacy-Medical-Clinic-17
268 Divine-Pharmacy-Medical-Clinic-09
269 Divine-Pharmacy-Medical-Clinic-11
270 Divine-Pharmacy-Medical-Clinic-22
272 Divine-Pharmacy-Medical-Clinic-16
273 Divine-Pharmacy-Medical-Clinic-13
274 Divine-Pharmacy-Medical-Clinic-10
275 Divine-Pharmacy-Medical-Clinic-23
277 Divine-Pharmacy-Medical-Clinic-24
279 Divine-Pharmacy-Medical-Clinic-31
280 Divine-Pharmacy-Medical-Clinic-08
281 Divine-Pharmacy-Medical-Clinic-12
282 Divine-Pharmacy-Medical-Clinic-29
283 Divine-Pharmacy-Medical-Clinic-14
284 Divine-Pharmacy-Medical-Clinic-32
286 Divine-Pharmacy-Medical-Clinic-04
287 Divine-Pharmacy-Medical-Clinic-25
288 Divine-Pharmacy-Medical-Clinic-21
290 Divine-Pharmacy-Medical-Clinic-27
291 Divine-Pharmacy-Medical-Clinic-26
186 AME02815-HDR
412 14
413 AME02879-HDR
414 AME02855-HDR
415 AME02837-HDR
416 AME02800-HDR
418 13
419 AME02878-HDR
420 AME02864-HDR
421 AME02792-HDR
422 AME02816-HDR
423 AME02850-HDR
424 AME02828-HDR
425 AME02887-HDR
426 AME02808-HDR
427 AME02927-HDR
428 AME02836-HDR
429 AME02823-HDR
432 AME02939-HDR
411 iHealth-45619-Yale-Rd-Chilliwack-04
449 iHealth-45619-Yale-Rd-Chilliwack-14
450 iHealth-45619-Yale-Rd-Chilliwack-01
451 iHealth-45619-Yale-Rd-Chilliwack-02
452 iHealth-45619-Yale-Rd-Chilliwack-05
453 iHealth-45619-Yale-Rd-Chilliwack-06
454 iHealth-45619-Yale-Rd-Chilliwack-03
455 iHealth-45619-Yale-Rd-Chilliwack-08
456 iHealth-45619-Yale-Rd-Chilliwack-13
457 iHealth-45619-Yale-Rd-Chilliwack-15
458 iHealth-45619-Yale-Rd-Chilliwack-07
459 iHealth-45619-Yale-Rd-Chilliwack-12
460 iHealth-45619-Yale-Rd-Chilliwack-09
461 iHealth-45619-Yale-Rd-Chilliwack-10
462 iHealth-45619-Yale-Rd-Chilliwack-11
30 Coastal_care_pharmacy_10-1
148 Coastal_care_pharmacy_01-1
176 Coastal_care_pharmacy_02-1
179 Coastal_care_pharmacy_09-1
182 Coastal_care_pharmacy_11-1
183 Coastal_care_pharmacy_04-1
524 mishe-optometry-01
584 mishe-optometry-05
591 mishe-optometry-03
603 mishe-optometry-06
613 mishe-optometry-07
600 mishe-optometry-04
933 Sigma-Eyecare_02-1
934 Sigma-Eyecare_06-1
935 Sigma-Eyecare_04-1
938 Sigma-Eyecare_01-1-1
939 Sigma-Eyecare_01-2-1
941 Sigma-Eyecare_05-1
E22 Sigma-Eyecare_01-1
388 goshen-port-moody-04197
390 goshen-port-moody-04239
643 Origin-27-1
645 Origin-42-1
658 Origin-50-1
659 Origin-43-1
661 Origin-40-1
662 Origin-45-1
665 Origin-66-1
667 Origin-35-1
247 Delta-Eye-Clinic_12
248 Delta-Eye-Clinic_09""".split('\n')
filled = {r['source'] for r in csv.DictReader(open('_tools/photo-fill-2026-12-08/map.csv'))}
html = {}
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith('_'): continue
    html[f]=open(f).read()
out=[]
for line in names:
    i,n=line.split(' ',1)
    c=[p for p in glob.glob('img/**/'+n+'-*.jpg', recursive=True) if re.fullmatch(r'.*/'+re.escape(n)+r'-\d+\.jpg',p)]
    bases=sorted({re.sub(r'-\d+\.jpg$','',p) for p in c})
    for b in bases:
        pages=[f for f,s in html.items() if '/'+b+'-' in s]
        sizes=sorted(int(re.search(r'-(\d+)\.jpg$',p).group(1)) for p in c if p.startswith(b+'-'))
        out.append(dict(id=i,base=b,ai=b in filled,pages=len(pages),sizes=sizes,where=[p.split('/')[0] if '/' in p else p for p in pages][:6]))
for o in out: print(o['id'],o['base'],'AI' if o['ai'] else '--',o['pages'],o['sizes'][-1] if o['sizes'] else None,o['where'])
json.dump(out,open('_tools/shelf-fill-2026-12-24/list.json','w'),indent=1)
