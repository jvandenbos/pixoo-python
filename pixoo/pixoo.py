"""
Pixoo 16 Controller

Handles Bluetooth communication with Divoom Pixoo 16 displays.
"""

import platform
import subprocess
from dataclasses import dataclass
from math import ceil, log10
from time import sleep
from typing import Optional, Tuple, List
from PIL import Image


@dataclass
class PixooConfig:
    """Configuration for Pixoo connection."""

    # Bluetooth address (required for Linux, optional for macOS)
    address: str = ""

    # Serial port path (macOS only, auto-detected if not specified)
    serial_port: str = "/dev/tty.Pixoo"

    # Default brightness (0-100)
    brightness: int = 80

    # Connection timeout in seconds
    timeout: int = 10

    # Number of connection retries
    retries: int = 3

    # Delay between retries in seconds
    retry_delay: int = 3


class Pixoo:
    """
    Controller for Divoom Pixoo 16 LED display.

    Example:
        # Linux
        pixoo = Pixoo("11:75:58:76:8F:F5")
        pixoo.connect()
        pixoo.set_color(255, 0, 0)  # Red
        pixoo.close()

        # macOS
        pixoo = Pixoo()  # Auto-detects /dev/tty.Pixoo
        pixoo.connect()
        pixoo.set_color(0, 255, 0)  # Green
        pixoo.close()
    """

    def __init__(self, address: str = "", config: Optional[PixooConfig] = None):
        """
        Initialize Pixoo controller.

        Args:
            address: Bluetooth address (required for Linux)
            config: Optional configuration object
        """
        self.config = config or PixooConfig()
        if address:
            self.config.address = address

        self._socket = None
        self._serial = None
        self._system = platform.system()
        self._connected = False

    def connect(self) -> None:
        """
        Connect to the Pixoo display.

        On Linux, uses native Bluetooth sockets.
        On macOS, uses the serial port created by Bluetooth pairing.

        IMPORTANT: For image commands to work on Pixoo 16, a fresh
        Bluetooth connection is required. This method handles that
        automatically on Linux by disconnecting first.
        """
        for attempt in range(self.config.retries):
            try:
                if self._system == "Linux":
                    self._connect_linux()
                elif self._system == "Darwin":
                    self._connect_macos()
                else:
                    raise OSError(f"Unsupported platform: {self._system}")

                self._connected = True
                sleep(1)  # Let connection stabilize

                # Set initial brightness
                self.set_brightness(self.config.brightness)
                return

            except (TimeoutError, OSError) as e:
                if attempt < self.config.retries - 1:
                    sleep(self.config.retry_delay)
                else:
                    raise TimeoutError(f"Failed to connect after {self.config.retries} attempts: {e}")

    def _connect_linux(self) -> None:
        """Connect using Linux native Bluetooth sockets."""
        import socket

        if not self.config.address:
            raise ValueError("Bluetooth address required for Linux")

        # IMPORTANT: Pixoo 16 quirk - must disconnect before connecting
        # for image commands to work properly
        self._bluetooth_disconnect()

        self._socket = socket.socket(
            socket.AF_BLUETOOTH,
            socket.SOCK_STREAM,
            socket.BTPROTO_RFCOMM
        )
        self._socket.settimeout(self.config.timeout)
        self._socket.connect((self.config.address, 1))
        self._socket.settimeout(None)

    def _connect_macos(self) -> None:
        """Connect using macOS serial port."""
        import serial

        self._serial = serial.Serial(
            self.config.serial_port,
            baudrate=115200,
            timeout=self.config.timeout
        )

    def _bluetooth_disconnect(self) -> None:
        """
        Disconnect Bluetooth before connecting.

        This is required for the Pixoo 16 to accept image commands.
        Without this, image commands (0x44) will blank the screen
        instead of displaying the image.
        """
        if self._system == "Linux":
            try:
                subprocess.run(
                    ["bluetoothctl", "disconnect", self.config.address],
                    capture_output=True,
                    timeout=5
                )
                sleep(2)
            except (subprocess.TimeoutExpired, FileNotFoundError):
                pass

    def close(self) -> None:
        """Close the connection."""
        if self._socket:
            self._socket.close()
            self._socket = None
        if self._serial:
            self._serial.close()
            self._serial = None
        self._connected = False

    def _send(self, data: bytes) -> None:
        """Send raw bytes to the device."""
        if self._socket:
            self._socket.send(data)
        elif self._serial:
            self._serial.write(data)
        else:
            raise ConnectionError("Not connected")

    @staticmethod
    def _encode_frame(cmd: int, args: List[int]) -> bytes:
        """
        Encode a command frame for the Pixoo protocol.

        Frame format:
        [0x01] [size_lo] [size_hi] [cmd] [args...] [checksum_lo] [checksum_hi] [0x02]

        - Start byte: 0x01
        - Size: 16-bit little-endian, equals len(args) + 3
        - Command: single byte
        - Args: variable length
        - Checksum: 16-bit little-endian sum of bytes from size to end of args
        - End byte: 0x02
        """
        payload_size = len(args) + 3
        frame = [0x01, payload_size & 0xff, (payload_size >> 8) & 0xff, cmd] + args
        checksum = sum(frame[1:]) & 0xffff
        frame += [checksum & 0xff, (checksum >> 8) & 0xff, 0x02]
        return bytes(frame)

    def set_brightness(self, brightness: int) -> None:
        """
        Set display brightness.

        Args:
            brightness: 0-100
        """
        brightness = max(0, min(100, brightness))
        self._send(self._encode_frame(0x74, [brightness]))

    def set_color(self, r: int, g: int, b: int) -> None:
        """
        Fill display with a solid color.

        Args:
            r: Red (0-255)
            g: Green (0-255)
            b: Blue (0-255)
        """
        self._send(self._encode_frame(0x6f, [r, g, b]))

    def show_clock(self, style: int = 0) -> None:
        """
        Show the built-in clock display.

        Args:
            style: Clock style (0 = default with weather)
        """
        self._send(self._encode_frame(0x45, [style, 0, 0]))

    def draw_image(self, img: Image.Image) -> None:
        """
        Draw a 16x16 PIL Image on the display.

        IMPORTANT: On Pixoo 16, this requires a fresh Bluetooth connection.
        The connect() method handles this automatically on Linux.
        On macOS, you may need to manually disconnect/reconnect Bluetooth
        in System Settings before sending images.

        Args:
            img: 16x16 RGB PIL Image
        """
        if img.size != (16, 16):
            img = img.resize((16, 16), Image.Resampling.NEAREST)

        if img.mode != "RGB":
            img = img.convert("RGB")

        num_colors, palette, pixels = self._encode_image(img)

        frame_size = 7 + len(pixels) + len(palette)
        header = [0xAA, frame_size & 0xff, (frame_size >> 8) & 0xff, 0, 0, 0, num_colors]
        frame = header + palette + pixels
        prefix = [0x00, 0x0A, 0x0A, 0x04]

        self._send(self._encode_frame(0x44, prefix + frame))

    @staticmethod
    def _encode_image(img: Image.Image) -> Tuple[int, List[int], List[int]]:
        """
        Encode image for Pixoo protocol.

        Uses palette-based encoding:
        1. Build color palette from unique RGB values
        2. Calculate bit width needed to index palette
        3. Pack pixel indices into bytes (LSB first)

        Returns:
            Tuple of (num_colors, palette_data, pixel_data)
        """
        pixels = []
        palette = []

        for y in range(16):
            for x in range(16):
                c = img.getpixel((x, y))[:3]
                if c not in palette:
                    palette.append(c)
                pixels.append(palette.index(c))

        num_colors = len(palette)
        bitwidth = ceil(log10(num_colors) / log10(2)) if num_colors > 1 else 1

        encoded_pixels = []
        encoded_byte = ""
        for i in pixels:
            encoded_byte = bin(i)[2:].rjust(bitwidth, "0") + encoded_byte
            if len(encoded_byte) >= 8:
                encoded_pixels.append(encoded_byte[-8:])
                encoded_byte = encoded_byte[:-8]

        pixel_data = [int(c, 2) for c in encoded_pixels]

        palette_data = []
        for r, g, b in palette:
            palette_data += [r, g, b]

        return num_colors, palette_data, pixel_data

    def draw_pixels(self, pixels: List[Tuple[int, int, Tuple[int, int, int]]]) -> None:
        """
        Draw individual pixels on the display.

        Args:
            pixels: List of (x, y, (r, g, b)) tuples
        """
        img = Image.new("RGB", (16, 16), (0, 0, 0))
        for x, y, color in pixels:
            if 0 <= x < 16 and 0 <= y < 16:
                img.putpixel((x, y), color)
        self.draw_image(img)

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        return False
