#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A haloed orange cat sits in perfect, prayerful innocence while a trail of
bright-blue pawprints leads from a tipped paint bucket straight to its
paint-covered front paws.  Pure standard library: a tiny scanline
rasteriser drawn at 2x and box-downsampled, plus a hand-rolled PNG writer,
so the entry needs no assets, no network and no third-party packages.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024 * S           # canvas, downsampled to 1024x1024 at the end
PIX = bytearray(W * H * 3)


def put_span(y, x0, x1, rgb):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    row = (y * W + x0) * 3
    PIX[row:row + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    for yy in range(int(y * S), int((y + h) * S)):
        put_span(yy, x * S, (x + w) * S - 1, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        put_span(yy, cx - dx, cx + dx, rgb)


def polygon(points, rgb):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            put_span(yy, nodes[i], nodes[i + 1], rgb)


def thick_line(x1, y1, x2, y2, width, rgb):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S / 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, rgb)


def arc(cx, cy, rx, ry, a0, a1, width, rgb):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, rgb)
        prev = p


# Palette: warm room, orange cat, one loud blue for the evidence.
WALL = (252, 240, 214)
FLOOR = (232, 196, 152)
FLOOR_LINE = (214, 172, 122)
RUG = (196, 84, 72)
RUG_EDGE = (168, 62, 54)
ORANGE = (244, 141, 52)
ORANGE_DARK = (214, 106, 32)
CREAM = (255, 238, 210)
PINK = (248, 150, 150)
INK = (58, 40, 34)
BLUE = (28, 96, 220)
BLUE_DARK = (18, 66, 168)
BLUE_LIGHT = (96, 158, 245)
GOLD = (250, 196, 44)
GREY = (150, 158, 168)
GREY_DARK = (104, 112, 124)


def room():
    rect(0, 0, 1024, 700, WALL)
    rect(0, 700, 1024, 324, FLOOR)
    for i in range(6):
        rect(0, 742 + i * 52, 1024, 5, FLOOR_LINE)
    # A round rug the suspect has chosen for its alibi.
    ellipse(392, 872, 330, 104, RUG_EDGE)
    ellipse(392, 864, 316, 96, RUG)
    ellipse(392, 864, 238, 66, (206, 100, 84))
    # One calm window, far from the scene of the crime.
    rect(742, 92, 196, 238, (255, 255, 255))
    rect(756, 106, 168, 210, (186, 224, 240))
    ellipse(878, 156, 30, 30, GOLD)
    rect(832, 106, 10, 210, (255, 255, 255))
    rect(756, 202, 168, 10, (255, 255, 255))


def tail():
    # Neatly curled around the body, striped, utterly blameless.
    arc(392, 796, 238, 96, 18, 178, 58, ORANGE)
    arc(392, 796, 238, 96, 18, 178, 58, ORANGE)
    for a in (38, 66, 94, 122, 150):
        r = math.radians(a)
        x = 392 + 238 * math.cos(r)
        y = 796 + 96 * math.sin(r)
        thick_line(x - 8, y - 24, x + 8, y + 24, 15, ORANGE_DARK)
    ellipse(622, 842, 34, 28, ORANGE_DARK)


def cat():
    tail()
    # Body and cream belly.
    ellipse(392, 700, 196, 218, ORANGE)
    ellipse(392, 742, 118, 158, CREAM)
    # Head, ears, inner ears.
    polygon([(252, 392), (272, 238), (392, 330)], ORANGE)
    polygon([(532, 392), (512, 238), (392, 330)], ORANGE)
    polygon([(282, 366), (292, 282), (356, 336)], PINK)
    polygon([(502, 366), (492, 282), (428, 336)], PINK)
    ellipse(392, 442, 188, 164, ORANGE)
    ellipse(392, 500, 118, 96, CREAM)
    # Forehead stripes.
    for dx in (-56, 0, 56):
        thick_line(392 + dx, 300, 392 + dx, 348, 16, ORANGE_DARK)
    # Serene closed eyes: the face of a cat who was asleep all afternoon.
    arc(318, 438, 42, 30, 18, 162, 11, INK)
    arc(466, 438, 42, 30, 18, 162, 11, INK)
    # Tiny nose and a small, satisfied, not-at-all-guilty smile.
    polygon([(374, 492), (410, 492), (392, 514)], PINK)
    arc(374, 508, 20, 16, 8, 150, 8, INK)
    arc(410, 508, 20, 16, 30, 172, 8, INK)
    # Whiskers, all present and correct.
    for dy, tilt in ((-16, -14), (2, 0), (20, 14)):
        thick_line(286, 500 + dy, 168, 500 + dy + tilt, 6, INK)
        thick_line(498, 500 + dy, 616, 500 + dy + tilt, 6, INK)
    # Front legs held together like a prayer; the paws are bright blue.
    ellipse(338, 748, 44, 132, ORANGE)
    ellipse(446, 748, 44, 132, ORANGE)
    ellipse(338, 868, 52, 40, BLUE)
    ellipse(446, 868, 52, 40, BLUE)
    for cx in (338, 446):
        for dx in (-26, 0, 26):
            ellipse(cx + dx, 838, 15, 17, BLUE)
    # Side feet stay orange so the blue front paws carry the clue.
    ellipse(224, 878, 62, 34, ORANGE)
    ellipse(560, 878, 62, 34, ORANGE)
    for cx in (224, 560):
        for dx in (-30, 0, 30):
            thick_line(cx + dx, 856, cx + dx, 884, 7, ORANGE_DARK)


def halo():
    # A golden halo, floating just a little too perfectly.
    arc(392, 218, 104, 30, 0, 360, 20, GOLD)
    arc(392, 218, 104, 30, 200, 340, 9, (255, 226, 120))


def pawprint(cx, cy, scale, angle, rgb=BLUE):
    """One print: a pad and four toes, rotated as a walking cat leaves it."""
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        ellipse(cx + (dx * ca - dy * sa) * scale,
                cy + (dx * sa + dy * ca) * scale,
                rx * scale, ry * scale, rgb)

    place(0, 10, 25, 19)
    for dx, dy in ((-27, -12), (-10, -22), (10, -22), (27, -12)):
        place(dx, dy, 10, 13)


def evidence():
    # The tipped bucket, on its side, mouth toward the cat.
    polygon([(788, 690), (962, 640), (992, 800), (820, 852)], GREY)
    polygon([(788, 690), (820, 852), (858, 844), (828, 682)], GREY_DARK)
    ellipse(806, 770, 34, 84, BLUE_DARK)
    ellipse(806, 770, 23, 66, BLUE)
    # Its label, with one blue drip running down it.
    polygon([(856, 678), (940, 656), (958, 772), (876, 800)], CREAM)
    ellipse(908, 720, 27, 27, BLUE)
    thick_line(908, 740, 900, 788, 13, BLUE)
    # The spill: one glossy puddle spreading across the floorboards.
    ellipse(716, 842, 104, 40, BLUE)
    ellipse(788, 880, 88, 32, BLUE)
    ellipse(694, 832, 44, 13, BLUE_LIGHT)
    for x, y, r in ((612, 820, 12), (900, 850, 10), (648, 902, 9)):
        ellipse(x, y, r, r * 0.7, BLUE)


def main():
    room()
    evidence()
    cat()
    halo()
    # The trail walks in the foreground from the puddle to the blue
    # front paws, drawn last so nothing can hide it.  No other cat
    # was ever here.
    trail = [(640, 918, 1.0), (566, 952, 1.0), (492, 920, 0.95),
             (446, 946, 0.9)]
    for i, (x, y, sc) in enumerate(trail):
        pawprint(x, y, sc, -0.45 if i % 2 else 0.3)
    # One last print, pressed proudly onto the cream belly.
    pawprint(392, 682, 0.85, 0.12)
    write_png(downsample())


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        src = (2 * y) * W * 3
        dst = y * 1024 * 3
        for x in range(1024):
            i = src + 2 * x * 3
            j = i + W * 3
            o = dst + x * 3
            out[o] = (PIX[i] + PIX[i + 3] + PIX[j] + PIX[j + 3]) // 4
            out[o + 1] = (PIX[i + 1] + PIX[i + 4] + PIX[j + 1] + PIX[j + 4]) // 4
            out[o + 2] = (PIX[i + 2] + PIX[i + 5] + PIX[j + 2] + PIX[j + 5]) // 4
    return bytes(out)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def write_png(rgb):
    raw = b"".join(b"\x00" + rgb[y * 3072:(y + 1) * 3072]
                   for y in range(1024))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        with open(path, "wb") as fh:
            fh.write(png)
    except OSError:
        os.makedirs("output", exist_ok=True)
        with open(os.path.join("output", "entry.png"), "wb") as fh:
            fh.write(png)


if __name__ == "__main__":
    main()
