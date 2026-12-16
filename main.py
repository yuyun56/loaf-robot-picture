#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Writes /output/entry.png (or ENTRY_OUTPUT): one warm kitchen scene
drawn procedurally with only the Python standard library, so it
runs anywhere python3 does. A tiny earnest robot, apron and face
dusted white with flour, one glowing eye squinting with pride,
hoists a hilariously lopsided sourdough loaf on a wooden board;
the loaf leans like it might slide off, and the robot could not
be prouder.
"""

import math
import os
import struct
import zlib

W = 900
H = 900
PIX = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            PIX[i], PIX[i + 1], PIX[i + 2] = color
        else:
            PIX[i] = int(PIX[i] * (1 - alpha) + color[0] * alpha)
            PIX[i + 1] = int(PIX[i + 1] * (1 - alpha) + color[1] * alpha)
            PIX[i + 2] = int(PIX[i + 2] * (1 - alpha) + color[2] * alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    reach = int(max(rx, ry)) + 2
    cos_r, sin_r = math.cos(rot), math.sin(rot)
    for y in range(int(cy) - reach, int(cy) + reach + 1):
        for x in range(int(cx) - reach, int(cx) + reach + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cos_r + dy * sin_r) / rx
            v = (-dx * sin_r + dy * cos_r) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            qx = max(x0 + r - x, 0, x - (x1 - r))
            qy = max(y0 + r - y, 0, y - (y1 - r))
            if qx * qx + qy * qy <= r * r:
                blend(x, y, color, alpha)


def capsule(x1, y1, x2, y2, width, color, alpha=1.0):
    reach = int(width / 2) + 2
    lo_x, hi_x = int(min(x1, x2)) - reach, int(max(x1, x2)) + reach
    lo_y, hi_y = int(min(y1, y2)) - reach, int(max(y1, y2)) + reach
    vx, vy = x2 - x1, y2 - y1
    length2 = vx * vx + vy * vy or 1.0
    for y in range(lo_y, hi_y + 1):
        for x in range(lo_x, hi_x + 1):
            t = max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / length2))
            dx, dy = x - (x1 + t * vx), y - (y1 + t * vy)
            if dx * dx + dy * dy <= (width / 2) ** 2:
                blend(x, y, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, color, alpha)


def arc(cx, cy, r, start, end, width, color, alpha=1.0):
    steps = 40
    prev = None
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        point = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], point[0], point[1], width, color, alpha)
        prev = point


def speckle(seed, count, box, color, alpha, r_max=5):
    """Deterministic flour dust: tiny soft dots inside a box."""
    state = seed
    x0, y0, x1, y1 = box
    for _ in range(count):
        state = (state * 1103515245 + 12345) % (2 ** 31)
        x = x0 + state % max(1, x1 - x0)
        state = (state * 1103515245 + 12345) % (2 ** 31)
        y = y0 + state % max(1, y1 - y0)
        state = (state * 1103515245 + 12345) % (2 ** 31)
        r = 1 + state % r_max
        ellipse(x, y, r, max(1, r - 1), color, alpha)


def background():
    top, bottom = (252, 231, 199), (243, 199, 155)
    for y in range(H):
        t = y / H
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        row = bytes(color) * W
        PIX[y * W * 3:(y + 1) * W * 3] = row
    # Arched window, left, with morning light.
    rrect(70, 90, 290, 470, 105, (255, 248, 224))
    rrect(88, 108, 272, 452, 92, (190, 224, 232))
    ellipse(180, 215, 52, 52, (255, 214, 110))
    ellipse(180, 215, 78, 78, (255, 226, 150), 0.35)
    capsule(180, 112, 180, 450, 10, (255, 248, 224))
    capsule(92, 285, 268, 285, 10, (255, 248, 224))
    poly([(300, 470), (620, 700), (430, 700), (180, 470)], (255, 240, 200), 0.20)
    # Shelf with jars, right.
    rrect(640, 300, 850, 322, 8, (164, 106, 66))
    for x, jar, lid in ((665, (232, 184, 120), (150, 84, 52)),
                        (735, (214, 150, 96), (120, 70, 44)),
                        (800, (238, 205, 150), (150, 84, 52))):
        rrect(x, 238, x + 44, 300, 12, jar)
        rrect(x + 4, 224, x + 40, 242, 7, lid)
    # Hanging lamp.
    capsule(450, 0, 450, 58, 7, (120, 80, 58))
    poly([(405, 105), (495, 105), (468, 58), (432, 58)], (196, 92, 66))
    ellipse(450, 112, 26, 15, (255, 220, 140))
    ellipse(450, 130, 120, 60, (255, 226, 160), 0.18)
    # Wooden floor and rug.
    for y in range(690, H):
        t = (y - 690) / 210
        color = (int(196 - 34 * t), int(138 - 26 * t), int(92 - 18 * t))
        PIX[y * W * 3:(y + 1) * W * 3] = bytes(color) * W
    for x in range(0, W, 150):
        capsule(x, 692, x - 60, 900, 5, (150, 98, 62), 0.55)
    ellipse(450, 815, 320, 62, (205, 110, 88))
    ellipse(450, 815, 272, 48, (226, 140, 108))
    ellipse(450, 815, 215, 35, (238, 175, 132))


def props():
    # Tipped flour bag, left, with a spill.
    poly([(118, 700), (205, 668), (248, 760), (160, 792)], (238, 222, 192))
    poly([(205, 668), (248, 760), (228, 748), (190, 682)], (219, 198, 164))
    ellipse(262, 778, 88, 24, (255, 252, 246))
    ellipse(300, 762, 46, 16, (255, 252, 246), 0.9)
    capsule(150, 712, 205, 700, 9, (196, 92, 66))
    capsule(158, 736, 214, 724, 9, (196, 92, 66), 0.7)
    # Mixing bowl and rolling pin, right.
    ellipse(742, 782, 92, 30, (120, 160, 168))
    poly([(652, 770), (832, 770), (792, 832), (692, 832)], (140, 182, 190))
    ellipse(742, 770, 90, 24, (255, 248, 232))
    capsule(668, 852, 822, 826, 34, (222, 178, 124))
    capsule(640, 858, 676, 850, 17, (164, 106, 66))
    capsule(812, 828, 850, 820, 17, (164, 106, 66))


def robot():
    teal, dark, cream = (96, 168, 164), (52, 96, 100), (255, 244, 224)
    # Shadow, feet, legs.
    ellipse(450, 842, 215, 34, (120, 70, 44), 0.35)
    rrect(352, 792, 432, 838, 20, dark)
    rrect(468, 792, 548, 838, 20, dark)
    capsule(392, 742, 392, 800, 42, teal)
    capsule(508, 742, 508, 800, 42, teal)
    # Arms raised to the board (drawn before the body).
    capsule(338, 590, 238, 356, 52, teal)
    capsule(562, 590, 662, 330, 52, teal)
    capsule(338, 590, 238, 356, 20, (126, 196, 190))
    capsule(562, 590, 662, 330, 20, (126, 196, 190))
    ellipse(338, 592, 40, 40, dark)
    ellipse(562, 592, 40, 40, dark)
    # Body.
    rrect(322, 540, 578, 782, 72, teal)
    rrect(322, 540, 578, 782, 72, (255, 255, 255), 0.0)
    ellipse(392, 596, 66, 92, (150, 212, 204), 0.55, rot=0.25)
    # Apron, flour-dusted, with pocket and strap.
    poly([(372, 548), (528, 548), (560, 764), (340, 764)], cream)
    capsule(372, 548, 450, 500, 15, cream)
    capsule(528, 548, 450, 500, 15, cream)
    rrect(402, 668, 498, 738, 16, (244, 226, 196))
    capsule(402, 668, 498, 668, 8, (222, 198, 164))
    ellipse(450, 618, 30, 30, (232, 120, 96))
    ellipse(450, 618, 19, 19, (244, 156, 120))
    # Neck and head.
    rrect(420, 500, 480, 552, 14, dark)
    rrect(310, 330, 590, 528, 88, (140, 202, 196))
    ellipse(392, 392, 72, 58, (190, 230, 222), 0.65, rot=0.35)
    # Ear caps and antenna.
    ellipse(306, 438, 26, 42, dark)
    ellipse(594, 438, 26, 42, dark)
    capsule(450, 332, 450, 282, 11, dark)
    ellipse(450, 268, 21, 21, (244, 156, 84))
    ellipse(443, 261, 7, 7, (255, 230, 190))
    # One big glowing eye, squinting with pride: a round amber eye
    # with the upper lid lowered over its top third, so it reads as
    # a happy squint rather than a grin.
    ellipse(450, 422, 62, 62, (38, 58, 66))
    ellipse(450, 422, 51, 51, (255, 196, 84))
    ellipse(450, 422, 51, 51, (255, 220, 130), 0.35)
    ellipse(450, 430, 21, 27, (74, 44, 30))
    ellipse(440, 410, 11, 11, (255, 252, 240))
    ellipse(463, 444, 6, 6, (255, 244, 210), 0.9)
    ellipse(450, 364, 66, 27, (140, 202, 196))
    arc(450, 332, 76, 0.85, math.pi - 0.85, 9, dark)
    # Proud brow tilted over the eye, blush, and a small smile
    # well below the eye so the face reads clearly.
    capsule(402, 362, 440, 348, 11, dark)
    capsule(460, 348, 498, 362, 11, dark)
    ellipse(356, 482, 30, 17, (244, 150, 128), 0.75)
    ellipse(544, 482, 30, 17, (244, 150, 128), 0.75)
    arc(450, 470, 36, 0.4, math.pi - 0.4, 10, (74, 44, 30))
    # Flour smears on the face.
    ellipse(352, 382, 42, 20, (255, 252, 246), 0.85, rot=-0.5)
    ellipse(548, 470, 36, 17, (255, 252, 246), 0.8, rot=0.4)
    ellipse(512, 356, 30, 14, (255, 252, 246), 0.75, rot=0.3)


def loaf_and_board():
    # Board, tilted; the loaf leans further than the board does.
    capsule(196, 352, 700, 300, 34, (196, 140, 88))
    capsule(196, 344, 700, 292, 13, (226, 178, 124))
    ellipse(196, 352, 20, 20, (164, 106, 66))
    ellipse(700, 300, 20, 20, (164, 106, 66))
    # Lopsided loaf: one big sagging mass, heavier on the left.
    lean = -0.16
    ellipse(452, 252, 228, 104, (196, 122, 62), rot=lean)
    ellipse(452, 238, 218, 96, (222, 152, 82), rot=lean)
    ellipse(318, 272, 104, 72, (230, 166, 96), rot=-0.35)
    ellipse(612, 226, 86, 54, (214, 140, 74), rot=-0.05)
    ellipse(452, 196, 168, 58, (240, 188, 116), 0.9, rot=lean)
    # A sagging drip over the board's left edge.
    ellipse(252, 318, 40, 52, (222, 152, 82))
    ellipse(252, 356, 26, 30, (214, 140, 74))
    # Scoring slashes.
    for x, y in ((356, 206), (452, 186), (548, 176)):
        capsule(x - 34, y + 16, x + 38, y - 14, 15, (252, 228, 186))
        capsule(x - 34, y + 16, x + 38, y - 14, 6, (255, 244, 214))
    # Flour dusting on the crust.
    ellipse(420, 168, 96, 26, (255, 252, 246), 0.55, rot=lean)
    ellipse(566, 188, 58, 18, (255, 252, 246), 0.45, rot=lean)
    # Hands gripping the board ends.
    ellipse(232, 350, 34, 34, (52, 96, 100))
    ellipse(666, 326, 34, 34, (52, 96, 100))
    for dx in (-18, 0, 18):
        capsule(232 + dx, 330, 232 + dx, 352, 13, (96, 168, 164))
        capsule(666 + dx, 306, 666 + dx, 328, 13, (96, 168, 164))


def finishing():
    white = (255, 252, 246)
    # Flour dust over apron, head, arms and floor.
    speckle(12345, 260, (345, 555, 555, 760), white, 0.85, 6)
    speckle(67890, 130, (325, 340, 575, 520), white, 0.8, 5)
    speckle(24680, 90, (210, 330, 340, 600), white, 0.7, 5)
    speckle(13579, 90, (560, 300, 690, 600), white, 0.7, 5)
    speckle(97531, 160, (120, 700, 800, 860), white, 0.55, 6)
    # Little flour puffs still hanging in the air.
    for x, y, r in ((262, 430, 30), (640, 420, 26), (300, 250, 22),
                    (618, 210, 20), (450, 120, 18)):
        ellipse(x, y, r, int(r * 0.62), white, 0.5)
        ellipse(x + r // 2, y + 6, int(r * 0.7), int(r * 0.45), white, 0.4)
    # Proud sparkles around the loaf.
    for x, y, r in ((196, 196, 20), (706, 176, 24), (640, 96, 16),
                    (250, 104, 15)):
        capsule(x - r, y, x + r, y, 7, (255, 205, 92))
        capsule(x, y - r, x, y + r, 7, (255, 205, 92))
        ellipse(x, y, 7, 7, (255, 240, 200))


def render():
    background()
    props()
    robot()
    loaf_and_board()
    finishing()
    raw = b"".join(b"\x00" + bytes(PIX[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    if not png.startswith(b"\x89PNG") or len(png) < 1000:
        raise ValueError("rendered PNG looks invalid")
    return png


def main():
    png = render()
    out_path = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(png)
    print(f"Wrote {W}x{H} PNG, {len(png)} bytes, to {out_path}")


if __name__ == "__main__":
    main()
