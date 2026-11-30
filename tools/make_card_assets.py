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
