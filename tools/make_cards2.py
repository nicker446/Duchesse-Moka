# assets/cards2/dm2_<god>.png (ChatGPT, die-cut card on black) -> site/cards/<god>.webp with a transparent background
import pathlib, numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, binary_opening, gaussian_filter
root = pathlib.Path(__file__).resolve().parent.parent
out = root / 'site/cards'; out.mkdir(exist_ok=True)
for p in sorted((root / 'assets/cards2').glob('dm2_*.png')):
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
    L = a.max(2)
    solid = binary_fill_holes(binary_opening(L > .25, iterations=2))          # the card, foil and deep shadows included
    soft = np.clip((L - .04) / .5, 0, 1)                                        # the edge, anti-aliased against the black
    alpha = np.where(solid, 1.0, soft * (gaussian_filter(solid.astype(np.float32), 2) > .02))
    # take the black back out of the edge pixels
    rgb = np.clip(a / np.maximum(alpha[..., None], 1e-3), 0, 1)
    ys, xs = np.where(alpha > .02)
    y0, y1, x0, x1 = ys.min() - 4, ys.max() + 5, xs.min() - 4, xs.max() + 5
    img = np.dstack([rgb, alpha])[y0:y1, x0:x1]
    im = Image.fromarray((img * 255 + .5).astype(np.uint8))
    h = 960; im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    name = p.stem.replace('dm2_', '')
    im.save(out / f'{name}.webp', quality=86, method=6)
    print(name, im.size, (out / f'{name}.webp').stat().st_size // 1024, 'KB')
