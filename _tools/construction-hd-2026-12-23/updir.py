import torch,numpy as np,sys,os,glob
from spandrel import ModelLoader
from PIL import Image
torch.set_num_threads(int(os.environ.get('NT','4')))
m=ModelLoader().load_from_file('/tmp/claude-0/sr/realesr-general-x4v3.pth').eval()
src=sys.argv[1];dst=src+'-hd';os.makedirs(dst,exist_ok=True)
for f in sorted(glob.glob(src+'/*.png')):
    o=dst+'/'+os.path.basename(f)
    if os.path.exists(o):continue
    im=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255
    with torch.no_grad(): y=m(torch.from_numpy(im).permute(2,0,1)[None])[0].permute(1,2,0).numpy()
    Image.fromarray((y.clip(0,1)*255+.5).astype(np.uint8)).resize((1920,1280),Image.LANCZOS).save(o+'.tmp.png'); os.rename(o+'.tmp.png',o)
print('done',src)
