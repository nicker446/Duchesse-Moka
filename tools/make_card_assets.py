# Pictures for the crest-click sequence (落合 2026-11-30: the four figure panels "appear like cards" after the crest is clicked).
#   site/base_plain.jpg   the desktop relief before any panel: the paper below the main frame is blank
#   site/base_frames.jpg  the panels' frames on that paper, no figures yet
#   site/cards/<name>_front.jpg, _back.jpg   each panel cut out (with figure / frame only), for the card-flip version
#   site/cards/rects.json  where each panel sits, in relief pixels and in % of the relief
# Run after tools/place_figures.py.
import json, pathlib, shutil, numpy as np, cv2
import place_figures as pf
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
Q = [cv2.IMWRITE_JPEG_QUALITY, 90, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]

plain = cv2.imread(str(root / 'build/no_figures/base.jpg'), cv2.IMREAD_COLOR)
full = cv2.imread(str(S / 'base.jpg'), cv2.IMREAD_COLOR)
H, W = full.shape[:2]
cv2.imwrite(str(S / 'base_plain.jpg'), plain, Q)

frames = plain.copy().astype(np.float32)
figs, boxes, _ = pf.layout()
for n, (x0, y0, bw, bh) in boxes.items():
    a, b = max(x0, 0), min(x0 + bw, W)
    frames[y0:y0 + bh, a:b] *= pf.frame_ratio(bw, bh)[:, a - x0:b - x0, None]
frames = np.clip(frames, 0, 255).astype(np.uint8)
cv2.imwrite(str(S / 'base_frames.jpg'), frames, Q)

(S / 'cards').mkdir(exist_ok=True)
rects = {}
for n, (x0, y0, bw, bh) in boxes.items():
    al = figs[n][0]; h, w = al.shape
    fx, fy = x0 + (bw - w) // 2, y0 + bh - pf.PAD - 3 - h       # where the figure sits (as place_figures puts it)
    cv2.imwrite(str(S / 'cards' / f'{n}_front.jpg'), full[y0:y0 + bh, x0:x0 + bw], Q)
    cv2.imwrite(str(S / 'cards' / f'{n}_back.jpg'), frames[y0:y0 + bh, x0:x0 + bw], Q)
    rects[n] = {'px': [x0, y0, bw, bh], 'fig': [fx, fy, w, h],
                'pct': [round(100 * x0 / W, 4), round(100 * y0 / H, 4), round(100 * bw / W, 4), round(100 * bh / H, 4)]}
(S / 'cards' / 'rects.json').write_text(json.dumps({'W': W, 'H': H, 'panels': rects}, indent=1))
print(json.dumps(rects))

# ---------- site/cardfx.jpg: what the effects need to know about the panels ----------
#   R  carving: figure or frame (0..1)        G  height of the carving (0..1), for light that moves over it
#   B  figure only (its silhouette)
from scipy import ndimage as nd
carve = np.zeros((H, W), np.float32); height = np.zeros((H, W), np.float32); figm = np.zeros((H, W), np.float32)
for n, (x0, y0, bw, bh) in boxes.items():
    a, b = max(x0, 0), min(x0 + bw, W)
    r = pf.frame_ratio(bw, bh)[:, a - x0:b - x0]
    fr = np.clip(np.abs(cv2.GaussianBlur(r, (0, 0), 1.0) - 1) * 14, 0, 1)                 # the frame's mouldings
    carve[y0:y0 + bh, a:b] = np.maximum(carve[y0:y0 + bh, a:b], fr)
    height[y0:y0 + bh, a:b] = np.maximum(height[y0:y0 + bh, a:b], cv2.GaussianBlur(fr, (0, 0), 1.6) * 0.45)
    al, shade = figs[n]; h, w = al.shape
    fx, fy = x0 + (bw - w) // 2, y0 + bh - pf.PAD - 3 - h
    inside = al > 0.5
    dist = nd.distance_transform_edt(inside)
    dome = np.sqrt(dist / max(dist.max(), 1))                                                 # rounded body, highest in the middle
    detail = cv2.GaussianBlur(shade, (0, 0), 1.2) - cv2.GaussianBlur(shade, (0, 0), 7)          # folds and features
    hf = np.clip(0.72 * dome + 0.9 * detail * inside + 0.12 * al, 0, 1)
    hf = cv2.GaussianBlur(hf.astype(np.float32), (0, 0), 1.0) * al
    sl = (slice(fy, fy + h), slice(fx, fx + w))
    height[sl] = np.maximum(height[sl], hf); carve[sl] = np.maximum(carve[sl], al); figm[sl] = np.maximum(figm[sl], al)
fxmap = np.dstack([figm, height, carve])                                                         # cv2 writes BGR
cv2.imwrite(str(S / 'cardfx.jpg'), np.clip(fxmap * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print('cardfx.jpg written')

# ---------- site/base_blank.jpg: the opening's blank sheet (落合: only the crest at first; the reader rubs the relief out) ----------
# the paper with nothing on it at all: the main relief's rows replaced by blank paper from further down, blended into the
# paper below over 40 rows
blank = plain.astype(np.float32).copy()
TOPR = 1320
blank[:TOPR] = plain[TOPR:2 * TOPR].astype(np.float32)
for y in range(TOPR - 40, TOPR):
    a = (y - (TOPR - 40)) / 40
    blank[y] = plain[TOPR + y].astype(np.float32) * (1 - a) + plain[y].astype(np.float32) * a if y >= 1308 else plain[TOPR + y]
cv2.imwrite(str(S / 'base_blank.jpg'), np.clip(blank, 0, 255).astype(np.uint8), Q)
print('base_blank.jpg written')
