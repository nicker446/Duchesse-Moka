import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
# crop box from the cutout itself, or from a reference cutout (argv[3]) so a derived layer (e.g. the bean mask) lands in the same place
ref = Image.open(sys.argv[3]).convert('RGBA') if len(sys.argv) > 3 else im
a = np.array(ref)[...,3]
ys, xs = np.where(a > 8); im = im.crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1))
# fit into the old figure box (x 10..1073, bottom 1272) of the 1086x1448 frame
W = 1063; H = round(W * im.height / im.width)
im = im.resize((W, H), Image.LANCZOS)
# premultiplied edge clean-up: pull colour of semi-transparent pixels from the solid interior (kills white halos)
arr = np.array(im).astype(np.float32)/255; al = arr[...,3]
import cv2
solid = (al > 0.95).astype(np.float32)
num = cv2.GaussianBlur(arr[...,:3]*solid[...,None], (0,0), 2); den = cv2.GaussianBlur(solid, (0,0), 2)[...,None]
fill = num/np.maximum(den, 1e-4)
edge = ((al > 0.02) & (al < 0.95))[...,None]
arr[...,:3] = np.where(edge, fill, arr[...,:3])
frame = np.zeros((1448, 1086, 4), np.float32)
x0 = (1086 - W)//2 + 0; y0 = 1272 - H
frame[y0:y0+H, x0:x0+W] = arr
Image.fromarray((frame*255).round().astype(np.uint8)).save(out, lossless=True)
print('placed', x0, y0, W, H)
