# The opening's objects (落合 2026-11-30): the relief above is woken one object at a time, as the panels rise: the knight, the
# chest (with its beans), the goddess, and the rest (frame, arch). site/opening_objects.png: R = 0 knight, 85 chest,
# 170 goddess, 255 the rest. Split by a watershed on the relief's own picture from a seed in each, inside the silhouette.
import pathlib, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
ROWS = 1320
m = np.asarray(Image.open(S / 'mask.jpg').convert('RGB')).astype(np.float32) / 255
fg = np.maximum(m[..., 0], m[..., 1])[:ROWS] > 0.5
b = cv2.imread(str(S / 'base.jpg'))[:ROWS]
# the chest is a box: inside its outline it is the chest (but for the goddess's arm resting on its lid), and so are the
# beans spilled on the floor; the rest of the silhouette is the knight to the left, the goddess to the right
yy, xx = np.mgrid[0:fg.shape[0], 0:fg.shape[1]]
# the chest's own outline: the lid and its scrolls, the knight's drape over its left side, the goddess's hand on its lid
# and her drape over its right side, the front box below (drawn on the picture at full size)
chest = np.zeros(fg.shape, np.uint8)
# (落合 2026-12-01: a straight cut showed through the right scroll while the chest rose) the outline now follows the carving:
# the two scrolls are round, the lid's sides run along the creases where the knight's and the goddess's drapes meet them,
# and the goddess's forearm and fingers, lying over the right scroll, are hers
cv2.fillPoly(chest, [np.array([(358, 424), (500, 425), (700, 426), (787, 428), (838, 481), (834, 515), (820, 545), (815, 600),
                               (812, 650), (812, 700), (814, 760), (822, 800), (870, 804), (870, 1128), (282, 1128), (282, 804),
                               (332, 800), (334, 700), (326, 600), (318, 545), (300, 520), (296, 483)], np.int32)], 1)
cv2.circle(chest, (358, 483), 63, 1, -1)                    # the left scroll
cv2.circle(chest, (787, 481), 54, 1, -1)                    # the right scroll
hers = np.zeros(fg.shape, np.uint8)
cv2.fillPoly(hers, [np.array([(690, 378), (845, 405), (858, 432), (888, 450), (892, 502), (846, 503), (822, 498), (821, 447),
                              (800, 438), (770, 431), (740, 430), (690, 424)], np.int32)], 1)
chest = chest.astype(bool) & ~hers.astype(bool)
arm = np.zeros(fg.shape, bool)
beans = (np.asarray(Image.open(S / 'mask.jpg').convert('RGB'))[:ROWS, :, 1] > 128) & (yy > 1090)
ws = np.where(xx < 583, 1, 3)
ws[(chest & ~arm) | beans] = 2
ws[~fg] = 4
# soft memberships (R knight, G chest, B goddess; the rest is the frame, the arch and the paper), feathered so that two
# objects rising at different moments meet without a seam
H = cv2.imread(str(S / 'base.jpg')).shape[0]
soft = np.zeros((H, b.shape[1], 3), np.float32)
for c, k in enumerate((1, 2, 3)):
    soft[:ROWS, :, c] = cv2.GaussianBlur((ws == k).astype(np.float32), (0, 0), 2.5)
Image.fromarray(np.clip(soft * 255 + .5, 0, 255).astype(np.uint8)).save(S / 'opening_objects.png', optimize=True)
print({k: int((ws == k).sum()) for k in range(1, 5)})
