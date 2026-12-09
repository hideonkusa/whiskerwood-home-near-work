"""Adds the bilingual title to the AI cover art -> workshop preview_final.jpg (<1 MB)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "workshop", "cover_ai.png")  # the illustration, not included in the repo
OUT = os.path.join(ROOT, "workshop", "preview_final.jpg")
F = r"C:\Windows\Fonts"
S = 1024

base = Image.open(SRC).convert("RGB").resize((S, S), Image.LANCZOS)
dark = Image.new("RGB", (S, S), (24, 16, 8))

# warm dark gradient over the calm bottom third for the title
mask = Image.new("L", (S, S), 0)
md = ImageDraw.Draw(mask)
top = int(S * 0.58)
for y in range(top, S):
    t = (y - top) / (S - top)
    md.line([(0, y), (S, y)], fill=int(225 * min(1.0, t * 1.35)))
# light vignette at the very top for the language badge
for y in range(0, 110):
    md.line([(0, y), (S, y)], fill=int(120 * (1 - y / 110)))
img = Image.composite(dark, base, mask)

d = ImageDraw.Draw(img)
gold, cream = (246, 206, 118), (252, 243, 224)
f_zh = ImageFont.truetype(F + r"\msyhbd.ttc", 140)
f_en = ImageFont.truetype(F + r"\georgiab.ttf", 76)
f_sub = ImageFont.truetype(F + r"\msyh.ttc", 33)
f_badge = ImageFont.truetype(F + r"\msyhbd.ttc", 30)


def centered(text, font, y, fill, shadow=4):
    w = d.textlength(text, font=font)
    x = (S - w) / 2
    if shadow:
        d.text((x + shadow - 1, y + shadow), text, font=font, fill=(10, 6, 2))
    d.text((x, y), text, font=font, fill=fill)


centered("就近居住", f_zh, 636, gold)
centered("Home Near Work", f_en, 806, cream)
centered("鼠民住得离工位更近  ·  Whiskers live closer to work", f_sub, 912, (232, 218, 192), shadow=2)

badge = "中文 / English"
bw = d.textlength(badge, font=f_badge)
d.rounded_rectangle([28, 28, 28 + bw + 36, 80], radius=14, fill=(30, 20, 10), outline=gold, width=3)
d.text((46, 34), badge, font=f_badge, fill=gold)

img.save(OUT, "JPEG", quality=90, optimize=True)
print(OUT, os.path.getsize(OUT), "bytes")
