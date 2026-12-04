# The product pages' pictures (落合 2026-12-04): her product photographs, made by her with ChatGPT, kept in
# assets/products/<name>/ as she sent them; the page gets copies no wider than 1600 px. Also a small seamless tile of the
# relief's own paper (from the wall beside it), so the product sheet is the same paper as the wall.
import pathlib, numpy as np, cv2
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
A, S = root / 'assets/products', root / 'site/products'
for d in sorted(p for p in A.iterdir() if p.is_dir()):
    (S / d.name).mkdir(parents=True, exist_ok=True)
    for f in sorted(d.glob('*.jpg')):                  # (sub-folders, such as unused/, are not published)
        im = Image.open(f).convert('RGB')
        if im.width > 1600: im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        im.save(S / d.name / f.name, quality=86, optimize=True, progressive=True)
        print(d.name, f.name, im.size)
        # a portrait photograph also gets a 4:3 copy for the gallery's window: each row carries on sideways in the
        # colour at its own edge (the backdrops are plain), softened so the join cannot be seen
        if im.height > im.width:
            a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; W = round(h * 4 / 3); L = (W - w) // 2
            wide = cv2.copyMakeBorder(a, 0, 0, L, W - w - L, cv2.BORDER_REPLICATE)
            soft = cv2.GaussianBlur(wide, (0, 0), 6)
            ramp = np.clip(np.abs(np.arange(W) - (L + w / 2)) - (w / 2 - 12), 0, 24)[None, :, None] / 24     # 0 inside, 1 outside
            wide = wide * (1 - ramp) + soft * ramp
            Image.fromarray(np.clip(wide, 0, 255).astype(np.uint8)).save(S / d.name / (f.stem + '_wide.jpg'), quality=86, optimize=True, progressive=True)
            print(d.name, f.stem + '_wide.jpg', (W, h))
# the paper: a patch of the wall, its slow light taken out, mirrored into a tile that repeats without a seam
w = cv2.imread(str(root / 'site/wall_l.jpg')).astype(np.float32)
p = w[1300:1556, 300:556]
p = p - cv2.GaussianBlur(p, (0, 0), 24) + p.mean(axis=(0, 1))
t = np.vstack([np.hstack([p, p[:, ::-1]]), np.hstack([p[::-1], p[::-1, ::-1]])])
cv2.imwrite(str(S / 'paper.jpg'), np.clip(t, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
print('paper', t.shape, t.mean(axis=(0, 1)))
