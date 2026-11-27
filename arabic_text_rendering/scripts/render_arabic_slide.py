#!/usr/bin/env python3
"""Render one Arabic title slide (1280x720) with correct RTL shaping.

Requires Pillow with Raqm support. Pass RAW logical Arabic strings: Raqm
shapes the letters and orders right to left by itself. Do not pre-shape
with arabic_reshaper or reorder with python-bidi, that renders the text
backwards. See the arabic_text_rendering skill.

Usage:
  render_arabic_slide.py --title "أقسام الكلام" \
      --subtitle "ثلاثة أقسام" --chips "الاسم,الفعل,الحرف" \
      --output slide.png

Chips are given in reading order: the first chip lands rightmost.
The script prints a hamza check and exits 1 when a title starting with
Alef with Hamza renders with its topmost ink on the left half, which
means the text came out reversed.
"""

import argparse
import sys

from PIL import Image, ImageDraw, ImageFont, features

W, H = 1280, 720
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
CHIP_COLORS = [
    ((76, 201, 240), (6, 40, 61)),
    ((128, 237, 153), (10, 51, 25)),
    ((255, 143, 163), (61, 10, 20)),
]


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img


def draw_chip(d, cx, y, text, font, bg, fg):
    bbox = d.textbbox((cx, y), text, font=font, anchor="mm")
    pad_x, pad_y = 34, 18
    d.rounded_rectangle(
        [bbox[0] - pad_x, bbox[1] - pad_y, bbox[2] + pad_x, bbox[3] + pad_y],
        radius=40,
        fill=bg,
    )
    d.text((cx, y), text, font=font, fill=fg, anchor="mm")
    return bbox[2] - bbox[0] + 68


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--subtitle", default="")
    parser.add_argument("--chips", default="")
    parser.add_argument("--output", default="slide.png")
    parser.add_argument("--top", default="#1a1a2e")
    parser.add_argument("--bottom", default="#0f3460")
    parser.add_argument("--title-size", type=int, default=120)
    parser.add_argument("--subtitle-size", type=int, default=46)
    args = parser.parse_args()

    if not features.check("raqm"):
        print("ERROR: this Pillow has no Raqm support, refusing to render.")
        print("Use the no-Raqm method in the arabic_text_rendering skill.")
        return 2

    img = gradient(W, H, hex_to_rgb(args.top), hex_to_rgb(args.bottom))
    d = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(FONT_BOLD, args.title_size)
    f_sub = ImageFont.truetype(FONT_REG, args.subtitle_size)
    f_chip = ImageFont.truetype(FONT_BOLD, 50)

    title_y = 300 if args.subtitle or args.chips else 360
    d.text((W // 2, title_y), args.title, font=f_title,
           fill=(255, 255, 255), anchor="mm")
    if args.subtitle:
        d.text((W // 2, title_y + 130), args.subtitle, font=f_sub,
               fill=(235, 245, 255), anchor="mm")
    chips = [c for c in args.chips.split(",") if c]
    if chips:
        # RTL: first chip goes rightmost, so place them in reverse order.
        order = list(reversed(list(enumerate(chips))))
        widths = []
        for _, text in order:
            bbox = d.textbbox((0, 0), text, font=f_chip, anchor="mm")
            widths.append(bbox[2] - bbox[0] + 68)
        total = sum(widths) + 28 * (len(order) - 1)
        x = (W - total) // 2
        for (i, text), w in zip(order, widths):
            bg, fg = CHIP_COLORS[i % len(CHIP_COLORS)]
            draw_chip(d, x + w // 2, title_y + 260, text, f_chip, bg, fg)
            x += w + 28

    img.save(args.output)
    print("saved", args.output)

    # Hamza check: a title starting with Alef with Hamza must have its
    # topmost bright ink on the right half of the image.
    if args.title.startswith("أ"):
        gray = img.convert("L")
        px = gray.load()
        for y in range(0, H):
            xs = [x for x in range(W) if px[x, y] > 200]
            if xs:
                side = "right" if min(xs) > W // 2 else "left"
                print("topmost ink x:", min(xs), "-", max(xs), "->", side)
                if side == "left":
                    print("FAIL: title renders reversed, fix the render.")
                    return 1
                print("OK: title reads the right way round.")
                break
    return 0


if __name__ == "__main__":
    sys.exit(main())
