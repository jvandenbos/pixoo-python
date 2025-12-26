#!/usr/bin/env python3
"""
Display a fitness streak with flame icon, day count, and progress bar.

Usage:
    python streak.py [days] [goal] [bluetooth_address]
    python streak.py 18 24 11:75:58:76:8F:F5
"""

import sys
from PIL import Image, ImageDraw
from pixoo import Pixoo
from pixoo.drawing import draw_digit

# Parse arguments
DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 18
GOAL = int(sys.argv[2]) if len(sys.argv) > 2 else 24
ADDRESS = sys.argv[3] if len(sys.argv) > 3 else "11:75:58:76:8F:F5"


def create_streak_image(days: int, goal: int) -> Image.Image:
    """Create a 16x16 streak display image."""
    img = Image.new("RGB", (16, 16), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Flame icon
    # Yellow tip
    draw.point((7, 0), fill=(255, 200, 0))
    draw.point((8, 0), fill=(255, 200, 0))
    # Orange body
    for px in [6, 7, 8, 9]:
        draw.point((px, 1), fill=(255, 100, 0))
        draw.point((px, 2), fill=(255, 100, 0))
    draw.point((7, 3), fill=(255, 100, 0))
    draw.point((8, 3), fill=(255, 100, 0))

    # Day count (white)
    if days < 10:
        draw_digit(draw, days, 6, 5, (255, 255, 255))
    elif days < 100:
        draw_digit(draw, days // 10, 4, 5, (255, 255, 255))
        draw_digit(draw, days % 10, 9, 5, (255, 255, 255))
    else:
        draw_digit(draw, days // 100, 1, 5, (255, 255, 255))
        draw_digit(draw, (days // 10) % 10, 6, 5, (255, 255, 255))
        draw_digit(draw, days % 10, 11, 5, (255, 255, 255))

    # Progress bar (12 pixels wide, 2 pixels tall)
    bar_width = 12
    bar_fill = int(bar_width * min(days / goal, 1.0))

    # Background (dark gray)
    for x in range(2, 2 + bar_width):
        draw.point((x, 12), fill=(40, 40, 40))
        draw.point((x, 13), fill=(40, 40, 40))

    # Fill (green)
    for x in range(2, 2 + bar_fill):
        draw.point((x, 12), fill=(0, 200, 60))
        draw.point((x, 13), fill=(0, 200, 60))

    return img


print(f"Displaying streak: {DAYS}/{GOAL} days")
print(f"Connecting to {ADDRESS}...")

with Pixoo(ADDRESS) as pixoo:
    img = create_streak_image(DAYS, GOAL)
    pixoo.draw_image(img)
    print("Streak displayed!")
