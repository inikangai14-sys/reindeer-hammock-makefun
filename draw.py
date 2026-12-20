#!/usr/bin/env python3
"""Wordless picture: Santa's reindeer napping in a hammock slung under the sleigh.

Rendered with PIL at 3x supersampling, downscaled to 1024x1024.
No text anywhere in the image.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 3
W = 1024 * S


def sc(points):
    return [(x * S, y * S) for x, y in points]


def bez(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def curve(*segments):
    pts = []
    for seg in segments:
        part = bez(*seg)
        pts.extend(part[1:] if pts else part)
    return pts


def line(d, pts, fill, width):
    d.line(sc(pts), fill=fill, width=int(width * S), joint="curve")
    r = width * S / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=fill)


def ell(d, cx, cy, rx, ry, fill, outline=None, width=1):
    d.ellipse(
        [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
        fill=fill,
        outline=outline,
        width=int(width * S),
    )


def poly(d, pts, fill):
    d.polygon(sc(pts), fill=fill)


def blob(cx, cy, rx, ry, wobble=0.12, seed=1, n=36):
    rng = random.Random(seed)
    phases = [rng.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + wobble * 0.5 * math.sin(3 * a + phases[0]) + wobble * 0.3 * math.sin(5 * a + phases[1])
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


# palette
NAVY = (16, 24, 64)
TEAL = (24, 74, 96)
PLUM = (74, 48, 96)
MOON = (255, 238, 190)
RED = (196, 38, 44)
RED_D = (140, 24, 34)
RED_L = (226, 72, 66)
GOLD = (244, 183, 64)
GOLD_D = (196, 132, 36)
BROWN = (146, 92, 54)
BROWN_D = (108, 64, 36)
BROWN_L = (178, 122, 76)
CREAM = (246, 226, 188)
SKIN = (250, 199, 160)
WHITE = (252, 250, 246)
GREEN = (38, 128, 92)
TEAL_F = (34, 140, 150)


def sky(img):
    px = img.load()
    top, mid, bot = NAVY, (34, 52, 110), TEAL
    for y in range(W):
        t = y / W
        if t < 0.55:
            k = t / 0.55
            c = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
        else:
            k = (t - 0.55) / 0.45
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * k) for i in range(3))
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = c
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(20261221)
    for _ in range(190):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 820)
        r = rng.uniform(1.2, 3.4)
        a = rng.randint(90, 235)
        ell(d, x, y, r, r, (255, 250, 220, a))
    for _ in range(18):  # tiny sparkles
        x, y = rng.uniform(30, 994), rng.uniform(30, 700)
        r = rng.uniform(4, 8)
        line(d, [(x - r, y), (x + r, y)], (255, 246, 200, 110), 1.8)
        line(d, [(x, y - r), (x, y + r)], (255, 246, 200, 110), 1.8)
    # moon + glow, top right
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ell(gd, 852, 138, 150, 150, (255, 232, 170, 70))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(60 * S // 3))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, 852, 138, 88, 88, MOON)
    ell(d, 822, 112, 16, 13, (238, 214, 158, 160))
    ell(d, 878, 168, 12, 10, (238, 214, 158, 140))
    ell(d, 846, 182, 9, 8, (238, 214, 158, 120))
    return d


def rooftops(d):
    dark = (18, 26, 54)
    houses = [(-30, 952, 210, 90), (150, 930, 190, 110), (320, 962, 230, 80),
              (530, 936, 200, 104), (710, 958, 220, 84), (900, 932, 190, 108)]
    for x, y, w, h in houses:
        d.rectangle(sc([(x, y), (x + w, 1024)]), fill=dark)
        poly(d, [(x - 14, y + 4), (x + w / 2, y - 58), (x + w + 14, y + 4)], dark)
        # snow cap
        line(d, [(x - 14, y + 2), (x + w / 2, y - 58), (x + w + 14, y + 2)], (214, 230, 248), 7)
        # chimney
        d.rectangle(sc([(x + w * 0.68, y - 62), (x + w * 0.68 + 26, y - 18)]), fill=dark)
        line(d, [(x + w * 0.68 - 3, y - 62), (x + w * 0.68 + 29, y - 62)], (214, 230, 248), 6)
    rng = random.Random(7)
    for x, y, w, h in houses:
        for _ in range(5):
            wx = x + rng.uniform(18, w - 34)
            wy = y + rng.uniform(16, 58)
            d.rounded_rectangle(sc([(wx, wy), (wx + 17, wy + 22)]), radius=3 * S,
                                fill=(255, 196, 92, 235))


def sleigh(d):
    # runners (gold), curling up at the front (left)
    runner = curve(((196, 452), (250, 486), (640, 492), (806, 470)),
                   ((806, 470), (858, 462), (862, 420), (824, 402)))
    line(d, runner, GOLD_D, 13)
    line(d, [(x, y - 4) for x, y in runner], GOLD, 8)
    front_curl = curve(((196, 452), (150, 438), (146, 388), (190, 372)),
                       ((190, 372), (224, 360), (240, 388), (218, 406)))
    line(d, front_curl, GOLD_D, 13)
    line(d, front_curl, GOLD, 8)
    # struts
    for x in (330, 500, 680):
        line(d, [(x, 404), (x - 8, 472)], GOLD_D, 11)
    # hull: boat shape, high curled prow at left, high back at right
    hull = curve(((238, 300), (252, 396), (360, 438), (520, 438)),
                 ((520, 438), (700, 438), (792, 398), (806, 300)))
    hull += [(806, 262), (760, 288), (640, 306), (420, 306), (300, 292), (252, 252), (238, 300)]
    poly(d, hull, RED)
    # darker belly shading
    belly = curve(((262, 356), (330, 424), (470, 442), (600, 436)),
                  ((600, 436), (720, 430), (782, 386), (800, 330)))
    belly += [(800, 356), (760, 410), (640, 448), (430, 448), (316, 420), (262, 356)]
    poly(d, belly, (RED_D[0], RED_D[1], RED_D[2], 150))
    # gold trim along top edge + side swirl
    trim = curve(((252, 258), (330, 300), (640, 314), (762, 292)),
                 ((762, 292), (792, 284), (804, 272), (806, 262)))
    line(d, trim, GOLD, 10)
    for x, y in ((400, 384), (520, 396), (700, 376)):
        ell(d, x, y, 10, 10, GOLD)
        ell(d, x - 3, y - 3, 3, 3, (255, 240, 190))
    # prow curl ornament
    line(d, curve(((252, 252), (214, 236), (206, 196), (240, 182)),
                  ((240, 182), (272, 170), (288, 202), (262, 220))), GOLD, 12)
    ell(d, 244, 198, 13, 13, GOLD)


def gifts(d):
    boxes = [(318, 196, 104, 84, GREEN), (408, 216, 88, 66, (52, 96, 180)),
             (352, 140, 78, 62, (150, 62, 150))]
    for x, y, w, h, c in boxes:
        d.rounded_rectangle(sc([(x, y), (x + w, y + h)]), radius=8 * S, fill=c)
        d.rectangle(sc([(x + w / 2 - 8, y), (x + w / 2 + 8, y + h)]), fill=GOLD)
        d.rectangle(sc([(x, y + h / 2 - 7), (x + w, y + h / 2 + 7)]), fill=(GOLD[0], GOLD[1], GOLD[2], 190))
        ell(d, x + w / 2 - 15, y - 6, 16, 10, GOLD)
        ell(d, x + w / 2 + 15, y - 6, 16, 10, GOLD)


def santa(d):
    # torso leaning forward (to the left) over the sleigh edge
    poly(d, blob(668, 238, 96, 104, 0.06, 3), RED)
    poly(d, blob(668, 268, 92, 76, 0.06, 4), (RED_D[0], RED_D[1], RED_D[2], 120))
    line(d, [(612, 168), (640, 306)], WHITE, 20)  # fur front
    d.rectangle(sc([(588, 286), (752, 314)]), fill=(52, 34, 26))  # belt
    d.rounded_rectangle(sc([(650, 288), (694, 312)]), radius=5 * S, outline=GOLD, width=6 * S)
    # head
    ell(d, 624, 116, 62, 58, SKIN)
    ell(d, 586, 128, 17, 13, (244, 150, 130, 170))  # cheek
    # beard: big white blob under face
    poly(d, blob(612, 176, 66, 62, 0.16, 5), WHITE)
    poly(d, blob(640, 150, 52, 44, 0.14, 6), WHITE)
    ell(d, 606, 122, 13, 11, (240, 160, 128))  # nose
    # exasperated eye + raised brow, looking down-left
    ell(d, 592, 104, 8, 11, (40, 30, 28))
    ell(d, 589, 100, 3, 3, WHITE)
    line(d, [(572, 82), (608, 74)], WHITE, 10)
    line(d, [(588, 150), (616, 146)], (150, 90, 80), 6)  # flat mouth in beard gap
    # hat flopping back
    poly(d, curve(((566, 92), (580, 30), (660, 6), (724, 34))) +
         curve(((724, 34), (776, 58), (786, 104), (752, 118))) +
         [(700, 96), (620, 84), (566, 92)], RED)
    line(d, curve(((562, 96), (620, 76), (700, 84), (748, 104))), WHITE, 24)
    ell(d, 756, 122, 24, 24, WHITE)
    # far arm resting on sleigh edge
    line(d, curve(((716, 220), (756, 262), (764, 300), (742, 322))), RED_D, 40)
    ell(d, 740, 326, 20, 17, SKIN)
    # near arm reaching down-left, outlined so it reads against the red hull
    arm = curve(((618, 212), (562, 262), (522, 322), (504, 388)))
    line(d, arm, RED_D, 50)
    line(d, arm, RED_L, 38)
    line(d, [(508, 364), (504, 392)], WHITE, 40)  # fur cuff


def candy_cane(d):
    # long cane from Santa's hand down to the reindeer's belly: the poke
    shaft = curve(((502, 392), (516, 456), (534, 512), (552, 556)))
    line(d, shaft, (120, 30, 36), 36)
    line(d, shaft, WHITE, 28)
    for t in range(7):
        x = 506 + t * 6.6
        y = 412 + t * 21
        line(d, [(x - 12, y + 8), (x + 12, y - 10)], RED, 13)
    hook = curve(((502, 392), (468, 372), (462, 332), (494, 318)),
                 ((494, 318), (524, 306), (542, 332), (526, 356)))
    line(d, hook, (120, 30, 36), 34)
    line(d, hook, WHITE, 26)
    for x, y in ((476, 348), (496, 322), (528, 330)):
        ell(d, x, y, 11, 11, RED)
    ell(d, 502, 396, 22, 20, SKIN)  # hand gripping the shaft
    line(d, [(488, 388), (516, 402)], (232, 168, 128), 7)  # fingers


def hammock_and_reindeer(img):
    d = ImageDraw.Draw(img, "RGBA")
    # ropes from sleigh runners down to hammock ends, thick and fanned
    for dx in (-20, 0, 20):
        line(d, [(272 + dx, 456), (258, 574)], (150, 116, 72), 11)
        line(d, [(272 + dx, 456), (258, 574)], (238, 216, 172), 7)
        line(d, [(764 + dx, 452), (786, 574)], (150, 116, 72), 11)
        line(d, [(764 + dx, 452), (786, 574)], (238, 216, 172), 7)
    ell(d, 258, 578, 16, 16, GOLD_D)
    ell(d, 786, 578, 16, 16, GOLD_D)

    # --- reindeer body behind fabric top edge, belly up ---
    # legs in the air, shorter so hooves clear the sleigh runner
    legs = [((424, 560), (398, 482), (356, 458)),   # front leg flopped left
            ((492, 542), (486, 462), (522, 430)),   # front leg up
            ((644, 544), (672, 464), (718, 442)),   # back leg up-right
            ((702, 566), (756, 510), (804, 512))]   # back leg kicked out
    for a, b, c in legs:
        line(d, curve((a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b, b),
                      (b, ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2), c, c)), BROWN, 42)
        ell(d, c[0], c[1], 25, 19, BROWN_D)  # hoof
        line(d, [(c[0] - 4, c[1] - 16), (c[0] - 2, c[1] + 14)], (70, 42, 24), 5)
    # tail sticking out right
    poly(d, blob(798, 618, 34, 24, 0.2, 9), BROWN_L)
    # body: brown flanks visible around a smaller cream belly
    poly(d, blob(528, 620, 222, 110, 0.05, 11), BROWN)
    poly(d, blob(528, 656, 208, 78, 0.05, 12), (BROWN_D[0], BROWN_D[1], BROWN_D[2], 130))
    poly(d, blob(540, 592, 132, 62, 0.06, 13), CREAM)
    poly(d, blob(540, 576, 104, 44, 0.06, 14), (252, 240, 210))
    ell(d, 566, 586, 7, 6, (214, 182, 140))  # belly button
    # antlers, kept low and left so they clear the gold runner
    for base, tip, tines in (((326, 516), (268, 428), ((292, 474),)),
                             ((368, 504), (352, 408), ((356, 456),))):
        line(d, curve((base, ((base[0] + tip[0]) / 2 + 12, (base[1] + tip[1]) / 2), tip, tip)),
             (150, 112, 70), 19)
        line(d, curve((base, ((base[0] + tip[0]) / 2 + 12, (base[1] + tip[1]) / 2), tip, tip)),
             (216, 182, 130), 13)
        for tx, ty in tines:
            line(d, [(tx, ty), (tx - 36, ty - 26)], (216, 182, 130), 11)
            line(d, [(tx, ty), (tx + 30, ty - 32)], (216, 182, 130), 11)
    # ear flopped
    poly(d, blob(392, 536, 40, 20, 0.15, 15), BROWN_D)
    poly(d, blob(392, 536, 24, 11, 0.15, 16), (232, 168, 150))
    ell(d, 330, 560, 96, 78, BROWN_L)
    ell(d, 262, 592, 58, 44, CREAM)          # muzzle
    ell(d, 214, 584, 24, 22, (226, 44, 52))  # red nose
    ell(d, 206, 576, 8, 7, (255, 170, 170))
    # closed happy eye (arc) + brow
    d.arc(sc([(306, 528), (352, 562)]), start=15, end=165, fill=(52, 34, 24), width=8 * S)
    ell(d, 300, 586, 18, 13, (240, 150, 128, 160))  # cheek
    line(d, curve(((252, 618), (276, 632), (304, 628), (318, 612))), (120, 72, 44), 7)  # smile

    # --- hammock fabric over lower body, deep sagging pocket ---
    fabric = curve(((258, 578), (380, 682), (660, 682), (786, 578)))
    fabric += curve(((786, 578), (660, 800), (380, 800), (258, 578)))[1:]
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(sc(fabric), fill=255)
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.polygon(sc(fabric), fill=TEAL_F)
    stripe_cols = [(246, 226, 188), RED_L, GOLD, (246, 226, 188), RED_L, GOLD]
    for i, col in enumerate(stripe_cols):
        y0 = 612 + i * 36
        pts = curve(((240, y0 - 70), (400, y0 + 30), (650, y0 + 30), (810, y0 - 70)))
        line(ld, pts, col + (235,), 21)
    # soft shading at the pocket bottom
    line(ld, curve(((300, 742), (450, 806), (620, 806), (748, 736))), (10, 60, 72, 110), 34)
    img.paste(Image.composite(layer, Image.new("RGBA", (W, W), (0, 0, 0, 0)), mask), (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    line(d, curve(((258, 578), (380, 682), (660, 682), (786, 578))), (22, 96, 106), 13)
    line(d, curve(((258, 578), (380, 800), (660, 800), (786, 578))), (22, 96, 106, 170), 9)

    # --- harness half-on: one strap on, one dangling ---
    line(d, curve(((452, 512), (500, 580), (540, 648), (560, 700))), RED, 30)
    for x, y in ((472, 548), (502, 600), (532, 652)):
        ell(d, x, y, 17, 17, GOLD)
        ell(d, x - 5, y - 5, 5, 5, (255, 240, 190))
    # dangling strap over the hammock front edge, bells swinging free below it
    line(d, curve(((628, 676), (646, 762), (640, 836), (606, 876))), RED_D, 26)
    for x, y in ((644, 772), (634, 830), (608, 874)):
        ell(d, x, y, 16, 16, GOLD)
        ell(d, x - 5, y - 5, 5, 5, (255, 240, 190))
    d.rounded_rectangle(sc([(606, 658), (652, 696)]), radius=6 * S, outline=GOLD, width=7 * S)
    # slack reins from sleigh prow drooping to the harness, loose loop
    line(d, curve(((262, 330), (210, 470), (280, 580), (452, 560)),
                  ((452, 560), (520, 552), (560, 580), (548, 616))), (120, 40, 44, 220), 9)

    # snore bubbles rising from the nose
    for x, y, r, a in ((182, 540, 13, 200), (152, 492, 19, 170), (128, 432, 27, 140), (116, 360, 36, 105)):
        ell(d, x, y, r, r, (210, 232, 252, a), outline=(255, 255, 255, a), width=3)
        ell(d, x - r * 0.35, y - r * 0.35, r * 0.28, r * 0.28, (255, 255, 255, a))
    return d


def lantern(d):
    # warm lantern hanging off the prow, clear of the hull
    line(d, curve(((238, 262), (214, 286), (208, 308), (212, 326))), GOLD_D, 7)
    ell(d, 214, 362, 40, 40, (255, 196, 92, 46))
    d.rounded_rectangle(sc([(190, 326), (238, 392)]), radius=12 * S, fill=(255, 222, 140),
                        outline=GOLD_D, width=7 * S)
    ell(d, 214, 360, 12, 19, (255, 150, 60))
    line(d, [(190, 344), (238, 344)], GOLD_D, 5)


def main():
    img = Image.new("RGB", (W, W), NAVY)
    d = sky(img)
    rooftops(d)
    sleigh(d)
    gifts(d)
    santa(d)
    lantern(d)
    d = hammock_and_reindeer(img)
    candy_cane(d)  # in front of hull and legs so the poke reads at a glance
    # falling snow, sparse and soft
    rng = random.Random(99)
    for _ in range(120):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
        r = rng.uniform(2.5, 6)
        ell(d, x, y, r, r, (255, 255, 255, rng.randint(70, 170)))
    out = img.resize((1024, 1024), Image.LANCZOS)
    path = Path(__file__).with_name("entry.png")
    out.save(path, optimize=True)
    print(path, path.stat().st_size)


if __name__ == "__main__":
    main()
