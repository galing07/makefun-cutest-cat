"""Render a cute kitten portrait as a 1024x1024 PNG.

Standard library only. A big-eyed orange kitten raises one paw beside
a ball of yarn, drawn with soft shading and bright eye highlights.
"""

import math
import os  # MAKEFUN_OUTPUT_DIR overrides /output for local tests
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, c, a)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def tri(x1, y1, x2, y2, x3, y3, c, a=1.0):
    minx, maxx = min(x1, x2, x3), max(x1, x2, x3)
    miny, maxy = min(y1, y2, y3), max(y1, y2, y3)
    d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            w1 = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / d
            w2 = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / d
            w3 = 1 - w1 - w2
            if w1 >= 0 and w2 >= 0 and w3 >= 0:
                blend(x, y, c, a)


def line(x1, y1, x2, y2, c, width=4, a=1.0):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for i in range(steps + 1):
        x = int(x1 + (x2 - x1) * i / steps)
        y = int(y1 + (y2 - y1) * i / steps)
        circle(x, y, width, c, a)


# Warm backdrop with soft circles.
for y in range(H):
    for x in range(W):
        d = math.hypot(x - 512, y - 470) / 760
        shade = max(0.72, 1.08 - d * 0.3)
        set_px(x, y, tuple(min(255, int(v * shade)) for v in (250, 226, 205)))
for cx, cy, r in ((180, 180, 90), (850, 150, 70), (880, 830, 110), (150, 850, 80)):
    circle(cx, cy, r, (255, 244, 224), 0.55)
ellipse(512, 905, 360, 70, (214, 172, 140), 0.55)

FUR = (244, 166, 84)
FUR_D = (222, 128, 54)
CREAM = (255, 240, 214)
PINK = (244, 140, 160)

# Ears.
tri(300, 330, 250, 130, 460, 230, FUR)
tri(724, 330, 774, 130, 564, 230, FUR)
tri(315, 300, 285, 180, 415, 240, PINK)
tri(709, 300, 739, 180, 609, 240, PINK)

# Head and body.
ellipse(512, 820, 300, 190, FUR)
ellipse(512, 500, 300, 265, FUR)
ellipse(512, 610, 190, 130, CREAM)
# Forehead stripes.
for dx in (-70, 0, 70):
    line(512 + dx, 265, 512 + dx, 330, FUR_D, 9, 0.8)
for dx in (-250, 250):
    line(512 + dx, 470, 512 + dx + (30 if dx > 0 else -30), 500, FUR_D, 8, 0.7)

# Eyes: big, glossy, looking up.
for cx in (400, 624):
    ellipse(cx, 500, 58, 74, (52, 96, 58))
    ellipse(cx, 500, 40, 58, (30, 60, 36))
    circle(cx - 16, 468, 16, (255, 255, 255))
    circle(cx + 14, 520, 8, (255, 255, 255), 0.9)
# Brows and blush.
line(352, 410, 448, 398, FUR_D, 7, 0.8)
line(576, 398, 672, 410, FUR_D, 7, 0.8)
ellipse(330, 590, 44, 24, PINK, 0.45)
ellipse(694, 590, 44, 24, PINK, 0.45)

# Nose, mouth, tongue.
tri(486, 592, 538, 592, 512, 622, (232, 96, 118))
line(512, 622, 512, 640, (160, 90, 70), 4)
line(512, 640, 478, 656, (160, 90, 70), 4)
line(512, 640, 546, 656, (160, 90, 70), 4)
ellipse(512, 672, 26, 18, (244, 140, 160))

# Whiskers.
for dy, tilt in ((-18, -26), (0, 0), (18, 26)):
    line(300, 600 + dy, 140, 600 + dy + tilt, (255, 252, 246), 3, 0.9)
    line(724, 600 + dy, 884, 600 + dy + tilt, (255, 252, 246), 3, 0.9)

# Raised paw and resting paw.
ellipse(790, 700, 70, 95, FUR)
ellipse(790, 640, 52, 42, CREAM)
for dx in (-26, 0, 26):
    circle(790 + dx, 612, 13, PINK)
ellipse(250, 860, 90, 55, CREAM)
for dx in (-40, 0, 40):
    circle(250 + dx, 838, 12, PINK)

# Yarn ball.
circle(820, 880, 78, (120, 170, 220))
for t in range(-60, 61, 24):
    line(820 - 70, 880 + t, 820 + 70, 880 - t, (86, 132, 186), 5, 0.8)
line(760, 930, 620, 960, (120, 170, 220), 6, 0.9)


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))

out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'entry.png'), 'wb') as f:
    f.write(png)
