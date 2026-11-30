"""Regenerate the looping profile banner: python3 scripts/create_banner.py."""

from math import pi, sin
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "profile-banner.gif"
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
WIDTH, HEIGHT = 1370, 700
FRAME_COUNT = 20
CARD_MARGIN = 16
CARD_RADIUS = 42


def text_mask(label, position, font):
    mask = Image.new("L", (WIDTH, HEIGHT))
    ImageDraw.Draw(mask).text(position, label, font=font, fill=255)
    return mask


def dark_background():
    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)
    top = (8, 20, 39)
    bottom = (15, 34, 60)
    for y in range(HEIGHT):
        fraction = y / (HEIGHT - 1)
        color = tuple(round(a + (b - a) * fraction) for a, b in zip(top, bottom))
        draw.line((0, y, WIDTH, y), fill=color)

    glow = Image.new("RGB", (WIDTH, HEIGHT))
    ImageDraw.Draw(glow).ellipse((700, 15, 1500, 680), fill=(16, 36, 64))
    glow = glow.filter(ImageFilter.GaussianBlur(145))
    return Image.blend(image, glow, 0.22)


def rounded_card(frame):
    canvas_size = (WIDTH + CARD_MARGIN * 2, HEIGHT + CARD_MARGIN * 2)
    card_box = (CARD_MARGIN, CARD_MARGIN, CARD_MARGIN + WIDTH - 1, CARD_MARGIN + HEIGHT - 1)

    shadow = Image.new("RGBA", canvas_size)
    ImageDraw.Draw(shadow).rounded_rectangle(
        (CARD_MARGIN + 7, CARD_MARGIN + 10, card_box[2] + 7, card_box[3] + 10),
        radius=CARD_RADIUS,
        fill=(0, 0, 0, 170),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(7))

    mask = Image.new("L", (WIDTH, HEIGHT))
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, WIDTH - 1, HEIGHT - 1), radius=CARD_RADIUS, fill=255
    )
    canvas = shadow
    canvas.paste(frame, (CARD_MARGIN, CARD_MARGIN), mask)
    ImageDraw.Draw(canvas).rounded_rectangle(
        card_box, radius=CARD_RADIUS, outline=(91, 184, 208, 255), width=3
    )

    # GIF transparency makes all four rounded corners visible on either GitHub theme.
    opaque = Image.new("RGB", canvas_size, "#071321")
    alpha = canvas.getchannel("A")
    opaque.paste(canvas, mask=alpha)
    indexed = opaque.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    indexed.paste(255, mask=alpha.point(lambda value: 255 if value < 128 else 0))
    indexed.info["transparency"] = 255
    return indexed


def banner_frame(index, stars, background, name_masks):
    phase = 2 * pi * index / FRAME_COUNT
    image = background.copy()
    draw = ImageDraw.Draw(image)

    # A quiet moving constellation, short accents, and diagonal light trails.
    for number, (x, y, size) in enumerate(stars):
        brightness = (sin(phase + number * 1.71) + 1) / 2
        blue = int(42 + 92 * brightness)
        draw.rectangle((x, y, x + size, y + size), fill=(7, blue, min(196, blue + 37)))
    offset = int(34 * sin(phase))
    draw.line((715 + offset, 602, 1100 + offset, 351), fill="#0a4259", width=2)
    draw.line((1000 - offset, 542, 1250 - offset, 384), fill="#0a384d", width=1)
    draw.text((76, 48), "HELLO, I’M", font=ImageFont.truetype(FONT, 34), fill="#ffffff")

    # Keep every line of text solid white against the darker shade.
    for mask in name_masks:
        shadow = Image.new("RGB", (WIDTH, HEIGHT), "#103f52")
        image.paste(shadow, (0, 4), mask)
        image.paste("#ffffff", (0, 0), mask)

    draw = ImageDraw.Draw(image)
    degree_font = ImageFont.truetype(FONT, 49)
    draw.text((77, 420), "BSc (Hons) in Information Technology", font=degree_font, fill="#ffffff")
    draw.text((77, 486), "Specializing in Artificial Intelligence", font=degree_font, fill="#ffffff")
    draw.text(
        (77, 583),
        "AI | Machine Learning | Software Engineering",
        font=ImageFont.truetype(FONT, 54),
        fill="#ffffff",
    )

    return rounded_card(image)


def main():
    rng = random.Random(17)
    stars = [(rng.randrange(WIDTH), rng.randrange(HEIGHT), rng.choice((2, 2, 3, 5, 7)))
             for _ in range(105)]
    name_font = ImageFont.truetype(FONT, 104)
    name_masks = [
        text_mask("Sukirthan", (75, 126), name_font),
        text_mask("Chandrakumar", (75, 253), name_font),
    ]
    background = dark_background()
    frames = [banner_frame(index, stars, background, name_masks) for index in range(FRAME_COUNT)]
    OUTPUT.parent.mkdir(exist_ok=True)
    frames[0].save(
        OUTPUT, save_all=True, append_images=frames[1:], duration=120,
        loop=0, optimize=True, disposal=2, transparency=255,
    )
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
