import numpy as np, cv2
from PIL import Image
def inpaint(im, mask, r=7):
    a=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
    out=cv2.inpaint(a,(np.asarray(mask)>0).astype('uint8')*255,r,cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(out,cv2.COLOR_BGR2RGB))
