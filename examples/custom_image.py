#!/usr/bin/env python3
"""
Draw a custom 16x16 image on the Pixoo display.

Usage:
    python custom_image.py [bluetooth_address]
    python custom_image.py 11:75:58:76:8F:F5
"""

import sys
from PIL import Image, ImageDraw
from pixoo import Pixoo

ADDRESS = sys.argv[1] if len(sys.argv) > 1 else "11:75:58:76:8F:F5"


def create_smiley() -> Image.Image:
    """Create a simple smiley face."""
    img = Image.new("RGB", (16, 16), (0, 0, 50))  # Dark blue background
    draw = ImageDraw.Draw(img)

    yellow = (255, 220, 0)
    black = (0, 0, 0)

    # Face circle (approximated)
    for y in range(3, 13):
        for x in range(3, 13):
            # Simple circular mask
            dx, dy = x - 7.5, y - 7.5
            if dx*dx + dy*dy < 25:
                draw.point((x, y), fill=yellow)

    # Eyes
    draw.point((5, 6), fill=black)
    draw.point((10, 6), fill=black)

    # Smile
    for x in range(5, 11):
        draw.point((x, 10), fill=black)
    draw.point((5, 9), fill=black)
    draw.point((10, 9), fill=black)

    return img


print(f"Connecting to {ADDRESS}...")

with Pixoo(ADDRESS) as pixoo:
    img = create_smiley()
    pixoo.draw_image(img)
    print("Smiley displayed!")
