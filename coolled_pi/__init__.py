"""Build CoolLEDUX programs offline. Only send() performs I/O with a sign."""

from functools import lru_cache
import json
from pathlib import Path
import re
import struct
import unicodedata

from PIL import Image, ImageSequence
from coolledux.colors import ANIMATION_OFF_COLOR, rgb444_pixel_color, rgb444_text_color
from coolledux.content import (
    UX_PACKAGE_SIZE,
    build_tiled_pixel_animation_program_bytes,
    render_pixel_grid,
)
from coolledux.wire import (
    get_data_packet,
    get_start_data_for_program,
    lzss_compress_safe,
)
from .jungle import alphabet, accents

WIDTH, HEIGHT, GAP = 96, 16, 112
DATA = Path(__file__).parent / "data"


def _read(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


MOTIFS = _read("motifs.json")
EMOJI = _read("emoji.json")
ROUNDED = _read("rounded.json")
JUNGLE = accents(alphabet())
_LONGEST = max(map(len, EMOJI))


@lru_cache(maxsize=1)
def _atlas():
    with Image.open(DATA / "tiles.png") as im:
        return im.convert("RGB")


def tile(index):
    x, y = index % 64 * 16, index // 64 * 16
    return _atlas().crop((x, y, x + 16, y + 16))


def _tokens(text):
    if any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in text):
        raise ValueError("Control characters in text")
    text = (
        unicodedata.normalize("NFC", text)
        .replace("\ufe0f", "")
        .replace("\ufe0e", "")
        .strip()
    )
    if not 1 <= len(text) <= 120:
        raise ValueError("Expected 1 to 120 characters")
    while text:
        for i in range(min(_LONGEST, len(text)), 0, -1):
            if text[:i] in EMOJI:
                yield text[:i], EMOJI[text[:i]]
                break
        else:
            if unicodedata.category(text[0]) == "Cf":
                raise ValueError("Unknown join sequence")
            i = 1
            yield (" " if text[0].isspace() else text[0]), None
        text = text[i:]


def _cell(token, gap, font):
    char, index = token
    if index is None:
        glyph = font.get(char, ROUNDED.get(char, ROUNDED["?"]))
        data = bytes.fromhex(glyph) + bytes(2 * gap)
        return len(data) // 2, 0, data
    image = tile(index)
    data = b"".join(
        rgb444_pixel_color("#%02x%02x%02x" % image.getpixel((x, y)))
        for x in range(16)
        for y in range(16)
    )
    return 16 + gap, 1, data + bytes(32 * gap)


def _segment(data):
    return struct.pack(">I", len(data) + 4) + data


def scroll(text, *, font="nunito", color="#00ff00", speed=38, direction="left"):
    """Build one native, two-layer scrolling program with inline colour emoji."""
    if font not in ("nunito", "jungle") or direction not in ("left", "right"):
        raise ValueError("Unknown font or direction")
    if (
        type(speed) is not int
        or not 1 <= speed <= 49
        or not re.fullmatch("#[0-9a-fA-F]{6}", color)
    ):
        raise ValueError("Expected speed 1..49 and #rrggbb")
    face = JUNGLE if font == "jungle" else ROUNDED
    tokens = list(_tokens(text))
    cells = [
        _cell(t, 2 if i + 1 < len(tokens) else 0, face) for i, t in enumerate(tokens)
    ]
    cells.extend([(16, 0, bytes(32))] * (GAP // 16))
    widths = bytes(w for w, _, _ in cells)
    area = struct.pack(
        ">4H3B", 0, 0, WIDTH, HEIGHT, 2 if direction == "left" else 3, 206 + speed, 3
    )
    count, total = len(cells), sum(widths)
    colors = b"\x06" + bytes(7) + area + b"\x00" + struct.pack(">HH", count, total)
    body = b"\x01" + bytes(7) + b"\x01" + area + struct.pack(">HHI", 0, count, total)
    glyphs = b"".join(bytes((w, kind)) + data for w, kind, data in cells)
    return (
        bytes(8)
        + bytes([2, 0])
        + _segment(colors + widths + rgb444_text_color(color) * count)
        + _segment(body + glyphs)
    )


def frames(key, *, original=False):
    """Yield (RGB tile, milliseconds). Compact sequences preserve total duration."""
    entry = MOTIFS[key]
    seq = entry.get("compact") if not original else None
    if seq is None:
        seq = enumerate([entry["delay"]] * len(entry["frames"]))
    for index, delay in seq:
        yield tile(entry["frames"][index]), delay


def _grid(image):
    if image.width > WIDTH or image.height > HEIGHT:
        raise ValueError("Frame exceeds 96 x 16")
    canvas = Image.new("RGB", (WIDTH, HEIGHT))
    frame = image.convert("RGBA")
    canvas.paste(
        frame, ((WIDTH - image.width) // 2, (HEIGHT - image.height) // 2), frame
    )
    pixels = canvas.load()

    def pixel(x, y):
        rgb = pixels[x, y]
        return "#%02x%02x%02x" % rgb if any(rgb) else None

    return render_pixel_grid(WIDTH, HEIGHT, pixel, off_color=ANIMATION_OFF_COLOR)


def animation(sequence):
    """Build a centred image or animation from (Pillow image, hold_ms) pairs."""
    grids, times = [], []
    for image, delay in sequence:
        if len(grids) >= 40 or type(delay) is not int or not 50 <= delay <= 65000:
            raise ValueError("Expected at most 40 frames, 50..65000 ms each")
        grids.append(_grid(image))
        times.append(delay)
    if not grids:
        raise ValueError("No frames")
    return build_tiled_pixel_animation_program_bytes(grids, times, WIDTH, HEIGHT)


def local_image(path):
    """Read PNG, APNG or GIF already sized for the panel."""
    with Image.open(path, formats=("PNG", "GIF")) as im:
        if im.width > WIDTH or im.height > HEIGHT:
            raise ValueError("Resize image to fit 96 x 16 first")

        def sequence():
            for i, frame in enumerate(ImageSequence.Iterator(im)):
                if not i and im.info.get("default_image"):
                    continue
                yield frame, max(50, round(frame.info.get("duration", 500) or 500))

        return animation(sequence())


def packets(program):
    """Frame a single program using the upstream UX transport."""
    if not 0 < len(program) <= 180000:
        raise ValueError("Invalid program size")
    return [
        get_start_data_for_program(program, 0, 1, 1),
        *get_data_packet(lzss_compress_safe(program), 3, UX_PACKAGE_SIZE),
    ]


async def send(address, program_packets):
    """Write once. A successful write cannot confirm what appeared on the panel."""
    from coolledux.ble import CoolLeduxSign

    if not address or not address.strip() or not program_packets:
        raise ValueError("Missing address or packets")
    async with CoolLeduxSign(address) as sign:
        await sign.send_packets(program_packets)
