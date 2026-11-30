# The figures 落合 makes for the paper below the relief (assets/figures/<name>.webp, white plaster on transparent),
# set into the desktop relief maps as part of the same plaster:
#   base.jpg    the figure's own light and shade multiplied onto the paper under it
#   mask.jpg    R = its silhouette (the pointer turns it bronze like the figures above), G = its coffee beans (bean gold)
#   normal.jpg  surface normal read from its shading (lit from the upper left), so the pointer's lamp moves over it
# Layout (落合's sketch, assets/figures/layout_sketch_2026-11-30.jpg): four rectangles in a pinwheel, no frames:
#   top left landscape, top right portrait, bottom right landscape, bottom left portrait, a small square left in the middle.
# Run last in pipeline/build.sh (after clean_relief.py). It draws onto the maps, so run it on fresh maps only.
import pathlib, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
root = pathlib.Path(__file__).resolve().parent.parent

# the block, in the desktop relief's pixels (1086 wide): about the width inside the frame, starting below its bottom edge
BX, BY, BW, BH, GAP = 118, 1350, 850, 780, 26
SLOTS = {   # x0, y0, x1, y1 as shares of the block
    'top_left':     (0.00, 0.00, 0.62, 0.33),
    'top_right':    (0.62, 0.00, 1.00, 0.66),
    'bottom_right': (0.35, 0.66, 1.00, 1.00),
    'bottom_left':  (0.00, 0.33, 0.35, 1.00),
}
FIGURES = [   # name, slot, and where its coffee beans are (a box in the figure's own pixels), if any
    ('apollo', 'top_left', (1380, 0, 1672, 340)),          # faces right, into the middle
    ('urn_goddess', 'top_right', None),                    # faces left, into the middle
    ('athena', 'bottom_right', None),                      # head on the left, toward the middle
    ('dionysus', 'bottom_left', None),                     # faces right, into the middle
]
# v48 (落合: too small, too loose): composed by hand in the sketch's pinwheel order, larger and interlocking.
# name -> (left, top, height) in relief pixels; the figure's own blank areas (drapery, scales) fill each other's gaps.
PLACE = {
    'apollo':      (58, 1318, 352),
    'urn_goddess': (676, 1300, 712),
    'dionysus':    (64, 1694, 640),
    'athena':      (448, 1994, 320),
}
# 落合 2026-11-30: no pointer metal on these figures for now (an editable panel for it comes later).
# True writes their silhouette and beans into mask.jpg (R/G) and their normals into normal.jpg, as in v46.
METAL = False

def slot_px(slot):
    x0, y0, x1, y1 = SLOTS[slot]
    g = GAP / 2
    return (BX + x0 * BW + (g if x0 > 0 else 0), BY + y0 * BH + (g if y0 > 0 else 0),
            BX + x1 * BW - (g if x1 < 1 else 0), BY + y1 * BH - (g if y1 < 1 else 0))

def place(name, slot, beans, base, mask, normal, over=1.0):
    im = Image.open(root / 'assets/figures' / f'{name}.webp').convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255
    ys, xs = np.where(a[..., 3] > 0.03)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    bx = (beans[0] - xs.min(), beans[1] - ys.min(), beans[2] - xs.min(), beans[3] - ys.min()) if beans else None
    if name in PLACE:                                                 # hand-composed (v48)
        px, py, h = PLACE[name]; s = h / a.shape[0]; w = max(1, round(a.shape[1] * s))
    else:                                                             # fit the sketch's slot, never stretched
        x0, y0, x1, y1 = slot_px(slot)
        s = min(over * (x1 - x0) / a.shape[1], (y1 - y0) / a.shape[0])
        w, h = max(1, round(a.shape[1] * s)), max(1, round(a.shape[0] * s))
        px, py = round(x0 + (x1 - x0 - w) / 2), round(y0 + (y1 - y0 - h) / 2)
        if w > x1 - x0: px = round(x0) if x0 - BX < BW / 2 else round(x1 - w)
    # premultiplied resize keeps the edge clean
    pm = np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]])
    pm = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA)
    al = np.clip(pm[..., 3], 0, 1); rgb = pm[..., :3] / np.maximum(al[..., None], 1e-4)
    # shading: the figure's brightest plaster sits on the paper's own tone
    lum = rgb.mean(2); white = np.percentile(lum[al > .9], 97)
    shade = np.clip(lum / white, 0, 1.15)[..., None]                    # brightness only: the paper keeps its own warm colour
    sl = (slice(py, py + h), slice(px, px + w))
    paper = base[sl].astype(np.float32)
    base[sl] = np.clip(paper * (1 - al[..., None]) + paper * shade * al[..., None], 0, 255)
    if not METAL:
        print(f'{name}: {w}x{h} at ({px},{py}) in {slot}'); return
    # silhouette -> R; beans -> G
    m = mask[sl].astype(np.float32)
    m[..., 2] = np.maximum(m[..., 2], al * 255)                      # cv2 is BGR: index 2 = R
    if bx:
        bm = np.zeros_like(al)
        lab, n = nd.label(al > .5)
        for i in range(1, n + 1):
            yy, xx = np.where(lab == i)
            cx, cy = xx.mean() / s, yy.mean() / s
            if bx[0] <= cx <= bx[2] and bx[1] <= cy <= bx[3] and len(xx) < 0.02 * al.size: bm[lab == i] = 1
        bm = cv2.GaussianBlur(bm, (0, 0), 0.8) * al
        m[..., 1] = np.maximum(m[..., 1], bm * 255)
    mask[sl] = np.clip(m, 0, 255)
    # normal from the shading: what is brighter than its surroundings faces the light (upper left)
    L = cv2.GaussianBlur(lum.astype(np.float32), (0, 0), 1.0)
    hp = L - cv2.GaussianBlur(L, (0, 0), 10)
    k = 4.0 / max(white, 1e-3)
    nx, ny = -0.707 * hp * k, -0.707 * hp * k                        # image y down: the light's y is up, so both negative here
    nrm = np.dstack([nx, -ny, np.ones_like(nx)])                      # r = x (right), g = y (up), b = z, as the relief's normal map
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    enc = (nrm * .5 + .5) * 255                                       # RGB
    enc = enc[..., ::-1]                                              # to BGR
    n0 = normal[sl].astype(np.float32)
    normal[sl] = np.clip(n0 * (1 - al[..., None]) + enc * al[..., None], 0, 255)
    print(f'{name}: {w}x{h} at ({px},{py}) in {slot}')

if __name__ == '__main__':
    paths = {k: root / 'site' / f'{k}.jpg' for k in ('base', 'mask', 'normal')}
    maps = {k: cv2.imread(str(p), cv2.IMREAD_COLOR) for k, p in paths.items()}
    assert maps['base'].shape[0] >= BY + BH, maps['base'].shape
    for name, slot, beans, *over in FIGURES:
        place(name, slot, beans, maps['base'], maps['mask'], maps['normal'], over[0] if over else 1.0)
    for k, p in paths.items():
        cv2.imwrite(str(p), maps[k], [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
