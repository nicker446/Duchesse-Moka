# White blind-embossed cards (assets/cards3/dm3_<god>.png, ChatGPT, on black) ->
#   site/cards/<god>.webp     the card, transparent around its die-cut edge
#   site/cards/<god>_nm.webp  RGB = surface normal read from the paper's own shading, A = where the foil goes (the emblem)
# The foil is not in the picture: the page lays metal into the mask and lights it from the pointer.
# Writes a check image per card to build/cards3_check/.
import pathlib, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
root = pathlib.Path(__file__).resolve().parent.parent
out = root / 'site/cards'; out.mkdir(exist_ok=True)
chk = root / 'build/cards3_check'; chk.mkdir(parents=True, exist_ok=True)
H = 960
# per card tweaks: detail threshold, extra rows to leave out at the top of the emblem zone
TUNE = {'aphrodite': {'pct': 38, 'close': 9}, 'zeus': {'pct': 58, 'close': 3}, 'hermes': {'pct': 55, 'close': 4, 'x': .065}}

def cut(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
    L = a.max(2)
    solid = nd.binary_fill_holes(nd.binary_opening(L > .25, iterations=2))
    soft = np.clip((L - .04) / .5, 0, 1)
    alpha = np.where(solid, 1.0, soft * (nd.gaussian_filter(solid.astype(np.float32), 2) > .02))
    rgb = np.clip(a / np.maximum(alpha[..., None], 1e-3), 0, 1)
    ys, xs = np.where(alpha > .02)
    y0, y1, x0, x1 = ys.min() - 4, ys.max() + 5, xs.min() - 4, xs.max() + 5
    img = Image.fromarray((np.dstack([rgb, alpha])[y0:y1, x0:x1] * 255 + .5).astype(np.uint8))
    return img.resize((round(img.width * H / img.height), H), Image.LANCZOS)

def plaque_row(L, A):
    # the blank plaque: the strongest pair of horizontal edges in the lower third, centre columns
    h, w = L.shape
    band = L[int(h * .66):int(h * .93), int(w * .3):int(w * .7)]
    gy = np.abs(np.diff(nd.gaussian_filter(band, 1), axis=0)).mean(1)
    rows = np.argsort(gy)[::-1]
    top = rows[0]; bot = next((r for r in rows[1:] if abs(r - top) > 25), top)
    a, b = sorted([top, bot])
    return (int(h * .66) + a, int(h * .66) + b)

for p in sorted((root / 'assets/cards3').glob('dm3_*.png')):
    name = p.stem.replace('dm3_', '')
    im = cut(p); im.save(out / f'{name}.webp', quality=88, method=6)
    a = np.asarray(im).astype(np.float32) / 255
    rgb, A = a[..., :3], a[..., 3]
    L = rgb @ np.array([.299, .587, .114], np.float32)
    L = np.where(A > .5, L, np.median(L[A > .5]))
    h, w = L.shape
    # --- normal from shading: lit from the upper left, so what is brighter than its surroundings faces the upper left
    s = nd.gaussian_filter(L - nd.gaussian_filter(L, 14), 1.0)
    k = 7.0
    nx, ny = -0.707 * s * k, 0.707 * s * k              # x right, y up (texture space)
    nz = np.ones_like(s)
    n = np.dstack([nx, ny, nz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    # --- foil mask: the emblem, i.e. the busy relief between the inner border and the plaque
    if name == 'back':
        mask = np.zeros_like(L)
    else:
        p0, p1 = plaque_row(L, A)
        det = nd.gaussian_filter(np.abs(L - nd.gaussian_filter(L, 6)), 3)
        thr = np.percentile(det[A > .5], TUNE.get(name, {}).get('pct', 50))
        roi = np.zeros_like(L, bool)
        xm = TUNE.get(name, {}).get('x', .14)
        roi[int(h * .13):p0 - int(h * .03), int(w * xm):int(w * (1 - xm))] = True
        inner = nd.distance_transform_edt(A > .5) > w * .062      # keep clear of the embossed inner border
        m = (det > thr) & roi & inner
        m = nd.binary_closing(m, iterations=TUNE.get(name, {}).get('close', 5))
        # fill only small holes (gaps in the carving); open spaces like the inside of the lyre stay paper
        holes = nd.binary_fill_holes(m) & ~m
        hl, hn = nd.label(holes)
        if hn:
            hs = nd.sum(holes, hl, range(1, hn + 1))
            m = m | np.isin(hl, [i + 1 for i, v in enumerate(hs) if v < 0.004 * h * w])
        m = nd.binary_opening(m, iterations=2)
        lab, nlab = nd.label(m)
        if nlab:
            sizes = nd.sum(m, lab, range(1, nlab + 1))
            keep = [i + 1 for i, sz in enumerate(sizes) if sz > 0.12 * sizes.max()]
            m = np.isin(lab, keep)
        m = nd.binary_dilation(m, iterations=2) & inner
        mask = np.clip(nd.gaussian_filter(m.astype(np.float32), 1.4), 0, 1) * (A > .5)
        print(name, 'plaque rows', p0, p1, 'centre', round((p0 + p1) / 2 / h, 3), 'foil share', round(float(mask.mean()), 3))
    nm = np.dstack([(n * .5 + .5), mask])
    Image.fromarray((nm * 255 + .5).astype(np.uint8)).save(out / f'{name}_nm.webp', quality=92, method=6)
    # check: the card with the foil area tinted gold
    vis = rgb * (1 - mask[..., None] * .55) + np.array([.85, .62, .2]) * mask[..., None] * .55
    vis = np.dstack([vis, A])
    bg = Image.new('RGBA', (w, h), (60, 60, 60, 255)); bg.alpha_composite(Image.fromarray((vis * 255).astype(np.uint8)))
    bg.convert('RGB').resize((w // 2, h // 2)).save(chk / f'{name}.png')
print('ok')
