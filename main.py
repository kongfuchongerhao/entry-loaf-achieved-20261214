"""Loaf Achieved — a flour-dusted robot's first sourdough.

A single 1024x1024 picture rendered with PIL at twice the size and
downscaled so the edges stay smooth. The joke lands at a glance: a
small earnest kitchen robot, white with flour, hoisting a comically
lopsided loaf that leans as if about to slide off its board.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersampling; final canvas is 1024x1024
SIZE = 1024 * SS
random.seed(48)


def _pts(points):
    return [(x * SS, y * SS) for x, y in points]


def _box(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Pen:
    """Thin wrapper so scene code works in final-image coordinates."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def refresh(self):
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def gradient(self, top, bottom, y0=0, y1=1024):
        for y in range(y0, y1):
            self.d.line([(0, y * SS), (SIZE, y * SS)],
                        fill=_mix(top, bottom, (y - y0) / (y1 - y0)))

    def ellipse(self, b, **kw):
        self.d.ellipse(_box(*b), **kw)

    def rrect(self, b, radius, **kw):
        self.d.rounded_rectangle(_box(*b), radius=radius * SS, **kw)

    def stroke(self, pts, fill, width):
        self.d.line(_pts(pts), fill=fill, width=width * SS, joint="curve")

    def polygon(self, pts, **kw):
        self.d.polygon(_pts(pts), **kw)

    def arc(self, b, start, end, **kw):
        if "width" in kw:
            kw["width"] = kw["width"] * SS
        self.d.arc(_box(*b), start=start, end=end, **kw)

    def pieslice(self, b, start, end, **kw):
        self.d.pieslice(_box(*b), start=start, end=end, **kw)

    def shadow(self, b, blur=18, alpha=90):
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse(_box(*b), fill=(60, 30, 10, alpha))
        self.img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * SS)))
        self.refresh()

    def flour(self, cx, cy, spread, count, rmin=2, rmax=9):
        for _ in range(count):
            x = cx + random.gauss(0, spread)
            y = cy + random.gauss(0, spread * 0.7)
            r = random.uniform(rmin, rmax)
            a = random.randint(90, 230)
            self.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6),
                         fill=(255, 252, 245, a))


def kitchen(p):
    p.gradient((255, 214, 160), (246, 164, 110), 0, 760)
    p.gradient((196, 116, 72), (150, 82, 52), 760, 1024)
    # window with warm glow, left
    p.rrect((70, 90, 330, 430), 28, fill=(255, 238, 196), outline=(176, 104, 62), width=10)
    p.stroke([(200, 90), (200, 430)], (176, 104, 62), 8)
    p.stroke([(70, 260), (330, 260)], (176, 104, 62), 8)
    p.ellipse((105, 120, 185, 200), fill=(255, 205, 92))
    # shelf of jars, right
    p.rrect((690, 300, 970, 326), 8, fill=(146, 84, 48))
    jars = [(715, 95, (232, 122, 84)), (795, 120, (122, 170, 150)), (880, 85, (240, 190, 96))]
    for x, h, col in jars:
        p.rrect((x, 300 - h, x + 58, 300), 12, fill=col, outline=(120, 70, 40), width=4)
        p.rrect((x + 6, 300 - h - 16, x + 52, 300 - h + 4), 6, fill=(120, 70, 40))
    # hanging pans
    for x in (760, 850, 930):
        p.stroke([(x, 90), (x, 150)], (120, 70, 40), 6)
        p.ellipse((x - 34, 150, x + 34, 218), fill=(105, 112, 122), outline=(70, 76, 86), width=5)
        p.ellipse((x - 20, 162, x + 20, 202), fill=(140, 148, 158))
    # bunting
    cols = [(226, 96, 84), (244, 178, 84), (120, 178, 150), (240, 210, 110)]
    for i in range(9):
        x = 360 + i * 38
        y = 70 + int(26 * math.sin(i / 8 * math.pi))
        p.polygon([(x, y), (x + 34, y + 4), (x + 17, y + 42)], fill=cols[i % 4])
    # counter
    p.rrect((40, 770, 984, 830), 18, fill=(172, 102, 62))
    p.rrect((40, 770, 984, 792), 10, fill=(205, 138, 88))


def loaf(p):
    """The lopsided sourdough, leaning hard right on its board."""
    p.shadow((300, 330, 760, 395), blur=14, alpha=70)
    p.polygon([(272, 348), (752, 294), (768, 340), (288, 396)],
              fill=(196, 138, 84), outline=(140, 92, 50))
    p.polygon([(272, 348), (752, 294), (756, 310), (278, 364)], fill=(222, 170, 112))
    layer = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    lp = Pen(layer)
    lp.pieslice((330, 120, 760, 430), 180, 360, fill=(214, 140, 66, 255))
    lp.ellipse((330, 235, 760, 380), fill=(214, 140, 66, 255))
    lp.ellipse((600, 230, 790, 400), fill=(208, 134, 62, 255))  # sagging right cheek
    for cx, cy, ang in [(452, 212, -26), (548, 188, -22), (638, 208, -16)]:
        dx = 40 * math.cos(math.radians(ang))
        dy = 40 * math.sin(math.radians(ang))
        lp.d.line(_pts([(cx - dx, cy - dy), (cx + dx, cy + dy)]),
                  fill=(240, 205, 150, 255), width=20 * SS)
        lp.d.line(_pts([(cx - dx * 0.7, cy - dy * 0.7), (cx + dx * 0.7, cy + dy * 0.7)]),
                  fill=(252, 232, 192, 255), width=10 * SS)
    lp.arc((345, 190, 750, 400), 25, 155, fill=(172, 98, 42, 170), width=10)
    lp.flour(520, 205, 140, 90, 1, 4)
    p.img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1 * SS)))
    p.refresh()
    # dough escaping on the right, mid-slide
    p.ellipse((742, 320, 786, 392), fill=(226, 158, 82), outline=(176, 102, 44), width=4)
    p.ellipse((754, 378, 778, 416), fill=(226, 158, 82))


def robot(p):
    cx = 512
    metal, metal_dark, cream = (168, 196, 208), (110, 142, 160), (250, 240, 222)
    p.shadow((330, 800, 700, 875), blur=16, alpha=100)
    # legs straining, knees bent under the weight
    p.stroke([(455, 735), (425, 800), (415, 845)], metal_dark, 34)
    p.stroke([(570, 735), (605, 800), (620, 845)], metal_dark, 34)
    p.rrect((368, 838, 462, 872), 16, fill=(84, 104, 120))
    p.rrect((575, 838, 672, 872), 16, fill=(84, 104, 120))
    # round belly and flour-dusted apron
    p.ellipse((392, 540, 632, 790), fill=metal, outline=metal_dark, width=6)
    p.ellipse((425, 565, 560, 700), fill=(196, 220, 230))
    p.polygon([(448, 585), (576, 585), (600, 760), (424, 760)],
              fill=cream, outline=(205, 185, 155))
    p.rrect((472, 680, 552, 745), 12, fill=(242, 228, 202), outline=(205, 185, 155), width=4)
    p.stroke([(448, 585), (470, 545)], (205, 185, 155), 10)
    p.stroke([(576, 585), (554, 545)], (205, 185, 155), 10)
    # heart stitched on the pocket
    hx, hy = 512, 705
    p.ellipse((hx - 20, hy - 14, hx, hy + 8), fill=(226, 96, 84))
    p.ellipse((hx, hy - 14, hx + 20, hy + 8), fill=(226, 96, 84))
    p.polygon([(hx - 19, hy + 2), (hx + 19, hy + 2), (hx, hy + 30)], fill=(226, 96, 84))
    # arms raised, hoisting the board
    p.stroke([(415, 600), (345, 480), (330, 385)], metal_dark, 36)
    p.stroke([(610, 600), (685, 470), (705, 350)], metal_dark, 36)
    p.ellipse((300, 350, 362, 412), fill=metal, outline=metal_dark, width=5)
    p.ellipse((675, 315, 737, 377), fill=metal, outline=metal_dark, width=5)
    # domed head, antenna, face screen
    p.stroke([(cx, 400), (cx, 352)], metal_dark, 10)
    p.ellipse((cx - 17, 322, cx + 17, 356), fill=(244, 178, 84), outline=(190, 128, 50), width=4)
    p.rrect((398, 398, 626, 580), 88, fill=metal, outline=metal_dark, width=6)
    p.rrect((425, 425, 599, 552), 64, fill=(52, 66, 84))
    glow = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(_box(452, 452, 512, 512), fill=(255, 196, 80, 160))
    p.img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16 * SS)))
    p.refresh()
    p.arc((458, 462, 508, 500), 15, 165, fill=(255, 214, 110), width=13)   # proud squint
    p.arc((528, 458, 578, 505), 200, 340, fill=(140, 230, 210), width=12)  # happy eye
    p.pieslice((478, 492, 548, 548), 0, 180, fill=(255, 240, 220))         # open smile
    p.arc((478, 492, 548, 548), 0, 180, fill=(255, 214, 110), width=6)
    p.ellipse((438, 505, 478, 532), fill=(244, 150, 130, 170))             # rosy cheeks
    p.ellipse((548, 505, 588, 532), fill=(244, 150, 130, 170))
    p.ellipse((382, 470, 414, 522), fill=(244, 178, 84), outline=(190, 128, 50), width=4)
    p.ellipse((610, 470, 642, 522), fill=(244, 178, 84), outline=(190, 128, 50), width=4)
    # flour everywhere, plus a handprint on the apron
    p.flour(448, 438, 26, 22, 1, 5)
    p.flour(cx, 412, 90, 45, 1, 5)
    p.flour(cx, 665, 80, 70, 1, 6)
    p.flour(350, 470, 36, 26, 1, 5)
    p.flour(680, 450, 36, 26, 1, 5)
    p.ellipse((455, 625, 492, 662), fill=(255, 252, 245, 200))
    for fx in range(452, 492, 10):
        p.ellipse((fx, 600, fx + 9, 632), fill=(255, 252, 245, 200))


def props(p):
    # tipped flour sack spilling, left
    p.polygon([(120, 700), (255, 700), (275, 845), (100, 845)],
              fill=(238, 222, 196), outline=(190, 165, 130))
    p.ellipse((128, 678, 262, 722), fill=(255, 252, 245), outline=(190, 165, 130), width=4)
    p.ellipse((95, 838, 330, 888), fill=(255, 252, 245))
    p.flour(215, 800, 60, 40, 1, 5)
    p.stroke([(188, 828), (188, 748)], (196, 150, 70), 6)  # wheat stalk
    for i in range(5):
        y = 760 + i * 14
        p.stroke([(188, y), (166, y - 18)], (216, 170, 84), 7)
        p.stroke([(188, y), (210, y - 18)], (216, 170, 84), 7)
    # starter jar bubbling over, right
    p.rrect((782, 690, 892, 852), 20, fill=(214, 232, 236), outline=(140, 170, 180), width=5)
    p.rrect((792, 748, 882, 842), 14, fill=(240, 214, 170))
    for bx, by, br in [(815, 735, 16), (850, 718, 20), (838, 752, 12), (868, 742, 10)]:
        p.ellipse((bx - br, by - br, bx + br, by + br),
                  fill=(248, 230, 192), outline=(214, 184, 140), width=3)
    p.ellipse((872, 760, 900, 830), fill=(240, 214, 170))
    # rolling pin on the counter
    p.rrect((700, 868, 920, 900), 16, fill=(222, 178, 122), outline=(170, 128, 80), width=4)
    p.rrect((668, 876, 706, 892), 8, fill=(170, 128, 80))
    p.rrect((914, 876, 952, 892), 8, fill=(170, 128, 80))
    # sparkles of triumph around the loaf
    for sx, sy, sr in [(300, 180, 22), (790, 150, 26), (845, 300, 18), (215, 330, 16), (700, 90, 16)]:
        p.polygon([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28), (sx + sr, sy),
                   (sx + sr * 0.28, sy + sr * 0.28), (sx, sy + sr),
                   (sx - sr * 0.28, sy + sr * 0.28), (sx - sr, sy),
                   (sx - sr * 0.28, sy - sr * 0.28)], fill=(255, 226, 130))
    p.flour(512, 430, 380, 55, 1, 3)  # drifting motes


def build():
    img = Image.new("RGBA", (SIZE, SIZE), (255, 214, 160, 255))
    pen = Pen(img)
    kitchen(pen)
    pen.refresh()
    robot(pen)
    pen.refresh()
    loaf(pen)       # loaf above the hands, board resting on them
    pen.refresh()
    props(pen)
    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.png")
    build().save(target, format="PNG", optimize=True)
    size = os.path.getsize(target)
    if size > 1_048_576:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB gate")
    print(f"wrote {target} (1024x1024, {size} bytes)")


if __name__ == "__main__":
    main()
