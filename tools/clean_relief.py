# Desktop relief, after tools/trim_relief.py: the inner frame's two short vertical lines in each lower corner (below the
# figures' hems) lost their lower half when the blank band was cut out, and read as stray rectangular bumps (落合 2026-11-30).
# Paint them out: the paper's own tone filled in from around them, its grain laid back from a blank patch, edges feathered.
# base.jpg gets tone + grain; normal.jpg and mask.jpg are filled from either side, so the pointer finds no line and no metal. Safe to rerun.
import pathlib, numpy as np, cv2
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
BOXES = [(88, 1117, 124, 1206, 84, 140), (955, 1126, 990, 1206, 950, 996), (972, 1115, 990, 1130, 968, 996)]   # x0, y0, x1, y1, and the paper columns either side to take the tone from
GRAIN = (420, 1340)                                           # top-left of a blank paper patch (the paper added below the frame)

def region(shape):
    m = np.zeros(shape[:2], np.float32)
    for x0, y0, x1, y1, *_ in BOXES: m[y0:y1, x0:x1] = 1
    return m

def clean(path, grain):
    a = cv2.imread(str(path), cv2.IMREAD_COLOR).astype(np.float32)
    blur = cv2.GaussianBlur(a, (0, 0), 1.5)
    out = a.copy()
    for x0, y0, x1, y1, xl, xr in BOXES:
        # tone: row by row, a straight blend between the paper just left and just right (nothing is carried down from above)
        L = blur[y0:y1, xl - 1:xl + 2].mean(1); R = blur[y0:y1, xr - 1:xr + 2].mean(1)
        t = ((np.arange(x0, x1) - xl) / (xr - xl))[None, :, None]
        tone = L[:, None] * (1 - t) + R[:, None] * t
        if grain:
            gx, gy = GRAIN; patch = a[gy:gy + (y1 - y0), gx:gx + (x1 - x0)]
            tone = tone + patch - cv2.GaussianBlur(patch, (0, 0), 4)
        out[y0:y1, x0:x1] = tone
    soft = cv2.GaussianBlur(region(a.shape), (0, 0), 2.0)[..., None]
    res = a * (1 - soft) + out * soft
    cv2.imwrite(str(path), np.clip(res + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])

if __name__ == '__main__':
    clean(root / 'site/base.jpg', True)
    clean(root / 'site/normal.jpg', False)
    clean(root / 'site/mask.jpg', False)      # nor any metal: the mask takes the paper's value from either side
    print('ok')
