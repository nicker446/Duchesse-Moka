import os, sys, numpy as np, cv2
from PIL import Image
I, out, dy = sys.argv[1], sys.argv[2], int(sys.argv[3])
LOGO_CY = float(os.environ.get('LOGO_CY', 300))
plate = np.array(Image.open(f'{I}/6.webp').convert('RGB')).astype(np.float32)/255
cut = np.array(Image.open(f'{I}/5.webp')).astype(np.float32)/255
h, w = plate.shape[:2]
M = np.float32([[1, 0, 0], [0, 1, -dy]])
cut = cv2.warpAffine(cut, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
a = cut[..., 3]
Ms = np.float32([[1,0,5],[0,1,7]]); sh = cv2.warpAffine(a, Ms, (w, h))
sh = cv2.GaussianBlur(sh,(0,0),7)*0.22 + cv2.GaussianBlur(a,(0,0),2.5)*0.10
comp = cut[..., :3]*a[..., None] + plate*(1 - sh[..., None])*(1 - a[..., None])
Image.fromarray((comp*255).round().clip(0,255).astype(np.uint8)).save(f'{out}/base.png')
m = np.clip((a-0.3)/0.4, 0, 1); m = m*m*(3-2*m)
cv2.imwrite(f'{out}/mask_sam.jpg', (m*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
# mock with the crest where it sits now (size 0.89 of a 420 px box centred at y 300)
logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'logo.png')); lw = int(420*0.89); lh = round(lw*logo.height/logo.width)
l = np.array(logo.resize((lw, lh), Image.LANCZOS)).astype(np.float32)/255; la = np.clip((l[...,3:]-0.35)/0.3, 0, 1)
mock = comp.copy(); x0 = w//2 - lw//2; y0 = int(LOGO_CY - lh/2)
mock[y0:y0+lh, x0:x0+lw] = l[...,:3]*la*(1.0 - (1-0.92)) + mock[y0:y0+lh, x0:x0+lw]*(1-la)
Image.fromarray((mock*255).astype(np.uint8)).resize((w//2, h//2)).save(f'{out}/mock_{dy}.jpg', quality=88)
