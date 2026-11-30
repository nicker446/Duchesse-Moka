# Desktop relief: more paper below the frame (落合 2026-11-30, comment on the artifact: "拉长这个白色的画布，往下拉长").
# Appends EXTRA rows of the relief's own paper under the bottom edge: each column starts exactly as the last row looks and
# eases within a few rows into the smooth paper tone; grain is patched from blank paper between the beans and the frame.
# Run after tools/trim_relief.py. Safe to rerun: images already the extended height are left alone.
import pathlib, sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d
root = pathlib.Path(__file__).resolve().parent.parent
H0, EXTRA = 1308, 1210
H1 = H0 + EXTRA
ref = np.asarray(Image.open(root / 'site/base.jpg').convert('RGB')).astype(np.float32)
assert ref.shape[0] in (H0, H1), ref.shape

def grain(src, h, w, seed, P=48, step=24):
    g0 = src - gaussian_filter(src, (6, 6, 0) if src.ndim == 3 else 6)
    rng = np.random.default_rng(seed)
    win = np.outer(np.hanning(P), np.hanning(P)); win = win[..., None] if src.ndim == 3 else win
    shape = (h + 2 * P, w + 2 * P) + src.shape[2:]
    acc = np.zeros(shape, np.float32); ws = np.zeros(shape[:2] + ((1,) if src.ndim == 3 else ()), np.float32)
    for y in range(0, h + P, step):
        for x in range(0, w + P, step):
            sy = rng.integers(0, g0.shape[0] - P); sx = rng.integers(0, g0.shape[1] - P)
            q = g0[sy:sy + P, sx:sx + P]
            if rng.random() < .5: q = q[:, ::-1]
            acc[y:y + P, x:x + P] += q * win; ws[y:y + P, x:x + P] += win
    g = (acc / np.maximum(ws, 1e-6))[P // 2:P // 2 + h, P // 2:P // 2 + w]
    return g * g0.std() / max(g.std(), 1e-6)

def extend(a, kind, seed):
    a = a.astype(np.float32)
    w = a.shape[1]
    near = a[-3:].mean(0)                                         # the last rows, column by column
    near[:8], near[-8:] = near[8], near[-9]                       # the picture's outermost columns are darkened by its edge
    far = gaussian_filter1d(near, 40, axis=0, mode='nearest')     # the same light, smoothed sideways
    d = np.arange(EXTRA, dtype=np.float32)[:, None] if a.ndim == 2 else np.arange(EXTRA, dtype=np.float32)[:, None, None]
    k = np.exp(-d / 10)
    block = near[None] * k + far[None] * (1 - k)
    if kind == 'paper':                                           # base and side paper get grain; maps stay flat
        src = ref[1190:1250, 200:880] if a.ndim == 3 else ref[1190:1250, 200:880].mean(2)
        block = block + grain(src, EXTRA, w, seed) * (1 - np.exp(-d / 4))
    return np.concatenate([a, block])

def run(name, kind, seed):
    p = root / 'site' / name
    im = Image.open(p)
    if im.height == H1: return f'{name}: already {H1}'
    assert im.height == H0, (name, im.size)
    out = Image.fromarray(np.clip(extend(np.asarray(im), kind, seed) + .5, 0, 255).astype(np.uint8)).convert(im.mode)
    out.save(p, quality=92, subsampling=0)
    return f'{name}: {H0} -> {H1}'

if __name__ == '__main__':
    for name, kind, seed in [('base.jpg', 'paper', 3), ('wall_l.jpg', 'paper', 5), ('wall_r.jpg', 'paper', 7),
                             ('normal.jpg', 'flat', 0), ('mask.jpg', 'flat', 0), ('height.jpg', 'flat', 0)]:
        print(run(name, kind, seed))
