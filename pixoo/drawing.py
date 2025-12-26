"""
Drawing utilities for Pixoo 16.

Provides 3x5 pixel fonts for digits and letters, plus helper functions
for creating text-based images on the 16x16 display.
"""

from typing import Tuple, List
from PIL import Image, ImageDraw


# 3x5 pixel digit patterns
DIGIT_PATTERNS = {
    0: [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(2,2),(0,3),(2,3),(0,4),(1,4),(2,4)],
    1: [(1,0),(0,1),(1,1),(1,2),(1,3),(0,4),(1,4),(2,4)],
    2: [(0,0),(1,0),(2,0),(2,1),(0,2),(1,2),(2,2),(0,3),(0,4),(1,4),(2,4)],
    3: [(0,0),(1,0),(2,0),(2,1),(0,2),(1,2),(2,2),(2,3),(0,4),(1,4),(2,4)],
    4: [(0,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2),(2,3),(2,4)],
    5: [(0,0),(1,0),(2,0),(0,1),(0,2),(1,2),(2,2),(2,3),(0,4),(1,4),(2,4)],
    6: [(0,0),(1,0),(2,0),(0,1),(0,2),(1,2),(2,2),(0,3),(2,3),(0,4),(1,4),(2,4)],
    7: [(0,0),(1,0),(2,0),(2,1),(2,2),(2,3),(2,4)],
    8: [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2),(0,3),(2,3),(0,4),(1,4),(2,4)],
    9: [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2),(2,3),(0,4),(1,4),(2,4)],
}

# 3x5 pixel letter patterns (some are 4 or 5 pixels wide)
LETTER_PATTERNS = {
    "A": [(1,0),(0,1),(2,1),(0,2),(1,2),(2,2),(0,3),(2,3),(0,4),(2,4)],
    "B": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(1,2),(1,4),(2,1),(2,3)],
    "C": [(0,1),(0,2),(0,3),(1,0),(1,4),(2,0),(2,4)],
    "D": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(1,4),(2,1),(2,2),(2,3)],
    "E": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(1,2),(1,4),(2,0),(2,4)],
    "F": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(1,2),(2,0)],
    "G": [(0,1),(0,2),(0,3),(1,0),(1,4),(2,0),(2,2),(2,3),(2,4)],
    "H": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,2),(2,0),(2,1),(2,2),(2,3),(2,4)],
    "I": [(0,0),(1,0),(2,0),(1,1),(1,2),(1,3),(0,4),(1,4),(2,4)],
    "J": [(2,0),(2,1),(2,2),(2,3),(0,3),(0,4),(1,4)],
    "K": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,2),(2,0),(2,1),(2,3),(2,4)],
    "L": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,4),(2,4)],
    "M": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,1),(2,2),(3,1),(4,0),(4,1),(4,2),(4,3),(4,4)],
    "N": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,1),(2,0),(2,1),(2,2),(2,3),(2,4)],
    "O": [(0,1),(0,2),(0,3),(1,0),(1,4),(2,1),(2,2),(2,3)],
    "P": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(1,2),(2,1)],
    "Q": [(0,1),(0,2),(0,3),(1,0),(1,4),(2,1),(2,2),(2,3),(2,4)],
    "R": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,0),(1,2),(2,1),(2,3),(2,4)],
    "S": [(1,0),(2,0),(0,1),(1,2),(2,3),(0,4),(1,4)],
    "T": [(0,0),(1,0),(2,0),(1,1),(1,2),(1,3),(1,4)],
    "U": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,4),(2,0),(2,1),(2,2),(2,3),(2,4)],
    "V": [(0,0),(0,1),(0,2),(2,0),(2,1),(2,2),(1,3),(1,4)],
    "W": [(0,0),(0,1),(0,2),(0,3),(0,4),(1,3),(2,2),(3,3),(4,0),(4,1),(4,2),(4,3),(4,4)],
    "X": [(0,0),(0,1),(0,3),(0,4),(1,2),(2,0),(2,1),(2,3),(2,4)],
    "Y": [(0,0),(0,1),(2,0),(2,1),(1,2),(1,3),(1,4)],
    "Z": [(0,0),(1,0),(2,0),(2,1),(1,2),(0,3),(0,4),(1,4),(2,4)],
}


def get_letter_width(letter: str) -> int:
    """Get the pixel width of a letter (3-5 pixels)."""
    letter = letter.upper()
    if letter in LETTER_PATTERNS:
        max_x = max(p[0] for p in LETTER_PATTERNS[letter])
        return max_x + 1
    return 3  # Default width


def draw_digit(draw: ImageDraw.Draw, digit: int, x: int, y: int,
               color: Tuple[int, int, int]) -> None:
    """
    Draw a 3x5 pixel digit.

    Args:
        draw: PIL ImageDraw object
        digit: 0-9
        x: X position (left edge)
        y: Y position (top edge)
        color: RGB tuple
    """
    for px, py in DIGIT_PATTERNS.get(digit, []):
        draw.point((x + px, y + py), fill=color)


def draw_letter(draw: ImageDraw.Draw, letter: str, x: int, y: int,
                color: Tuple[int, int, int]) -> None:
    """
    Draw a 3x5 pixel letter.

    Args:
        draw: PIL ImageDraw object
        letter: A-Z (case insensitive)
        x: X position (left edge)
        y: Y position (top edge)
        color: RGB tuple
    """
    for px, py in LETTER_PATTERNS.get(letter.upper(), []):
        draw.point((x + px, y + py), fill=color)


def draw_number(draw: ImageDraw.Draw, number: int, x: int, y: int,
                color: Tuple[int, int, int], center: bool = False) -> int:
    """
    Draw a multi-digit number.

    Args:
        draw: PIL ImageDraw object
        number: Integer to draw
        x: X position
        y: Y position
        color: RGB tuple
        center: If True, center the number at x position

    Returns:
        Width of the drawn number in pixels
    """
    digits = [int(d) for d in str(number)]
    width = len(digits) * 4 - 1  # 3px per digit + 1px spacing

    if center:
        x = x - width // 2

    for i, digit in enumerate(digits):
        draw_digit(draw, digit, x + i * 4, y, color)

    return width


def draw_text(draw: ImageDraw.Draw, text: str, x: int, y: int,
              color: Tuple[int, int, int], spacing: int = 1) -> int:
    """
    Draw text string.

    Args:
        draw: PIL ImageDraw object
        text: String to draw
        x: X position
        y: Y position
        color: RGB tuple
        spacing: Pixels between letters

    Returns:
        Width of the drawn text in pixels
    """
    cursor = x
    for letter in text:
        if letter == " ":
            cursor += 2
        elif letter.upper() in LETTER_PATTERNS:
            draw_letter(draw, letter, cursor, y, color)
            cursor += get_letter_width(letter) + spacing
        elif letter.isdigit():
            draw_digit(draw, int(letter), cursor, y, color)
            cursor += 4

    return cursor - x


def create_text_image(text: str, color: Tuple[int, int, int] = (255, 255, 255),
                      bg_color: Tuple[int, int, int] = (0, 0, 0)) -> Image.Image:
    """
    Create a 16x16 image with centered text.

    Args:
        text: Text to display (short strings work best)
        color: Text color RGB
        bg_color: Background color RGB

    Returns:
        16x16 PIL Image
    """
    img = Image.new("RGB", (16, 16), bg_color)
    draw = ImageDraw.Draw(img)

    # Calculate text width for centering
    width = 0
    for letter in text:
        if letter == " ":
            width += 2
        elif letter.upper() in LETTER_PATTERNS:
            width += get_letter_width(letter) + 1
        elif letter.isdigit():
            width += 4

    x = (16 - width) // 2
    y = (16 - 5) // 2  # 5 is letter height

    draw_text(draw, text, x, y, color)
    return img
