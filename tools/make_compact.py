# Takes rows compact.C0..C1 out of every map of the relief, desktop and phone (see tools/compact.py), and moves the
# card layout (site/cards/rects*.json, gold*.json) up with them. Run after tools/make_phone_assets.py and before
# tools/make_card_text.py. Each picture is cut only while it still has its full height, and the layouts carry a marker,
# so running this twice does nothing more.
import json, pathlib, numpy as np, cv2
import compact as CP
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
MAPS = ['base.jpg', 'base_plain.jpg', 'base_frames.jpg', 'base_blank.jpg', 'cardfx.jpg', 'normal.jpg', 'height.jpg',
        'mask.jpg', 'gold.png', 'opening_objects.png']
FULL = {'': 3050, '_p': 4255}


def side_weight(w):
    x = np.arange(w, dtype=np.float32)
    a, b = CP.SIDE
    return np.clip(np.maximum((a - x) / 8 + 0.5, (x - b) / 8 + 0.5), 0, 1)


def cut(im, corners=True):
    out = np.concatenate([im[:CP.C0], im[CP.C1:]], axis=0).astype(np.float32)
    if corners:
        w = side_weight(im.shape[1])
        w = w[None, :, None] if im.ndim == 3 else w[None, :]
        r0 = CP.C0 - CP.CORNER
        out[r0:CP.C0] = out[r0:CP.C0] * (1 - w) + im[CP.C1 - CP.CORNER:CP.C1].astype(np.float32) * w
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def save(path, im):
    if path.suffix == '.png': cv2.imwrite(str(path), im, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    else:
        q = 95 if path.name.startswith(('normal', 'height', 'mask')) else 92
        cv2.imwrite(str(path), im, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])


def pictures():
    done = []
    for sfx, H in FULL.items():
        for n in MAPS:
            p = S / n.replace('.', sfx + '.', 1)
            im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
            if im.shape[0] != H: continue
            save(p, cut(im)); done.append(p.name)
    for n in ['wall_l.jpg', 'wall_r.jpg']:                     # the walls beside the relief: rows simply taken out
        p = S / n; im = cv2.imread(str(p))
        if im.shape[0] == FULL['']: save(p, cut(im, corners=False)); done.append(n)
    p = S / 'chest_mask.png'; im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    if im.shape[0] == 1320: save(p, cut(im, corners=False)); done.append(p.name)   # rows 0-1320 -> 0-915
    return done


def layouts():
    done = []
    for sfx in ['', '_p']:
        p = S / 'cards' / f'rects{sfx}.json'; R = json.loads(p.read_text())
        if 'compact' not in R:
            R['H'] -= CP.D
            for v in R['panels'].values():
                v['px'][1] = CP.f(v['px'][1]); v['fig'][1] = CP.f(v['fig'][1])
                x, y, w, h = v['px']; v['pct'] = [round(100 * x / R['W'], 4), round(100 * y / R['H'], 4), round(100 * w / R['W'], 4), round(100 * h / R['H'], 4)]
            R['compact'] = [CP.C0, CP.C1]; p.write_text(json.dumps(R)); done.append(p.name)
        p = S / 'cards' / f'gold{sfx}.json'; G = json.loads(p.read_text())
        if 'compact' not in G:
            pt = lambda q: [q[0], CP.f(q[1])]
            for st in G['stations']:
                if 'rows' in st: st['rows'] = [CP.f(r) for r in st['rows']]
                for k in ('entry', 'exit'):
                    if k in st: st[k] = [pt(q) for q in st[k]]
            G['streams'] = [[[pt(q) for q in line] for line in group] for group in G['streams']]
            G['compact'] = [CP.C0, CP.C1]; p.write_text(json.dumps(G)); done.append(p.name)
    return done


if __name__ == '__main__':
    print('cut', pictures()); print('moved', layouts())
