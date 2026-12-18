import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def setp(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            setp(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                setp(x, y, c)


def poly(pts, c):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                setp(x, y, c)


def line(x0, y0, x1, y1, w, c):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        ellipse(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, w / 2, w / 2, c)


FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'D': ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '6': ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    '+': ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ';': ["00000", "00100", "00100", "00000", "00100", "00100", "01000"],
    ' ': ["00000"] * 7,
}


def text(s, x, y, scale, c):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r, row in enumerate(g):
            for col, v in enumerate(row):
                if v == '1':
                    rect(cx + col * scale, y + r * scale,
                         cx + (col + 1) * scale, y + (r + 1) * scale, c)
        cx += 6 * scale


def textw(s, scale):
    return len(s) * 6 * scale - scale


NAVY = (24, 34, 56)
DARK = (16, 22, 38)
SCREEN = (226, 238, 248)
HEAD = (196, 216, 235)
INK = (32, 44, 64)
RED = (206, 32, 44)
ORANGE = (240, 140, 32)
ORANGE2 = (214, 110, 20)
CREAM = (255, 238, 214)
PINK = (248, 160, 170)
GREY = (198, 208, 220)
GREY2 = (150, 164, 184)

rect(0, 0, W, H, NAVY)

# Glowing mail window: gibberish typed, then the sent-to-boss twist.
rect(56, 28, 968, 348, DARK)
rect(76, 48, 948, 328, SCREEN)
rect(76, 48, 948, 96, HEAD)
ellipse(106, 72, 13, 13, (224, 60, 50))
ellipse(142, 72, 13, 13, (240, 190, 40))
ellipse(178, 72, 13, 13, (70, 190, 110))
text("MAIL", 212, 56, 4, INK)
s = "ASDFGHJKL;;;;"
text(s, (W - textw(s, 8)) // 2, 108, 8, INK)
s = "SENT TO BOSS"
text(s, (W - textw(s, 10)) // 2, 176, 10, RED)
s = "+ 46 OTHERS!"
# Kept below the SENT line; ear tips only brush its lowest pixels.
text(s, (W - textw(s, 10)) // 2, 256, 10, RED)

# Cat body sitting down; the keyboard is drawn in front of its base.
ellipse(500, 760, 292, 252, ORANGE)
ellipse(500, 806, 178, 168, CREAM)

# Left paw raised in denial, pink pads showing.
line(300, 680, 196, 520, 92, ORANGE)
ellipse(182, 472, 82, 96, ORANGE)
ellipse(182, 498, 46, 56, CREAM)
for dx, dy in ((-46, -62), (0, -76), (46, -62)):
    ellipse(182 + dx, 472 + dy, 17, 17, PINK)

# Ears, then the big innocent head.
poly([(318, 472), (352, 300), (478, 412)], ORANGE)
poly([(682, 472), (648, 300), (522, 412)], ORANGE)
poly([(350, 440), (366, 350), (438, 410)], PINK)
poly([(650, 440), (634, 350), (562, 410)], PINK)
ellipse(500, 552, 238, 202, ORANGE)
for dx in (-78, 0, 78):
    line(500 + dx, 376, 500 + dx, 436, 15, ORANGE2)
ellipse(500, 648, 138, 92, CREAM)
# Raised brows and huge side-eye: caught, denying everything.
line(356, 476, 448, 452, 14, ORANGE2)
line(644, 476, 552, 452, 14, ORANGE2)
ellipse(408, 560, 76, 88, (255, 255, 255))
ellipse(592, 560, 76, 88, (255, 255, 255))
ellipse(378, 572, 34, 42, (18, 18, 24))
ellipse(562, 572, 34, 42, (18, 18, 24))
ellipse(390, 556, 11, 11, (255, 255, 255))
ellipse(574, 556, 11, 11, (255, 255, 255))
poly([(476, 636), (524, 636), (500, 664)], (232, 90, 110))
line(500, 664, 500, 684, 7, INK)
line(500, 684, 468, 700, 7, INK)
line(500, 684, 532, 700, 7, INK)
line(292, 624, 340, 636, 10, ORANGE2)
line(708, 624, 660, 636, 10, ORANGE2)
for dy in (-22, 0, 22):
    line(356, 648 + dy, 238, 636 + dy * 2, 6, (255, 255, 255))
    line(644, 648 + dy, 762, 636 + dy * 2, 6, (255, 255, 255))

# Big keyboard in front, belly squashing its top edge.
rect(28, 796, 996, 992, (38, 48, 70))
for row in range(2):
    y = 816 + row * 58
    for col in range(8):
        x = 52 + col * 76
        rect(x, y, x + 60, y + 42, GREY if (row + col) % 3 else GREY2)
rect(52, 932, 500, 976, GREY)
for col in range(3):
    x = 524 + col * 66
    rect(x, 932, x + 52, 976, GREY2)

# Huge red ENTER key, label clear of the guilty paw.
rect(724, 816, 972, 976, RED)
text("ENTER", 734, 946, 3, (255, 255, 255))

# One foot planted on the spacebar.
ellipse(240, 962, 104, 40, ORANGE)
ellipse(240, 968, 60, 24, CREAM)
for dx in (-44, 0, 44):
    line(240 + dx, 940, 240 + dx, 960, 7, ORANGE2)

# Right arm over the keyboard, paw still planted on ENTER.
line(716, 786, 884, 902, 84, ORANGE)
ellipse(884, 916, 84, 56, ORANGE)
ellipse(884, 932, 46, 28, CREAM)
for dx in (-42, 0, 42):
    line(884 + dx, 884, 884 + dx, 906, 7, ORANGE2)

rect(0, 992, W, H, NAVY)


def png_bytes():
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(t, d):
        return (struct.pack('>I', len(d)) + t + d
                + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff))

    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9))
            + chunk(b'IEND', b''))


def main():
    out_dir = (os.environ.get("ENTRY_OUT")
               or os.environ.get("MAKEFUN_OUTPUT_DIR")
               or "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
