set -e
while pgrep -f "sh chain.sh" >/dev/null; do sleep 15; done
mkdir -p /home/user/conhd/final
for k in con-build con-mill con-trades; do
  python3 compose.py $k
  O=/home/user/conhd/out/$k; D=/home/user/conhd/final/$k-hd
  ffmpeg -v error -y -framerate 30 -i $O/%04d.png -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -movflags +faststart -an $D.mp4
  ffmpeg -v error -y -framerate 30 -i $O/%04d.png -c:v libvpx-vp9 -crf 34 -b:v 0 -row-mt 1 -deadline good -cpu-used 2 -pix_fmt yuv420p -an $D.webm
  python3 - <<PY
from PIL import Image
import glob
fs=sorted(glob.glob('$O/*.png'))
Image.open(fs[0]).convert('RGB').resize((1440,960),Image.LANCZOS).save('$D.webp',quality=82)
fr=[Image.open(f).convert('RGB').resize((960,640),Image.LANCZOS) for f in fs[::2]]
fr[0].save('$D.anim.webp',save_all=True,append_images=fr[1:],duration=1000*2//30,loop=0,quality=55,method=4)
PY
done
ls -la /home/user/conhd/final
