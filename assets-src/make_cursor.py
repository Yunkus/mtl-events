# Builds docs/cursor-32.png and docs/cursor-64.png from assets-src/cursor-original.webp:
#   python assets-src/make_cursor.py assets-src/cursor-original.webp docs
# (also writes docs/preview.png, a check over a chequerboard; delete it afterwards)
import sys
from PIL import Image, ImageFilter, ImageChops
src, outdir = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
a = im.getchannel("A")
# depth inside the shape: erode the mask (at 1/4 size) past the glass rim; what's left is the centre
small = a.point(lambda v: 255 if v > 128 else 0).resize((256, 256), Image.BILINEAR)
inner = small
for _ in range(24):            # ~96px at full size: the rim stays solid
    inner = inner.filter(ImageFilter.MinFilter(3))
inner = inner.filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BICUBIC)
# keep bright bits (highlights, bubbles, sparkles) solid even inside
lum = im.convert("L").point(lambda v: 0 if v < 120 else min(255, (v - 120) * 3))
CENTRE = 0.85                  # alpha of the see-through middle (1 = solid)
AMBER, WARM = (255, 176, 0), 0.40   # how far the middle's colour moves toward the site's amber
fade = inner.point(lambda v: int(255 - v * (1 - CENTRE)))          # 255 at the rim, ~107 in the middle
keep = ImageChops.lighter(fade, lum)
alpha = ImageChops.multiply(a, keep)
# warm the dark middle toward the site's amber (the rim keeps its own colours)
amber = Image.new("RGB", im.size, AMBER)
tint = Image.composite(Image.blend(im.convert("RGB"), amber, WARM), im.convert("RGB"), inner)
out = tint.convert("RGBA"); out.putalpha(alpha)
out = out.crop(out.getchannel("A").getbbox())
print("cropped", out.size)
w, h = out.size; side = max(w, h)
sq = Image.new("RGBA", (side, side), (0, 0, 0, 0)); sq.paste(out, (0, 0))   # tip stays at the top-left corner
for px in (32, 64):
    r = sq.convert("RGBa").resize((px, px), Image.LANCZOS).convert("RGBA")
    r.save(f"{outdir}/cursor-{px}.png", optimize=True)
    al = r.getchannel("A")
    # hotspot: first opaque-ish pixel scanning the top-left diagonal
    tip = min(((x, y) for y in range(px) for x in range(px) if al.getpixel((x, y)) > 100), key=lambda p: p[0] + p[1])
    print(px, "tip", tip)
big = sq.resize((256, 256), Image.LANCZOS); bg = Image.new("RGBA", (256, 256), (40, 90, 160, 255))
for y in range(0, 256, 32):
    for x in range(0, 256, 32):
        if (x // 32 + y // 32) % 2: bg.paste((230, 230, 230, 255), (x, y, x + 32, y + 32))
Image.alpha_composite(bg, big).save(f"{outdir}/preview.png")
