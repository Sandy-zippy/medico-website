import sys
from PIL import Image, ImageDraw
src,out=sys.argv[1],sys.argv[2]
box=tuple(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 and sys.argv[3] else None
step=int(sys.argv[4]) if len(sys.argv)>4 else 100
im=Image.open(src).convert('RGB')
if box: im=im.crop(box)
else: box=(0,0)+im.size
d=ImageDraw.Draw(im)
for x in range((box[0]//step+1)*step, box[2], step):
    d.line([(x-box[0],0),(x-box[0],im.height)],fill=(255,0,0),width=1); d.text((x-box[0]+2,2),str(x),fill=(255,0,0))
for y in range((box[1]//step+1)*step, box[3], step):
    d.line([(0,y-box[1]),(im.width,y-box[1])],fill=(0,0,255),width=1); d.text((2,y-box[1]+2),str(y),fill=(0,0,255))
im.save(out,quality=90)
print(im.size)
