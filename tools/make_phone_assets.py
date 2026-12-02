# The phone layout of the choose page (落合 2026-12-01: "重排成手机版式"). The main relief and the Apollo panel stay exactly
# as on the desktop; below them the two panels that sit side by side on the desktop are stacked, one per row, at the full
# width and with their figures 1.5 times as large; Athena follows. Every map the page reads gets a phone copy (<name>_p.*):
#   base_p, base_plain_p, base_frames_p, base_blank_p   the pictures (frames and figures drawn on the paper as on the desktop)
#   normal_p, mask_p, height_p, opening_objects_p        the lower page is plain paper in these, as on the desktop
#   cardfx_p    R carving, G height, B figure (as tools/make_card_assets.py)
#   gold_p.png  R where the gold goes (落合's painting moved with each figure), G/B the order it fills and leaves
#   cards/rects_p.json, cards/gold_p.json   where the panels and the gold stations are
# Run after tools/make_gold_assets.py.
import json, pathlib, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
import place_figures as pf
from make_gold_assets import flow_order
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
R = json.loads((S / 'cards/rects.json').read_text()); W, H, P = R['W'], R['H'], R['panels']
Q = [cv2.IMWRITE_JPEG_QUALITY, 90, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
KEEP = P['apollo']['px'][1] + P['apollo']['px'][3]          # rows kept as they are: the main relief and Apollo (1796)
BIG = 1.5                                                   # the two narrow panels' figures, enlarged
X0, BW = pf.LEFT0, pf.ROW_W

def figure(n, k):
    a = np.asarray(Image.open(root / 'assets/figures' / f'{n}.webp').convert('RGBA')).astype(np.float32) / 255
    ys, xs = np.where(a[..., 3] > 0.03)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = pf.HEAD * k / pf.HEADS[n]
    w, h = round(a.shape[1] * s), round(a.shape[0] * s)
    pm = cv2.resize(np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]]), (w, h), interpolation=cv2.INTER_AREA)
    al = np.clip(pm[..., 3], 0, 1); rgb = pm[..., :3] / np.maximum(al[..., None], 1e-4)
    lum = rgb.mean(2); white = np.percentile(lum[al > .9], 97)
    return al, np.clip(lum / white, 0, 1.15)

# ---------- the layout ----------
LOW = [('dionysus', BIG), ('urn_goddess', BIG), ('athena', 1.0)]
figs, boxes, y = {}, {}, KEEP
for n, k in LOW:
    al, sh = figure(n, k); figs[n] = (al, sh)
    bh = al.shape[0] + 2 * pf.PAD + 6
    boxes[n] = (X0, y, BW, bh); y += bh
HP = y + (H - (P['athena']['px'][1] + P['athena']['px'][3]))  # the same paper below the last panel as on the desktop
fig_at = {}
for n, (x0, y0, bw, bh) in boxes.items():
    h, w = figs[n][0].shape
    fig_at[n] = (x0 + (bw - w) // 2, y0 + bh - pf.PAD - 3 - h, w, h)
print('phone relief', W, 'x', HP, {n: boxes[n] for n in boxes})

def extend(img, flip_y_normal=False):
    """the desktop map, carried on below its last row as its own mirror image (plain paper either way)"""
    out = np.concatenate([img, img[::-1]], 0)[:HP].copy()
    if flip_y_normal: out[H:, ..., 1] = 255 - out[H:, ..., 1]          # mirrored: the normal's up (G, in BGR index 1) turns over
    return out

rd = lambda f, flag=cv2.IMREAD_COLOR: cv2.imread(str(S / f), flag)
plain = extend(rd('base_plain.jpg')).astype(np.float32)
frames = plain.copy(); base = plain.copy()
for name, arr in [('base_frames.jpg', frames), ('base.jpg', base)]:
    arr[:KEEP] = rd(name)[:KEEP]
for n, (x0, y0, bw, bh) in boxes.items():
    r = pf.frame_ratio(bw, bh)[..., None]
    frames[y0:y0 + bh, x0:x0 + bw] *= r
    base[y0:y0 + bh, x0:x0 + bw] *= r
    al, sh = figs[n]; fx, fy, w, h = fig_at[n]
    base[fy:fy + h, fx:fx + w] *= 1 - al[..., None] + sh[..., None] * al[..., None]
blank = plain.copy(); blank[:KEEP] = rd('base_blank.jpg')[:KEEP]
for name, arr in [('base_plain_p.jpg', plain), ('base_frames_p.jpg', frames), ('base_p.jpg', base), ('base_blank_p.jpg', blank)]:
    cv2.imwrite(str(S / name), np.clip(arr + .5, 0, 255).astype(np.uint8), Q)

normal = extend(rd('normal.jpg'), True)
cv2.imwrite(str(S / 'normal_p.jpg'), normal, Q)
mask = extend(rd('mask.jpg')); mask[KEEP:] = 0
cv2.imwrite(str(S / 'mask_p.jpg'), mask, Q)
height = extend(rd('height.jpg', cv2.IMREAD_GRAYSCALE))
cv2.imwrite(str(S / 'height_p.jpg'), height, [cv2.IMWRITE_JPEG_QUALITY, 95])
obj = np.zeros((HP, W, 3), np.uint8); obj[:KEEP] = rd('opening_objects.png')[:KEEP]
cv2.imwrite(str(S / 'opening_objects_p.png'), obj)

# ---------- cardfx (as tools/make_card_assets.py) ----------
fx = np.zeros((HP, W, 3), np.float32); fx[:KEEP] = rd('cardfx.jpg')[:KEEP].astype(np.float32) / 255
figm, hgt, carve = fx[..., 0], fx[..., 1], fx[..., 2]                   # BGR: B figure, G height, R carving
for n, (x0, y0, bw, bh) in boxes.items():
    r = pf.frame_ratio(bw, bh)
    fr = np.clip(np.abs(cv2.GaussianBlur(r, (0, 0), 1.0) - 1) * 14, 0, 1)
    carve[y0:y0 + bh, x0:x0 + bw] = np.maximum(carve[y0:y0 + bh, x0:x0 + bw], fr)
    hgt[y0:y0 + bh, x0:x0 + bw] = np.maximum(hgt[y0:y0 + bh, x0:x0 + bw], cv2.GaussianBlur(fr, (0, 0), 1.6) * 0.45)
    al, shade = figs[n]; fxx, fy, w, h = fig_at[n]
    inside = al > 0.5
    dist = nd.distance_transform_edt(inside)
    dome = np.sqrt(dist / max(dist.max(), 1))
    detail = cv2.GaussianBlur(shade, (0, 0), 1.2) - cv2.GaussianBlur(shade, (0, 0), 7)
    hf = np.clip(0.72 * dome + 0.9 * detail * inside + 0.12 * al, 0, 1)
    hf = cv2.GaussianBlur(hf.astype(np.float32), (0, 0), 1.0) * al
    sl = (slice(fy, fy + h), slice(fxx, fxx + w))
    hgt[sl] = np.maximum(hgt[sl], hf); carve[sl] = np.maximum(carve[sl], al); figm[sl] = np.maximum(figm[sl], al)
cv2.imwrite(str(S / 'cardfx_p.jpg'), np.clip(fx * 255 + .5, 0, 255).astype(np.uint8), Q)

# ---------- the gold ----------
# each figure's painted gold moves with the figure: desktop figure rect -> phone figure rect
gd = np.asarray(Image.open(S / 'gold.png').convert('RGB')).astype(np.float32) / 255
gold = np.zeros((HP, W), np.float32); gold[:KEEP] = gd[:KEEP, :, 0]
def to_phone(n, x, y):
    dx, dy, dw, dh = P[n]['fig']; px, py, pw, ph = fig_at[n]
    return (px + (x - dx) * pw / dw, py + (y - dy) * ph / dh)
for n in boxes:
    dx, dy, dw, dh = P[n]['fig']; px, py, pw, ph = fig_at[n]
    src = gd[dy:dy + dh, dx:dx + dw, 0]
    gold[py:py + ph, px:px + pw] = np.maximum(gold[py:py + ph, px:px + pw], cv2.resize(src, (pw, ph), interpolation=cv2.INTER_LINEAR))
fill = np.ones((HP, W), np.float32); drain = np.ones((HP, W), np.float32)
fill[:KEEP] = gd[:KEEP, :, 1]; drain[:KEEP] = gd[:KEEP, :, 2]
ath_top = boxes['athena'][1]
STATIONS = [
    {'name': 'crest', 'anchor': 0},
    {'name': 'pile', 'anchor': 400, 'rows': (0, 1276), 'entry': [(583, 712)], 'exit': [(583, 800)]},
    {'name': 'apollo', 'anchor': 900, 'rows': (1276, KEEP), 'entry': [(643, 1341)], 'exit': [(612, 1452), (872, 1468)]},
    {'name': 'middle', 'anchor': 1600, 'rows': (KEEP, ath_top),
     'entry': [to_phone('dionysus', 449, 1937), to_phone('urn_goddess', 794 + pf.NUDGE.get('urn_goddess', 0), 1958)],
     'exit': [to_phone('dionysus', 405, 2080), to_phone('urn_goddess', 801 + pf.NUDGE.get('urn_goddess', 0), 2040)]},
    {'name': 'athena', 'anchor': 2050, 'rows': (ath_top, HP), 'entry': [to_phone('athena', 469, 2681)], 'exit': [to_phone('athena', 469, 2681)]},
]
rng = np.random.default_rng(7)
for st in STATIONS[3:]:
    r0, r1 = st['rows']
    e = [(x, y - r0) for x, y in st['entry']]; x_ = [(x, y - r0) for x, y in st['exit']]
    fill[r0:r1] = flow_order(gold[r0:r1], e, rng)
    drain[r0:r1] = flow_order(gold[r0:r1], x_, rng, downhill=False)
Image.fromarray(np.clip(np.dstack([gold, fill, drain]) * 255 + .5, 0, 255).astype(np.uint8)).save(S / 'gold_p.png', optimize=True)
for st in STATIONS:
    for k in ('entry', 'exit'):
        if k in st: st[k] = [[round(x), round(y)] for x, y in st[k]]
(S / 'cards/gold_p.json').write_text(json.dumps({'stations': STATIONS, 'streams': []}))

rects = {'apollo': P['apollo']}
for n, (x0, y0, bw, bh) in boxes.items():
    rects[n] = {'px': [x0, y0, bw, bh], 'fig': list(fig_at[n]),
                'pct': [round(100 * x0 / W, 4), round(100 * y0 / HP, 4), round(100 * bw / W, 4), round(100 * bh / HP, 4)]}
rects['apollo'] = dict(P['apollo'], pct=[round(100 * P['apollo']['px'][0] / W, 4), round(100 * P['apollo']['px'][1] / HP, 4),
                                         round(100 * P['apollo']['px'][2] / W, 4), round(100 * P['apollo']['px'][3] / HP, 4)])
(S / 'cards/rects_p.json').write_text(json.dumps({'W': W, 'H': HP, 'panels': rects}, indent=1))
print('phone maps written; athena from row', ath_top)
