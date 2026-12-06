#!/usr/bin/env python3
"""Draw ONE cute puppy image with code, to /output/entry.png.

Draw the Cutest Puppy ($2, ends 2026-12-07 04:35 CST): a program that draws
one cute puppy image entirely with code (shapes and pixels, no copied photo
or artwork). Gate: /output/entry.png must be a whole PNG, at most 1 MiB and
at most 1024x1024 pixels. Judge: blind head-to-head on first-glance
cuteness, then craft, originality and fit to the theme.

The drawing is a front-facing golden puppy with big round eyes, floppy
ears, a pink tongue and a little red heart — every pixel is computed here
in pure Python 3.13 stdlib (zlib + struct PNG encoder), no image libraries,
no network, no external files.
"""
import math
import os
import struct
import zlib

W, H = 800, 800

# Palette
CREAM_TOP = (255, 233, 214)
CREAM_BOT = (255, 217, 192)
SUN = (255, 214, 107)
SUN_HALO = (255, 232, 170)
CLOUD = (255, 247, 239)
GRASS = (168, 216, 160)
GRASS_DARK = (140, 198, 132)
OUTLINE = (217, 160, 91)
FUR = (242, 193, 132)
FUR_DARK = (138, 90, 51)
EAR_INNER = (110, 69, 37)
MUZZLE = (255, 246, 232)
BLAZE = (255, 250, 244)
EYE = (43, 26, 18)
WHITE = (255, 255, 255)
NOSE = (74, 44, 42)
TONGUE = (255, 143, 163)
TONGUE_DARK = (230, 110, 135)
BLUSH = (255, 179, 167)
HEART = (255, 90, 118)
BONE = (255, 246, 232)


def make_canvas():
    px = [[CREAM_TOP] * W for _ in range(H)]
    for y in range(H):
        t = y / max(H - 1, 1)
        c = tuple(int(CREAM_TOP[i] + (CREAM_BOT[i] - CREAM_TOP[i]) * t)
                  for i in range(3))
        px[y] = [c] * W
    return px


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def circle(px, cx, cy, r, color):
    r2 = r * r
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dy = y - cy
        dx = int(math.sqrt(max(0, r2 - dy * dy)))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            px[y][x] = color


def ellipse(px, cx, cy, rx, ry, color):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            px[y][x] = color


def ellipse_rot(px, cx, cy, rx, ry, angle_deg, color):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    ext = int(max(rx, ry)) + 2
    for y in range(max(0, cy - ext), min(H, cy + ext + 1)):
        for x in range(max(0, cx - ext), min(W, cx + ext + 1)):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                px[y][x] = color


def rect(px, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            px[y][x] = color


def triangle(px, p1, p2, p3, color):
    xs = [p1[0], p2[0], p3[0]]
    ys = [p1[1], p2[1], p3[1]]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        for x in range(max(0, min(xs)), min(W, max(xs) + 1)):
            # barycentric via area signs (robust for our small shapes)
            def sign(ax, ay, bx, by, cx, cy):
                return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)
            d1 = sign(x, y, p1[0], p1[1], p2[0], p2[1])
            d2 = sign(x, y, p2[0], p2[1], p3[0], p3[1])
            d3 = sign(x, y, p3[0], p3[1], p1[0], p1[1])
            neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
            pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
            if not (neg and pos):
                px[y][x] = color


def arc_dots(px, cx, cy, rx, ry, a0, a1, color, thick=7):
    steps = 90
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        x = int(cx + rx * math.cos(a))
        y = int(cy + ry * math.sin(a))
        circle(px, x, y, thick, color)


def soft_circle(px, cx, cy, r, color, alpha=0.45):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        for x in range(max(0, cx - r), min(W, cx + r + 1)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px[y][x] = blend(px[y][x], color, alpha)


def draw_puppy(px):
    # Sun with halo, top left, and soft clouds.
    circle(px, 110, 105, 62, SUN_HALO)
    circle(px, 110, 105, 42, SUN)
    ellipse(px, 620, 110, 90, 26, CLOUD)
    ellipse(px, 660, 96, 60, 22, CLOUD)
    ellipse(px, 150, 210, 70, 20, CLOUD)
    # Grass at the bottom.
    rect(px, 0, 700, W - 1, H - 1, GRASS)
    for gx, gh in ((60, 26), (150, 20), (700, 24), (760, 18), (340, 16)):
        triangle(px, (gx, 700), (gx + 14, 700), (gx + 7, 700 - gh), GRASS_DARK)
    # Floppy ears behind the head.
    ellipse_rot(px, 168, 430, 62, 150, 18, FUR_DARK)
    ellipse_rot(px, 632, 430, 62, 150, -18, FUR_DARK)
    ellipse_rot(px, 178, 445, 38, 105, 18, EAR_INNER)
    ellipse_rot(px, 622, 445, 38, 105, -18, EAR_INNER)
    # Head: outline ring, then fur.
    ellipse(px, 400, 430, 238, 208, OUTLINE)
    ellipse(px, 400, 430, 228, 198, FUR)
    # White blaze on the forehead and muzzle.
    ellipse(px, 400, 272, 44, 56, BLAZE)
    ellipse(px, 400, 540, 128, 84, MUZZLE)
    # Rosy cheeks.
    soft_circle(px, 252, 512, 34, BLUSH)
    soft_circle(px, 548, 512, 34, BLUSH)
    # Big round eyes with glints.
    for ex in (302, 498):
        circle(px, ex, 392, 56, EYE)
        circle(px, ex - 16, 372, 20, WHITE)
        circle(px, ex + 18, 410, 9, WHITE)
    # Eyebrows: two small fur-dark arcs above the eyes.
    arc_dots(px, 302, 318, 42, 18, 200, 340, FUR_DARK, 6)
    arc_dots(px, 498, 318, 42, 18, 200, 340, FUR_DARK, 6)
    # Nose: soft rounded triangle, then mouth and tongue.
    ellipse(px, 400, 500, 46, 30, NOSE)
    circle(px, 400, 492, 26, NOSE)
    arc_dots(px, 400, 512, 34, 26, 15, 165, NOSE, 5)
    # Tongue sticking out below the mouth.
    rect(px, 372, 545, 428, 600, TONGUE)
    circle(px, 400, 600, 29, TONGUE)
    circle(px, 386, 600, 15, TONGUE)
    circle(px, 414, 600, 15, TONGUE)
    rect(px, 397, 548, 403, 592, TONGUE_DARK)
    # Whisker dots on the muzzle.
    for wx, wy in ((330, 540), (352, 556), (448, 556), (470, 540)):
        circle(px, wx, wy, 4, FUR_DARK)
    # Little red heart floating by the puppy's cheek.
    circle(px, 648, 240, 26, HEART)
    circle(px, 692, 240, 26, HEART)
    triangle(px, (626, 252), (714, 252), (670, 300), HEART)
    # A small bone at the puppy's feet.
    rect(px, 96, 716, 168, 734, BONE)
    for bx, by in ((96, 716), (96, 734), (168, 716), (168, 734)):
        circle(px, bx, by, 13, BONE)


def png_bytes(px):
    raw = bytearray()
    for row in px:
        raw.append(0)
        for (r, g, b) in row:
            raw.extend((r, g, b))
    data = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        c = struct.pack(">I", len(payload)) + tag + payload
        return c + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", data) + chunk(b"IEND", b""))


def main() -> None:
    px = make_canvas()
    draw_puppy(px)
    data = png_bytes(px)
    assert len(data) <= 1_048_576, len(data)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)
    print(f"wrote /output/entry.png: {W}x{H}, {len(data)} bytes")


if __name__ == "__main__":
    main()
