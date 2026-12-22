from pathlib import Path
from PIL import Image, ImageDraw
from app import process


def create_samples(p):
    (p / "input").mkdir(parents=True)
    for i in range(24):
        w, h = [(900, 480), (480, 900), (600, 600)][i % 3]
        im = Image.new("RGB", (w, h), (229, 236, 241))
        dr = ImageDraw.Draw(im)
        x, y = w // 2, h // 2
        if i % 3 == 0:
            dr.rounded_rectangle((x - 130, y - 75, x + 130, y + 75), radius=18, fill="#273e53")
            dr.rounded_rectangle((x - 110, y - 57, x + 110, y + 52), radius=10, fill="#658aaf")
        elif i % 3 == 1:
            dr.rounded_rectangle((x - 75, y - 160, x + 75, y + 160), radius=18, fill="#273e53")
            dr.rounded_rectangle((x - 60, y - 140, x + 60, y + 130), radius=10, fill="#80afae")
        else:
            dr.ellipse((x - 120, y - 120, x + 120, y + 120), fill="#273e53")
            dr.ellipse((x - 80, y - 80, x + 80, y + 80), fill="#c5d6e0")
        dr.text((18, 18), f"DEMO {i+1:02d}", fill="#2b4359")
        im.save(p / "input" / f"item_{i+1:02d}.png")


if __name__ == "__main__":
    p = Path(__file__).parent / "demo"
    create_samples(p)
    rows = process(p / "input", p / "output")
    assert len(rows) == 24 and all(r[-1] == "ok" for r in rows)
    canvas = Image.new("RGB", (640, 720), "#edf1f5")
    dr = ImageDraw.Draw(canvas)
    dr.text((20, 16), "BEFORE", fill="#25374a")
    dr.text((340, 16), "AFTER - 1000 x 1000", fill="#25374a")
    for j, i in enumerate((1, 2, 3)):
        for k, sub in enumerate(("input", "output")):
            with Image.open(p / sub / f"item_{i:02d}.png") as im:
                if k:
                    assert im.size == (1000, 1000)
                im.thumbnail((300, 210))
                canvas.paste(
                    im,
                    (20 + k * 320 + (300 - im.width) // 2, 40 + j * 225 + (210 - im.height) // 2),
                )
    canvas.save(p / "comparison.png")
    print("24 images processed")
