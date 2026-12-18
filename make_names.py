"""Draw the team names to PNG files.

The setup screen blits these images because pygame cannot shape Arabic.
Run this after changing a name in team.py:

    python make_names.py
"""

import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("This script needs Pillow:  pip install pillow")
    sys.exit(1)

import team

FONTS = [
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]

SIZE = 17
SCALE = 2
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "team")


def find_font():
    for path in FONTS:
        if os.path.exists(path):
            return path
    raise SystemExit("No Arabic font found. Add one to FONTS in make_names.py.")


def main():
    font_path = find_font()
    font = ImageFont.truetype(font_path, SIZE * SCALE)
    os.makedirs(OUTPUT, exist_ok=True)
    for index, (name, _) in enumerate(team.TEAM):
        probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        left, top, right, bottom = probe.textbbox((0, 0), name, font=font)
        image = Image.new("RGBA", (right - left + 8, bottom - top + 8), (0, 0, 0, 0))
        ImageDraw.Draw(image).text((4 - left, 4 - top), name, font=font, fill=(238, 242, 247, 255))
        image = image.resize((image.width // SCALE, image.height // SCALE), Image.LANCZOS)
        path = os.path.join(OUTPUT, "member%d.png" % (index + 1))
        image.save(path)
        print("wrote", path, image.size)
    print("font:", font_path)


if __name__ == "__main__":
    main()
