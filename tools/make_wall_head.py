# The header on the wall (落合 2026-12-04, design board v6 + "手写字太死了，要像旁边的按钮一样自然"):
# a strip of the same paper above the relief, and on it Coffee / Gift / Story / Salon in the cards' roundhand (the regular
# face, crisply raised: the bold face blurred looked stiff), JP / EN, a round paper seal (account) and a ticket with a stub
# (cart), all carved out of the paper. At rest they are the paper raised; chosen, the page turns them to the cards' gold.
#   site/wallhead/band.jpg, band_p.jpg          the paper strip (desktop, phone), at the relief's own scale (1 px per relief px)
#   site/wallhead/<item><sfx>.png               the item at rest: rgb = the strip under it with its light and shade, a = coverage
#   site/wallhead/<item><sfx>_fx.png            r, g = its surface normal (x, y up), b = the parts that turn gold
#   site/wallhead/layout.json                   the strip's size and each item's box, relief px
# Run after tools/make_phone_assets.py (it reads base.jpg / base_p.jpg).
import json, math, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'; OUT = S / 'wallhead'
SNELL = '/System/Library/Fonts/Supplemental/SnellRoundhand.ttc'       # 0 Regular, 1 Bold
DIDOT = '/System/Library/Fonts/Supplemental/Didot.ttc'
SS = 2          # item pictures: 2 px per relief px
DRAW = 4        # drawing supersample on top of that

def strip(base, H):
    """the paper above the relief: each column's colour at the very top of the relief, with the paper's grain"""
    a = cv2.imread(str(S / base)).astype(np.float32)
    col = cv2.GaussianBlur(a[:6].mean(axis=0)[None], (0, 0), 30)[0]
    tile = cv2.imread(str(S / 'products/paper.jpg')).astype(np.float32)
    reps = (math.ceil(H / tile.shape[0]), math.ceil(a.shape[1] / tile.shape[1]), 1)
    g = np.tile(tile, reps)[-H:, :a.shape[1]] - tile.mean(axis=(0, 1))
    out = col[None] + g * 0.85
    # the last rows ease into the relief's own first row, so the join cannot be seen
    k = np.clip((np.arange(H) - (H - 6)) / 6, 0, 1)[:, None, None]
    out = out * (1 - k) + a[:1] * k
    return np.clip(out, 0, 255)

def draw_text(t, size, font, face, track=0):
    """a word as a coverage mask at SS px per relief px, tight round the ink with room for the light and shadow"""
    k = SS * DRAW; f = ImageFont.truetype(font, round(size * k), index=face)
    w = int(f.getlength(t) + track * k * len(t)) + 24 * k; h = int(size * 2.2 * k)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    if track:
        x = 12 * k
        for ch in t: d.text((x, h * 0.64), ch, font=f, fill=255, anchor='ls'); x += f.getlength(ch) + track * k
    else:
        d.text((12 * k, h * 0.64), t, font=f, fill=255, anchor='ls')
    a = cv2.resize(np.asarray(im).astype(np.float32) / 255, (w // DRAW, h // DRAW), interpolation=cv2.INTER_AREA)
    ys, xs = np.where(a > 0.02); p = 5 * SS
    return a[max(ys.min() - p, 0):ys.max() + p, max(xs.min() - p, 0):xs.max() + p]

def concave(d, x, y, w, h, r, fill=255, width=0):
    p = []
    def arc(cx, cy, a0, a1):
        for i in range(17):
            a = math.radians(a0 + (a1 - a0) * i / 16); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    arc(x, y, 90, 0); arc(x + w, y, 180, 90); arc(x + w, y + h, 270, 180); arc(x, y + h, 0, -90)
    if width: d.line(p + [p[0]], fill=fill, width=width, joint='curve')
    else: d.polygon(p, fill=fill)

def light(height, unit, blur):
    """the relief's light (from the upper left) on a height map; unit = px per css px of the layout, so a desktop and a
    phone item look the same on screen. Returns the ratio to the bare paper, the coverage and the normal."""
    k = unit / 2
    h = cv2.GaussianBlur(height, (0, 0), blur * k)
    hx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * 6.0 * k     # (the same slope per css px at any scale)
    hy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * 6.0 * k
    nx, ny, nz = -hx, hy, np.ones_like(h); n = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / n, ny / n, nz / n
    L = np.array([-0.5, 0.6, 0.65]); L /= np.linalg.norm(L)
    s = nx * L[0] + ny * L[1] + nz * L[2] - L[2]
    M = np.float32([[1, 0, 1.2 * k], [0, 1, 1.8 * k]])
    sh = cv2.GaussianBlur(cv2.warpAffine(np.clip(height, 0, 1), M, (h.shape[1], h.shape[0])), (0, 0), 2.2 * k)
    ratio = (1 + 0.8 * s) * (1 - 0.16 * sh * (1 - cv2.GaussianBlur(np.clip(height, 0, 1), (0, 0), .8 * k)))
    cover = np.clip(np.abs(ratio - 1) * 60, 0, 1)
    cover = cv2.GaussianBlur(cv2.dilate(np.maximum(cover, np.clip(height, 0, 1)), np.ones((3, 3), np.uint8)), (0, 0), 1.2 * k)
    return ratio, np.clip(cover, 0, 1), nx, ny

def emboss(a, unit, bevel=1.2, k=0.95, ao=0.14, rim=0.6):
    """落合 2026-12-04 ("要浮雕凸出来的感觉，不是飘起来；阴影太死，像黑字"): letters raised out of the paper. The face is the
    paper itself; round it a rounded bevel (from the distance to the letter's edge), lit from the upper left like the
    carving; at its foot only a faint ambient shade, no cast shadow. unit = item px per css px."""
    bw = bevel * unit
    inside = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5) + a - 0.5
    h = np.clip(inside / bw, 0, 1); h = h * h * (3 - 2 * h)
    h = cv2.GaussianBlur(h, (0, 0), 0.35 * unit)
    hx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * bw * 0.9
    hy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * bw * 0.9
    nx, ny, nz = -hx, hy, np.ones_like(h); n = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / n, ny / n, nz / n
    L = np.array([-0.5, 0.6, 0.65]); L /= np.linalg.norm(L)
    sh = nx * L[0] + ny * L[1] + nz * L[2] - L[2]
    ratio = 1 + k * sh + rim * np.clip(sh, 0, None)
    M = np.float32([[1, 0, .5 * unit], [0, 1, .8 * unit]])
    occ = cv2.GaussianBlur(cv2.warpAffine(a, M, (a.shape[1], a.shape[0])), (0, 0), 1.1 * unit) * (1 - a)
    ratio = np.clip(ratio * (1 - ao * occ), 0.8, 1.06)
    cover = np.clip(np.abs(ratio - 1) * 60, 0, 1)
    cover = cv2.GaussianBlur(cv2.dilate(np.maximum(cover, a), np.ones((3, 3), np.uint8)), (0, 0), .6 * unit)
    return ratio, np.clip(cover, 0, 1), nx, ny

def save(name, height, gold, band, x, y, unit, blur=0.7, shaded=None, letters=()):
    """an item whose height map (SS px per relief px) has its top-left corner at relief (x, y) on the strip"""
    ratio, cover, nx, ny = shaded if shaded else light(height, unit, blur)
    for (a, X, Y, bv) in letters:                                      # embossed letters laid on a carved object
        r2, c2, nx2, ny2 = emboss(a, unit, bevel=bv); hh, ww = a.shape; sl = np.s_[Y:Y + hh, X:X + ww]
        m = np.clip(c2 * 1.5, 0, 1)
        ratio[sl] = ratio[sl] * r2; cover[sl] = np.maximum(cover[sl], c2)
        nx[sl] = nx[sl] * (1 - m) + nx2 * m; ny[sl] = ny[sl] * (1 - m) + ny2 * m
    H, W = height.shape; w, h = math.ceil(W / SS), math.ceil(H / SS)
    pad = lambda m, v=0.0: np.pad(m, ((0, h * SS - H), (0, w * SS - W)), constant_values=v)
    ratio, cover, nx, ny, gold = pad(ratio, 1), pad(cover), pad(nx), pad(ny), pad(gold)
    xi, yi = int(round(x)), int(round(y))
    under = cv2.resize(band[yi:yi + h, xi:xi + w], (w * SS, h * SS), interpolation=cv2.INTER_CUBIC)
    rest = np.clip(under * ratio[..., None], 0, 255)
    Image.fromarray(np.dstack([rest[..., ::-1], cover * 255]).astype(np.uint8)).save(OUT / f'{name}.png', optimize=True)
    fx = np.dstack([(nx * .5 + .5) * 255, (ny * .5 + .5) * 255, np.clip(gold, 0, 1) * 255])
    Image.fromarray(np.clip(fx + .5, 0, 255).astype(np.uint8)).save(OUT / f'{name}_fx.png', optimize=True)
    return [xi, yi, w, h]

def word_item(name, t, size, x, cy, band, unit, font=SNELL, face=2, track=0, depth=1.0, bevel=1.2):
    a = draw_text(t, size, font, face, track)                         # (the ink starts 5 relief px in)
    sh = emboss(a, unit, bevel=bevel, k=0.95 * depth, ao=0.14 * depth)
    return save(name, a, a, band, x - 5, cy - a.shape[0] / SS / 2, unit, shaded=sh), a.shape[1] / SS - 10

def seal_item(name, d, x, y, band, unit, icon='user'):
    k = SS * DRAW; o = 6 * k; R = d * k / 2; c = o + R; size = int(d * k + 2 * o)
    disc = Image.new('L', (size, size), 0); ImageDraw.Draw(disc).ellipse([c - R, c - R, c + R, c + R], fill=255)
    lines = Image.new('L', (size, size), 0); dl = ImageDraw.Draw(lines); u = d / 44 * k       # (drawn for a 44 px seal)
    r2 = R - 4.2 * u; dl.ellipse([c - r2, c - r2, c + r2, c + r2], outline=255, width=max(1, int(.9 * u)))
    for i in range(4):
        a = i * math.pi / 2; px, py = c + r2 * math.cos(a), c + r2 * math.sin(a); q = 2.1 * u
        dl.polygon([(px, py - q), (px + q, py), (px, py + q), (px - q, py)], fill=255)
    if icon == 'user':
        dl.ellipse([c - 3.6 * u, c - 6.6 * u, c + 3.6 * u, c + .6 * u], outline=255, width=max(1, int(1.15 * u)))
        dl.arc([c - 7.4 * u, c + 2.4 * u, c + 7.4 * u, c + 16 * u], 200, 340, fill=255, width=max(1, int(1.15 * u)))
    else:
        dl.line([c - 6 * u, c - 2.4 * u, c + 6 * u, c - 2.4 * u], fill=255, width=max(1, int(1.15 * u)))
        dl.line([c - 6 * u, c + 2.6 * u, c + 2 * u, c + 2.6 * u], fill=255, width=max(1, int(1.15 * u)))
    dn = lambda im: cv2.resize(np.asarray(im).astype(np.float32) / 255, (size // DRAW, size // DRAW), interpolation=cv2.INTER_AREA)
    ln = dn(lines)
    return save(name, dn(disc) * 0.24 + ln * 0.5, ln, band, x - 6, y - 6, unit, blur=.8)

def ticket_item(name, w, h, stub, x, y, band, unit, count='00'):
    k = SS * DRAW; o = 6 * k; W, H = int(w * k + 2 * o), int(h * k + 2 * o); u = h / 46 * k
    plate = Image.new('L', (W, H), 0); dp = ImageDraw.Draw(plate)
    concave(dp, o, o, w * k, h * k, 6 * u)
    sx = o + (w - stub) * k; n = 3.6 * u
    dp.ellipse([sx - n, o - n, sx + n, o + n], fill=0); dp.ellipse([sx - n, o + h * k - n, sx + n, o + h * k + n], fill=0)
    lines = Image.new('L', (W, H), 0); dl = ImageDraw.Draw(lines)
    concave(dl, o + 4 * u, o + 4 * u, (w - stub) * k - 8.5 * u, h * k - 8 * u, 3.4 * u, width=max(1, int(.85 * u)))
    concave(dl, sx + 4.5 * u, o + 4 * u, stub * k - 8.5 * u, h * k - 8 * u, 3.4 * u, width=max(1, int(.85 * u)))
    holes = Image.new('L', (W, H), 0); dh = ImageDraw.Draw(holes); yy = o + n + 3 * u
    while yy < o + h * k - n - 2.4 * u: dh.ellipse([sx - .9 * u, yy - .9 * u, sx + .9 * u, yy + .9 * u], fill=255); yy += 3.3 * u
    dn = lambda im: cv2.resize(np.asarray(im).astype(np.float32) / 255, (W // DRAW, H // DRAW), interpolation=cv2.INTER_AREA)
    ln = dn(lines); hgt = dn(plate) * 0.24 + ln * 0.45 - dn(holes) * 0.4
    gold = ln.copy(); letters = []
    def put(a, cx, cy, bv=1.2):
        Hh, Ww = a.shape; X = int(cx - Ww / 2); Y = int(cy - Hh / 2)
        gold[Y:Y + Hh, X:X + Ww] = np.maximum(gold[Y:Y + Hh, X:X + Ww], a); letters.append((a, X, Y, bv))
    put(draw_text('Cart', 22 * h / 46, SNELL, 2), (o / DRAW) + (w - stub) * SS / 2, (o / DRAW) + h * SS / 2 + 1 * SS * h / 46)
    put(draw_text(count, 17 * h / 46, DIDOT, 2), (o / DRAW) + (w - stub) * SS + stub * SS / 2, (o / DRAW) + h * SS / 2 + 1 * SS * h / 46, .7)
    return save(name, hgt, gold, band, x - 6, y - 6, unit, blur=.8, letters=letters)

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    meta = {'W': 1166}
    # desktop: the relief is shown about 1.084 css px per relief px at 1440 x 900, so 1 css px is 0.922 relief px
    q = 1 / 1.0843; unit = SS * q                       # item px per css px (q = relief px per css px)
    HB = 72; band = strip('base.jpg', HB); cv2.imwrite(str(OUT / 'band.jpg'), band.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    # 落合 2026-12-04 ("刚进入网站时标头条那块白一块"): the opening shows the blank relief, a shade darker; the strip has one too
    cv2.imwrite(str(OUT / 'band_blank.jpg'), strip('base_blank.jpg', HB).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    items, cy, L, R = {}, 40, 31, 1135
    x = L
    for t in ['Coffee', 'Gift', 'Story', 'Salon']:
        box, wpx = word_item(t.lower(), t, 25 * q, x, cy, band, unit)
        items[t.lower()] = box; x += wpx + 40 * q
    items['lang'], _ = word_item('lang', 'JP · EN', 13 * q, R - 266 * q, cy + 1 * q, band, unit, DIDOT, 2, track=2.4 * q, depth=.9, bevel=.55)
    items['account'] = seal_item('account', 44 * q, R - 174 * q, cy - 22 * q, band, unit)
    items['cart'] = ticket_item('cart', 120 * q, 46 * q, 37 * q, R - 120 * q, cy - 23 * q, band, unit)
    meta['desk'] = {'H': HB, 'items': items}
    # phone: 1 css px is 3 relief px (the relief is 1166 wide on a 390 px screen)
    q = 1166 / 390; unit = SS * q
    HBp = 126; band_p = strip('base_p.jpg', HBp); cv2.imwrite(str(OUT / 'band_p.jpg'), band_p.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    cv2.imwrite(str(OUT / 'band_blank_p.jpg'), strip('base_blank_p.jpg', HBp).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    cyp = HBp / 2
    meta['phone'] = {'H': HBp, 'items': {
        'menu': seal_item('menu_p', 36 * q, 16 * q, cyp - 18 * q, band_p, unit, icon='menu'),
        'cart': ticket_item('cart_p', 100 * q, 34 * q, 30 * q, 1166 - 16 * q - 100 * q, cyp - 17 * q, band_p, unit),
    }}
    (OUT / 'layout.json').write_text(json.dumps(meta))
    print(json.dumps(meta))
