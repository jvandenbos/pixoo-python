#!/usr/bin/env python3
"""
Cycle through RGB colors on the Pixoo display.

Usage:
    python color_cycle.py [bluetooth_address]
    python color_cycle.py 11:75:58:76:8F:F5
"""

import sys
from time import sleep
from pixoo import Pixoo

# Get address from command line or use default
ADDRESS = sys.argv[1] if len(sys.argv) > 1 else "11:75:58:76:8F:F5"

COLORS = [
    (255, 0, 0),    # Red
    (0, 255, 0),    # Green
    (0, 0, 255),    # Blue
    (255, 255, 0),  # Yellow
    (255, 0, 255),  # Magenta
    (0, 255, 255),  # Cyan
    (255, 255, 255),# White
]

print(f"Connecting to {ADDRESS}...")

with Pixoo(ADDRESS) as pixoo:
    print("Connected! Cycling colors (Ctrl+C to stop)")

    try:
        while True:
            for r, g, b in COLORS:
                print(f"  RGB({r}, {g}, {b})")
                pixoo.set_color(r, g, b)
                sleep(1)
    except KeyboardInterrupt:
        print("\nDone!")
