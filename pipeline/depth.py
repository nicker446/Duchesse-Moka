import sys, numpy as np, torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
src, out = sys.argv[1], sys.argv[2]
name = "depth-anything/Depth-Anything-V2-Small-hf"
proc = AutoImageProcessor.from_pretrained(name); model = AutoModelForDepthEstimation.from_pretrained(name).eval()
img = Image.open(src).convert('RGB'); W, H = img.size
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'; model.to(dev)
def run(im, size):
    inp = proc(images=im, return_tensors='pt', size={'height': size, 'width': int(size*W/H)//14*14}, do_resize=True)
    with torch.no_grad():
        d = model(pixel_values=inp['pixel_values'].to(dev)).predicted_depth
    d = torch.nn.functional.interpolate(d[:,None], size=(H, W), mode='bicubic', align_corners=False)[0,0]
    return d.cpu().numpy()
# multi-res: high-res pass for detail; also a flipped pass to cancel bias
d1 = run(img, 1036)
d2 = run(img.transpose(Image.FLIP_LEFT_RIGHT), 1036)[:, ::-1]
d = (d1 + d2) / 2
np.save(f'{out}/depth.npy', d.astype(np.float32))
v = (d - d.min()) / (d.max() - d.min())
Image.fromarray((v*255).astype(np.uint8)).save(f'{out}/depth.png')
print('ok', d.shape, float(d.min()), float(d.max()))
