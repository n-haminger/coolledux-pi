"""Original 16-row sloped pixel lettering. Stroke coordinates are hexadecimal x,y pairs."""


def alphabet():
    strokes = {
        "a": "76 55 35 17 09 0a 1b 3b 67 75 5a 6b 89",
        "b": "17 43 50 70 72 56 28 15 0a 1b 3b 58 56 45 26 17",
        "c": "56 55 35 17 09 0a 1b 3b 59",
        "d": "66 45 35 17 09 0a 1b 3b 67 a0 90 5a 6b 89",
        "e": "18 38 56 55 35 17 09 0a 1b 3b 69",
        "f": "94 a1 90 70 52 1d 0f 2f 3d 3a 18 67",
        "g": "76 55 35 17 09 0a 1b 3b 67 75 4d 2f 0f 0e 1d 89",
        "h": "0b 50 70 72 46 28 55 75 76 5a 6b 89",
        "i": "06 25 36 1a 2b 59/42 43",
        "j": "16 35 55 2d 0f 0e/62 63",
        "k": "0b 50 70 72 46 28 65 85 76 38 59 5a 6b 89",
        "l": "18 54 61 50 40 22 09 0a 1b 49",
        "m": "07 25 35 1b 46 65 75 5b 86 a5 b5 9a ab c9",
        "n": "07 25 35 1b 46 65 75 5a 6b 89",
        "o": "45 25 07 0a 1b 3b 59 66 55 35 56 77",
        "p": "17 35 45 0f/38 65 85 87 69 4b 2b 19 39",
        "q": "76 55 35 17 09 0a 1b 3b 67 85 4e 5f 6e 6c 9a",
        "r": "07 25 35 1b 47 65 75 77 96",
        "s": "16 35 55 56 37 19 1a 2b 4b 69 68 47 36 45/09 1a",
        "t": "07 57/62 2a 3b 59",
        "u": "07 25 35 1a 2b 3b 67 75 5a 6b 89",
        "v": "07 25 35 1a 2b 3b 69 85 75 76 97",
        "w": "07 25 35 1a 2b 3b 67 75 5a 6b 7b a8 b5 a5 a6 c7",
        "x": "06 25 35 5a 6b 89/85 75 1b 0b",
        "y": "07 25 35 1a 2b 3b 67 75 4d 2f 0f 0e 1d 89",
        "z": "07 25 55 66 19 0b 3a 5b 5d 3f 1f 2e 89",
        "ß": "0b 33 51 71 82 74 55 56 77 7a 6b 4b 39",
        "A": "05 13 51 80 91 89 8a 9b ba/0b 2b 90/27 97",
        "B": "04 12 40 90 b1 b3 94 55 95 a6 a8 8a 5b 1b 09 18/61 2b",
        "C": "94 b2 a0 70 42 15 09 2b 5b 89 97",
        "D": "04 12 40 80 b2 c5 b8 8a 5b 1b 09 18/61 2b",
        "E": "94 a2 90 60 32 34 55 26 08 0a 2b 5b 89/45 75",
        "F": "04 22 60 b0 c1/80 4a 2b 1b 09 18/26 96",
        "G": "94 b2 a0 70 42 15 09 2b 4b 78 97 6d 4f 1f 0e 2d a9/66 b6",
        "H": "04 22 50 60 2a 1b 09/16 a6/c0 89 8b ab c9",
        "I": "14 32 60 90/70 3a 1b 0a 08 17/2b 5b 7a",
        "J": "24 22 50 b0/90 5c 3e 1f 0e 0c 2a 79",
        "K": "04 22 50 60 2b/d1 b0 86 46 66 8a ab c9",
        "L": "05 34 62 70 60 42 39 1b 0a 19 7b 9a b8",
        "M": "04 22 50 60 2b/60 6b e0 ab cb ea",
        "N": "04 22 50 60 8b/c0 b1 8b/60 2a 1b 09",
        "O": "74 63 81 a1 b3 b6 99 6b 3b 19 16 33 60 90",
        "P": "04 12 40 90 b1 b3 95 76 46 35/61 2a 1b 09",
        "Q": "74 63 81 a1 b3 b6 99 6b 3b 19 16 33 60 90/3a 48 68 9c bc da",
        "R": "04 12 40 90 b1 b3 95 56 46/61 2b/66 8a ab ca",
        "S": "94 b2 a0 70 42 33 44 86 97 99 7b 3b 1a 08 17 37",
        "T": "05 22 40 91 c0/70 39 2b 1b 09 18",
        "U": "04 22 50 60 28 2a 3b 5b 89 b0 8a 9b ca",
        "V": "04 22 50 60 39 3b 5b a5 c1 b0 a1",
        "W": "04 12 40 60 2a 3b 8a c0 89 9b db f5",
        "X": "05 22 50 60 7a 9b ba/c0 a1 2a 0b 09",
        "Y": "04 22 50 60 37 38 49 69 96 b0 7c 5e 3f 1e 1c 3b 99",
        "Z": "05 23 40 b0 1a 0b 3a 8b aa b8/46 86",
        "0": "53 72 83 77 59 3b 1b 0a 17 35 52 72",
        "1": "15 53 62 2b/0b 5b",
        "2": "05 13 32 62 73 75 08 0b 2a 5b 79",
        "3": "05 13 32 62 73 65 36 57 69 4b 1b 09",
        "4": "62 08 78/72 3b",
        "5": "82 32 16 45 66 68 4b 1b 09",
        "6": "82 62 34 17 0a 1b 3b 59 57 46 17",
        "7": "05 22 82 45 1b",
        "8": "35 33 52 72 83 75 17 09 1b 4b 69 68 35",
        "9": "78 82 52 34 26 37 57 85 69 4b 1b 09",
        "!": "50 28/1a 1b",
        "?": "04 22 61 82 84 66 38/2a 2b",
        ".": "0a 0b",
        ",": "1a 1c 0d",
        ":": "26 27/0a 0b",
        "-": "07 57",
        " ": "",
    }
    out = {}
    for ch, paths in strokes.items():
        cols = [0] * 20
        for line in paths.split("/"):
            pts = [(int(a, 16), int(b, 16)) for a, b in line.split()]
            for (x, y), (u, v) in zip(pts, pts[1:]):
                n = max(abs(u - x), abs(v - y), 1)
                for i in range(n + 1):
                    xx = round(x + (u - x) * i / n)
                    yy = round(y + (v - y) * i / n)
                    for dx in (0, 1):
                        cols[xx + dx] |= 1 << (15 - yy)
        if ch == " ":
            cols = [0] * 4
        else:
            while not cols[-1]:
                cols.pop()
            while not cols[0]:
                cols.pop(0)
        out[ch] = "".join(f"{x:04x}" for x in cols)
    return out


def accents(mapping):
    for ch, base in zip("ÄÖÜäöü", "AOUaou"):
        s = mapping[base]
        upper = base.isupper()
        cols = [
            int(s[i : i + 4], 16) >> (3 if upper else 0) for i in range(0, len(s), 4)
        ]
        center = len(cols) // 2
        for i in (center - 2, center - 1, center + 2, center + 3):
            cols[i] |= 0xC000 if upper else 0x3000
        mapping[ch] = "".join(f"{x:04x}" for x in cols)
    return mapping
