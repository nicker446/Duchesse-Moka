# The chest on its own (落合 2026-12-01: "把箱子抠出来，我想给箱子更换材质"). site/chest_mask.png is 1166 x 1320 (the rows of
# the main relief, the same on the desktop and phone layouts), white where the chest is, its alpha the chest. It starts from
# the chest of the opening's objects (tools/make_opening_objects.py), without the beans, which keep their own gold; 落合 can
# repaint it on the page (the chest editor in the tuning panel).
import pathlib, numpy as np
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
ROWS = 1320
obj = np.asarray(Image.open(S / 'opening_objects.png'))[:ROWS, :, 1] > 128
beans = np.asarray(Image.open(S / 'mask.jpg').convert('RGB'))[:ROWS, :, 1] > 128
chest = obj & ~beans
a = (chest * 255).astype(np.uint8)
rgba = np.dstack([np.full_like(a, 255)] * 3 + [a])
Image.fromarray(rgba).save(S / 'chest_mask.png', optimize=True)
print('chest pixels', int(chest.sum()))
# 落合 2026-12-01 cut the chest out herself in the chest editor; site/chest_mask.png is now her outline (saved in the page,
# copied into the repo). Running this script again would put the first, automatic outline back.
