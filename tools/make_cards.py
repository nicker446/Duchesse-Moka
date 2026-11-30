# assets/cards/dm_card_<god>.png (ChatGPT, 1024x1536) -> site/cards/<god>.jpg, 640x960 for the menu deck
import pathlib
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
out = root / 'site/cards'; out.mkdir(exist_ok=True)
for p in sorted((root / 'assets/cards').glob('dm_card_*.png')):
    im = Image.open(p).convert('RGB').resize((640, 960), Image.LANCZOS)
    im.save(out / (p.stem.replace('dm_card_', '') + '.jpg'), quality=84, optimize=True, progressive=True)
    print(p.stem)
