import sys
from PIL import Image
# usage: python _crop.py src.png x1 y1 x2 y2 out.png [zoom]
src, x1, y1, x2, y2, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
zoom = float(sys.argv[7]) if len(sys.argv) > 7 else 4.0
im = Image.open(src)
c = im.crop((x1, y1, x2, y2))
c = c.resize((int(c.width*zoom), int(c.height*zoom)), Image.LANCZOS)
c.save(out)
print(out, c.size)
