import asyncio
from collections import Counter
import contextlib
import io
import struct
import tempfile
import unittest
from unittest.mock import patch, AsyncMock
from pathlib import Path
from PIL import Image
import coolled_pi as led
from coolled_pi.__main__ import main


class Driver(unittest.TestCase):
    def test_text_on_wire(self):
        for face in ("jungle", "nunito"):
            for direction, d in [("left", 2), ("right", 3)]:
                raw = led.scroll("Grüße 🌴", font=face, direction=direction)
                body = 14 + struct.unpack_from(">I", raw, 10)[0]
                self.assertEqual(raw[body + 17 : body + 19], bytes([d, 244]))
                count, width = struct.unpack_from(">HI", raw, body + 22)
                self.assertEqual(count, 14)
                cursor = body + 28
                cells = []
                for _ in range(count):
                    w, kind = raw[cursor : cursor + 2]
                    cursor += 2
                    end = cursor + w * (32 if kind else 2)
                    cells.append((w, kind, raw[cursor:end]))
                    cursor = end
                self.assertEqual(len(raw), cursor)
                self.assertEqual(sum(v[0] for v in cells), width)
                self.assertEqual(cells[-7:], [(16, 0, bytes(32))] * 7)
                self.assertEqual(cells[-8][:2], (16, 1))
                self.assertTrue(any(cells[-8][2]))

    def test_glyphs(self):
        self.assertEqual(len(led.EMOJI), 4009)
        for key in "ÄÖÜäöüß":
            self.assertIn(key, led.JUNGLE)
            self.assertIn(key, led.ROUNDED)
        for font in (led.ROUNDED, led.JUNGLE):
            for key, data in font.items():
                self.assertTrue(len(data) and len(data) % 4 == 0)
                if key.strip():
                    self.assertTrue(any(bytes.fromhex(data)), key)
        self.assertEqual(led.scroll("o\u0308"), led.scroll("ö"))
        self.assertEqual(led.scroll("☃️"), led.scroll("☃"))
        self.assertEqual(led.scroll("\U0010ffff"), led.scroll("?"))
        for key in led.EMOJI:
            self.assertIsNotNone(led.tile(led.EMOJI[key]).getbbox(), key)

    def test_rejections(self):
        for text in ("", " ", "A" * 121, "Hi\n", "\u200d"):
            with self.assertRaises(ValueError):
                led.scroll(text)
        for kw in [
            dict(speed=50),
            dict(color="green"),
            dict(direction="up"),
            dict(font="unknown"),
        ]:
            with self.assertRaises(ValueError):
                led.scroll("abc", **kw)

    def test_all_motifs(self):
        self.assertEqual(
            Counter(k[0] for k in led.MOTIFS), dict(T=80, P=47, S=73, N=62)
        )
        compact = 0
        for key in led.MOTIFS:
            short = list(led.frames(key))
            full = list(led.frames(key, original=True))
            self.assertEqual(sum(t for _, t in short), sum(t for _, t in full), key)
            if len(full) > 1:
                self.assertGreater(len({im.tobytes() for im, _ in short}), 1, key)
            else:
                self.assertTrue(short[0][0].getbbox())
            with contextlib.redirect_stdout(io.StringIO()):
                batch = led.packets(led.animation(short))
                self.assertGreater(len(batch), 1)
                if len(short) < len(full):
                    compact += 1
                    original = led.packets(led.animation(full))
                    self.assertLess(len(batch), len(original), key)
                    if key == "N060":
                        self.assertEqual((len(batch), len(original)), (167, 331))
        self.assertEqual(compact, 133)

    def test_user_image(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "local.png"
            red = Image.new("RGB", (16, 16), "red")
            red.save(path)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertTrue(led.local_image(path))
            Image.new("RGB", (97, 16)).save(path)
            with self.assertRaises(ValueError):
                led.local_image(path)
            with self.assertRaises(ValueError):
                led.animation([(red, 100)] * 41)

    def test_offline(self):
        with (
            patch("coolled_pi.__main__.send") as writer,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            main(["--text", "Hi", "--address", "mock"])
            writer.assert_not_called()

    def test_send_flag_requires_full_spelling(self):
        with (
            patch("coolled_pi.__main__.send") as writer,
            contextlib.redirect_stderr(io.StringIO()),
        ):
            with self.assertRaises(SystemExit) as exc:
                main(["--text", "Hi", "--address", "mock", "--se"])
            self.assertEqual(exc.exception.code, 2)
            writer.assert_not_called()

    def test_no_retry(self):
        with patch("coolledux.ble.CoolLeduxSign") as sign:
            client = sign.return_value.__aenter__.return_value
            client.send_packets = AsyncMock(side_effect=TimeoutError)
            with self.assertRaises(TimeoutError):
                asyncio.run(led.send("mock", [b"test"]))
            client.send_packets.assert_awaited_once()
