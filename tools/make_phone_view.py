# The desktop page as seen on a phone (落合 2026-12-04: "手机版看电脑版卡的不得了，一进去完全动不了，加载太慢了").
# The whole 1440 px page is shown about 390 px wide there, so it does not need the full pictures: this writes lighter
# copies of them to site/pc_light/ (kept in the repository, since Vercel's build has no Python). tools/make_deploy.mjs
# then builds /pc from them: deploy/pc.html is the shell (site/phone_view/index.html), deploy/pcv/frame.html the page
# with the finger-as-mouse shim, drawn at 0.75 of its CSS pixels, reading the light pictures.
#   - the relief's maps at 70 % (each of them is 14 MB on the GPU at full size, about 7 MB like this), the side walls,
#     the crest and the card lettering smaller too; the page reads them in relief coordinates, so nothing else changes
# Run after tools/make_card_text.py and tools/make_wall_head.py, before tools/make_deploy.mjs.
import pathlib, shutil
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'; OUT = S / 'pc_light'
SCALE = {                      # picture -> scale
    'base.jpg': .7, 'base_plain.jpg': .7, 'base_frames.jpg': .7, 'base_blank.jpg': .7, 'cardfx.jpg': .7,
    'normal.jpg': .7, 'height.jpg': .7, 'mask.jpg': .7, 'gold.png': .7, 'opening_objects.png': .7,
    'wall_l.jpg': .6, 'wall_r.jpg': .6, 'logo.png': .62, 'logo_normal.jpg': .62,
}


def shrink(src, dst, s):
    im = Image.open(src)
    w, h = im.size
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix == '.png': im.save(dst, optimize=True)
    else: im.convert('RGB').save(dst, quality=86, subsampling=0 if dst.name in ('normal.jpg', 'height.jpg', 'mask.jpg') else 2)


def main():
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
    for name, s in SCALE.items(): shrink(S / name, OUT / name, s)
    for f in sorted((S / 'cardtext').glob('*.png')):
        if '_p.' not in f.name and '_p_' not in f.name: shrink(f, OUT / 'cardtext' / f.name, .55)   # (the phone layout's own are not used)
    for f in sorted((S / 'cards').glob('*.jpg')): shrink(f, OUT / 'cards' / f.name, .6)
    # 落合 2026-12-05: the crest is the loading now, so it must arrive first: the public site reads a WebP copy of it
    # (about a quarter of the PNG; the letters' alpha exact, their shade within a step or two)
    Image.open(S / 'logo.png').save(S / 'logo.webp', quality=92, alpha_quality=100, method=6)
    print('site/logo.webp written,', round((S / 'logo.webp').stat().st_size / 1e3), 'KB')
    tot = sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file())
    print('site/pc_light written,', round(tot / 1e6, 2), 'MB')


if __name__ == '__main__':
    main()
