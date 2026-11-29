import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
SHAPE = float(sys.argv[3]) if len(sys.argv)>3 else 12.0
DETAIL = float(sys.argv[4]) if len(sys.argv)>4 else 2.0
img = np.array(Image.open(src).convert('RGB')); h, w = img.shape[:2]
lum = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)/255
d = np.load(f'{out}/depth.npy')
d = (d - d.min())/(d.max()-d.min())
k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))

# 1) ground level by rolling-ball: the lowest depth within a window wider than any figure
small = cv2.resize(d, (w//4, h//4), interpolation=cv2.INTER_AREA)
bgs = cv2.morphologyEx(small, cv2.MORPH_OPEN, k(81))
bgs = cv2.GaussianBlur(bgs, (0,0), 12)
plane = cv2.resize(bgs, (w, h), interpolation=cv2.INTER_CUBIC)
rel = d - plane                         # relief height above the ground
np.save(f'{out}/relief.npy', rel)

# 2) mask = everything standing proud of the ground and not reachable from open ground
proud = (rel > 0.06).astype(np.uint8)
ground = (1-proud)*255
fill = ground.copy(); m = np.zeros((h+2,w+2),np.uint8)
for sx,sy in [(.5,.15),(.5,.25),(.08,.1),(.92,.1),(.5,.96),(.05,.96),(.95,.96),(.3,.93),(.7,.93)]:
    p=(int(w*sx),int(h*sy))
    if fill[p[1],p[0]]==255: cv2.floodFill(fill,m,p,128)
fg = (fill!=128).astype(np.uint8)*255
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, k(9))      # drop frame/arch lines
n,lab,st,_ = cv2.connectedComponentsWithStats(fg)
keep = np.zeros_like(fg)
for i in range(1,n):
    x,y,bw,bh,a = st[i]
    if a > 0.0003*h*w and not (y < 0.06*h) and not (y > 0.93*h) and not (x > 0.93*w) and not (x+bw < 0.07*w): keep[lab==i]=255
def fill_holes(x):
    f = x.copy(); cv2.floodFill(f,np.zeros((h+2,w+2),np.uint8),(0,0),255); return x | cv2.bitwise_not(f)
keep = fill_holes(keep)
# pockets that open to the ground only through a narrow slit (e.g. the open lid) belong to the object
closed = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, k(19))
pockets = cv2.subtract(fill_holes(closed), closed)
n2,lab2,st2,_ = cv2.connectedComponentsWithStats(pockets)
for i in range(1,n2):
    if st2[i,4] > 0.002*h*w: keep[lab2==i] = 255
keep = fill_holes(keep)
# the open lid: fill the hull of the chest itself (lid frame + body), inside a window around it
win = np.zeros_like(keep); win[int(.393*h):int(.84*h), int(.27*w):int(.73*w)] = 255
pts = cv2.findNonZero(cv2.bitwise_and(keep, win))
hull = np.zeros_like(keep)
if pts is not None: cv2.fillConvexPoly(hull, cv2.convexHull(pts), 255)
keep |= cv2.bitwise_and(hull, win)
# floor near the feet: only things that really stand proud
low = np.zeros_like(keep); low[int(.80*h):,:] = 255
keep[(low>0) & (rel < 0.11)] = 0
keep = cv2.morphologyEx(keep, cv2.MORPH_OPEN, k(5))
# 3) edge refinement: guided filter with the photo so the boundary hugs the carved silhouette
def guided(I, p, r, eps):
    mI=cv2.boxFilter(I,-1,(r,r)); mp=cv2.boxFilter(p,-1,(r,r))
    cov=cv2.boxFilter(I*p,-1,(r,r))-mI*mp; var=cv2.boxFilter(I*I,-1,(r,r))-mI*mI
    a=cov/(var+eps); b=mp-a*mI
    return cv2.boxFilter(a,-1,(r,r))*I+cv2.boxFilter(b,-1,(r,r))
guide = np.clip(rel*4,0,1)*0.6 + lum*0.4
soft = guided(guide.astype(np.float32), keep.astype(np.float32)/255, 9, 1e-3)
soft = np.clip((soft-0.5)*6+0.5, 0, 1)
soft = cv2.dilate(soft, k(3))   # grow ~2px so no plaster rim shows at the silhouette                 # tight, anti-aliased edge (~2px)
cv2.imwrite(f'{out}/mask.jpg', (soft*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY,95])

import os
if os.path.exists(f'{out}/mask_sam.jpg'):
    soft = cv2.imread(f'{out}/mask_sam.jpg', 0).astype(np.float32)/255   # SAM silhouette wins
cv2.imwrite(f'{out}/mask.jpg', (soft*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY,95])
# 4) normals: shape from depth + fine carving detail from shading
H_shape = cv2.GaussianBlur(rel, (0,0), 1.2) * SHAPE     # depth gives the big forms
lum_hp = lum - cv2.GaussianBlur(lum,(0,0),6)
H_detail = cv2.GaussianBlur(lum_hp,(0,0),0.8) * DETAIL     # shading gives engraved lines
Hgt = H_shape + H_detail * soft                       # detail only on the relief itself
gx = cv2.Sobel(Hgt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Hgt, cv2.CV_32F, 0, 1, ksize=3)
gx = cv2.GaussianBlur(gx,(0,0),0.6); gy = cv2.GaussianBlur(gy,(0,0),0.6)
n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n,axis=-1,keepdims=True)
nm = ((n*0.5+0.5)*255).clip(0,255).astype(np.uint8)
cv2.imwrite(f'{out}/normal.jpg', cv2.cvtColor(nm, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY,95])
# also ship a height map (for ambient occlusion in the shader)
ao_h = np.clip(rel/ max(np.percentile(rel,99.5),1e-3), 0, 1)
cv2.imwrite(f'{out}/height.jpg', (ao_h*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY,92])

ov = img.copy(); cnts,_ = cv2.findContours((soft>0.5).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(ov, cnts, -1, (220,30,30), 1); Image.fromarray(ov).save(f'{out}/mask_overlay.png')
im = Image.fromarray(ov)
im.crop((0,180,560,1000)).save(f'{out}/crop_knight.png'); im.crop((180,980,900,1300)).save(f'{out}/crop_box.png'); im.crop((560,120,1086,700)).save(f'{out}/crop_goddess.png')
sheet = np.concatenate([img, nm, np.stack([(soft*255).astype(np.uint8)]*3,-1)],1)
Image.fromarray(ov).resize((w//2,h//2)).save(f'{out}/overlay_small.jpg', quality=88)
Image.fromarray(sheet).resize((sheet.shape[1]//2, sheet.shape[0]//2)).save(f'{out}/maps_sheet_v2.jpg', quality=85)
print('ok')
