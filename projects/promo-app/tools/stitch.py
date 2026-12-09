import json
from pathlib import Path
from PIL import Image

caps = Path(__file__).resolve().parent.parent / 'captures'
meta = json.loads((caps / 'meta.json').read_text(encoding='utf-8'))

for tab, info in meta['screens'].items():
    parts = []
    for part in info['parts']:
        im = Image.open(caps / part['file']).convert('RGB')
        scale = im.width / info['width']
        parts.append((round(part['y'] * scale), im))
    width = parts[0][1].width
    total_h = round(info['height'] * width / info['width'])
    canvas = Image.new('RGB', (width, total_h), (238, 242, 248))
    for y, im in parts:
        canvas.paste(im, (0, y))
    canvas = canvas.crop((0, 0, width, min(total_h, canvas.height)))
    out_w = 780
    out_h = round(canvas.height * out_w / canvas.width)
    canvas = canvas.resize((out_w, out_h), Image.LANCZOS)
    dst = caps / f'tall-{tab}-web.png'
    canvas.save(dst, optimize=True)
    print(tab, canvas.size, '->', dst.name)
