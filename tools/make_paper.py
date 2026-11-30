# site/paper.jpg: the menu page, a fresh sheet of the relief's own paper (same grain as tools/make_wall_side.py), evenly lit
import pathlib, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
root = pathlib.Path(__file__).resolve().parent.parent
a = np.asarray(Image.open(root / 'site/base.jpg').convert('RGB')).astype(np.float32)
src = a[1215:1360, 140:940]
grain_src = src - gaussian_filter(src, (6, 6, 0))
tone = np.median(src.reshape(-1, 3), 0)
H, W, P, step = 1600, 1200, 128, 64
rng = np.random.default_rng(5)
win = np.outer(np.hanning(P), np.hanning(P))[..., None]
acc = np.zeros((H + 2 * P, W + 2 * P, 3), np.float32); ws = np.zeros((H + 2 * P, W + 2 * P, 1), np.float32)
for y in range(0, H + P, step):
    for x in range(0, W + P, step):
        sy = rng.integers(0, grain_src.shape[0] - P); sx = rng.integers(0, grain_src.shape[1] - P)
        q = grain_src[sy:sy + P, sx:sx + P]
        if rng.random() < .5: q = q[:, ::-1]
        acc[y:y + P, x:x + P] += q * win; ws[y:y + P, x:x + P] += win
g = (acc / np.maximum(ws, 1e-6))[P // 2:P // 2 + H, P // 2:P // 2 + W]
g = g * grain_src.std() / g.std()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
light = 1.02 - 0.05 * ((xx / W) * .4 + (yy / H) * .6)          # soft light from the upper left
out = tone[None, None] * light[..., None] + g
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(root / 'site/paper.jpg', quality=84, subsampling=0, optimize=True)
print('ok', tone)
