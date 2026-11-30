"""Regenerate the role strip below the profile banner."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "role-strip.png"
WIDTH, HEIGHT = 1370, 126
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)
    for x in range(WIDTH):
        fraction = x / (WIDTH - 1)
        left = (37, 122, 111)
        right = (31, 78, 111)
        color = tuple(round(a + (b - a) * fraction) for a, b in zip(left, right))
        draw.line((x, 0, x, HEIGHT), fill=color)

    overlay = Image.new("RGBA", (WIDTH, HEIGHT))
    shade = ImageDraw.Draw(overlay)
    shade.polygon(
        [(0, 113), (410, 105), (900, 77), (WIDTH, 95), (WIDTH, HEIGHT), (0, HEIGHT)],
        fill=(9, 39, 60, 105),
    )
    image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    ImageDraw.Draw(image).text(
        (37, 19),
        "AI | Machine Learning | Software Engineering",
        font=ImageFont.truetype(FONT, 58),
        fill="#ffffff",
    )
    OUTPUT.parent.mkdir(exist_ok=True)
    image.save(OUTPUT, optimize=True)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
