#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

A ginger kitten peeking over a cream knitted blanket at sunset, a small
butterfly hovering by its nose. Pure stdlib: the PNG encoder is written
by hand (zlib + struct) and the picture is painted with deterministic
geometry only -- no randomness, no time, no network, no files read.
Running the program twice produces byte-identical output.
"""

import math
import os
import struct
import zlib

W = H = 1024

buf = bytearray(W * H * 3)

# ---------- low-level pixel helpers ----------

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H and a > 0.0:
        if a > 1.0:
            a = 1.0
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1.0 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1.0 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1.0 - a) + c[2] * a)


def hline(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    if x0 < 0:
        x0 = 0
    if x1 > W - 1:
        x1 = W - 1
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    buf[i:i + n * 3] = bytes(c) * n


def fill_ellipse(cx, cy, rx, ry, c):
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        q = 1.0 - dy * dy
        if q < 0.0:
            continue
        dx = rx * math.sqrt(q)
        hline(y, int(cx - dx), int(cx + dx), c)


def fill_circle(cx, cy, r, c):
    fill_ellipse(cx, cy, r, r, c)


def fill_triangle(p1, p2, p3, c):
    pts = sorted((p1, p2, p3), key=lambda p: p[1])
    (x1, y1), (x2, y2), (x3, y3) = pts

    def edge_x(xa, ya, xb, yb, y):
        if yb == ya:
            return float(xa)
        return xa + (xb - xa) * (y - ya) / (yb - ya)

    for y in range(max(0, y1), min(H, y3 + 1)):
        if y < y2:
            xa = edge_x(x1, y1, x2, y2, y)
        else:
            xa = edge_x(x2, y2, x3, y3, y)
        xb = edge_x(x1, y1, x3, y3, y)
        hline(y, int(min(xa, xb)), int(max(xa, xb)), c)


def line(x0, y0, x1, y1, c, w=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        if w <= 1:
            set_px(x, y, c)
        else:
            fill_circle(x, y, w // 2, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def arc(cx, cy, r, a0, a1, c, w=1):
    steps = max(4, int(abs(a1 - a0) * r / 6))
    px = py = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        x = int(cx + r * math.cos(a))
        y = int(cy + r * math.sin(a))
        if px is not None:
            line(px, py, x, y, c, w)
        px, py = x, y


def radial_disc(cx, cy, r, c, alpha_max):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        for x in range(max(0, cx - r), min(W, cx + r + 1)):
            d = math.hypot(x - cx, y - cy)
            if d < r:
                t = 1.0 - d / r
                blend_px(x, y, c, alpha_max * t * t)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- palette ----------
GINGER = (224, 138, 60)
GINGER_DARK = (185, 106, 36)
GINGER_LIGHT = (246, 217, 168)
PINK = (232, 122, 122)
PINK_SOFT = (242, 160, 160)
BUTTERFLY = (255, 159, 46)
BUTTERFLY_DARK = (120, 70, 20)

# ---------- scene ----------

def draw_background():
    stops = [
        (0.00, (255, 227, 179)),
        (0.45, (255, 196, 122)),
        (0.75, (255, 158, 110)),
        (1.00, (244, 138, 110)),
    ]
    for y in range(H):
        t = y / (H - 1)
        col = stops[-1][1]
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                col = lerp(c0, c1, (t - t0) / (t1 - t0))
                break
        buf[y * W * 3:(y + 1) * W * 3] = bytes(col) * W
    # low sun, upper right, with a soft glow
    radial_disc(770, 225, 170, (255, 246, 205), 0.85)
    fill_circle(770, 225, 78, (255, 250, 220))
    # gentle bokeh for warmth
    radial_disc(180, 180, 55, (255, 200, 140), 0.12)
    radial_disc(880, 430, 40, (255, 210, 150), 0.10)
    radial_disc(120, 520, 70, (255, 190, 130), 0.08)
    radial_disc(930, 620, 50, (255, 205, 145), 0.08)


def blanket_top(x):
    return 712 + 16 * math.sin(x * 0.006) + 7 * math.sin(x * 0.021 + 1.2)


def draw_blanket():
    # soft shadow the blanket casts on the wall just above its edge
    for x in range(W):
        y0 = int(blanket_top(x))
        for y in range(max(0, y0 - 16), y0):
            a = 0.14 * (1.0 - (y0 - y) / 16.0)
            blend_px(x, y, (150, 90, 50), a)
    # body, slightly darker toward the bottom
    for x in range(W):
        y0 = int(blanket_top(x))
        for y in range(y0, H):
            t = (y - y0) / max(1, H - y0)
            col = lerp((250, 238, 214), (228, 200, 160), t)
            set_px(x, y, col)
    # folded top band
    for x in range(W):
        y0 = int(blanket_top(x))
        for y in range(y0, min(H, y0 + 24)):
            blend_px(x, y, (214, 186, 146), 0.35)
    # stitch dashes along the fold
    for x in range(14, W - 14, 26):
        y0 = int(blanket_top(x))
        line(x, y0 + 30, x + 12, y0 + 30, (196, 168, 128), 2)
    # knit V stitches
    row = 0
    for yy in range(752, H - 8, 24):
        off = 11 if row % 2 else 0
        for xx in range(10 + off, W - 10, 22):
            line(xx - 4, yy, xx, yy + 6, (206, 178, 138), 2)
            line(xx, yy + 6, xx + 4, yy, (206, 178, 138), 2)
        row += 1


def yarn_chord(cx, cy, r, angle, offset, c, w=2):
    # a straight wrap line across the ball: a chord at `offset` from the
    # centre, perpendicular to `angle`, with its ends exactly on the circle
    dx = math.cos(angle)
    dy = math.sin(angle)
    px, py = -dy, dx
    half = math.sqrt(max(0.0, r * r - offset * offset))
    x0 = int(cx + dx * offset - px * half)
    y0 = int(cy + dy * offset - py * half)
    x1 = int(cx + dx * offset + px * half)
    y1 = int(cy + dy * offset + py * half)
    line(x0, y0, x1, y1, c, w)


def draw_yarn():
    # a small ball of yarn resting on the blanket, with a loose strand
    line(838, 852, 806, 800, (214, 186, 146), 3)
    line(806, 800, 786, 762, (214, 186, 146), 3)
    fill_circle(852, 884, 32, (206, 178, 138))
    fill_circle(852, 884, 28, (240, 220, 190))
    yarn_chord(852, 884, 26, 0.5, -8, (206, 178, 138), 2)
    yarn_chord(852, 884, 26, 1.2, 6, (206, 178, 138), 2)
    yarn_chord(852, 884, 26, 2.4, 0, (206, 178, 138), 2)


def eye(cx, cy):
    fill_ellipse(cx, cy, 58, 64, (255, 252, 246))      # sclera
    fill_circle(cx, cy, 45, (146, 96, 20))             # iris rim
    fill_circle(cx, cy, 37, (205, 146, 52))            # iris
    fill_circle(cx, cy, 25, (26, 18, 12))              # pupil
    fill_circle(cx - 15, cy - 17, 12, (255, 255, 255))  # catchlight
    fill_circle(cx + 13, cy + 15, 5, (255, 255, 255))   # second sparkle
    arc(cx, cy + 2, 62, math.pi * 1.08, math.pi * 1.92, GINGER_DARK, 4)


def paw(cx, cy):
    fill_ellipse(cx, cy, 70, 48, GINGER_DARK)
    fill_ellipse(cx, cy, 64, 42, GINGER)
    fill_ellipse(cx, cy - 8, 42, 24, GINGER_LIGHT)
    line(cx - 18, cy - 30, cx - 18, cy + 6, GINGER_DARK, 2)
    line(cx + 18, cy - 30, cx + 18, cy + 6, GINGER_DARK, 2)


def draw_kitten():
    # ears (drawn first so the head covers their bases)
    fill_triangle((350, 425), (290, 612), (470, 596), GINGER_DARK)
    fill_triangle((674, 425), (554, 596), (734, 612), GINGER_DARK)
    fill_triangle((356, 438), (304, 606), (456, 592), GINGER)
    fill_triangle((668, 438), (568, 592), (720, 606), GINGER)
    fill_triangle((360, 470), (332, 582), (434, 576), PINK_SOFT)
    fill_triangle((664, 470), (590, 576), (692, 582), PINK_SOFT)
    # head with a soft darker outline
    fill_ellipse(512, 650, 251, 211, GINGER_DARK)
    fill_ellipse(512, 650, 245, 205, GINGER)
    # forehead stripes
    line(470, 498, 488, 542, GINGER_DARK, 8)
    line(512, 490, 512, 540, GINGER_DARK, 8)
    line(554, 498, 536, 542, GINGER_DARK, 8)
    # light muzzle patch
    fill_ellipse(512, 735, 150, 95, GINGER_LIGHT)
    # cheek blush
    radial_disc(392, 706, 48, PINK, 0.22)
    radial_disc(632, 706, 48, PINK, 0.22)
    # big round eyes
    eye(415, 610)
    eye(609, 610)
    # nose
    fill_triangle((490, 672), (534, 672), (512, 696), PINK)
    fill_circle(490, 674, 7, PINK)
    fill_circle(534, 674, 7, PINK)
    fill_circle(512, 694, 7, PINK)
    # philtrum and little "w" mouth
    line(512, 696, 512, 714, (150, 80, 60), 2)
    line(512, 714, 500, 726, (150, 80, 60), 2)
    line(500, 726, 488, 722, (150, 80, 60), 2)
    line(512, 714, 524, 726, (150, 80, 60), 2)
    line(524, 726, 536, 722, (150, 80, 60), 2)
    # whiskers
    whisker = (255, 244, 226)
    line(452, 694, 330, 668, whisker, 2)
    line(450, 702, 322, 700, whisker, 2)
    line(452, 710, 332, 734, whisker, 2)
    line(572, 694, 694, 668, whisker, 2)
    line(574, 702, 702, 700, whisker, 2)
    line(572, 710, 692, 734, whisker, 2)
    # paws gripping the blanket edge
    paw(398, 798)
    paw(626, 798)


def draw_butterfly(cx, cy):
    fill_ellipse(cx - 24, cy - 8, 28, 20, BUTTERFLY_DARK)
    fill_ellipse(cx + 24, cy - 8, 28, 20, BUTTERFLY_DARK)
    fill_ellipse(cx - 18, cy + 14, 18, 13, BUTTERFLY_DARK)
    fill_ellipse(cx + 18, cy + 14, 18, 13, BUTTERFLY_DARK)
    fill_ellipse(cx - 24, cy - 8, 23, 16, BUTTERFLY)
    fill_ellipse(cx + 24, cy - 8, 23, 16, BUTTERFLY)
    fill_ellipse(cx - 18, cy + 14, 14, 10, (255, 183, 77))
    fill_ellipse(cx + 18, cy + 14, 14, 10, (255, 183, 77))
    fill_circle(cx - 26, cy - 10, 4, (255, 246, 220))
    fill_circle(cx + 26, cy - 10, 4, (255, 246, 220))
    fill_circle(cx - 30, cy - 2, 3, (255, 246, 220))
    fill_circle(cx + 30, cy - 2, 3, (255, 246, 220))
    fill_ellipse(cx, cy, 5, 14, (60, 38, 20))
    line(cx - 2, cy - 12, cx - 10, cy - 26, (60, 38, 20), 2)
    line(cx + 2, cy - 12, cx + 10, cy - 26, (60, 38, 20), 2)
    fill_circle(cx - 10, cy - 26, 2, (60, 38, 20))
    fill_circle(cx + 10, cy - 26, 2, (60, 38, 20))


def draw_vignette():
    for cx, cy in ((0, 0), (W, 0), (0, H), (W, H)):
        radial_disc(cx, cy, 300, (120, 60, 30), 0.10)


# ---------- PNG encoder (hand-written, deterministic) ----------

def png_chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw_plain = bytearray()
    raw_up = bytearray()
    for y in range(H):
        row = bytes(buf[y * W * 3:(y + 1) * W * 3])
        raw_plain += b"\x00" + row
        if y == 0:
            raw_up += b"\x00" + row
        else:
            prev = buf[(y - 1) * W * 3:y * W * 3]
            raw_up += b"\x02" + bytes((b - p) & 0xFF for b, p in zip(row, prev))
    comp_plain = zlib.compress(bytes(raw_plain), 9)
    comp_up = zlib.compress(bytes(raw_up), 9)
    data = comp_plain if len(comp_plain) <= len(comp_up) else comp_up
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png += png_chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += png_chunk(b"IDAT", data)
    png += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    draw_background()
    draw_blanket()
    draw_yarn()
    draw_kitten()
    draw_butterfly(775, 655)
    draw_vignette()
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
