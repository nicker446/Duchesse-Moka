# Header v6 (落合 2026-12-04): the header carved into the wall's own top margin with the cards' relief recipe.
# At rest the words are the paper raised; chosen, they are the cards' matte gold. Seal and ticket are carved too.
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
SNELL = '/System/Library/Fonts/Supplemental/SnellRoundhand.ttc'
DIDOT = '/System/Library/Fonts/Supplemental/Didot.ttc'
S = 2          # image px per css px in the screenshots
SS = 4         # drawing supersample on top of that

def canvas(w, h):
    im = Image.new('L', (w * S * SS, h * S * SS), 0); return im, ImageDraw.Draw(im)

def down(im):
    a = np.asarray(im).astype(np.float32) / 255
    return cv2.resize(a, (im.width // SS, im.height // SS), interpolation=cv2.INTER_AREA)

def text_mask(t, size, font=SNELL, idx=1, track=0):
    f = ImageFont.truetype(font, round(size * S * SS), index=idx)
    w = int(f.getlength(t) + track * S * SS * (len(t) - 1)) + 20 * S * SS; h = int(size * 2.0 * S * SS)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    if track:
        x = 10 * S * SS
        for ch in t: d.text((x, h * 0.62), ch, font=f, fill=255, anchor='ls'); x += f.getlength(ch) + track * S * SS
    else:
        d.text((w / 2, h * 0.62), t, font=f, fill=255, anchor='ms')
    a = down(im); ys, xs = np.where(a > 0.02)
    return a[max(ys.min() - 6, 0):ys.max() + 7, max(xs.min() - 6, 0):xs.max() + 7]

def concave(d, x, y, w, h, r, fill=255, width=0):
    # a rectangle with concave corners, in drawing px
    p = []
    def arc(cx, cy, a0, a1):
        for k in range(17):
            a = math.radians(a0 + (a1 - a0) * k / 16); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    arc(x, y, 90, 0); arc(x + w, y, 180, 90); arc(x + w, y + h, 270, 180); arc(x, y + h, 0, -90)
    if width: d.line(p + [p[0]], fill=fill, width=width, joint='curve')
    else: d.polygon(p, fill=fill)

def shade(height, blur):
    """the cards' light: from the upper left; returns (ratio to the bare paper, normal x, normal y, cast shadow)"""
    h = cv2.GaussianBlur(height, (0, 0), blur)
    hx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * S * 2.4
    hy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * S * 2.4
    nx, ny, nz = -hx, hy, np.ones_like(h); n = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / n, ny / n, nz / n
    L = np.array([-0.5, 0.6, 0.65]); L /= np.linalg.norm(L)
    s = nx * L[0] + ny * L[1] + nz * L[2] - L[2]
    M = np.float32([[1, 0, 1.3 * S], [0, 1, 1.6 * S]])
    cast = cv2.GaussianBlur(cv2.warpAffine(np.clip(height, 0, 1), M, (h.shape[1], h.shape[0])), (0, 0), 1.4 * S)
    return s, nx, ny, cast

def carve(img, x, y, height, gold_mask=None, blur=0.9, depth=1.0):
    """lay a carved element (height map, image px) onto the screenshot at css (x, y)"""
    H, W = height.shape; X, Y = int(round(x * S)), int(round(y * S))
    sub = img[Y:Y + H, X:X + W].astype(np.float32)
    s, nx, ny, cast = shade(height * depth, blur * S)
    ratio = (1 + 0.62 * s) * (1 - 0.11 * cast * (1 - np.clip(cv2.GaussianBlur(height, (0, 0), .6 * S), 0, 1)))
    out = sub * ratio[..., None]
    if gold_mask is not None:
        # the cards' matte gold: a warm ramp lit by the same light, a little grain
        lum = np.clip(0.58 + 1.25 * s + 0.12 * ny, 0, 1)
        ramp = np.array([[92, 62, 24], [150, 108, 46], [198, 154, 78], [229, 196, 122], [246, 228, 172]], np.float32)[:, ::-1]   # BGR
        t = lum * (len(ramp) - 1); i = np.clip(t.astype(int), 0, len(ramp) - 2); f = (t - i)[..., None]
        g = ramp[i] * (1 - f) + ramp[i + 1] * f
        rng = np.random.default_rng(3); g *= (1 + 0.05 * (rng.random(g.shape[:2]) - 0.5))[..., None]
        m = np.clip(cv2.GaussianBlur(gold_mask, (0, 0), 0.35 * S), 0, 1)[..., None]
        out = out * (1 - m) + g * m
    img[Y:Y + H, X:X + W] = np.clip(out, 0, 255)

def word(img, x, cy, t, size, gold=False, font=SNELL, idx=1, track=0, depth=1.0):
    a = text_mask(t, size, font, idx, track)
    carve(img, x, cy - a.shape[0] / S / 2, a, a if gold else None, blur=0.75, depth=depth)
    return a.shape[1] / S

def seal(img, x, y, d, gold=False):
    im, dr = canvas(d + 8, d + 8); o = 4 * S * SS; R = d * S * SS / 2; c = o + R
    hp = Image.new('L', im.size, 0); dp = ImageDraw.Draw(hp)
    dp.ellipse([c - R, c - R, c + R, c + R], fill=110)                                   # the disc, low
    lines = Image.new('L', im.size, 0); dl = ImageDraw.Draw(lines)
    r2 = R - 4.2 * S * SS; dl.ellipse([c - r2, c - r2, c + r2, c + r2], outline=255, width=int(.9 * S * SS))
    for k in range(4):
        a = k * math.pi / 2; px, py = c + r2 * math.cos(a), c + r2 * math.sin(a); q = 2.1 * S * SS
        dl.polygon([(px, py - q), (px + q, py), (px, py + q), (px - q, py)], fill=255)
    # the person: head and shoulders
    k = S * SS; dl.ellipse([c - 3.6 * k, c - 6.4 * k, c + 3.6 * k, c + .8 * k], outline=255, width=int(1.15 * k))
    dl.arc([c - 7.4 * k, c + 2.6 * k, c + 7.4 * k, c + 16 * k], 200, 340, fill=255, width=int(1.15 * k))
    hl = down(lines); h = down(hp) * 0.55 + hl * 0.5
    carve(img, x - 4, y - 4, h, hl if gold else None, blur=.8)

def ticket(img, x, y, w, h, stub, gold=False):
    im, _ = canvas(w + 8, h + 8); k = S * SS; o = 4 * k
    plate = Image.new('L', im.size, 0); dp = ImageDraw.Draw(plate)
    concave(dp, o, o, w * k, h * k, 6 * k, fill=110)
    sx = o + (w - stub) * k; n = 3.6 * k
    dp.ellipse([sx - n, o - n, sx + n, o + n], fill=0); dp.ellipse([sx - n, o + h * k - n, sx + n, o + h * k + n], fill=0)
    lines = Image.new('L', im.size, 0); dl = ImageDraw.Draw(lines)
    concave(dl, o + 4 * k, o + 4 * k, (w - stub - 8.5) * k, (h - 8) * k, 3.4 * k, fill=255, width=int(.85 * k))
    concave(dl, sx + 4.5 * k, o + 4 * k, (stub - 8.5) * k, (h - 8) * k, 3.4 * k, fill=255, width=int(.85 * k))
    holes = Image.new('L', im.size, 0); dh = ImageDraw.Draw(holes)
    yy = o + n + 3 * k
    while yy < o + h * k - n - 2.4 * k: dh.ellipse([sx - .9 * k, yy - .9 * k, sx + .9 * k, yy + .9 * k], fill=255); yy += 3.3 * k
    hgt = down(plate) * 0.55 + down(lines) * 0.45 - down(holes) * 0.5
    # words on the plate
    cart = text_mask('Cart', 19); num = text_mask('02', 16, DIDOT, 0)
    def paste(a, cx, cy):
        H, W = a.shape; X = int(cx * S - W / 2); Y = int(cy * S - H / 2)
        hgt[Y:Y + H, X:X + W] += a * 0.5
        return (Y, X, a)
    pa = paste(cart, 4 + (w - stub) / 2, 4 + h / 2 + 1); pb = paste(num, 4 + (w - stub) + stub / 2, 4 + h / 2 + 1)
    gm = None
    if gold:
        gm = np.zeros_like(hgt)
        for Y, X, a in (pa, pb): gm[Y:Y + a.shape[0], X:X + a.shape[1]] = np.maximum(gm[Y:Y + a.shape[0], X:X + a.shape[1]], a)
        gm = np.maximum(gm, down(lines))
    carve(img, x - 4, y - 4, hgt, gm, blur=.8)

def header(src, out, hot=None):
    img = np.asarray(Image.open(src).convert('RGB'))[..., ::-1].astype(np.float32).copy()
    L, R, cy = 122, 1318, 47
    x = L
    for i, t in enumerate(['Coffee', 'Gift', 'Story', 'Salon']):
        x += word(img, x, cy, t, 25, gold=(hot == t)) + 40
    word(img, R - 268, cy + 1, 'JP / EN', 11.5, gold=False, font=DIDOT, idx=0, track=2.6, depth=.5)
    seal(img, R - 174, cy - 22, 44, gold=(hot == 'seal'))
    ticket(img, R - 120, cy - 23, 120, 46, 37, gold=(hot == 'Cart'))
    Image.fromarray(img[..., ::-1].astype(np.uint8)).save(out); print(out)

def phone(src, out):
    img = np.asarray(Image.open(src).convert('RGB'))[..., ::-1].astype(np.float32).copy()
    global S; S0 = S; S = 3
    # menu seal: a disc with two raised lines
    k = S * SS; d = 36; im = Image.new('L', ((d + 8) * k, (d + 8) * k), 0); o = 4 * k; R_ = d * k / 2; c = o + R_
    dp = ImageDraw.Draw(im); dp.ellipse([c - R_, c - R_, c + R_, c + R_], fill=110)
    ln = Image.new('L', im.size, 0); dl = ImageDraw.Draw(ln); r2 = R_ - 3.6 * k
    dl.ellipse([c - r2, c - r2, c + r2, c + r2], outline=255, width=int(.85 * k))
    dl.line([c - 6 * k, c - 2.4 * k, c + 6 * k, c - 2.4 * k], fill=255, width=int(1.1 * k)); dl.line([c - 6 * k, c + 2.6 * k, c + 2 * k, c + 2.6 * k], fill=255, width=int(1.1 * k))
    carve(img, 16 - 4, 5 - 4, down(im) * .55 + down(ln) * .5, None, blur=.8)
    ticket(img, 390 - 16 - 100, 6, 100, 34, 30)
    S = S0
    Image.fromarray(img[..., ::-1].astype(np.uint8)).save(out); print(out)

if __name__ == '__main__':
    header('d_top_m.png', 'd6_rest.png')
    header('d_top_m.png', 'd6_coffee.png', hot='Coffee')
    header('d_top_m.png', 'd6_cart.png', hot='Cart')
    phone('m_top_m.png', 'm6.png')
