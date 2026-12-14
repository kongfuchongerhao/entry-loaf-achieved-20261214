"""Loaf Achieved: a flour-dusted robot's first sourdough.

One 1024x1024 picture, drawn with PIL at double size and downscaled
for smooth edges. The joke reads at a glance: a tiny earnest kitchen
robot, white with flour, hoisting a hilariously lopsided loaf that
leans like it is about to slide off the board. Warm kitchen, charm
first, comedy second, clarity always.
"""

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; final image is 1024x1024
W = H = 1024 * S
random.seed(48)


def xy(points):
    return [(x * S, y * S) for x, y in points]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(draw, top, bottom, y0=0, y1=1024):
    for y in range(y0, y1):
        draw.line([(0, y * S), (W, y * S)], fill=lerp(top, bottom, (y - y0) / (y1 - y0)))


def ellipse(draw, b, **kw):
    draw.ellipse(box(*b), **kw)


def rrect(draw, b, radius, **kw):
    draw.rounded_rectangle(box(*b), radius=radius * S, **kw)


def line(draw, pts, fill, width):
    draw.line(xy(pts), fill=fill, width=width * S, joint="curve")


def soft_shadow(img, b, blur=18, alpha=90):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(*b), fill=(60, 30, 10, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * S)))


def flour_dust(draw, cx, cy, spread, count, rmin=2, rmax=9):
    for _ in range(count):
        x = cx + random.gauss(0, spread)
        y = cy + random.gauss(0, spread * 0.7)
        r = random.uniform(rmin, rmax)
        a = random.randint(90, 230)
        ellipse(draw, (x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(255, 252, 245, a))


def draw_kitchen(img, d):
    vertical_gradient(d, (255, 214, 160), (246, 164, 110), 0, 760)
    vertical_gradient(d, (196, 116, 72), (150, 82, 52), 760, 1024)
    # warm window glow, left
    rrect(d, (70, 90, 330, 430), 28, fill=(255, 238, 196), outline=(176, 104, 62), width=10)
    line(d, [(200, 90), (200, 430)], (176, 104, 62), 8)
    line(d, [(70, 260), (330, 260)], (176, 104, 62), 8)
    ellipse(d, (105, 120, 185, 200), fill=(255, 205, 92))  # sun
    # shelf with jars, right
    rrect(d, (690, 300, 970, 326), 8, fill=(146, 84, 48))
    for x, h, col in [(715, 95, (232, 122, 84)), (795, 120, (122, 170, 150)), (880, 85, (240, 190, 96))]:
        rrect(d, (x, 300 - h, x + 58, 300), 12, fill=col, outline=(120, 70, 40), width=4)
        rrect(d, (x + 6, 300 - h - 16, x + 52, 300 - h + 4), 6, fill=(120, 70, 40))
    # hanging pans / utensils
    for x in (760, 850, 930):
        line(d, [(x, 90), (x, 150)], (120, 70, 40), 6)
        ellipse(d, (x - 34, 150, x + 34, 218), fill=(105, 112, 122), outline=(70, 76, 86), width=5)
        ellipse(d, (x - 20, 162, x + 20, 202), fill=(140, 148, 158))
    # bunting for warmth
    cols = [(226, 96, 84), (244, 178, 84), (120, 178, 150), (240, 210, 110)]
    for i in range(9):
        x = 360 + i * 38
        y = 70 + int(26 * math.sin(i / 8 * math.pi))
        d.polygon(xy([(x, y), (x + 34, y + 4), (x + 17, y + 42)]), fill=cols[i % 4])
    # counter top the robot stands behind / on
    rrect(d, (40, 770, 984, 830), 18, fill=(172, 102, 62))
    rrect(d, (40, 770, 984, 792), 10, fill=(205, 138, 88))


def draw_loaf(img, d):
    """Lopsided sourdough on a board, leaning hard to the right."""
    soft_shadow(img, (300, 330, 760, 395), blur=14, alpha=70)
    # board, tilted: drawn as a slanted rounded plank
    d.polygon(xy([(272, 348), (752, 294), (768, 340), (288, 396)]), fill=(196, 138, 84), outline=(140, 92, 50))
    d.polygon(xy([(272, 348), (752, 294), (756, 310), (278, 364)]), fill=(222, 170, 112))
    # loaf body: big sagging dome, heavy on the right
    loaf = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(loaf)
    ld.pieslice(box(330, 120, 760, 430), start=180, end=360, fill=(214, 140, 66, 255))
    ld.ellipse(box(330, 235, 760, 380), fill=(214, 140, 66, 255))
    # sagging right cheek drooping over the board edge
    ld.ellipse(box(600, 230, 790, 400), fill=(208, 134, 62, 255))
    # scored slashes, opening pale
    for cx, cy, ang in [(452, 212, -26), (548, 188, -22), (638, 208, -16)]:
        dx, dy = 40 * math.cos(math.radians(ang)), 40 * math.sin(math.radians(ang))
        ld.line(xy([(cx - dx, cy - dy), (cx + dx, cy + dy)]), fill=(240, 205, 150, 255), width=20 * S)
        ld.line(xy([(cx - dx * 0.7, cy - dy * 0.7), (cx + dx * 0.7, cy + dy * 0.7)]),
                fill=(252, 232, 192, 255), width=10 * S)
    ld.arc(box(345, 190, 750, 400), start=25, end=155, fill=(172, 98, 42, 170), width=10 * S)
    # flour dusting on crust
    flour_dust(ld, 520, 205, 140, 90, 1, 4)
    img.alpha_composite(loaf.filter(ImageFilter.GaussianBlur(1 * S)))
    # a drip of dough escaping on the right, mid-slide
    ellipse(d, (742, 320, 786, 392), fill=(226, 158, 82), outline=(176, 102, 44), width=4)
    ellipse(d, (754, 378, 778, 416), fill=(226, 158, 82))


def draw_robot(img, d):
    cx = 512
    soft_shadow(img, (330, 800, 700, 875), blur=16, alpha=100)
    metal = (168, 196, 208)
    metal_dark = (110, 142, 160)
    cream = (250, 240, 222)
    # legs straining, knees bent under the weight
    line(d, [(455, 735), (425, 800), (415, 845)], metal_dark, 34)
    line(d, [(570, 735), (605, 800), (620, 845)], metal_dark, 34)
    rrect(d, (368, 838, 462, 872), 16, fill=(84, 104, 120))   # feet
    rrect(d, (575, 838, 672, 872), 16, fill=(84, 104, 120))
    # body: round belly
    ellipse(d, (392, 540, 632, 790), fill=metal, outline=metal_dark, width=6)
    ellipse(d, (425, 565, 560, 700), fill=(196, 220, 230))
    # apron, flour-dusted
    d.polygon(xy([(448, 585), (576, 585), (600, 760), (424, 760)]), fill=cream, outline=(205, 185, 155))
    rrect(d, (472, 680, 552, 745), 12, fill=(242, 228, 202), outline=(205, 185, 155), width=4)  # pocket
    line(d, [(448, 585), (470, 545)], (205, 185, 155), 10)  # apron straps
    line(d, [(576, 585), (554, 545)], (205, 185, 155), 10)
    # little heart stitched on the pocket
    hx, hy = 512, 705
    ellipse(d, (hx - 20, hy - 14, hx, hy + 8), fill=(226, 96, 84))
    ellipse(d, (hx, hy - 14, hx + 20, hy + 8), fill=(226, 96, 84))
    d.polygon(xy([(hx - 19, hy + 2), (hx + 19, hy + 2), (hx, hy + 30)]), fill=(226, 96, 84))
    # arms raised, hoisting the board
    line(d, [(415, 600), (345, 480), (330, 385)], metal_dark, 36)
    line(d, [(610, 600), (685, 470), (705, 350)], metal_dark, 36)
    ellipse(d, (300, 350, 362, 412), fill=metal, outline=metal_dark, width=5)  # hands under board
    ellipse(d, (675, 315, 737, 377), fill=metal, outline=metal_dark, width=5)
    # head: dome with antenna
    line(d, [(cx, 400), (cx, 352)], metal_dark, 10)
    ellipse(d, (cx - 17, 322, cx + 17, 356), fill=(244, 178, 84), outline=(190, 128, 50), width=4)
    rrect(d, (398, 398, 626, 580), 88, fill=metal, outline=metal_dark, width=6)
    rrect(d, (425, 425, 599, 552), 64, fill=(52, 66, 84))  # face screen
    # one glowing eye squinting with pride (left), other a happy arc
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(452, 452, 512, 512), fill=(255, 196, 80, 160))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16 * S)))
    d.arc(box(458, 462, 508, 500), start=15, end=165, fill=(255, 214, 110), width=13 * S)  # squint
    d.arc(box(528, 458, 578, 505), start=200, end=340, fill=(140, 230, 210), width=12 * S)  # happy eye
    # proud open smile
    d.pieslice(box(478, 492, 548, 548), start=0, end=180, fill=(255, 240, 220))
    d.arc(box(478, 492, 548, 548), start=0, end=180, fill=(255, 214, 110), width=6 * S)
    # rosy cheeks, one flour-smudged
    ellipse(d, (438, 505, 478, 532), fill=(244, 150, 130, 170))
    ellipse(d, (548, 505, 588, 532), fill=(244, 150, 130, 170))
    # ear caps
    ellipse(d, (382, 470, 414, 522), fill=(244, 178, 84), outline=(190, 128, 50), width=4)
    ellipse(d, (610, 470, 642, 522), fill=(244, 178, 84), outline=(190, 128, 50), width=4)
    # flour everywhere: face screen smudge, head, apron, arms
    flour_dust(d, 448, 438, 26, 22, 1, 5)
    flour_dust(d, cx, 412, 90, 45, 1, 5)
    flour_dust(d, cx, 665, 80, 70, 1, 6)
    flour_dust(d, 350, 470, 36, 26, 1, 5)
    flour_dust(d, 680, 450, 36, 26, 1, 5)
    # flour handprint on the apron
    ellipse(d, (455, 625, 492, 662), fill=(255, 252, 245, 200))
    for fx in range(452, 492, 10):
        ellipse(d, (fx, 600, fx + 9, 632), fill=(255, 252, 245, 200))


def draw_props(img, d):
    # tipped flour sack, left, spilling
    d.polygon(xy([(120, 700), (255, 700), (275, 845), (100, 845)]), fill=(238, 222, 196), outline=(190, 165, 130))
    ellipse(d, (128, 678, 262, 722), fill=(255, 252, 245), outline=(190, 165, 130), width=4)
    ellipse(d, (95, 838, 330, 888), fill=(255, 252, 245))  # spill
    flour_dust(d, 215, 800, 60, 40, 1, 5)
    # wheat stalk on the sack
    line(d, [(188, 828), (188, 748)], (196, 150, 70), 6)
    for i in range(5):
        y = 760 + i * 14
        line(d, [(188, y), (166, y - 18)], (216, 170, 84), 7)
        line(d, [(188, y), (210, y - 18)], (216, 170, 84), 7)
    # starter jar, right, bubbling over with pride too
    rrect(d, (782, 690, 892, 852), 20, fill=(214, 232, 236), outline=(140, 170, 180), width=5)
    rrect(d, (792, 748, 882, 842), 14, fill=(240, 214, 170))
    for bx, by, br in [(815, 735, 16), (850, 718, 20), (838, 752, 12), (868, 742, 10)]:
        ellipse(d, (bx - br, by - br, bx + br, by + br), fill=(248, 230, 192), outline=(214, 184, 140), width=3)
    ellipse(d, (872, 760, 900, 830), fill=(240, 214, 170))  # overflow drip
    # rolling pin on the counter
    rrect(d, (700, 868, 920, 900), 16, fill=(222, 178, 122), outline=(170, 128, 80), width=4)
    rrect(d, (668, 876, 706, 892), 8, fill=(170, 128, 80))
    rrect(d, (914, 876, 952, 892), 8, fill=(170, 128, 80))
    # sparkles of triumph around the loaf
    for sx, sy, sr in [(300, 180, 22), (790, 150, 26), (845, 300, 18), (215, 330, 16), (700, 90, 16)]:
        d.polygon(xy([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28), (sx + sr, sy),
                      (sx + sr * 0.28, sy + sr * 0.28), (sx, sy + sr),
                      (sx - sr * 0.28, sy + sr * 0.28), (sx - sr, sy),
                      (sx - sr * 0.28, sy - sr * 0.28)]), fill=(255, 226, 130))
    # drifting flour motes in the warm air
    flour_dust(d, 512, 430, 380, 55, 1, 3)


def build() -> Image.Image:
    img = Image.new("RGBA", (W, H), (255, 214, 160, 255))
    d = ImageDraw.Draw(img, "RGBA")
    draw_kitchen(img, d)
    d = ImageDraw.Draw(img, "RGBA")
    draw_robot(img, d)
    d = ImageDraw.Draw(img, "RGBA")
    draw_loaf(img, d)   # loaf above hands, board resting on them
    d = ImageDraw.Draw(img, "RGBA")
    draw_props(img, d)
    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main() -> None:
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    target = out / "entry.png"
    build().save(target, format="PNG", optimize=True)
    size = target.stat().st_size
    if size > 1_048_576:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB gate")
    print(f"wrote {target} (1024x1024, {size} bytes)")


if __name__ == "__main__":
    main()
