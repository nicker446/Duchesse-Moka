#!/usr/bin/env bash
# Rebuild every texture of the site from a cutout (RGBA, transparent background) and the plate.
# Usage: pipeline/build.sh assets/source/11_cutout_v2.webp
# Needs: python3 with numpy, opencv-python, pillow; and a Python with torch + transformers for depth.py
#        (set DEPTH_PY to that interpreter, e.g. a venv: DEPTH_PY=.venv/bin/python).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; P="$ROOT/pipeline"
CUT="${1:?cutout path}"; DEPTH_PY="${DEPTH_PY:-python3}"
DY="${DY:-90}"; LOGO_CY="${LOGO_CY:-250}"   # desktop: figures moved up DY px; crest centre y in the 1448 px frame
W="$ROOT/build"; mkdir -p "$W/I" "$W/d" "$W/m"
cp "$ROOT/assets/source/06_plate.webp" "$W/I/6.webp"
python3 "$P/prep_cutout.py" "$CUT" "$W/I/5.webp"                 # fit into the 1086x1448 frame
# desktop
LOGO_CY="$LOGO_CY" python3 "$P/compose_desktop.py" "$W/I" "$W/d" "$DY"
"$DEPTH_PY" "$P/depth.py" "$W/d/base.png" "$W/d"
python3 "$P/maps_v2.py" "$W/d/base.png" "$W/d" 10 2.0
python3 "$P/soft_shadow.py" "$W/I" "$W/d" "$DY" 30 0.3 0.16
# mobile: iPhone 9:19.5 composition, crest box 640 px wide centred at y 700
python3 "$P/compose_mobile.py" "$W/I" "$W/m" 640 700
"$DEPTH_PY" "$P/depth.py" "$W/m/base.png" "$W/m"
python3 "$P/maps_v2.py" "$W/m/base.png" "$W/m" 10 2.0
python3 "$P/soft_shadow.py" "$W/I" "$W/m" -1 30 0.3 0.16
# bean layer: SAM mask of every coffee bean, carried through the same placement as the cutout
mkdir -p "$W/Ib" "$W/bd" "$W/bm"; cp "$W/I/6.webp" "$W/Ib/6.webp"
"$DEPTH_PY" "$P/bean_mask_sam.py" "$CUT" "$W/Ib/beans_src.webp" "$W/Ib/beans_src.png"
python3 "$P/prep_cutout.py" "$W/Ib/beans_src.webp" "$W/Ib/5.webp" "$CUT"
LOGO_CY="$LOGO_CY" python3 "$P/compose_desktop.py" "$W/Ib" "$W/bd" "$DY"
python3 "$P/compose_mobile.py" "$W/Ib" "$W/bm" 640 700
python3 - "$W" "$ROOT/site" <<'PY'
import sys, shutil
from PIL import Image
W, S = sys.argv[1], sys.argv[2]
Image.open(f'{W}/d/base_soft.png').convert('RGB').save(f'{S}/base.jpg', quality=92)
Image.open(f'{W}/m/base_soft.png').convert('RGB').save(f'{S}/base_m.jpg', quality=92)
for a, b in [('d/normal.jpg','normal.jpg'),('d/height.jpg','height.jpg'),('m/normal.jpg','normal_m.jpg')]:
    shutil.copy(f'{W}/{a}', f'{S}/{b}')
# mask texture: R = relief silhouette, G = coffee beans (full-resolution chroma so the channels do not bleed)
import cv2, numpy as np
for m, b, name in [('d/mask.jpg', 'bd/mask_sam.jpg', 'mask.jpg'), ('m/mask.jpg', 'bm/mask_sam.jpg', 'mask_m.jpg')]:
    r = cv2.imread(f'{W}/{m}', 0); g = cv2.imread(f'{W}/{b}', 0)
    cv2.imwrite(f'{S}/{name}', np.dstack([np.zeros_like(r), g, r]), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print('site textures updated')
PY

# side paper for wide screens (continues the relief past its left and right edges)
python3 "$ROOT/tools/unshadow.py"      # lift the figures' and chest's cast shadows off the paper (before the side paper is matched to it)
python3 "$ROOT/tools/make_wall_side.py"
python3 "$ROOT/tools/trim_relief.py"   # frame bottom up to just below the beans (desktop maps and the side paper)
python3 "$ROOT/tools/extend_relief.py" # more paper below the frame
python3 "$ROOT/tools/clean_relief.py"  # paint out the inner frame stubs the trim left in the lower corners
python3 "$ROOT/tools/widen_frame.py"  # the main frame's sides out to where the clothes end (canvas 1086 -> 1166)
mkdir -p "$ROOT/build/no_figures" && cp "$ROOT/site/base.jpg" "$ROOT/build/no_figures/base.jpg"   # the page before the figures
python3 "$ROOT/tools/place_figures.py"  # 落合's figures in the paper below the frame (pinwheel of four slots)
