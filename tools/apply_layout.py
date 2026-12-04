# Fix 落合's layout (tools/layout_params.py) into the relief's source maps: the two figures, the chest and the beans of the
# first panel are scaled about the chest's foot and moved. Where they no longer stand, the wall shows: the paper (the
# blank relief's grain under the finished relief's light), and at the far left and right the frame's sides, carried on
# from a clean row below the figures. Their soft shadows move with them.
# The maps are read from build/pre_layout/ (copied there the first time), so running this again starts from the original.
# Then run the usual chain: place_figures, make_card_assets, make_gold_assets, make_phone_assets, make_compact, make_card_text,
# make_wall_head, make_layout_editor, make_choose_page, make_phone_view, then node tools/make_deploy.mjs.
import pathlib, shutil, numpy as np, cv2
import layout_params as L
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'; B = root / 'build/pre_layout'
TOPR = 1266                      # the first panel ends here; nothing below moves
SIDE = 112                       # columns this close to the edges hold the frame's sides
YREF = (160, 232)                # clean rows of those sides, above the figures (straight, past the top corners)
FILES = {'base_plain.jpg': S / 'base_plain.jpg', 'base_frames.jpg': S / 'base_frames.jpg', 'no_figures_base.jpg': root / 'build/no_figures/base.jpg',
         'normal.jpg': S / 'normal.jpg', 'height.jpg': S / 'height.jpg', 'mask.jpg': S / 'mask.jpg',
         'opening_objects.png': S / 'opening_objects.png', 'chest_mask.png': S / 'chest_mask.png'}

def src(name):
    B.mkdir(parents=True, exist_ok=True)
    if not (B / name).exists(): shutil.copyfile(FILES[name], B / name)
    return cv2.imread(str(B / name), cv2.IMREAD_UNCHANGED)

M = np.float32(L.affine())
warp = lambda a, n=TOPR: cv2.warpAffine(a, M, (a.shape[1], n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

# where the figures are (soft), and the zone round them that holds their shadows
mask0 = src('mask.jpg')
A = (mask0[:TOPR, :, 2] > 128).astype(np.float32)
A = cv2.GaussianBlur(A, (0, 0), 0.8)
Hz = cv2.dilate((A > 0.02).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))).astype(np.float32)
Hf = cv2.GaussianBlur(Hz, (0, 0), 4)                         # feathered, for laying the rebuilt wall in
A2 = warp(A)
W = A.shape[1]
xs = np.arange(W)
sidecol = ((xs < SIDE) | (xs >= W - SIDE)).astype(np.float32)[None, :]

def paper_light(img):
    """the finished relief's light on the blank relief's grain: blank x (smoothed ratio over the plain paper)"""
    blank = cv2.imread(str(S / 'base_blank.jpg')).astype(np.float32)[:TOPR]
    r = img / np.maximum(blank, 1)
    d = np.abs(img - blank).mean(2)
    plain = ((Hz < 0.5) & (d - cv2.GaussianBlur(d, (0, 0), 10) < 3)).astype(np.float32)[..., None]
    # the light, spread from the plain paper into the big holes the figures leave: finer where there is paper near,
    # coarser further in (a smoothed ratio, normalised by how much paper went into it)
    G = None
    for sg in (30, 90, 260):
        num = cv2.GaussianBlur(r * plain, (0, 0), sg); den = cv2.GaussianBlur(plain[..., 0], (0, 0), sg)[..., None]
        g = num / np.maximum(den, 1e-6)
        if G is None: G, have = g, np.clip(den / 0.25, 0, 1)
        else: G = G * have + g * (1 - have); have = np.maximum(have, np.clip(den / 0.25, 0, 1))
    return blank * G

def rebuild(img, paper):
    """the wall behind the figures: paper, and the frame's sides carried down from YREF"""
    out = paper.copy()
    ref = np.median(img[YREF[0]:YREF[1]].astype(np.float32) / np.maximum(paper[YREF[0]:YREF[1]], 1), axis=0)[None]
    sides = paper * ref
    s = sidecol[..., None] if img.ndim == 3 else sidecol
    return out * (1 - s) + sides * s

# the arch over the crest passes behind both heads; where a head no longer stands, the arch goes on along its circle
# (fitted to its edge, within half a pixel) until it is behind the head again. Its section is taken from the clean arch
# just past the gap and swept along. 落合 2026-12-04: "人物画圈的位置…明显的一个线条的 bug"
ARC = (577.63, 509.26, 421.97)
U = np.arange(-40, 51).astype(np.float32)          # across the band (it lies within about -10..+32 of the fitted edge)
BAND = (U >= -10) & (U <= 32)

def _polar(img, degs):
    t = np.deg2rad(np.asarray(degs, np.float32))
    X = ARC[0] + (ARC[2] + U[:, None]) * np.cos(t)[None]; Y = ARC[1] + (ARC[2] + U[:, None]) * np.sin(t)[None]
    return cv2.remap(np.ascontiguousarray(img, np.float32), X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR)

def _arch_spans():
    """per side: the clean degrees to take the section from, and the degrees to draw it over"""
    degs = np.arange(-180, 0.01, 0.25)
    old = _polar(Hz, degs)[BAND].max(0)            # where the old figures stood (or their shadow zone)
    cov = _polar(A2, degs)[BAND].min(0)            # where the moved figures cover the whole band
    cov0 = _polar(A, degs)[BAND].min(0)            # and where the figures as they were did
    out = []
    for side in (-1, 1):                           # left half (from -90 towards -180), right half (towards 0)
        order = np.where(degs <= -90)[0][::-1] if side < 0 else np.where(degs >= -90)[0]
        cut = None
        for i in order:
            if old[i] > 0: cut = i; break
        if cut is None: continue
        k = order.tolist().index(cut)
        ref = degs[order[max(0, k - 28):k - 4]]   # 1..6 degrees before the gap
        end, seen0 = None, False                   # on until it is behind the head now and was before
        for i in order[k:]:
            seen0 = seen0 or cov0[i] > 0.98
            if seen0 and cov[i] > 0.98: end = i; break
        stop = degs[end] if end is not None else degs[order[-1]]
        out.append((ref, degs[cut], stop + side * 2.0))
    return out

def _arch_field(shape):
    """for each pixel: its place across the band (u), and how much of the drawn arch it gets (w)"""
    H, W = shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = np.hypot(xx - ARC[0], yy - ARC[1]) - ARC[2]
    deg = np.rad2deg(np.arctan2(yy - ARC[1], xx - ARC[0]))
    radial = np.clip((50 - np.abs(u - 5)) / 6, 0, 1)
    fields = []
    for ref, cut, stop in _arch_spans():
        a, b = sorted((cut, stop)); near = cut + (5 if stop < cut else -5)   # an overlap into the clean arch, over the old cut
        lo, hi = min(a, near), max(b, near)
        w = np.clip(np.minimum(deg - lo, hi - deg) / 1.5, 0, 1) * radial
        fields.append((ref, w))
    return u, deg, fields

def _sweep(prof, u):
    """lay a section (len(U) x C) out along the circle"""
    idx = np.clip(u - U[0], 0, len(U) - 1)
    i0 = np.floor(idx).astype(int); i1 = np.minimum(i0 + 1, len(U) - 1); f = (idx - i0)[..., None]
    return prof[i0] * (1 - f) + prof[i1] * f

def arch_weight(shape):
    """where the drawn arch replaces what was there (over the old cut too, which the feathered wall only half covers)"""
    u, deg, fields = _arch_field(shape)
    w = np.zeros(shape[:2], np.float32)
    for ref, f in fields: w = np.maximum(w, f)
    return w

def arch_ratio(top, paper):
    """colour: the arch's light over the paper, as a multiplier (1 away from it)"""
    u, deg, fields = _arch_field(top.shape)
    M = np.ones_like(top)
    for ref, w in fields:
        prof = np.median(_polar(top, ref) / np.maximum(_polar(paper, ref), 1), axis=1)
        M = M * (1 + (_sweep(prof, u) - 1) * w[..., None])
    return M

def arch_surface(top, wall, normal):
    """heights: the section's rise over the plain wall; normals: its slope, turned with the circle (green points up)"""
    u, deg, fields = _arch_field(top.shape)
    out = wall.copy()
    for ref, w in fields:
        d = _polar(top, ref) - _polar(wall, ref)
        if normal:
            t = np.deg2rad(ref)[None]
            nx, ny = d[..., 2], -d[..., 1]               # BGR: red is x, green is y (up), so image-down y is -green
            radial = np.median(nx * np.cos(t) + ny * np.sin(t), axis=1)
            tang = np.median(-nx * np.sin(t) + ny * np.cos(t), axis=1)
            T = np.deg2rad(deg)
            r = _sweep(radial[:, None], u)[..., 0]; g = _sweep(tang[:, None], u)[..., 0]
            X = r * np.cos(T) - g * np.sin(T); Y = r * np.sin(T) + g * np.cos(T)
            add = np.zeros_like(out); add[..., 2] = X; add[..., 1] = -Y
            add[..., 0] = _sweep(np.median(d[..., 0], axis=1)[:, None], u)[..., 0]
        else:
            add = _sweep(np.median(d.reshape(len(U), len(ref), -1), axis=1), u).reshape(out.shape)
        out = out + add * (w[..., None] if out.ndim == 3 else w)
    return out

def colour(name, out_path):
    full = src(name).astype(np.float32); top = full[:TOPR]
    paper = paper_light(top)
    arch = arch_ratio(top, paper)
    wall = rebuild(top, paper) * arch
    hf = np.maximum(Hf, arch_weight(top.shape))[..., None]
    bg = top * (1 - hf) + wall * hf
    # their shadows: the darkening of the paper round them (not where the frame's sides are, nor the arch), moved with them
    sh = np.clip(top / np.maximum(paper * arch, 1), 0.55, 1.0)
    ring = (Hz * (1 - np.clip(A * 3, 0, 1)))[..., None] * (1 - sidecol[..., None])
    # nor the arch's band: the dark seam where it met the old heads must not travel with them
    yy, xx = np.mgrid[0:TOPR, 0:W].astype(np.float32)
    ub = np.hypot(xx - ARC[0], yy - ARC[1]) - ARC[2]
    ring = ring * (1 - np.clip((26 - np.abs(ub - 11)) / 4, 0, 1))[..., None]
    sh = 1 + (sh - 1) * ring
    sh2 = 1 + warp(sh - 1)
    obj2 = warp(top * A[..., None])
    newtop = bg * sh2 * (1 - A2[..., None]) + obj2
    full[:TOPR] = np.clip(newtop, 0, 255)
    cv2.imwrite(str(out_path), full.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])

def surface(name, out_path, quality=92):
    """normals and heights: the plain paper's value behind them (its median), the sides carried down; then them, moved"""
    full = src(name).astype(np.float32); top = full[:TOPR]
    plainm = (Hz < 0.5) & (sidecol[0][None, :] < 0.5)
    med = np.median(top[plainm], axis=0)
    wall = np.broadcast_to(med, top.shape).copy()
    s = sidecol[..., None] if top.ndim == 3 else sidecol
    wall = wall * (1 - s) + np.broadcast_to(np.median(top[YREF[0]:YREF[1]], axis=0)[None], top.shape) * s
    wall = arch_surface(top, wall, name == 'normal.jpg')
    hfm = np.maximum(Hf, arch_weight(top.shape))
    hf = hfm[..., None] if top.ndim == 3 else hfm
    a2 = A2[..., None] if top.ndim == 3 else A2
    a = A[..., None] if top.ndim == 3 else A
    bg = top * (1 - hf) + wall * hf
    full[:TOPR] = np.clip(bg * (1 - a2) + warp(top * a), 0, 255)
    cv2.imwrite(str(out_path), full.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, quality])

def moved(name, out_path, rows=TOPR):
    """masks: only them, so they simply move"""
    full = src(name).astype(np.float32)
    full[:rows] = warp(full[:rows], rows)
    params = [cv2.IMWRITE_PNG_COMPRESSION, 9] if str(out_path).endswith('.png') else [cv2.IMWRITE_JPEG_QUALITY, 95]
    cv2.imwrite(str(out_path), np.clip(full + .5, 0, 255).astype(np.uint8), params)

if __name__ == '__main__':
    print('layout', L.P)
    for n in ['base_plain.jpg', 'base_frames.jpg', 'no_figures_base.jpg']: colour(n, FILES[n])
    surface('normal.jpg', FILES['normal.jpg'])
    surface('height.jpg', FILES['height.jpg'], 95)
    moved('mask.jpg', FILES['mask.jpg'])
    moved('opening_objects.png', FILES['opening_objects.png'])
    moved('chest_mask.png', FILES['chest_mask.png'], 1320)
    print('done; the chest foot is now at row', round(L.T(583, 1189)[1]))
