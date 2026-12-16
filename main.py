"""He Is The Fridge: a snowman's first beach job, rendered with the
standard library only. Writes /output/entry.png (1024x1024)."""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            if a >= 1:
                put(x, y, c)
            else:
                blend(x, y, c, a)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                if a >= 1:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def line(x0, y0, x1, y1, wdt, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt, c)


def arc(cx, cy, r, a0, a1, wdt, c):
    steps = 90
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(t), cy + r * math.sin(t), wdt, c)


# ---- sky, sun, sea, sand -------------------------------------------------
for y in range(H):
    if y < 560:
        t = y / 560
        c = (int(64 + 120 * t), int(170 + 60 * t), int(235 - 20 * t))
    elif y < 700:
        t = (y - 560) / 140
        c = (int(20 + 30 * t), int(150 + 40 * t), int(200 - 10 * t))
    else:
        t = (y - 700) / 324
        c = (int(248 - 18 * t), int(214 - 30 * t), int(140 - 34 * t))
    rect(0, y, W, y + 1, c)

# blazing sun with rays, top right
for k in range(12):
    ang = k * math.pi / 6
    line(858 + 118 * math.cos(ang), 150 + 118 * math.sin(ang),
         858 + 168 * math.cos(ang), 150 + 168 * math.sin(ang), 9,
         (255, 196, 40))
circle(858, 150, 108, (255, 214, 64))
circle(858, 150, 88, (255, 232, 120))
# sun face: smug grin aimed at the snowman
circle(828, 138, 9, (120, 70, 10))
circle(884, 138, 9, (120, 70, 10))
arc(856, 156, 34, 0.25, math.pi - 0.25, 7, (120, 70, 10))

# clouds
for cx, cy, s in [(170, 120, 1.0), (470, 80, 0.7), (660, 210, 0.55)]:
    for dx, dy, r in [(-70, 8, 42), (0, -14, 56), (72, 6, 44), (0, 16, 50)]:
        ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.62 * s,
                (255, 255, 255), 0.92)

# sea sparkle + foam line
for i in range(46):
    x = (i * 173) % 1000 + 12
    y = 578 + (i * 37) % 108
    line(x, y, x + 34, y, 3, (210, 245, 255))
rect(0, 694, W, 706, (255, 250, 235))

# beach umbrella, left background
line(150, 700, 196, 452, 7, (140, 90, 50))
for k in range(6):
    a0 = math.pi + k * math.pi / 6
    a1 = math.pi + (k + 1) * math.pi / 6
    pts = [(196, 452)]
    for s in range(9):
        t = a0 + (a1 - a0) * s / 8
        pts.append((196 + 190 * math.cos(t), 452 + 120 * math.sin(t)))
    poly(pts, (240, 70, 80) if k % 2 == 0 else (255, 246, 230))

# ---- melt puddle under the snowman ---------------------------------------
ellipse(470, 936, 300, 52, (120, 205, 240))
ellipse(470, 928, 252, 40, (170, 226, 250))
ellipse(392, 922, 90, 16, (225, 246, 255))

# ---- the snowman: he is the fridge ---------------------------------------
# body: big belly ball + head, shaded on the sun side
ellipse(470, 712, 218, 226, (238, 246, 252))
ellipse(470, 712, 218, 226, (255, 255, 255))
# keep a soft blue shadow crescent on the left
for y in range(500, 930):
    t = (y - 712) / 226
    if abs(t) < 1:
        dx = 218 * math.sqrt(1 - t * t)
        for x in range(int(470 - dx), int(470 - dx + 34)):
            blend(x, y, (168, 205, 235), 0.55)
circle(470, 392, 142, (255, 255, 255))
for y in range(260, 530):
    t = (y - 392) / 142
    if abs(t) < 1:
        dx = 142 * math.sqrt(1 - t * t)
        for x in range(int(470 - dx), int(470 - dx + 24)):
            blend(x, y, (168, 205, 235), 0.5)
# warm rim light on the right edges
arc(470, 712, 214, -0.9, 0.9, 7, (255, 226, 160))
arc(470, 392, 139, -0.9, 0.9, 6, (255, 226, 160))

# fridge cavity cut into the belly: dark interior, shelves, cold cans
rect(382, 588, 560, 824, (52, 84, 110))
rect(394, 600, 548, 812, (196, 232, 248))
rect(394, 600, 548, 812, (225, 244, 252))
can_cols = [(235, 60, 70), (40, 160, 90), (245, 150, 30),
            (60, 110, 235), (160, 70, 200), (235, 60, 70)]
for row, top in enumerate((618, 706)):
    for col in range(3):
        x = 412 + col * 48
        c = can_cols[row * 3 + col]
        rect(x, top, x + 36, top + 62, c)
        rect(x, top, x + 36, top + 10, (225, 232, 238))
        rect(x + 6, top + 18, x + 13, top + 54, (255, 255, 255))
    rect(398, top + 66, 544, top + 74, (140, 180, 205))
# cold mist spilling out of the open fridge
for cx, cy, r in [(420, 856, 46), (492, 872, 58), (556, 850, 40)]:
    ellipse(cx, cy, r, r * 0.42, (255, 255, 255), 0.75)

# open fridge door swung to his left, with a handle and a snowflake seal
poly([(382, 588), (268, 636), (268, 848), (382, 824)], (250, 252, 255))
poly([(382, 588), (268, 636), (268, 848), (382, 824)], (190, 220, 240))
poly([(368, 606), (288, 646), (288, 830), (368, 810)], (255, 255, 255))
line(300, 690, 300, 790, 8, (120, 150, 175))
# snowflake on the door
fx, fy = 330, 716
for k in range(6):
    ang = k * math.pi / 3
    line(fx, fy, fx + 34 * math.cos(ang), fy + 34 * math.sin(ang), 5,
         (90, 170, 225))

# paper soda-jerk hat + bowtie + name badge: first day on the job
poly([(392, 292), (548, 292), (522, 196), (418, 196)], (255, 255, 255))
rect(384, 282, 556, 306, (235, 70, 80))
for x in range(428, 530, 26):
    rect(x, 206, x + 12, 282, (255, 120, 130))
poly([(470, 540), (412, 512), (412, 568)], (235, 60, 80))
poly([(470, 540), (528, 512), (528, 568)], (235, 60, 80))
circle(470, 540, 15, (190, 35, 60))
rect(586, 560, 648, 606, (255, 214, 64))
circle(617, 583, 13, (235, 120, 40))

# face: proud, pretending he is not melting
circle(424, 372, 13, (30, 34, 44))
circle(516, 372, 13, (30, 34, 44))
circle(428, 367, 4, (255, 255, 255))
circle(520, 367, 4, (255, 255, 255))
arc(424, 348, 26, math.pi * 1.12, math.pi * 1.72, 6, (30, 34, 44))
arc(516, 348, 26, math.pi * 1.28, math.pi * 1.88, 6, (30, 34, 44))
# drooping carrot nose
poly([(466, 398), (586, 430), (462, 428)], (245, 125, 30))
line(500, 408, 508, 424, 3, (200, 90, 20))
line(536, 418, 542, 430, 3, (200, 90, 20))
# brave grin
arc(466, 440, 52, 0.3, math.pi - 0.55, 8, (30, 34, 44))
for dx in (-38, -14, 12, 34):
    circle(466 + dx, 486 - abs(dx) // 3, 6, (30, 34, 44))
ellipse(382, 442, 30, 18, (255, 150, 150), 0.8)
ellipse(556, 446, 28, 17, (255, 150, 150), 0.8)
# sweat drops flying off
for cx, cy in [(612, 330), (648, 392), (330, 318)]:
    poly([(cx, cy - 26), (cx - 13, cy + 12), (cx + 13, cy + 12)],
         (90, 190, 245))
    circle(cx, cy + 12, 13, (90, 190, 245))

# stick arms: left holds the fridge door open, right thumbs-up
line(292, 676, 206, 742, 11, (120, 76, 40))
line(206, 742, 158, 716, 8, (120, 76, 40))
line(206, 742, 166, 786, 8, (120, 76, 40))
line(640, 628, 770, 512, 11, (120, 76, 40))
line(770, 512, 826, 452, 8, (120, 76, 40))
line(770, 512, 838, 516, 8, (120, 76, 40))
line(770, 512, 792, 438, 8, (120, 76, 40))

# ---- crab customer with a gold coin, reaching for a cold can -------------
ellipse(838, 892, 92, 56, (240, 92, 60))
ellipse(838, 876, 76, 44, (252, 122, 78))
for dx in (-64, -34, 34, 64):
    line(838 + dx, 922, 838 + dx * 1.5, 962, 9, (220, 74, 48))
# eye stalks, delighted
line(806, 848, 792, 792, 8, (220, 74, 48))
line(868, 848, 884, 792, 8, (220, 74, 48))
circle(790, 782, 20, (255, 255, 255))
circle(886, 782, 20, (255, 255, 255))
circle(784, 778, 9, (30, 34, 44))
circle(880, 778, 9, (30, 34, 44))
arc(838, 888, 30, 0.3, math.pi - 0.3, 7, (120, 36, 22))
ellipse(782, 902, 18, 11, (255, 160, 140), 0.9)
ellipse(894, 902, 18, 11, (255, 160, 140), 0.9)
# big claw holding the coin up to pay
line(762, 868, 700, 796, 13, (220, 74, 48))
circle(688, 780, 40, (240, 92, 60))
poly([(688, 780), (716, 724), (742, 786)], (240, 92, 60))
circle(724, 700, 40, (255, 205, 55))
circle(724, 700, 29, (255, 224, 110))
circle(724, 700, 12, (255, 205, 55))
# other claw already holding a frosty can from the fridge
line(914, 868, 962, 792, 13, (220, 74, 48))
circle(968, 778, 34, (240, 92, 60))
rect(940, 700, 982, 772, (40, 160, 90))
rect(940, 700, 982, 712, (225, 232, 238))
rect(948, 720, 956, 760, (255, 255, 255))
for cx, cy in [(932, 688), (990, 676)]:
    poly([(cx, cy - 18), (cx - 9, cy + 8), (cx + 9, cy + 8)],
         (90, 190, 245))
    circle(cx, cy + 8, 9, (90, 190, 245))

# scattered shells and a starfish on the sand
for cx, cy, c in [(120, 952, (255, 190, 200)), (240, 984, (255, 230, 200)),
                  (700, 978, (255, 190, 200))]:
    ellipse(cx, cy, 26, 15, c)
    arc(cx, cy + 4, 18, math.pi, 2 * math.pi, 3, (220, 150, 150))
sx, sy = 148, 862
for k in range(5):
    ang = -math.pi / 2 + k * 2 * math.pi / 5
    line(sx, sy, sx + 44 * math.cos(ang), sy + 44 * math.sin(ang), 13,
         (250, 160, 70))
circle(sx, sy, 16, (250, 175, 90))


def write_png(path):
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))

    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(raw, 9)) +
           chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


if __name__ == '__main__':
    out = os.environ.get('ENTRY_OUT', '/output/entry.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print('wrote', out, write_png(out), 'bytes')
