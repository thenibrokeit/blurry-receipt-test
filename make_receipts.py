"""Draw 30 invented receipts, each as six pictures: clear, tilted, small,
and three levels of blur.

usage: make_receipts.py OUT_DIR [FONT.ttf]   (writes PNG files and answers.json)

The default font has a plain zero. Some fonts draw a slash through it, and a
blurred slashed zero looks like an 8, which would make the test unfair.
"""
import json, random, sys
from datetime import date, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

STORES = ["Harbor Coffee", "Green Basket", "Pine Hardware", "Lantern Books", "Corner Pharmacy",
          "Bluebird Bakery", "Metro Fuel", "Noodle House", "Paper Crane", "Fresh Field Market"]
ITEMS = ["Coffee", "Bread", "Batteries", "Notebook", "Soap", "Apples", "Tea", "Lamp", "Soup", "Pens", "Olive oil", "Candles"]
FONT = sys.argv[2] if len(sys.argv) > 2 else next(p for p in (
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf") if Path(p).exists())


def draw(rec):
    big, small = ImageFont.truetype(FONT, 34), ImageFont.truetype(FONT, 26)
    img = Image.new("RGB", (620, 330 + 44 * len(rec["items"])), (250, 249, 245))
    d = ImageDraw.Draw(img)
    ink, y = (40, 40, 44), 36
    d.text((310, y), rec["store"], font=big, fill=ink, anchor="ma"); y += 60
    d.text((310, y), rec["date"], font=small, fill=ink, anchor="ma"); y += 60
    for name, price in rec["items"]:
        d.text((50, y), name, font=small, fill=ink)
        d.text((570, y), f"{price:.2f}", font=small, fill=ink, anchor="ra"); y += 44
    d.line((50, y + 8, 570, y + 8), fill=ink, width=2); y += 26
    d.text((50, y), "TOTAL", font=big, fill=ink)
    d.text((570, y), f"${rec['total']:.2f}", font=big, fill=ink, anchor="ra")
    page = Image.new("RGB", (img.width + 160, img.height + 160), (112, 98, 84))
    page.paste(img, (80, 80))
    return page


def versions(page):
    yield "clear", page
    yield "tilted", page.rotate(14, expand=True, fillcolor=(112, 98, 84), resample=Image.Resampling.BICUBIC)
    yield "small", page.resize((page.width // 4, page.height // 4), Image.Resampling.BILINEAR)
    for radius in (5, 7, 9):
        yield f"blur{radius}", page.filter(ImageFilter.GaussianBlur(radius))


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True)
    r, answers = random.Random(7), {}
    for i in range(1, 31):
        items = [(n, r.randint(150, 9900) / 100) for n in r.sample(ITEMS, r.randint(3, 6))]
        rec = {"store": r.choice(STORES), "date": str(date(2026, 1, 1) + timedelta(r.randrange(330))),
               "items": items, "total": round(sum(p for _, p in items), 2)}
        answers[f"{i:02d}"] = rec
        for kind, img in versions(draw(rec)):
            img.save(out / f"{i:02d}-{kind}.png")
    (out / "answers.json").write_text(json.dumps(answers, indent=1))
    print(len(answers), "receipts,", len(answers) * 6, "pictures")
