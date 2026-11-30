# Desktop relief: the frame's bottom edge comes up to just below the beans on the ground (落合 2026-11-30).
# Rows CUT0..CUT1 of the 1086 x 1448 frame are plain paper between the outer frame lines; they are taken out and the
# two sides meet in a short cross-fade. Applied to every desktop map that is aligned row for row with the relief.
# Safe to rerun: images already 1308 rows tall are left alone. pipeline/build.sh calls it after make_wall_side.py.
import pathlib, sys, numpy as np
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
CUT0, CUT1, F, H0 = 1195, 1335, 16, 1448
H1 = H0 - (CUT1 - CUT0)

def trim(a):
    a = a.astype(np.float32)
    w = np.linspace(0, 1, F)[:, None] if a.ndim == 2 else np.linspace(0, 1, F)[:, None, None]
    seam = a[CUT0 - F:CUT0] * (1 - w) + a[CUT1 - F:CUT1] * w
    return np.concatenate([a[:CUT0 - F], seam, a[CUT1:]])

def run(path):
    im = Image.open(path)
    if im.height == H1: return f'{path.name}: already {H1}'
    assert im.height == H0, (path, im.size)
    out = Image.fromarray(np.clip(trim(np.asarray(im)) + .5, 0, 255).astype(np.uint8)).convert(im.mode)
    out.save(path, quality=92, subsampling=0) if path.suffix == '.jpg' else out.save(path)
    return f'{path.name}: {H0} -> {out.height}'

if __name__ == '__main__':
    names = sys.argv[1:] or ['base.jpg', 'normal.jpg', 'mask.jpg', 'height.jpg', 'wall_l.jpg', 'wall_r.jpg']
    for n in names: print(run(root / 'site' / n))
