# Bean mask in the cutout's own coordinates, by SAM (facebook/sam-vit-base) with box prompts.
# Writes an RGBA cutout whose alpha is (bean mask x cutout alpha), so it can go through the same
# prep/compose steps as the cutout and land exactly where the beans are on the desktop and mobile bases.
import sys, numpy as np, torch, cv2
from PIL import Image
from transformers import SamModel, SamProcessor
src, out = sys.argv[1], sys.argv[2]
rgba = np.array(Image.open(src).convert('RGBA')); a = rgba[..., 3].astype(np.float32)/255
img = (rgba[..., :3]*a[..., None] + 128*(1-a[..., None])).astype(np.uint8)
proc = SamProcessor.from_pretrained('facebook/sam-vit-base'); model = SamModel.from_pretrained('facebook/sam-vit-base').eval()
# boxes in 11_cutout_v2.webp pixels (2000x1934): every floor bean, and the pile inside the chest in tiles
FLOOR = [(300,1785,450,1905),(460,1820,625,1930),(1252,1785,1400,1900),(1362,1830,1510,1934),(1482,1790,1630,1900)]
PILE = [(x, y, x+150, y+130) for y in (1030, 1100) for x in range(540, 1440, 110)]
def seg(box, pad=30):
    x0, y0, x1, y1 = box; X0, Y0 = max(x0-pad, 0), max(y0-pad, 0); X1, Y1 = min(x1+pad, img.shape[1]), min(y1+pad, img.shape[0])
    tile = Image.fromarray(img[Y0:Y1, X0:X1])
    inp = proc(tile, input_boxes=[[[x0-X0, y0-Y0, x1-X0, y1-Y0]]], return_tensors='pt')
    with torch.no_grad(): o = model(**inp, multimask_output=False)
    m = proc.image_processor.post_process_masks(o.pred_masks, inp['original_sizes'], inp['reshaped_input_sizes'], binarize=False)[0][0, 0]
    full = np.zeros(a.shape, np.float32); full[Y0:Y1, X0:X1] = torch.sigmoid(m).numpy(); return full
mask = np.zeros(a.shape, np.float32)
for b in FLOOR: mask = np.maximum(mask, seg(b))
# the pile: one point prompt per grid cell, keep every mask the size of a single bean (automatic-mask style)
win = np.zeros(a.shape, np.uint8)
cv2.fillPoly(win, [np.array([(470,1232),(520,1130),(640,1075),(700,1030),(1340,1030),(1400,1075),(1500,1130),(1555,1232)], np.int32)], 1)   # keeps the lid's inner corners out
X0, Y0, X1, Y1 = 470, 990, 1560, 1245
tile = Image.fromarray(img[Y0:Y1, X0:X1])
emb = None
pile = np.zeros(a.shape, np.float32); kept = 0
pts = [(x, y) for y in range(1040, 1235, 28) for x in range(500, 1540, 28) if win[y, x]]
with torch.no_grad():
    base_inp = proc(tile, return_tensors='pt'); emb = model.get_image_embeddings(base_inp['pixel_values'])
    for i in range(0, len(pts), 32):
        chunk = pts[i:i+32]
        inp = proc(tile, input_points=[[[[x-X0, y-Y0]] for x, y in chunk]], return_tensors='pt')
        o = model(image_embeddings=emb, input_points=inp['input_points'], multimask_output=True)
        ms = proc.image_processor.post_process_masks(o.pred_masks, inp['original_sizes'], inp['reshaped_input_sizes'], binarize=False)[0]
        sc = o.iou_scores[0].numpy()
        for k in range(len(chunk)):
            for j in range(3):
                m = np.clip((torch.sigmoid(ms[k, j]).numpy() - 0.3) / 0.4, 0, 1); area = (m > 0.5).sum()
                if not (sc[k, j] > 0.8 and 1200 < area < 16000): continue
                ys, xs = np.where(m > 0.5); bw, bh = np.ptp(xs)+1, np.ptp(ys)+1
                # a bean is a compact oval lying on its side; the chest's inner walls are tall or thin strips
                if bh > bw * 1.3 or bw > 200 or not (0.5 < area / (bw*bh) < 0.86): continue   # strips of the lid edge are rectangles (fill ~1), a bean is an oval (~0.78)
                if True:
                    full = np.zeros(a.shape, np.float32); full[Y0:Y1, X0:X1] = m
                    pile = np.maximum(pile, full); kept += 1; break
print('pile masks kept', kept, 'of', len(pts))
pile = cv2.morphologyEx(pile, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))   # the crevices between beans go with them
mask = np.maximum(mask, pile*win)
mask = cv2.GaussianBlur(mask, (0,0), 1.0) * a
cv2.imwrite(sys.argv[3] if len(sys.argv) > 3 else out.replace('.webp', '_preview.png'), (mask*255).astype(np.uint8))
o = rgba.copy(); o[..., 3] = (mask*255).astype(np.uint8)
Image.fromarray(o).save(out, lossless=True); print('ok')
