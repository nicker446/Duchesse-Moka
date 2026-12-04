# Where the gold goes as the visitor reads down the page (落合 2026-11-30): the crest at the top -> the beans in the chest ->
# Apollo's sun and the beans at his hand -> Dionysus's scales and the goddess's urn -> the beans in Athena's arms.
#   site/gold.png   R = the gilded parts (the pile and spilled beans included), G = the order they fill in (0 first .. 1 last),
#                   from where the pour lands, liquid-like: running down is cheaper than running up, with a little noise
#   site/cards/gold.json   the stations (their scroll anchors and pour points) and the streams between them, in relief pixels
# Masks of the parts are drawn on the original figure pictures (polygons and rings over the figure's own alpha).
# Run after tools/make_card_assets.py.
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent)); import layout_params as _lp
_LT = lambda x, y: tuple(int(round(v)) for v in _lp.T(x, y))
import json, pathlib, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
import place_figures as pf
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
R = json.loads((S / 'cards/rects.json').read_text()); W, H, P = R['W'], R['H'], R['panels']

def alpha(n):
    return np.asarray(Image.open(root / 'assets/figures' / f'{n}.webp').convert('RGBA'))[..., 3].astype(np.float32) / 255

def poly(shape, pts):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(np.float32)

def parts(n):
    """the gilded parts of one figure, in its original picture's pixels"""
    a = alpha(n); h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w]
    if n == 'apollo':
        r = np.hypot(xx - 970, yy - 210)                                                # the disc's rim (r 112-130) and the rays
        sun = (r > 112) & (r < 258) & (yy < 300) & ~((xx < 870) & (yy > 252)) & ~((xx < 1085) & (yy > 278))   # not the ribbon or the shoulder
        lab, k = nd.label(a > 0.4)
        beans = np.zeros_like(a, bool)
        for i in range(1, k + 1):
            ys, xs = np.where(lab == i)
            if xs.min() > 1400 and ys.max() < 330 and len(xs) < 40000: beans |= lab == i   # the four beans floating by his hand
        m = (sun | beans).astype(np.float32)
    elif n == 'dionysus':
        s = 0.7601935
        m = poly(a.shape, [(x / s, y / s) for x, y in [(655, 128), (705, 128), (708, 192), (792, 200), (810, 418), (512, 425), (512, 330), (566, 300), (590, 222), (640, 196)]])
    elif n == 'urn_goddess':                                                            # the urn and the beans in its mouth, not her hands
        m = poly(a.shape, [(300, 318), (330, 302), (370, 298), (405, 310), (420, 335), (426, 352), (432, 372), (462, 405), (477, 438),
                           (475, 470), (462, 498), (445, 512), (360, 512), (330, 518), (302, 504), (284, 472), (276, 432), (282, 396),
                           (298, 372), (291, 356), (279, 346), (286, 330)])
    else:                                                                               # the beans in Athena's arms, not her hands
        m = poly(a.shape, [(378, 540), (392, 505), (425, 478), (455, 462), (505, 452), (520, 432), (545, 421), (580, 428), (600, 450),
                           (622, 470), (605, 505), (590, 530), (560, 548), (505, 558), (470, 570), (430, 572), (395, 565)])
    return cv2.GaussianBlur(m, (0, 0), 1.2) * a

def place(n, m):
    """the part mask, scaled and put where place_figures puts the figure"""
    a = alpha(n); ys, xs = np.where(a > 0.03)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    sc = pf.HEAD / pf.HEADS[n]
    w, h = round(m.shape[1] * sc), round(m.shape[0] * sc)
    fx, fy, fw, fh = P[n]['fig']
    assert (fw, fh) == (w, h), (n, fw, fh, w, h)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA), fx, fy, sc, xs.min(), ys.min()

if __name__ == '__main__':
    gold = np.zeros((H, W), np.float32)
    info = {}
    for n in ['apollo', 'dionysus', 'urn_goddess', 'athena']:
        m, fx, fy, sc, ox, oy = place(n, parts(n))
        gold[fy:fy + m.shape[0], fx:fx + m.shape[1]] = np.maximum(gold[fy:fy + m.shape[0], fx:fx + m.shape[1]], m)
        info[n] = (fx, fy, sc, ox, oy)
    beans = np.asarray(Image.open(S / 'mask.jpg').convert('RGB'))[..., 1].astype(np.float32) / 255   # the pile and floor beans
    beans[1250:] = 0
    gold = np.maximum(gold, np.clip((beans - 0.2) / 0.5, 0, 1))
    # 落合's own painting (saved from the choose page's painter) replaces my outlines below the main frame
    painted = sorted((root / 'assets/gold').glob('paint_*.png'))
    if painted:
        pa = np.asarray(Image.open(painted[-1]).convert('RGBA'))[..., 3].astype(np.float32) / 255
        assert pa.shape == (H - 1276, W), pa.shape
        # the goddess was painted where she stood before she was nudged (place_figures.NUDGE): her panel's painting moves with her
        for n, dx in pf.NUDGE.items():
            x0, y0, bw, bh = P[n]['px']; r0, r1 = y0 - 1276, y0 + bh - 1276
            pa[r0:r1, x0 + dx:x0 + bw] = pa[r0:r1, x0:x0 + bw - dx].copy(); pa[r0:r1, x0:x0 + dx] = 0
        gold[1276:] = pa
        print('using', painted[-1].name)
    np.save(root / 'build/gold_mask.npy', gold)
    print('parts done', {k: [round(v, 3) for v in vals] for k, vals in info.items()})

# ---------- the stations, the order the gold fills and leaves each one, the streams between them ----------
# relief pixels. Anchors: the scroll position (top of the screen, in relief rows) at which each station holds the gold.
GN = pf.NUDGE.get('urn_goddess', 0)                         # the goddess's points move with her
STATIONS = [
    {'name': 'crest', 'anchor': 0},
    {'name': 'pile', 'anchor': 400, 'rows': (0, 1276), 'entry': [_LT(583, 712)], 'exit': [_LT(583, 800)]},   # (moved with the figures, tools/layout_params.py)
    {'name': 'apollo', 'anchor': 900, 'rows': (1276, 1796), 'entry': [(643, 1341)], 'exit': [(612, 1452), (872, 1468)]},
    {'name': 'middle', 'anchor': 1600, 'rows': (1796, 2476), 'entry': [(449, 1937), (794 + GN, 1958)], 'exit': [(405, 2080), (801 + GN, 2040)]},
    {'name': 'athena', 'anchor': 2050, 'rows': (2476, 3050), 'entry': [(469, 2681)], 'exit': [(469, 2681)]},
]
STREAMS = [   # from station k to k+1: one or two pours, each a few control points (smoothed in the page)
    [[(583, 366), (583, 470), (583, 600), (583, 712)]],
    [[(583, 800), (583, 1000), (586, 1185), (603, 1262), (630, 1310), (643, 1341)]],
    [[(612, 1452), (566, 1600), (505, 1760), (462, 1880), (449, 1937)],
     [(872, 1468), (862 + GN // 3, 1620), (832 + GN * 2 // 3, 1780), (806 + GN, 1900), (794 + GN, 1958)]],
    [[(405, 2080), (418, 2300), (448, 2500), (469, 2681)],
     [(801 + GN, 2040), (762 + GN, 2250), (624, 2480), (505, 2640), (469, 2681)]],
]

def flow_order(mask, pts, rng, downhill=True):
    """0 where the gold arrives first .. 1 last: distance from the nearest point, cheaper downhill, with a slow wobble"""
    yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]].astype(np.float32)
    d = np.full(mask.shape, 1e9, np.float32)
    for x, y in pts:
        dy = yy - y
        k = np.where(dy > 0, 0.7, 1.5) if downhill else np.where(dy > 0, 1.5, 0.7)
        d = np.minimum(d, np.sqrt((xx - x) ** 2 + (dy * k) ** 2))
    noise = cv2.GaussianBlur(rng.standard_normal(mask.shape).astype(np.float32), (0, 0), 9)
    noise = noise / (noise.std() + 1e-6)
    sel = mask > 0.05
    if not sel.any(): return np.ones(mask.shape, np.float32)
    lo, hi = np.percentile(d[sel], 0.5), np.percentile(d[sel], 99.5)
    o = (d - lo) / max(hi - lo, 1) + 0.06 * noise
    return np.clip(o, 0, 1)

if __name__ == '__main__':
    rng = np.random.default_rng(7)
    fill = np.ones((H, W), np.float32); drain = np.ones((H, W), np.float32)
    for st in STATIONS[1:]:
        r0, r1 = st['rows']
        m = gold[r0:r1]
        e = [(x, y - r0) for x, y in st['entry']]; x_ = [(x, y - r0) for x, y in st['exit']]
        fill[r0:r1] = flow_order(m, e, rng)
        drain[r0:r1] = flow_order(m, x_, rng, downhill=False)                 # leaving: what is nearest the way out goes last
    img = np.dstack([gold, fill, drain])
    Image.fromarray(np.clip(img * 255 + .5, 0, 255).astype(np.uint8)).save(S / 'gold.png', optimize=True)
    (S / 'cards' / 'gold.json').write_text(json.dumps({'stations': STATIONS, 'streams': STREAMS}))
    print('gold.png written', (S / 'gold.png').stat().st_size)

# ---------- the beans in and around the chest turn gold one bean at a time (落合: the per-pixel front looked rough) ----------
def bean_pieces():
    """the pile split into single beans: bright bean bodies between the dark seams, watershed from their middles,
    halves split by a bean's groove joined back (touching, middles close)"""
    m = np.asarray(Image.open(S / 'mask.jpg').convert('RGB'))[..., 1].astype(np.float32) / 255
    m[1276:] = 0
    fg = m > 0.5
    b = cv2.imread(str(S / 'base.jpg')); L = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32)
    inside = (cv2.GaussianBlur(L, (0, 0), 1.2) > cv2.GaussianBlur(L, (0, 0), 9) - 1.0) & fg
    inside = nd.binary_opening(inside, iterations=1)
    dist = cv2.GaussianBlur(nd.distance_transform_edt(inside).astype(np.float32), (0, 0), 1.5)
    peaks = (dist == nd.maximum_filter(dist, size=19)) & (dist > 4)
    lab, n = nd.label(nd.binary_dilation(peaks, iterations=1))
    mk = lab.astype(np.int32); mk[~nd.binary_dilation(fg, iterations=3)] = n + 1
    ws = cv2.watershed(b, mk.copy()); ws[~fg] = 0; ws[ws < 0] = 0; ws[ws == n + 1] = 0
    # join halves
    cents = {k: np.array(nd.center_of_mass(ws == k)) for k in range(1, n + 1) if (ws == k).any()}
    area = {k: int((ws == k).sum()) for k in cents}                     # halves: touching, and close for their joint size
    parent = {k: k for k in cents}
    def root_(k):
        while parent[k] != k: k = parent[k]
        return k
    for k in cents:
        ring = nd.binary_dilation(ws == k, iterations=2)
        for j in np.unique(ws[ring]):
            if j and j != k and j in cents and np.linalg.norm(cents[k] - cents[j]) < 0.45 * np.sqrt(area[k] + area[j]): parent[root_(j)] = root_(k)
    out = np.zeros_like(ws)
    for k in cents: out[ws == k] = root_(k)
    # seams between beans take the nearest bean
    idx = nd.distance_transform_edt(out == 0, return_distances=False, return_indices=True)
    near = out[tuple(idx)]; near[~fg] = 0
    return near

def bean_orders(pieces, entry=(583, 712), rng=None):
    rng = rng or np.random.default_rng(11)
    fill = np.ones(pieces.shape, np.float32); drain = np.ones(pieces.shape, np.float32)
    ks = [k for k in np.unique(pieces) if k]
    info = {}
    for k in ks:
        ys, xs = np.where(pieces == k)
        cy, cx = ys.mean(), xs.mean(); dy = cy - entry[1]
        info[k] = (np.hypot(cx - entry[0], dy * (0.7 if dy > 0 else 1.5)), cy, ys.min(), ys.max())
    d = np.array([v[0] for v in info.values()]); cy = np.array([v[1] for v in info.values()])
    rank = lambda v: np.argsort(np.argsort(v)) / max(len(v) - 1, 1)              # evenly paced: one bean after another
    dn = rank(d); yn = rank(cy)
    # inside a bean the gold climbs its curved surface: from the lower rim upwards, the domed middle a little behind, so the
    # front bends with the bean's shape; with a slow noise so it is never a straight line (落合: like a liquid, like mist)
    noise = cv2.GaussianBlur(rng.standard_normal(pieces.shape).astype(np.float32), (0, 0), 3.5)
    noise = noise / (noise.std() + 1e-6)
    for i, k in enumerate(info):
        sel = pieces == k; ys, xs = np.where(sel)
        y0, y1 = info[k][2], info[k][3]
        up = 1 - (ys - y0) / max(y1 - y0, 1)                                         # 0 at the bean's bottom .. 1 at its top
        x0, x1 = xs.min(), xs.max()
        box = sel[y0:y1 + 1, x0:x1 + 1]
        dome = nd.distance_transform_edt(box); dome = np.sqrt(dome / max(dome.max(), 1))   # 0 at its rim .. 1 on its crown
        dm = dome[ys - y0, xs - x0]
        f = np.clip(0.62 * up + 0.26 * dm + 0.1 * noise[ys, xs], 0, 1)              # where on the bean, in climbing order
        of = np.clip(dn[i] + rng.uniform(-0.04, 0.04), 0, 1)
        od = np.clip(1 - yn[i] + rng.uniform(-0.04, 0.04), 0, 1)                    # leaving: the top beans first
        fill[ys, xs] = 0.8 * of + 0.18 * f                                           # arriving: each bean climbs from its lower rim
        drain[ys, xs] = 0.8 * od + 0.18 * f                                          # leaving: its top and crown first, the rim last
    return fill, drain

if __name__ == '__main__':
    pieces = bean_pieces()
    bf, bd = bean_orders(pieces)
    pile = pieces > 0
    img = np.asarray(Image.open(S / 'gold.png').convert('RGB')).astype(np.float32) / 255
    img[..., 1][:1276][pile[:1276]] = bf[:1276][pile[:1276]]
    img[..., 2][:1276][pile[:1276]] = bd[:1276][pile[:1276]]
    Image.fromarray(np.clip(img * 255 + .5, 0, 255).astype(np.uint8)).save(S / 'gold.png', optimize=True)
    print('beans', len(np.unique(pieces)) - 1)
