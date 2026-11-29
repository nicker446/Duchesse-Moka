# Height-aware soft shadows: light from the top-left, cast by the relief's own height field
import sys, numpy as np, cv2
from PIL import Image
I, U, dy = sys.argv[1], sys.argv[2], int(sys.argv[3])
LEN, SOFT, AO = float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
if dy < 0:   # mobile: plate and cut were saved by the mobile composer
    plate = np.load(f'{U}/plateM.npy'); cut = np.load(f'{U}/cutM.npy'); h, w = plate.shape[:2]
else:
    plate = np.array(Image.open(f'{I}/6.webp').convert('RGB')).astype(np.float32)/255
    cut = np.array(Image.open(f'{I}/5.webp')).astype(np.float32)/255
    h, w = plate.shape[:2]
    cut = cv2.warpAffine(cut, np.float32([[1,0,0],[0,1,-dy]]), (w, h), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
a = cut[..., 3]
rel = np.load(f'{U}/relief.npy').astype(np.float32)
Hs = np.clip(rel, 0, None) * cv2.dilate(a, np.ones((3,3), np.uint8))        # only the figures cast shadows
Hs = Hs / max(np.percentile(Hs[a > 0.5], 99), 1e-3)                          # 0 at the wall .. ~1 at the highest point
Hs = cv2.GaussianBlur(Hs, (0,0), 1.5)
L = np.array([-0.62, -0.78]); L /= np.linalg.norm(L)                         # towards the light (up-left on screen)
occ = np.zeros_like(Hs)
steps = int(LEN)
for t in range(1, steps + 1):
    shifted = cv2.warpAffine(Hs, np.float32([[1,0,-L[0]*t],[0,1,-L[1]*t]]), (w, h), flags=cv2.INTER_LINEAR)
    # a point is shaded when the relief between it and the light rises above the light ray
    occ = np.maximum(occ, shifted - (t / LEN))
# soft penumbra that widens with distance from the caster
shade = np.clip(occ / SOFT, 0, 1)
shade = cv2.GaussianBlur(shade, (0,0), 2.5) * 0.6 + cv2.GaussianBlur(shade, (0,0), 7) * 0.4
# ambient occlusion on the wall only: a soft darkening right where the wall meets the relief
near = cv2.GaussianBlur(Hs, (0,0), 9)
ao_wall = np.clip(near * 1.1, 0, 1) * (1 - a)
dark_wall = np.clip(shade * 0.34 + ao_wall * AO, 0, 0.45)
wall = plate * (1 - dark_wall[..., None])
comp = cut[..., :3] * a[..., None] + wall * (1 - a[..., None])
# on the figures, only what a higher part throws onto a lower one (the cast term), kept faint
self_dark = np.clip(shade - cv2.GaussianBlur(Hs, (0,0), 3) * 1.5, 0, 1) * 0.12 * a
comp = comp * (1 - self_dark[..., None])
Image.fromarray((comp*255).round().clip(0,255).astype(np.uint8)).save(f'{U}/base_soft.png')
print('ok')
