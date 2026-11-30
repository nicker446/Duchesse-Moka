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
TUNE = {'dionysus': {'thr': .019, 'close': 5}, 'apollo': {'thr': .02, 'close': 4, 'keep_big_holes': True}, 'aphrodite': {'thr': .02, 'close': 4}}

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

import cv2

def snap(rgb, L, m, allowed):
    """Move the rough mask's edge onto the emblem's real outline: a watershed between 'surely emblem' and 'surely paper',
    run on the picture with its light and shade drawn up, so the boundary settles on the strongest edge in between."""
    fg = nd.binary_erosion(m, iterations=6)
    bg = ~nd.binary_dilation(m, iterations=9) | ~allowed
    markers = np.zeros(L.shape, np.int32); markers[bg] = 1; markers[fg] = 2
    g = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply((np.clip(L, 0, 1) * 255).astype(np.uint8))
    g = cv2.GaussianBlur(g, (0, 0), 0.8)
    cv2.watershed(cv2.cvtColor(g, cv2.COLOR_GRAY2BGR), markers)
    out = markers == 2
    out = nd.binary_fill_holes(out) & ~(nd.binary_fill_holes(out) & ~out & big_holes(out))
    return out & allowed

def big_holes(m):
    holes = nd.binary_fill_holes(m) & ~m
    lab, n = nd.label(holes)
    if not n: return holes
    sz = nd.sum(holes, lab, range(1, n + 1))
    return np.isin(lab, [i + 1 for i, v in enumerate(sz) if v >= 0.004 * m.size])

def trace(m, sigma=2.2, ss=4):
    """Like a pen tool: follow each outline, smooth it into an even curve, and fill it back in, anti-aliased."""
    h, w = m.shape
    cs, hier = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    big = np.zeros((h * ss, w * ss), np.uint8)
    if hier is None: return np.zeros((h, w), np.float32)
    for i, c in enumerate(cs):
        pts = c[:, 0, :].astype(np.float32)
        if len(pts) < 12: continue
        k = max(3, int(sigma * 3))
        pad = np.concatenate([pts[-k:], pts, pts[:k]])
        pts = np.stack([nd.gaussian_filter1d(pad[:, j], sigma)[k:-k] for j in (0, 1)], 1)
        poly = np.round((pts + .5) * ss - .5).astype(np.int32)
        hole = hier[0][i][3] >= 0
        cv2.fillPoly(big, [poly], 0 if hole else 255, lineType=cv2.LINE_8)
    # outer shapes first, then holes on top (fillPoly order above already respects CCOMP: parents come before children)
    small = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return small

def outline(name, rgb, A, mask):
    """Check image: the card at 2x with the foil edge drawn in red."""
    h, w = mask.shape
    vis = (np.dstack([rgb * A[..., None] + .23 * (1 - A[..., None])]) * 255).astype(np.uint8)
    vis = cv2.resize(vis, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
    mk = cv2.resize(mask, (w * 2, h * 2), interpolation=cv2.INTER_LINEAR)
    edge = (mk > .5).astype(np.uint8)
    edge = edge - cv2.erode(edge, np.ones((3, 3), np.uint8))
    vis[edge > 0] = (230, 40, 40)
    Image.fromarray(vis).save(chk / f'{name}_edge.png')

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
        # the emblem: wherever the paper is clearly lighter or darker than the flat paper around it (the relief's lit and shaded
        # faces), closed up, then every outline it draws is filled. Gaps between parts stay paper because nothing closes them.
        cfg = TUNE.get(name, {})
        inner = nd.distance_transform_edt(A > .5) > w * .062      # keep clear of the embossed inner border
        Ls = cv2.GaussianBlur(L, (0, 0), 1.3)
        paper = nd.median_filter(np.where(inner, L, np.median(L[inner])), size=41)
        m = (np.abs(Ls - paper) > cfg.get('thr', .028)) & inner
        m[p0 - int(h * .025):] = False
        m[:int(h * .1)] = False
        m = nd.binary_closing(m, iterations=cfg.get('close', 3))
        if cfg.get('keep_big_holes'):
            m = m | (nd.binary_fill_holes(m) & ~m & ~big_holes(m))   # small gaps filled, open spaces (inside the lyre) stay paper
        else:
            m = nd.binary_fill_holes(m)
        lab, nlab = nd.label(m)
        if nlab:
            sz = nd.sum(m, lab, range(1, nlab + 1))
            m = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 400])
        m = nd.binary_opening(m, iterations=1) & inner
        m = nd.binary_erosion(m, iterations=2)    # off the cast shadow, onto the relief's own edge
        mask = trace(m) * (A > .5)
        outline(name, rgb, A, mask)
        print(name, 'plaque rows', p0, p1, 'centre', round((p0 + p1) / 2 / h, 3), 'foil share', round(float(mask.mean()), 3))
    nm = np.dstack([(n * .5 + .5), mask])
    Image.fromarray((nm * 255 + .5).astype(np.uint8)).save(out / f'{name}_nm.webp', quality=92, method=6)
    # check: the card with the foil area tinted gold
    vis = rgb * (1 - mask[..., None] * .55) + np.array([.85, .62, .2]) * mask[..., None] * .55
    vis = np.dstack([vis, A])
    bg = Image.new('RGBA', (w, h), (60, 60, 60, 255)); bg.alpha_composite(Image.fromarray((vis * 255).astype(np.uint8)))
    bg.convert('RGB').resize((w // 2, h // 2)).save(chk / f'{name}.png')
print('ok')
