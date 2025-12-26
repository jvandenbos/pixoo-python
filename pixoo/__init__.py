"""
Pixoo 16 Python Library

A cross-platform library for controlling Divoom Pixoo 16 LED displays.
Supports Linux (native Bluetooth) and macOS (serial port).
"""

from .pixoo import Pixoo, PixooConfig
from .drawing import draw_digit, draw_letter, create_text_image

__version__ = "0.1.0"
__all__ = ["Pixoo", "PixooConfig", "draw_digit", "draw_letter", "create_text_image"]
