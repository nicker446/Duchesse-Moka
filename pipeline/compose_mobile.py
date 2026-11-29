import os, sys, numpy as np, cv2
from PIL import Image
I, M = sys.argv[1], sys.argv[2]
LOGO_W, LOGO_CY = float(sys.argv[3]), float(sys.argv[4])
plate = np.array(Image.open(f'{I}/6.webp').convert('RGB')).astype(np.float32)/255
cut = np.array(Image.open(f'{I}/5.webp')).astype(np.float32)/255
H0, W = plate.shape[:2]
HM = int(round(W * 19.5 / 9))           # iPhone portrait ratio
extra = HM - H0
# 1) lengthen the plate: repeat the band of straight pillars (rows 750-1150) with feathered seams
SPLIT, SRC0, SRC1, FEATHER = 900, 750, 1150, 80
band = plate[SRC0:SRC1]
out = plate[:SPLIT].copy()
need = extra
def append(out, block):
    f = min(FEATHER, len(block), len(out))
    w = np.linspace(0, 1, f)[:, None, None]
    out[-f:] = out[-f:] * (1 - w) + block[:f] * w
    return np.concatenate([out, block[f:]], 0)
target_len = SPLIT + extra + FEATHER          # before the bottom joins
while len(out) < target_len:
    out = append(out, band)
out = out[:target_len]
out = append(out, plate[SPLIT - FEATHER:])
out = out[:HM] if len(out) >= HM else np.concatenate([out, np.repeat(out[-1:], HM - len(out), 0)], 0)
plateM = out
# 2) the cutout keeps its distance from the bottom edge
cutM = np.zeros((HM, W, 4), np.float32); cutM[extra:] = cut
a = cutM[..., 3]
np.save(f'{M}/plateM.npy', plateM.astype(np.float32)); np.save(f'{M}/cutM.npy', cutM.astype(np.float32))
M_ = np.float32([[1,0,5],[0,1,7]]); sh = cv2.warpAffine(a, M_, (W, HM))
sh = cv2.GaussianBlur(sh,(0,0),7)*0.22 + cv2.GaussianBlur(a,(0,0),2.5)*0.10
wall = plateM * (1 - sh[..., None])
comp = cutM[..., :3] * a[..., None] + wall * (1 - a[..., None])
Image.fromarray((comp*255).round().astype(np.uint8)).save(f'{M}/base.png')
m = np.clip((a-0.3)/0.4, 0, 1); m = m*m*(3-2*m)
cv2.imwrite(f'{M}/mask_sam.jpg', (m*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
# 3) mock-up with the crest in the arch
logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'logo.png')); lw = int(LOGO_W); lh = round(lw * logo.height / logo.width)
l = np.array(logo.resize((lw, lh), Image.LANCZOS)).astype(np.float32)/255; la = np.clip((l[...,3:]-0.35)/0.3, 0, 1)
mock = comp.copy(); x0 = W//2 - lw//2; y0 = int(LOGO_CY - lh/2)
mock[y0:y0+lh, x0:x0+lw] = l[...,:3]*la + mock[y0:y0+lh, x0:x0+lw]*(1-la)
Image.fromarray((mock*255).astype(np.uint8)).resize((W//3, HM//3)).save(f'{M}/mock.jpg', quality=88)
print('size', W, HM, 'extra', extra, 'logo box', x0, y0, x0+lw, y0+lh)
