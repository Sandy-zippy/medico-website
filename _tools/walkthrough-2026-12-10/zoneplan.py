"""Colour-zoned version of Medico's V4 space plan (Design page, Planning row).
Tints the white floor inside each room rectangle (coords in 1440-wide space); ink stays."""
import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); W,H = im.size; k = W/1440
a = np.asarray(im).astype(np.int16).copy()
EXAM=(208,226,246); PUB=(250,232,205); STAFF=(219,238,222); WC=(234,229,245); TR=(202,234,238); HALL=(244,245,247)
R = [(HALL,408,207,965,800),
 (EXAM,410,209,530,341),(EXAM,410,297,516,341),(EXAM,410,345,516,456),(EXAM,410,462,516,574),(EXAM,410,580,516,690),
 (EXAM,678,407,774,529),(EXAM,606,537,702,645),(EXAM,710,537,804,645),
 (EXAM,867,459,965,570),(EXAM,867,575,965,686),(EXAM,867,692,965,799),
 (PUB,802,209,965,318),(STAFF,538,209,690,292),(STAFF,692,209,798,322),
 (WC,867,324,965,398),(WC,867,402,965,455),
 (TR,606,407,670,466),(TR,606,471,670,529),(TR,624,736,690,799),(TR,693,736,754,799),(TR,758,736,822,799),
 (STAFF,410,694,620,799)]
for col,x0,y0,x1,y1 in R:
    xs,ys,xe,ye = [int(v*k) for v in (x0,y0,x1,y1)]
    blk = a[ys:ye, xs:xe]; white = (blk.min(axis=2) > 200)
    lum = blk.mean(axis=2, keepdims=True)/255.0
    tinted = (np.array(col)*lum).astype(np.int16)
    blk[white] = tinted[white]
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(out, quality=92)
# crop to the plan + dimensions, 3:2, and add a zone legend underneath
from PIL import ImageDraw, ImageFont
img = Image.open(out); 
x0,y0,x1,y1 = [int(v*k) for v in (330,40,1110,915)]
c = img.crop((x0,y0,x1,y1)); cw,ch = c.size
H2 = ch + int(70*k); W2 = int(H2*1.5)
can = Image.new('RGB',(W2,H2),'white'); can.paste(c,((W2-cw)//2,0))
d = ImageDraw.Draw(can); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', int(17*k))
items=[('Exam rooms',EXAM),('Treatment',TR),('Waiting',PUB),('Staff and admin',STAFF),('Washrooms',WC)]
sw=int(16*k); gap=int(34*k); widths=[sw+int(8*k)+d.textlength(t,font=f) for t,_ in items]
x=(W2-(sum(widths)+gap*(len(items)-1)))//2; y=ch+int(26*k)
for (t,col),w in zip(items,widths):
    d.rounded_rectangle((x,y,x+sw,y+sw),radius=int(3*k),fill=col,outline=(150,160,175),width=max(1,int(k)))
    d.text((x+sw+int(8*k),y+sw/2),t,font=f,fill=(40,52,70),anchor='lm'); x+=w+gap
can.save(out, quality=92)
