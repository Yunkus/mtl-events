# Builds the glass cursors: a solid rim, a mostly solid amber-warmed centre.
#   python assets-src/make_cursor.py assets-src/cursor-original.webp docs cursor
#   python assets-src/make_cursor.py assets-src/text-cursor-original.webp docs text-cursor --rim 14 --centred
# Writes docs/<name>-32.png and docs/<name>-64.png, plus docs/<name>-preview.png
# (a check over a chequerboard; delete it afterwards).
import argparse
from PIL import Image, ImageFilter, ImageChops

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("outdir"); ap.add_argument("name")
ap.add_argument("--rim", type=int, default=24, help="rim thickness, in steps of 4px at full size")
ap.add_argument("--centred", action="store_true", help="centre the shape in the square (I-beam) instead of top-left (arrow)")
args = ap.parse_args()

CENTRE = 0.85                       # alpha of the see-through middle (1 = solid)
AMBER, WARM = (255, 176, 0), 0.40   # how far the middle's colour moves toward the site's amber

im = Image.open(args.src).convert("RGBA")
a = im.getchannel("A")
# depth inside the shape: erode the mask (at 1/4 size) past the glass rim; what's left is the centre
small = a.point(lambda v: 255 if v > 128 else 0).resize((256, 256), Image.BILINEAR)
inner = small
for _ in range(args.rim):
    inner = inner.filter(ImageFilter.MinFilter(3))
inner = inner.filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BICUBIC)
# keep bright bits (highlights, bubbles, sparkles) solid even inside
lum = im.convert("L").point(lambda v: 0 if v < 120 else min(255, (v - 120) * 3))
fade = inner.point(lambda v: int(255 - v * (1 - CENTRE)))          # 255 at the rim, lower in the middle
alpha = ImageChops.multiply(a, ImageChops.lighter(fade, lum))
# warm the dark middle toward the site's amber (the rim keeps its own colours)
rgb = im.convert("RGB")
tint = Image.composite(Image.blend(rgb, Image.new("RGB", im.size, AMBER), WARM), rgb, inner)
out = tint.convert("RGBA"); out.putalpha(alpha)
out = out.crop(out.getchannel("A").getbbox())
w, h = out.size; side = max(w, h)
sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
sq.paste(out, ((side - w) // 2, (side - h) // 2) if args.centred else (0, 0))   # arrow: tip at the top-left corner
for px in (32, 64):
    r = sq.convert("RGBa").resize((px, px), Image.LANCZOS).convert("RGBA")
    r.save(f"{args.outdir}/{args.name}-{px}.png", optimize=True)
big = sq.resize((256, 256), Image.LANCZOS); bg = Image.new("RGBA", (256, 256), (40, 90, 160, 255))
for y in range(0, 256, 32):
    for x in range(0, 256, 32):
        if (x // 32 + y // 32) % 2: bg.paste((230, 230, 230, 255), (x, y, x + 32, y + 32))
Image.alpha_composite(bg, big).save(f"{args.outdir}/{args.name}-preview.png")
print(args.name, "from", out.size)
