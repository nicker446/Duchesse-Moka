# Fix 落合's layout (tools/layout_params.py) into the relief's source maps: the two figures, the chest and the beans of the
# first panel are scaled about the chest's foot and moved. Where they no longer stand, the wall shows: the paper (the
# blank relief's grain under the finished relief's light), and at the far left and right the frame's sides, carried on
# from a clean row below the figures. Their soft shadows move with them.
# The maps are read from build/pre_layout/ (copied there the first time), so running this again starts from the original.
# Then run the usual chain: place_figures, make_card_assets, make_gold_assets, make_phone_assets, make_card_text,
# make_wall_head, make_layout_editor, make_choose_page.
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

def colour(name, out_path):
    full = src(name).astype(np.float32); top = full[:TOPR]
    paper = paper_light(top)
    wall = rebuild(top, paper)
    bg = top * (1 - Hf[..., None]) + wall * Hf[..., None]
    # their shadows: the darkening of the paper round them (not where the frame's sides are), moved with them
    sh = np.clip(top / np.maximum(paper, 1), 0.55, 1.0)
    ring = (Hz * (1 - np.clip(A * 3, 0, 1)))[..., None] * (1 - sidecol[..., None])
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
    hf = Hf[..., None] if top.ndim == 3 else Hf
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
