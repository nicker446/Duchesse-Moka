# The layout desk (落合 2026-12-04: "给我开放一个权限，编辑主页第一页浮雕的大小、背景边框的大小（还要能增长增短）、
# 字的大小；我自己微调，调完再让你固定"). A page with sliders and a live preview of the first panel, built from layers
# cut out of the relief as it is; what she saves goes to the page's database, and Claude later rebuilds the real maps
# (base, normals, height, masks, gold, cards) from those numbers. This script makes the layers and writes the page.
#   site/layout/paper.jpg     the empty paper (the opening's blank relief), rows 0..1900
#   site/layout/frame.png     the top panel's frame and arch without the figures, alpha = where it differs from the paper
#   site/layout/objects.png   the two figures, the chest and the beans (mask.jpg), cut out
#   site/layout/below.jpg     the relief from the bottom of the top panel down (Apollo's card and on), rows 1266..1900
#   site/layout/crest.png     the crest in the page's gold; site/layout/head.png the header strip at rest
#   site/layout_editor.html   the page
import json, pathlib, numpy as np, cv2
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'; OUT = S / 'layout'
FH, BOT = 1266, 1900           # the top panel ends at row 1266 (Apollo's card starts at 1276); the preview goes to 1900
CREST = [373, 153, 420, 294]   # the crest's box on the relief (from the page's CSS: 31.990% 5.016% 36.021% 9.639%)

def main():
    OUT.mkdir(exist_ok=True)
    # 落合 2026-12-04: the desk works on the relief as it first was (build/pre_layout/, kept by tools/apply_layout.py); what
    # she saves is the whole layout from there, so it opens on the site as it is now and saving again never adds twice
    pre = root / 'build/pre_layout'
    base = cv2.imread(str(S / 'base.jpg')).astype(np.float32)
    if (pre / 'base_plain.jpg').exists(): base[:FH] = cv2.imread(str(pre / 'base_plain.jpg')).astype(np.float32)[:FH]
    blank = cv2.imread(str(S / 'base_blank.jpg')).astype(np.float32)
    mask = cv2.imread(str(pre / 'mask.jpg' if (pre / 'mask.jpg').exists() else S / 'mask.jpg'))
    obj = (mask[..., 2] > 128).astype(np.float32)
    obj = cv2.GaussianBlur(cv2.dilate(obj, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
    cv2.imwrite(str(OUT / 'paper.jpg'), blank[:BOT].astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
    # the frame: where the relief differs from the bare paper, outside the figures (their soft shadows mostly fall away
    # because only the sharper part of the difference is kept)
    top = base[:FH].copy(); bl = blank[:FH]
    d = np.abs(top - bl).mean(2)
    sharp = np.clip(d - cv2.GaussianBlur(d, (0, 0), 14) * 0.7, 0, None)
    a = np.clip(sharp / 6, 0, 1)
    a = cv2.GaussianBlur(cv2.dilate(a, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    o = cv2.GaussianBlur(cv2.dilate(obj[:FH], np.ones((15, 15), np.uint8)), (0, 0), 4)
    a = a * (1 - o)
    rgba = np.dstack([top, np.clip(a, 0, 1) * 255]).astype(np.uint8)
    cv2.imwrite(str(OUT / 'frame.png'), rgba)
    # the figures, the chest and the beans
    ys, xs = np.where(obj[:FH] > 0.02); x0, x1, y0, y1 = xs.min() - 4, xs.max() + 5, ys.min() - 4, ys.max() + 5
    cv2.imwrite(str(OUT / 'objects.png'), np.dstack([base[y0:y1, x0:x1], obj[y0:y1, x0:x1] * 255]).astype(np.uint8))
    cv2.imwrite(str(OUT / 'below.jpg'), base[FH:BOT].astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
    # the crest, in the page's gold (its plaster picture's light mapped onto a warm ramp)
    lg = np.asarray(Image.open(S / 'logo.png').convert('RGBA')).astype(np.float32)
    lum = lg[..., :3].mean(2) / 255
    ramp = np.array([[70, 44, 14], [150, 108, 44], [204, 160, 80], [236, 206, 134], [250, 236, 190]], np.float32)
    t = np.clip((lum - 0.55) / 0.45, 0, 1) * (len(ramp) - 1); i = np.clip(t.astype(int), 0, len(ramp) - 2); f = (t - i)[..., None]
    g = ramp[i] * (1 - f) + ramp[i + 1] * f
    Image.fromarray(np.dstack([g, lg[..., 3]]).astype(np.uint8)).resize((CREST[2] * 2, CREST[3] * 2), Image.LANCZOS).save(OUT / 'crest.png')
    # the header strip at rest
    L = json.loads((S / 'wallhead/layout.json').read_text())
    head = Image.open(S / 'wallhead/band.jpg').convert('RGBA')
    for n, (x, y, w, h) in L['desk']['items'].items():
        head.alpha_composite(Image.open(S / f'wallhead/{n}.png').convert('RGBA').resize((w, h), Image.LANCZOS), (x, y))
    head.convert('RGB').save(OUT / 'head.jpg', quality=90)
    meta = {'FH': FH, 'BOT': BOT, 'HEAD': L['desk']['H'], 'OBJ': [int(x0), int(y0), int(x1 - x0), int(y1 - y0)], 'CREST': CREST}
    page = (root / 'tools/layout_editor.html').read_text().replace('@META@', json.dumps(meta))
    (S / 'layout_editor.html').write_text(page)
    print('written', meta)

if __name__ == '__main__':
    main()
