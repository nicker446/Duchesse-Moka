# Apply a mask saved from the painter (site/editor.html) to the live site.
# Usage: python3 tools/apply_mask.py saved_mask.png   -> rewrites site/mask.jpg (R = relief sheen, G = gold beans)
import sys, cv2, numpy as np, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
m = cv2.imread(sys.argv[1], cv2.IMREAD_COLOR)            # BGR
assert m is not None and m.shape[:2] in ((1448, 1086), (1308, 1086), (2518, 1086)), 'expected a 1086x1448, 1308 or 2518 mask'
out = np.dstack([np.zeros_like(m[..., 0]), m[..., 1], m[..., 2]])
if out.shape[0] == 1448:                                  # painted on the full frame: take out the same rows as the relief
    sys.path.insert(0, str(root / 'tools')); from trim_relief import trim
    out = np.clip(trim(out) + .5, 0, 255).astype(np.uint8)
if out.shape[0] == 1308:                                  # and the blank paper added below the frame
    sys.path.insert(0, str(root / 'tools')); from extend_relief import EXTRA
    out = np.concatenate([out, np.zeros((EXTRA,) + out.shape[1:], np.uint8)])
cv2.imwrite(str(root / 'site/mask.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print('site/mask.jpg updated')
