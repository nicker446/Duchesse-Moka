# Desktop relief: the main frame's two sides out to where the clothes end (落合 2026-11-30: "两侧的这个边框稍微往两侧宽一些，
# 刚刚好截止在衣服边缘左右"). The knight's cloak reached column 10 and ran over the frame's three side lines (25, 36, 48 px
# in from each edge); the goddess's dress reached 1062. The canvas grows D columns each side and the frame is laid again
# D further out, so its innermost line now runs just outside the cloak.
#   base:   the old frame divided out (the frame pieces were cut from this very frame), D columns of the side paper added
#           each side (the side paper continued these edges, so the join is the old one), the frame multiplied back in at
#           the new width. The figures and the beans are left exactly as they were.
#   normal, height: the outermost column repeated; mask: zeros (no metal in the new paper).
#   wall_l, wall_r: their D columns next to the relief move into the relief.
# Run after tools/clean_relief.py, before tools/place_figures.py. Safe to rerun: maps already W1 wide are left alone.
import pathlib, sys, numpy as np, cv2
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / 'tools'))
from place_figures import frame_ratio
W0, D = 1086, 40
W1 = W0 + 2 * D
HF = 1308                                                  # the main frame: rows 0..1308, the full width
S = root / 'site'

def load(n): return np.asarray(Image.open(S / n).convert('RGB')).astype(np.float32)
def save(a, n, q=92): Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(S / n, quality=q, subsampling=0)

if __name__ == '__main__':
    base = load('base.jpg')
    if base.shape[1] == W1: print('already', W1); sys.exit()
    assert base.shape[1] == W0, base.shape
    mask, wl, wr = load('mask.jpg'), load('wall_l.jpg'), load('wall_r.jpg')
    keep = np.clip(np.maximum(mask[..., 0], mask[..., 1]) / 255 * 2, 0, 1)            # figures (R) and beans (G)
    keep = cv2.GaussianBlur(cv2.dilate(keep, np.ones((3, 3), np.uint8)), (0, 0), 1.0)[..., None]
    paper = 1 - keep

    # the old frame painted out: wherever the frame shows on paper, the paper's own tone (filled in from around it) plus
    # grain from blank paper below the frame; figures and beans keep every pixel
    r_old = frame_ratio(W0, HF)
    line = (np.abs(cv2.GaussianBlur(r_old, (0, 0), 1.0) - 1) > 0.008).astype(np.uint8)
    line = cv2.dilate(line, np.ones((9, 9), np.uint8))
    hole = np.zeros(base.shape[:2], np.uint8); hole[:HF] = line
    hole[keep[..., 0] > 0.5] = 0
    smooth = cv2.GaussianBlur(base, (0, 0), 2.0)
    tone = cv2.inpaint(np.clip(smooth, 0, 255).astype(np.uint8), hole, 12, cv2.INPAINT_TELEA).astype(np.float32)
    tone = cv2.GaussianBlur(tone, (0, 0), 3.0) * hole[..., None] + smooth * (1 - hole[..., None])
    src = base[1400:2900, 200:900]                                                     # blank extended paper
    g = src - cv2.GaussianBlur(src, (0, 0), 2.0)
    reps = (int(np.ceil(base.shape[0] / g.shape[0])), int(np.ceil(base.shape[1] / g.shape[1])), 1)
    grain = np.tile(g, reps)[:base.shape[0], :base.shape[1]]
    soft = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2.0)[..., None] * paper
    base = base * (1 - soft) + (tone + grain) * soft

    # the grey left along the figures' outer sides (落合 2026-11-30: "人物身后两侧这个阴影给我去掉"): with the frame lines gone,
    # the paper's broad light is measured again (median, so the carved arch is ignored), compared with the clean light
    # nearby, and darker paper lifted multiplicatively (grain kept). Figures and beans untouched.
    from scipy import ndimage as nd
    L = base[:HF].mean(2); pap = keep[:HF, :, 0] < 0.5
    idx = nd.distance_transform_edt(~pap, return_distances=False, return_indices=True)
    Lp = L[tuple(idx)]
    broad = cv2.GaussianBlur(nd.median_filter(Lp, size=15), (0, 0), 1.5)
    clean = cv2.GaussianBlur(nd.maximum_filter(broad, size=101), (0, 0), 30)
    gain = np.clip(clean / np.maximum(broad, 1), 1.0, 1.35)
    gain = cv2.GaussianBlur(np.where(pap, gain, 1.0).astype(np.float32), (0, 0), 1.5)
    gain = np.where(pap, gain, 1.0)[..., None] * paper[:HF] + (1 - paper[:HF])
    lifted = base[:HF] * gain
    cap = (clean + (L - broad).clip(0, None) + 2)[..., None]
    base[:HF] = np.minimum(lifted, np.maximum(cap, base[:HF]))
    print('shadow lift: max gain', round(float(gain.max()), 2), 'area', round(float((gain > 1.02).mean()), 3))

    wide = np.concatenate([wl[:, -D:], base, wr[:, :D]], 1)
    pw = np.pad(paper, ((0, 0), (D, D), (0, 0)), constant_values=1)
    r_new = frame_ratio(W1, HF)[..., None]
    wide[:HF] = wide[:HF] * (1 - pw[:HF]) + wide[:HF] * r_new * pw[:HF]
    save(wide, 'base.jpg')
    save(wl[:, :-D], 'wall_l.jpg', 86); save(wr[:, D:], 'wall_r.jpg', 86)

    a = load('normal.jpg'); save(np.pad(a, ((0, 0), (D, D), (0, 0)), mode='edge'), 'normal.jpg', 95)
    h = np.asarray(Image.open(S / 'height.jpg').convert('L'))
    Image.fromarray(np.pad(h, ((0, 0), (D, D)), mode='edge')).save(S / 'height.jpg', quality=95)
    m = load('mask.jpg'); save(np.pad(m, ((0, 0), (D, D), (0, 0))), 'mask.jpg', 95)
    print(f'{W0} -> {W1}')
