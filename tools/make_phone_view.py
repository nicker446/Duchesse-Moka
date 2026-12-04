# The desktop page as seen on a phone (落合 2026-12-04: "手机版看电脑版卡的不得了，一进去完全动不了，加载太慢了").
# The whole 1440 px page is shown about 390 px wide there, so it does not need the full pictures: this builds a lighter
# copy for that link only (build/phone_view/), the real site is untouched.
#   - the relief's maps at 70 % (each of them is 14 MB on the GPU at full size, about 7 MB like this), the side walls,
#     the crest and the card lettering smaller too; the page reads them in relief coordinates, so nothing else changes
#   - the page draws at 0.75 of its CSS pixels instead of 1 (it is shown at about 0.8 of them on a phone)
#   - index.html is the shell (site/phone_view/index.html), desktop.html the page with the finger-as-mouse shim
# Run after tools/make_deploy.mjs.
import pathlib, shutil
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
DEP = root / 'deploy'; OUT = root / 'build/phone_view'
SCALE = {                      # picture -> scale
    'base.jpg': .7, 'base_plain.jpg': .7, 'base_frames.jpg': .7, 'base_blank.jpg': .7, 'cardfx.jpg': .7,
    'normal.jpg': .7, 'height.jpg': .7, 'mask.jpg': .7, 'gold.png': .7, 'opening_objects.png': .7,
    'wall_l.jpg': .6, 'wall_r.jpg': .6, 'logo.png': .62, 'logo_normal.jpg': .62,
}
DPR = 0.75


def shrink(src, dst, s):
    im = Image.open(src)
    w, h = im.size
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix == '.png': im.save(dst, optimize=True)
    else: im.convert('RGB').save(dst, quality=86, subsampling=0 if dst.name in ('normal.jpg', 'height.jpg', 'mask.jpg') else 2)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, s in SCALE.items(): shrink(DEP / name, OUT / name, s)
    for f in sorted((DEP / 'cardtext').glob('*.png')):
        if '_p.' not in f.name and '_p_' not in f.name: shrink(f, OUT / 'cardtext' / f.name, .55)   # (the phone layout's own are not used)
    for f in sorted((DEP / 'cards').glob('*.jpg')): shrink(f, OUT / 'cards' / f.name, .6)
    pc = (DEP / 'pc.html').read_text()
    a = "Object.defineProperty(window, 'devicePixelRatio', { get: () => 1 });"
    assert pc.count(a) == 1
    pc = pc.replace(a, a.replace('=> 1', f'=> {DPR}'))
    shim = (root / 'site/phone_view/shim.html').read_text()
    i = pc.rindex('</body>') if '</body>' in pc else len(pc)
    (OUT / 'desktop.html').write_text(pc[:i] + shim + pc[i:])
    shutil.copyfile(root / 'site/phone_view/index.html', OUT / 'index.html')
    tot = sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file())
    print('build/phone_view written,', round(tot / 1e6, 2), 'MB')


if __name__ == '__main__':
    main()
