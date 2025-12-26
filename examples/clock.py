#!/usr/bin/env python3
"""
Show the built-in clock on the Pixoo display.

Usage:
    python clock.py [bluetooth_address]
    python clock.py 11:75:58:76:8F:F5
"""

import sys
from pixoo import Pixoo

ADDRESS = sys.argv[1] if len(sys.argv) > 1 else "11:75:58:76:8F:F5"

print(f"Connecting to {ADDRESS}...")

with Pixoo(ADDRESS) as pixoo:
    pixoo.show_clock()
    print("Clock displayed!")
