# Athena's pouch photograph (落合 2026-12-04, made with ChatGPT) came with Demeter's notes under the name ("Harvest Roast /
# Toasted hazelnut ... 実りの焙煎"). She wants the picture on the page, so the wrong lines are covered with clean paper
# from the same photograph (left of them, same rows), its light matched to the paper either side, the edges feathered.
# The name, the rule, the pouch and the beans are untouched. The original stays in assets/products/athena/unused/.
import pathlib, numpy as np, cv2
root = pathlib.Path(__file__).resolve().parent.parent
src = root / 'assets/products/athena/unused/pouch_wrong_text.jpg'
out = root / 'assets/products/athena/pouch.jpg'
a = cv2.imread(str(src)).astype(np.float32)
x0, x1, y0, y1 = 930, 1452, 1122, 1632            # the wrong lines (found from the gold pixels)
w = x1 - x0; sx0 = 360                             # clean paper the same width, left of them
patch = a[y0:y1, sx0:sx0 + w].copy()
band = 18
def col(img, xa, xb): return cv2.GaussianBlur(img[y0:y1, xa:xb].mean(axis=1)[:, None], (0, 0), 25)[:, 0]
dl = col(a, x0 - band, x0) - col(a, sx0 - band, sx0)                 # how the target's paper differs, left and right
dr = col(a, x1, x1 + band) - col(a, sx0 + w, sx0 + w + band)
t = np.linspace(0, 1, w)[None, :, None]
patch += dl[:, None, :] * (1 - t) + dr[:, None, :] * t
# feathered edge
f = 28
m = np.ones((y1 - y0, w), np.float32)
ramp = lambda n: (1 - np.cos(np.linspace(0, np.pi, n))) / 2
m[:f] *= ramp(f)[:, None]; m[-f:] *= ramp(f)[::-1, None]; m[:, :f] *= ramp(f)[None]; m[:, -f:] *= ramp(f)[None, ::-1]
reg = a[y0:y1, x0:x1]
a[y0:y1, x0:x1] = reg * (1 - m[..., None]) + patch * m[..., None]
cv2.imwrite(str(out), np.clip(a, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
print('written', out)
