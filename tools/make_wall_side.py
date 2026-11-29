# site/wall_l.jpg, site/wall_r.jpg: plain paper that continues the relief sideways on wide screens.
# Grain: patches of the relief's own blank paper (below the chest, inside the frame), blended without seams.
# Light: at the join each row takes exactly the colour of the relief's outermost column (so the join is invisible),
# then within ~40 px it eases into a smooth paper tone (so the capes' shadows at the edge are not smeared sideways).
import pathlib, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, median_filter
root = pathlib.Path(__file__).resolve().parent.parent
a = np.asarray(Image.open(root / 'site/base.jpg').convert('RGB')).astype(np.float32)
H = a.shape[0]
src = a[1215:1360, 140:940]
grain_src = src - gaussian_filter(src, (6, 6, 0))
W, P, step = 1024, 128, 64
def grain(seed):
    rng = np.random.default_rng(seed)
    win = np.outer(np.hanning(P), np.hanning(P))[..., None]
    acc = np.zeros((H + 2 * P, W + 2 * P, 3), np.float32); ws = np.zeros((H + 2 * P, W + 2 * P, 1), np.float32)
    for y in range(0, H + P, step):
        for x in range(0, W + P, step):
            sy = rng.integers(0, grain_src.shape[0] - P); sx = rng.integers(0, grain_src.shape[1] - P)
            p = grain_src[sy:sy + P, sx:sx + P]
            if rng.random() < .5: p = p[:, ::-1]
            acc[y:y + P, x:x + P] += p * win; ws[y:y + P, x:x + P] += win
    g = (acc / np.maximum(ws, 1e-6))[P // 2:P // 2 + H, P // 2:P // 2 + W]
    return g * grain_src.std() / g.std()
def side(cols, flip, seed):
    near = a[:, cols].mean(1)                                  # the relief's outermost column, row by row
    far = gaussian_filter1d(median_filter(near[2:-2], (41, 1), mode='reflect'), 60, axis=0, mode='reflect')  # the same light, without the shadows
    far = np.pad(far, ((2, 2), (0, 0)), mode='edge')            # (the image's outermost rows are darkened by the JPEG edge)
    near[:2], near[-2:] = far[:2], far[-2:]
    d = np.arange(W, dtype=np.float32)                         # distance from the join
    w = np.exp(-d / 14)[None, :, None]
    img = near[:, None] * w + far[:, None] * (1 - w)
    g = grain(seed) * (1 - np.exp(-d / 6))[None, :, None]      # fade grain in so the join column is exact
    out = img + g
    return np.clip(out[:, ::-1] if flip else out, 0, 255).astype(np.uint8)
Image.fromarray(side(slice(0, 2), True, 7)).save(root / 'site/wall_l.jpg', quality=86, subsampling=0)
Image.fromarray(side(slice(-2, None), False, 11)).save(root / 'site/wall_r.jpg', quality=86, subsampling=0)
print('ok')
