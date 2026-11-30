# Where the gold goes as the visitor reads down the page (落合 2026-11-30): the crest at the top -> the beans in the chest ->
# Apollo's sun and the beans at his hand -> Dionysus's scales and the goddess's urn -> the beans in Athena's arms.
#   site/gold.png   R = the gilded parts (the pile and spilled beans included), G = the order they fill in (0 first .. 1 last),
#                   from where the pour lands, liquid-like: running down is cheaper than running up, with a little noise
#   site/cards/gold.json   the stations (their scroll anchors and pour points) and the streams between them, in relief pixels
# Masks of the parts are drawn on the original figure pictures (polygons and rings over the figure's own alpha).
# Run after tools/make_card_assets.py.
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
        gold[1276:] = pa
        print('using', painted[-1].name)
    np.save(root / 'build/gold_mask.npy', gold)
    print('parts done', {k: [round(v, 3) for v in vals] for k, vals in info.items()})

# ---------- the stations, the order the gold fills and leaves each one, the streams between them ----------
# relief pixels. Anchors: the scroll position (top of the screen, in relief rows) at which each station holds the gold.
STATIONS = [
    {'name': 'crest', 'anchor': 0},
    {'name': 'pile', 'anchor': 345, 'rows': (0, 1276), 'entry': [(583, 712)], 'exit': [(583, 800)]},
    {'name': 'apollo', 'anchor': 1180, 'rows': (1276, 1796), 'entry': [(643, 1341)], 'exit': [(612, 1452), (872, 1468)]},
    {'name': 'middle', 'anchor': 1721, 'rows': (1796, 2476), 'entry': [(449, 1937), (794, 1958)], 'exit': [(405, 2080), (801, 2040)]},
    {'name': 'athena', 'anchor': 2215, 'rows': (2476, 3050), 'entry': [(469, 2681)], 'exit': [(469, 2681)]},
]
STREAMS = [   # from station k to k+1: one or two pours, each a few control points (smoothed in the page)
    [[(583, 366), (583, 470), (583, 600), (583, 712)]],
    [[(583, 800), (583, 1000), (586, 1185), (603, 1262), (630, 1310), (643, 1341)]],
    [[(612, 1452), (566, 1600), (505, 1760), (462, 1880), (449, 1937)],
     [(872, 1468), (862, 1620), (832, 1780), (806, 1900), (794, 1958)]],
    [[(405, 2080), (418, 2300), (448, 2500), (469, 2681)],
     [(801, 2040), (762, 2250), (624, 2480), (505, 2640), (469, 2681)]],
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
