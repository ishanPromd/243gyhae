"""Cover picture for Reels, TikTok and Shorts: one finished frame with the title in the dark trees left of the train.
usage: python scripts/make_cover.py [frames_dir] [frame] [out] [font]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

a = sys.argv[1:] + [None] * 4
src, frame, out, font = a[0] or "output/frames_steady", int(a[1] or 508), a[2] or "output/still_on_duty_cover.jpg", a[3]
WORDS, X, Y, SIZE, STEP = ("STILL", "ON", "DUTY"), 84, 318, 112, 116     # inside the middle 1080 x 1350, clear of the side buttons


def load(size):
    for name in ([font] if font else []) + ["InterDisplay-SemiBold.ttf", "InterDisplay-SemiBold.otf", "Inter-SemiBold.ttf", "DejaVuSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        f = ImageFont.truetype("Inter.ttc", size, index=0)
        return f
    except OSError as e:
        raise SystemExit("no usable font: pass one as the fourth argument") from e


def words(draw, fill):
    f = load(SIZE)
    for i, w in enumerate(WORDS):
        x = X
        for ch in w:
            draw.text((x, Y + i * STEP), ch, font=f, fill=fill)
            x += draw.textlength(ch, font=f) + SIZE * 0.045


im = Image.open(f"{src}/{frame:04d}.png").convert("RGB")
if im.size != (1080, 1920):
    im = im.resize((1080, 1920), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2))
p = np.asarray(im, np.float32) / 255
p = np.clip(p * 1.22, 0, 1) * 0.6 + (1 - (1 - np.clip(p * 1.22, 0, 1)) ** 1.35) * 0.4      # a cover is seen small and by daylight: a little brighter
yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
shade = np.exp(-(((xx - 250) / 330) ** 2 + ((yy - 500) / 260) ** 2))                    # quiet ground behind the words
im = Image.fromarray((np.clip(p * (1 - 0.45 * shade[..., None]), 0, 1) * 255 + 0.5).astype(np.uint8))
glow = Image.new("L", im.size, 0)
words(ImageDraw.Draw(glow), 150)
im.paste(Image.new("RGB", im.size, (0, 4, 12)), (0, 0), glow.filter(ImageFilter.GaussianBlur(14)))
words(ImageDraw.Draw(im), (242, 244, 247))
im.save(out, quality=95, subsampling=0)
print(out, im.size)
