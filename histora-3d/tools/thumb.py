"""Shorts thumbnail from a clean 3D frame. Usage: thumb.py frame.jpg out.jpg '{"badge":"1453 · CONSTANTINOPLE","l1":"HE SAILED","l2":"HIS SHIPS","gold":"OVER A HILL","punch":"AND WON."}'"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
F = "fonts/LuckiestGuy.ttf"; INK = (36, 23, 38); GOLD = (255, 211, 74); WHITE = (255, 255, 255); RED = (200, 52, 44)
def fit(s, size, maxw):
    while ImageFont.truetype(F, size).getlength(s) > maxw and size > 30: size -= 4
    return ImageFont.truetype(F, size)
def txt(d, xy, s, size, fill, maxw, stroke):
    f = fit(s, size, maxw)
    d.text((xy[0] + int(f.size * 0.07), xy[1] + int(f.size * 0.09)), s, font=f, fill=INK, stroke_width=stroke, stroke_fill=INK, anchor="mm")
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK, anchor="mm")
src, dst, c = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
im = Image.open(src).convert("RGB").resize((1080, 1920)); d = ImageDraw.Draw(im)
f = fit(c["badge"], 60, 916); w = f.getlength(c["badge"]); x = 540 - w / 2 - 22
d.rounded_rectangle((x, 110, x + w + 44, 110 + f.size * 1.25), radius=14, fill=RED, outline=INK, width=7); d.text((x + 22, 110 + f.size * 0.14), c["badge"], font=f, fill=WHITE)
txt(d, (540, 300), c["l1"], 150, WHITE, 980, 18); txt(d, (540, 455), c["l2"], 150, WHITE, 980, 18)
txt(d, (540, 640), c["gold"], 210, GOLD, 1000, 22); txt(d, (540, 1540), c["punch"], 150, WHITE, 1000, 18)
im.save(dst, quality=92); print(dst)
