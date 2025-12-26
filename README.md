# Pixoo Python

A Python library for controlling Divoom Pixoo 16 LED displays on Linux and macOS.

## Features

- Cross-platform: Works on Linux (Raspberry Pi, Ubuntu, etc.) and macOS
- Simple API for common operations (colors, brightness, images)
- Built-in 3x5 pixel font for text rendering
- Context manager support for clean connections
- Automatic handling of Pixoo 16 connection quirks

## Installation

```bash
pip install pixoo
```

Or install from source:

```bash
git clone https://github.com/janv/pixoo-python.git
cd pixoo-python
pip install -e .
```

## Quick Start

### Linux (Raspberry Pi recommended)

```python
from pixoo import Pixoo

# Connect using Bluetooth address
with Pixoo("11:75:58:76:8F:F5") as pixoo:
    pixoo.set_color(255, 0, 0)  # Red
```

### macOS

```python
from pixoo import Pixoo

# Auto-detects /dev/tty.Pixoo serial port
with Pixoo() as pixoo:
    pixoo.set_color(0, 255, 0)  # Green
```

## API Reference

### Basic Operations

```python
from pixoo import Pixoo

pixoo = Pixoo("11:75:58:76:8F:F5")
pixoo.connect()

# Set brightness (0-100)
pixoo.set_brightness(80)

# Fill with solid color
pixoo.set_color(255, 0, 0)  # RGB

# Show built-in clock
pixoo.show_clock()

pixoo.close()
```

### Drawing Images

```python
from PIL import Image
from pixoo import Pixoo

with Pixoo("11:75:58:76:8F:F5") as pixoo:
    # Load and display an image
    img = Image.open("icon.png")
    pixoo.draw_image(img)  # Auto-resizes to 16x16
```

### Drawing Text

```python
from PIL import Image, ImageDraw
from pixoo import Pixoo
from pixoo.drawing import draw_text, draw_number, create_text_image

with Pixoo("11:75:58:76:8F:F5") as pixoo:
    # Quick text image
    img = create_text_image("HI", color=(0, 255, 0))
    pixoo.draw_image(img)

    # Custom drawing
    img = Image.new("RGB", (16, 16), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw_number(draw, 42, x=5, y=5, color=(255, 255, 255))
    pixoo.draw_image(img)
```

### Drawing Pixels

```python
with Pixoo("11:75:58:76:8F:F5") as pixoo:
    pixels = [
        (7, 7, (255, 0, 0)),   # Red pixel at center
        (8, 7, (0, 255, 0)),   # Green pixel
        (7, 8, (0, 0, 255)),   # Blue pixel
    ]
    pixoo.draw_pixels(pixels)
```

## Platform Setup

### Linux (Raspberry Pi)

Linux is the **recommended platform** for reliable Pixoo 16 control.

1. Install dependencies:
```bash
sudo apt install bluetooth bluez python3-pip
pip3 install pixoo
```

2. Pair the Pixoo:
```bash
bluetoothctl
> scan on
# Wait for "Pixoo" to appear
> pair 11:75:58:76:8F:F5
> trust 11:75:58:76:8F:F5
> quit
```

3. Find your Pixoo's Bluetooth address:
```bash
bluetoothctl devices
```

### macOS

1. Turn on Pixoo 16 (hold front button 3-5 seconds)
2. Pair via System Settings → Bluetooth
3. Verify serial port exists:
```bash
ls /dev/tty.Pixoo
```

4. Install:
```bash
pip install pixoo pyserial
```

**Note:** macOS serial connections can be flaky. For production use, a Raspberry Pi is recommended.

## Important: Pixoo 16 Quirks

### Image Commands Require Fresh Connection

The Pixoo 16 has a quirk where **image commands (0x44) only work after a fresh Bluetooth disconnect**.

**Symptoms:**
- Sending an image blanks the screen instead of displaying it
- Simple commands (brightness, color) work fine
- Images worked once but stopped working

**Solution:**
On Linux, the library handles this automatically by calling `bluetoothctl disconnect` before connecting. On macOS, you may need to manually toggle Bluetooth or use the simpler commands.

### Commands That Always Work

These commands work without the disconnect workaround:

| Command | Method | Description |
|---------|--------|-------------|
| Brightness | `set_brightness(80)` | Set display brightness |
| Solid Color | `set_color(r, g, b)` | Fill with single color |
| Clock | `show_clock()` | Show built-in clock face |

### Commands That Need Fresh Connection

| Command | Method | Notes |
|---------|--------|-------|
| Draw Image | `draw_image(img)` | Requires disconnect/reconnect on Pixoo 16 |

## Protocol Reference

The Pixoo uses a binary protocol over Bluetooth SPP (Serial Port Profile).

### Frame Format

```
[0x01] [size_lo] [size_hi] [cmd] [args...] [checksum_lo] [checksum_hi] [0x02]
```

| Field | Size | Description |
|-------|------|-------------|
| Start | 1 byte | Always `0x01` |
| Size | 2 bytes | Little-endian, equals `len(args) + 3` |
| Command | 1 byte | Command code |
| Args | variable | Command arguments |
| Checksum | 2 bytes | Little-endian sum of bytes from size to end of args |
| End | 1 byte | Always `0x02` |

### Command Codes

| Code | Name | Args | Description |
|------|------|------|-------------|
| `0x74` | Brightness | `[0-100]` | Set display brightness |
| `0x6f` | Color | `[r, g, b]` | Fill with solid color |
| `0x45` | Box Mode | `[mode, vis, sub]` | Change display mode (0=clock) |
| `0x44` | Draw Image | `[frame_data]` | Draw 16x16 image |

### Image Encoding

Images use palette-based compression:

1. Extract unique colors to build palette (max 256 colors)
2. Calculate bits needed to index palette: `ceil(log2(num_colors))`
3. Pack pixel indices into bytes, LSB first
4. Prepend header: `[0xAA, size_lo, size_hi, 0, 0, 0, num_colors]`

## Troubleshooting

### "Connection refused" on Linux

```bash
# Make sure bluetoothd is running
sudo systemctl start bluetooth

# Check if device is paired
bluetoothctl devices
```

### Serial port not found on macOS

1. Make sure Pixoo is turned on and showing a display
2. Check Bluetooth is connected in System Settings
3. Try unpairing and re-pairing

### Images not displaying

This is usually the fresh-connection issue. On Linux, try:

```bash
bluetoothctl disconnect 11:75:58:76:8F:F5
# Then run your script
```

The library does this automatically, but if you're having issues, a manual disconnect can help.

### Commands sent but nothing happens

1. Check brightness is above 0: `pixoo.set_brightness(80)`
2. Add delays between commands: `time.sleep(0.3)`
3. Verify checksum calculation (the library handles this)

## Examples

See the `examples/` directory for complete working examples:

- `color_cycle.py` - Cycle through colors
- `clock.py` - Show built-in clock
- `streak.py` - Fitness streak display with flame icon
- `custom_image.py` - Draw custom 16x16 images

## Contributing

Contributions welcome! Please open an issue or PR on GitHub.

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- Protocol reverse-engineering help from [virtualabs/pixoo-client](https://github.com/virtualabs/pixoo-client)
- Divoom for making fun LED displays
