# The coffee on each card (落合 2026-12-02): each god stands for one coffee; a short note in a classical English roundhand,
# set like an engraved visiting card in the space beside the figure. At rest the letters are the paper itself, raised as
# the carving is; under the pointer they turn to the crest's matte gold and lift off the wall, as the crest does.
#   site/cardtext/<name>.png      the letters at rest (2 px per relief px): rgb = the paper under them with the raised
#                                 letters' light and shade, a = where that differs from the bare paper (letters and their
#                                 soft shadow); the page lays it over the relief, so the letters rise with their panel
#   site/cardtext/<name>_p.png    the same on the phone layout's paper
#   site/cardtext/<name>_fx.png   r, g = the letters' surface normal (x, y up), b = the letters alone (for the gold)
#   site/cardtext/text.json       where each block sits (relief px, desktop and phone) and its size
# The face is Snell Roundhand (it comes with macOS); only pictures of the letters are published, never the font.
# Run after tools/make_phone_assets.py (it reads the paper and where the figures are).
import json, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
OUT = S / 'cardtext'
FONT = '/System/Library/Fonts/Supplemental/SnellRoundhand.ttc'      # faces: 0 Regular, 1 Bold, 2 Black
FONT_JA = '/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'              # faces: 0 W3, 2 W6 (落合 2026-12-04: the roast's name in Japanese)
SS = 2                                                             # letters drawn at twice the relief's resolution

# the words. Each god is one coffee; the notes are a first draft for 落合 to change.
CARDS = {
    'apollo':      {'name': 'Apollo',   'sub': 'The Sunlit Roast',
                    'body': ['Bright citrus, white blossom', 'and wild honey;', 'a clear, golden finish.']},
    'dionysus':    {'name': 'Dionysus', 'sub': 'Wine-Dark Roast',
                    'body': ['Ripe red grape,', 'black cherry', '& cacao,', 'held in balance.']},
    'urn_goddess': {'name': 'Demeter',  'sub': 'Harvest Roast',
                    'body': ['Toasted hazelnut,', 'brown sugar', '& warm caramel,', 'round & generous.']},
    'athena':      {'name': 'Athena',   'sub': 'The Deep Roast',
                    'body': ['Dark chocolate,', 'roasted almond', '& a long,', 'steady finish.']},
}
# 落合 2026-12-04: each card also names its roast in Japanese, in Mincho, set wide under the notes like an engraved caption
JA = {'apollo': '陽光の焙煎', 'dionysus': '葡萄酒色の焙煎', 'urn_goddess': '実りの焙煎', 'athena': '深き焙煎'}
JA_SIZE = {'apollo': 16, 'dionysus': 13.5, 'urn_goddess': 13.5, 'athena': 14}
# type sizes (relief px): the name, the line under it, the notes
SIZES = {
    'apollo':      (52, 22, 22),
    'dionysus':    (30, 16, 17),
    'urn_goddess': (30, 16, 17),
    'athena':      (38, 17, 18),
}
# where each block goes on the desktop relief: the centre of its column and the top of its name (relief px)
DESK = {
    'apollo':      (905, 1503),
    'dionysus':    (454, 2150),
    'urn_goddess': (708, 2150),
    'athena':      (196, 2606),
}


def font(size, face):
    return ImageFont.truetype(FONT, round(size * SS), index=face)


def font_ja(size):
    return ImageFont.truetype(FONT_JA, round(size * SS), index=2)


def text_wide(d, cx, base, t, f, track):
    """Japanese set wide: each character centred on its own advance plus the tracking"""
    adv = [f.getlength(ch) for ch in t]; total = sum(adv) + track * (len(t) - 1)
    x = cx - total / 2
    for ch, a in zip(t, adv):
        d.text((x, base), ch, font=f, fill=255, anchor='ls'); x += a + track


def set_card(n, k=1.0):
    """the block's letters as a coverage mask at SS x, tight around the ink (with room for the shadow); k scales the type"""
    c, (sN, sS, sB) = CARDS[n], [v * k for v in SIZES[n]]
    lines = [(c['name'], font(sN, 2), sN * 1.02, 'name'), (None, None, sS * 0.95, 'rule'), (c['sub'], font(sS, 1), sS * 1.75, 'sub')]
    lines += [(t, font(sB, 1), sB * 1.08, 'body') for t in c['body']]
    sJ = JA_SIZE[n] * k
    lines += [(None, None, sJ * 0.9, 'gap'), (JA[n], font_ja(sJ), sJ * 1.5, 'ja')]
    trk = sJ * 0.32 * SS
    W = int(max((f.getlength(t) + (trk * (len(t) - 1) if kind == 'ja' else 0) for t, f, _, kind in lines if t), default=10)) + 40 * SS
    H = int(sum(h for *_, h, _ in lines) * SS) + 60 * SS
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    imj = Image.new('L', (W, H), 0); dj = ImageDraw.Draw(imj)          # the Japanese alone: its fine strokes are raised more sharply
    y = 18 * SS
    for t, f, h, kind in lines:
        if kind == 'rule':                                     # a short engraved rule with a lozenge in its middle
            cx, cy, L = W / 2, y + h * SS * 0.5, sN * 1.1 * SS
            for side in (-1, 1):
                for i in range(int(L)):
                    k = i / L; th = 1.3 * SS * (1 - k) ** 0.8          # tapering away from the lozenge
                    x = cx + side * (5 * SS + i)
                    d.ellipse([x - th / 2, cy - th / 2, x + th / 2, cy + th / 2], fill=255)
            r = 3.2 * SS; d.polygon([(cx - r, cy), (cx, cy - r), (cx + r, cy), (cx, cy + r)], fill=255)
        elif kind == 'ja':
            text_wide(d, W / 2, y + h * SS * 0.8, t, f, trk); text_wide(dj, W / 2, y + h * SS * 0.8, t, f, trk)
        elif kind == 'gap':
            pass
        else:
            d.text((W / 2, y + h * SS * 0.78), t, font=f, fill=255, anchor='ms')
        y += h * SS
    a = np.asarray(im).astype(np.float32) / 255; aj = np.asarray(imj).astype(np.float32) / 255
    ys, xs = np.where(a > 0.02); pad = 10 * SS
    box = np.s_[max(ys.min() - pad, 0):ys.max() + pad, max(xs.min() - pad, 0):xs.max() + pad]
    return a[box], aj[box]


def relief(a, aj):
    """raised letters lit from the upper left as the carving is: (ratio to the bare paper, coverage, normal x, normal y)"""
    h = cv2.GaussianBlur(a - aj, (0, 0), 0.9 * SS) + cv2.GaussianBlur(aj, (0, 0), 0.4 * SS) * 0.75
    hx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * SS * 2.2
    hy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * SS * 2.2
    n = np.dstack([-hx, hy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)   # x right, y up
    L = np.array([-0.5, 0.6, 0.65], np.float32); L /= np.linalg.norm(L)
    shade = n[..., 0] * L[0] + n[..., 1] * L[1] + n[..., 2] * L[2] - L[2]                       # 0 on the flat
    ratio = 1 + 0.55 * shade
    # the soft shadow the raised letters cast to the lower right, on the paper only
    M = np.float32([[1, 0, 1.4 * SS], [0, 1, 1.6 * SS]])
    sh = cv2.GaussianBlur(cv2.warpAffine(a, M, (a.shape[1], a.shape[0])), (0, 0), 1.3 * SS)
    ratio *= 1 - 0.1 * sh * (1 - cv2.GaussianBlur(a, (0, 0), 0.6 * SS))
    cover = np.clip(np.abs(ratio - 1) * 60, 0, 1)
    cover = np.maximum(cover, a)
    cover = cv2.GaussianBlur(cv2.dilate(cover, np.ones((5, 5), np.uint8)), (0, 0), 1.5 * SS)
    return ratio, np.clip(cover, 0, 1), n[..., 0], n[..., 1]


def paper_under(img, x0, y0, w, h):
    """the paper under a block, at SS x"""
    crop = img[y0:y0 + h, x0:x0 + w].astype(np.float32)
    return cv2.resize(crop, (w * SS, h * SS), interpolation=cv2.INTER_CUBIC)


def write(n, k, x0, y0, page, busy, suffix):
    """one block of one layout: its picture at rest and its letters' normal, at (x0, y0) of that layout's relief"""
    a, aj = set_card(n, k)
    ratio, cover, nx, ny = relief(a, aj)
    h2, w2 = a.shape; w, h = (w2 + SS - 1) // SS, (h2 + SS - 1) // SS
    def fit(m, fill=0.0):
        o = np.full((h * SS, w * SS), fill, np.float32); o[:h2, :w2] = m; return o
    ratio, cover, nx, ny, a = fit(ratio, 1), fit(cover), fit(nx), fit(ny), fit(a)
    x0, y0 = round(x0 - w / 2), round(y0 - 10)                      # (x0, y0) given as the column's centre and the name's top
    letters = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA) > 0.1
    M = 80; win = np.ones((h + 2 * M, w + 2 * M), np.uint8)          # (looked at with a margin round the block)
    ya, xa = max(y0 - M, 0), max(x0 - M, 0)
    sub = busy[ya:y0 + h + M, xa:x0 + w + M]; win[ya - (y0 - M):ya - (y0 - M) + sub.shape[0], xa - (x0 - M):xa - (x0 - M) + sub.shape[1]] = sub
    free = cv2.distanceTransform(1 - win, cv2.DIST_L2, 5)[M:M + h, M:M + w]
    gap = free[letters].min() if letters.any() else -1               # how close the letters come to a figure or a frame
    rest = np.clip(paper_under(page, x0, y0, w, h) * ratio[..., None], 0, 255)
    Image.fromarray(np.dstack([rest[..., ::-1], cover * 255]).astype(np.uint8)).save(OUT / f'{n}{suffix}.png', optimize=True)
    fx = np.dstack([(nx * .5 + .5) * 255, (ny * .5 + .5) * 255, a * 255])
    Image.fromarray(np.clip(fx + .5, 0, 255).astype(np.uint8)).save(OUT / f'{n}{suffix}_fx.png', optimize=True)
    print(f'{n}{suffix}: {w}x{h} at ({x0},{y0}), type x{k:.2f}; {gap:.0f} px from the nearest carving')
    return [x0, y0, w, h]


import compact as CP


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    meta = {'W': 1166, 'desk': {}, 'phone': {}}
    for lay, sfx, base, fxf, rects in [('desk', '', 'base.jpg', 'cardfx.jpg', 'rects.json'), ('phone', '_p', 'base_p.jpg', 'cardfx_p.jpg', 'rects_p.json')]:
        page = cv2.imread(str(S / base)).astype(np.float32)          # the page as it rests, frames and figures in place
        fxm = cv2.imread(str(S / fxf))
        busy = ((fxm[..., 0] > 30) | (fxm[..., 2] > 110)).astype(np.uint8)
        P = json.loads((S / 'cards' / rects).read_text())['panels']
        RD = json.loads((S / 'cards/rects.json').read_text()); D = RD['panels']
        for n in CARDS:
            # the phone keeps each block where it stands beside its figure, scaled with the figure
            dx, dy, dw, dh = D[n]['fig']; px, py, pw, ph = P[n]['fig']; k = pw / dw
            cx, top = DESK[n]
            if 'compact' in RD: top = CP.f(top)                       # the first panel was made shorter (tools/compact.py)
            meta[lay][n] = write(n, k, px + (cx - dx) * k, py + (top - dy) * k, page, busy, sfx)
    (OUT / 'text.json').write_text(json.dumps(meta))
