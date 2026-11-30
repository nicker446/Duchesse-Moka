# Lift the cast shadows of the figures and the chest off the paper (落合 2026-11-30: "把…阴影、影子取消掉，我看一下").
# Works on the full-frame desktop base (1086 x 1448, before trim). Only paper is touched (mask R below 0.5): its broad light
# is measured with a median filter (thin carved lines like the frame and the arch are narrower than the window, so they are
# ignored), compared with the clean paper light nearby (an upper envelope), and darker areas are lifted multiplicatively,
# which keeps the grain and the carved lines as they are. Input/output: site/base.jpg.
import pathlib, sys, numpy as np, cv2
from scipy import ndimage as nd
root = pathlib.Path(__file__).resolve().parent.parent
path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'site/base.jpg'
mpath = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else root / 'site/mask.jpg'
a = cv2.imread(str(path), cv2.IMREAD_COLOR).astype(np.float32)
m = cv2.imread(str(mpath), cv2.IMREAD_COLOR)[..., 2].astype(np.float32) / 255     # R channel = the relief's silhouette
assert a.shape[:2] == m.shape[:2] == (1448, 1086), (a.shape, m.shape)
L = a.mean(2)
paper = m < 0.5
# fill the relief with nearby paper so filters near its edge see paper, not plaster figures
idx = nd.distance_transform_edt(~paper, return_distances=False, return_indices=True)
Lp = L[tuple(idx)]
broad = cv2.GaussianBlur(nd.median_filter(Lp, size=13), (0, 0), 1.5)             # the paper's light at this spot, shadows included
clean = cv2.GaussianBlur(nd.maximum_filter(broad, size=121), (0, 0), 35)          # the light the paper would have without them
gain = np.clip(clean / np.maximum(broad, 1), 1.0, 1.5)
gain = np.where(paper, gain, 1.0)
gain = cv2.GaussianBlur(gain.astype(np.float32), (0, 0), 1.2)                        # no step at the silhouette
gain = np.where(m > 0.5, 1.0, gain)
out = a * gain[..., None]
# never brighter than clean paper plus its own grain: no halos where a shadow edge meets lit paper
cap = (clean + (L - broad).clip(0, None) + 2)[..., None]
out = np.where(paper[..., None], np.minimum(out, cap * out / np.maximum(out.mean(2, keepdims=True), 1)), out)
out = np.clip(out, 0, 255)
cv2.imwrite(str(path), (out + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print('lifted', round(float((gain > 1.01).mean()), 3), 'of the frame; max gain', round(float(gain.max()), 2))
