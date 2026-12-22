#!/usr/bin/env python3
"""Wordless sight gag: a very innocent cat beside a freshly spilled mug.

Deterministic, stdlib + Pillow only. Renders 1024x1024 to /output/entry.png.
All drawing helpers take logical 1024-space coordinates and scale by S.
"""
import math
import random
import os
import sys

try:
    import PIL  # noqa: F401
except ImportError:
    import zipfile

    if not os.path.exists("/tmp/pillow-vendor/PIL/__init__.py"):
        _wheel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "pillow-13.0.0-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl")
        with zipfile.ZipFile(_wheel) as _zf:
            _zf.extractall("/tmp/pillow-vendor")
    sys.path.insert(0, "/tmp/pillow-vendor")

from PIL import Image, ImageDraw, ImageFilter

S = 2
W = H = 1024
SS = W * S
rng = random.Random(20261223)


def sc(v):
    return int(round(v * S))


def box(b):
    return [sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])]


def pts(p):
    return [(sc(x), sc(y)) for x, y in p]


def ell(d, b, **kw):
    d.ellipse(box(b), **kw)


def rrect(d, b, r, **kw):
    d.rounded_rectangle(box(b), radius=sc(r), **kw)


def rect(d, b, **kw):
    d.rectangle(box(b), **kw)


def poly(d, p, **kw):
    d.polygon(pts(p), **kw)


def line(d, p, fill, width=3):
    d.line(pts(p), fill=fill, width=sc(width), joint="curve")


def arc(d, b, start, end, fill, width=4):
    d.arc(box(b), start, end, fill=fill, width=sc(width))


def vgrad(w, h, top, bottom):
    """Vertical gradient image in logical size w x h."""
    img = Image.new("RGB", (sc(w), sc(h)))
    d = ImageDraw.Draw(img)
    for y in range(sc(h)):
        t = y / max(1, sc(h) - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (sc(w), y)], fill=c)
    return img


def overlay():
    return Image.new("RGBA", (SS, SS), (0, 0, 0, 0))


def soft_shadow(base, b, alpha=90, blur=16):
    lay = overlay()
    d = ImageDraw.Draw(lay)
    ell(d, b, fill=(60, 32, 14, alpha))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(sc(blur))))


def speckle(base, region, n, colors, rmin=1, rmax=3, alpha=40):
    lay = overlay()
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = region
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        r = rng.uniform(rmin, rmax)
        c = rng.choice(colors)
        ell(d, (x - r, y - r, x + r, y + r), fill=c + (alpha,))
    base.alpha_composite(lay)


def blob(d, cx, cy, rx, ry, wobble, fill, seed=7):
    r = random.Random(seed)
    p = []
    for i in range(28):
        a = i / 28 * math.tau
        w = 1.0 + r.uniform(-wobble, wobble)
        p.append((cx + math.cos(a) * rx * w, cy + math.sin(a) * ry * w))
    poly(d, p, fill=fill)
    return p


def leaf(d, cx, cy, length, angle, fill):
    a = math.radians(angle)
    tip = (cx + math.cos(a) * length, cy + math.sin(a) * length)
    side = a + math.pi / 2
    w = length * 0.28
    p1 = (cx + math.cos(a) * length * 0.45 + math.cos(side) * w,
          cy + math.sin(a) * length * 0.45 + math.sin(side) * w)
    p2 = (cx + math.cos(a) * length * 0.45 - math.cos(side) * w,
          cy + math.sin(a) * length * 0.45 - math.sin(side) * w)
    poly(d, [(cx, cy), p1, tip, p2], fill=fill)
    line(d, [(cx, cy), tip], (34, 84, 44, 160), 2)


# ---------------------------------------------------------------- background
def draw_kitchen(img):
    img.alpha_composite(vgrad(W, 600, (250, 231, 196), (233, 183, 130))
                        .convert("RGBA"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # wall panel seams + wainscot line
    for x in range(90, 1024, 150):
        line(d, [(x, 0), (x, 565)], (214, 164, 112, 70), 3)
    rect(d, (0, 548, 1024, 566), fill=(196, 138, 88, 255))

    # ---- window, upper left, morning light
    soft_shadow(img, (52, 52, 372, 410), 55, 18)
    d = ImageDraw.Draw(img, "RGBA")
    rrect(d, (58, 48, 366, 404), 14, fill=(122, 82, 52, 255))
    sky = vgrad(284, 332, (255, 244, 196), (168, 214, 226)).convert("RGBA")
    img.alpha_composite(sky, (sc(70), sc(60)))
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, (96, 84, 176, 164), fill=(255, 224, 130, 235))          # sun
    ell(d, (88, 76, 184, 172), outline=(255, 238, 170, 120), width=sc(10))
    blob(d, 150, 350, 150, 46, 0.18, (140, 186, 140, 255), seed=3)  # hills
    blob(d, 300, 366, 120, 40, 0.18, (112, 168, 120, 255), seed=4)
    for bx, by in ((250, 130), (292, 104), (318, 146)):             # birds
        arc(d, (bx - 16, by - 8, bx, by + 8), 200, 340, (90, 110, 120, 200), 3)
        arc(d, (bx, by - 8, bx + 16, by + 8), 200, 340, (90, 110, 120, 200), 3)
    rect(d, (204, 60, 220, 392), fill=(122, 82, 52, 255))           # mullions
    rect(d, (70, 216, 354, 232), fill=(122, 82, 52, 255))
    rrect(d, (58, 48, 366, 404), 14, outline=(96, 62, 38, 255), width=sc(6))
    rect(d, (44, 400, 380, 422), fill=(150, 104, 64, 255))          # sill
    # curtains (teal, folded)
    for side, x0 in (("l", 58), ("r", 300)):
        p = []
        for i in range(9):
            y = 48 + i * 44
            sway = 14 * math.sin(i * 1.2 + (0 if side == "l" else 2))
            p.append((x0 + sway, y))
        for i in range(8, -1, -1):
            y = 48 + i * 44
            sway = 10 * math.sin(i * 1.4)
            p.append((x0 + 62 + sway, y))
        poly(d, p, fill=(38, 128, 128, 255))
        for f in range(3):
            fx = x0 + 14 + f * 18
            line(d, [(fx, 60), (fx + 8, 200), (fx, 392)], (24, 96, 100, 170), 5)
    rect(d, (44, 34, 384, 50), fill=(96, 62, 38, 255))              # rod
    ell(d, (34, 30, 58, 54), fill=(96, 62, 38, 255))
    ell(d, (370, 30, 394, 54), fill=(96, 62, 38, 255))
    # little plant on the sill
    poly(d, [(300, 400), (348, 400), (340, 362), (308, 362)], fill=(196, 96, 62, 255))
    for ang in (-120, -85, -50, -155, -20):
        leaf(d, 324, 364, 44, ang, (70, 150, 82, 255))

    # light shaft from window across the table
    shaft = overlay()
    sd = ImageDraw.Draw(shaft)
    poly(sd, [(90, 120), (350, 90), (760, 640), (420, 760)], fill=(255, 238, 180, 52))
    img.alpha_composite(shaft.filter(ImageFilter.GaussianBlur(sc(26))))

    # ---- shelf with blank jars, upper right
    d = ImageDraw.Draw(img, "RGBA")
    soft_shadow(img, (612, 300, 972, 336), 60, 12)
    d = ImageDraw.Draw(img, "RGBA")
    rect(d, (612, 296, 972, 318), fill=(146, 98, 58, 255))
    rect(d, (612, 296, 972, 304), fill=(176, 126, 76, 255))
    for bx in (648, 920):
        poly(d, [(bx, 318), (bx + 16, 318), (bx + 16, 352)], fill=(110, 72, 42, 255))
    jars = [(636, 196, 700, 296, (244, 226, 190)), (716, 170, 792, 296, (222, 196, 150)),
            (808, 210, 866, 296, (240, 214, 176)), (882, 184, 952, 296, (226, 204, 164))]
    for x0, y0, x1, y1, fill in jars:
        rrect(d, (x0, y0, x1, y1), 12, fill=fill + (255,))
        rrect(d, (x0 - 3, y0 - 18, x1 + 3, y0 + 4), 8, fill=(150, 96, 58, 255))
        rrect(d, (x0 + 10, y0 + 34, x1 - 10, y0 + 78), 6, fill=(252, 246, 230, 255))  # blank label
        line(d, [(x0 + 12, y0 + 12), (x0 + 12, y1 - 16)], (255, 255, 255, 130), 6)
    # hanging plant, top centre-right
    line(d, [(520, 0), (520, 74)], (110, 80, 52, 255), 4)
    poly(d, [(478, 74), (562, 74), (546, 138), (494, 138)], fill=(196, 96, 62, 255))
    rect(d, (472, 66, 568, 84), fill=(172, 78, 50, 255))
    for ang in (-160, -125, -90, -55, -20, 15, 165):
        leaf(d, 520, 72, 62, ang, (62, 142, 76, 255))
    for vx, vl in ((492, 120), (520, 160), (548, 104)):
        line(d, [(vx, 120), (vx - 12, 120 + vl * 0.5), (vx + 6, 120 + vl)],
             (52, 124, 66, 255), 4)
        for t in (0.35, 0.65, 0.95):
            leaf(d, vx + (t - 0.5) * 10, 120 + vl * t, 30,
                 -40 if t < 0.6 else 130, (76, 156, 86, 255))
    speckle(img, (0, 0, 1024, 560), 110, [(255, 255, 255), (200, 150, 100)], 1, 2.4, 26)


def draw_table(img):
    # tabletop: warm wood planks, lower half
    top = vgrad(W, 380, (196, 138, 84), (158, 102, 58)).convert("RGBA")
    img.alpha_composite(top, (0, sc(560)))
    d = ImageDraw.Draw(img, "RGBA")
    plank_tones = [(204, 146, 90), (190, 130, 78), (200, 140, 84), (182, 122, 70), (194, 134, 80)]
    for i in range(5):
        y = 560 + i * 76
        rect(d, (0, y, 1024, y + 76), fill=plank_tones[i] + (120,))
        line(d, [(0, y), (1024, y)], (116, 74, 40, 220), 4)
        for g in range(7):  # grain
            gy = y + 12 + g * 9 + rng.uniform(-3, 3)
            p = [(x, gy + 3 * math.sin(x / 140 + g)) for x in range(0, 1025, 128)]
            line(d, p, (140, 92, 52, 90), 2)
        for _ in range(2):  # knots
            kx, ky = rng.uniform(60, 960), y + rng.uniform(16, 60)
            ell(d, (kx - 16, ky - 8, kx + 16, ky + 8), outline=(120, 78, 44, 160), width=sc(3))
            ell(d, (kx - 6, ky - 3, kx + 6, ky + 3), fill=(110, 70, 40, 180))
    # front apron of the table
    rect(d, (0, 940, 1024, 1024), fill=(128, 82, 46, 255))
    rect(d, (0, 932, 1024, 946), fill=(226, 170, 110, 255))
    for x in range(40, 1024, 160):
        line(d, [(x, 950), (x, 1024)], (100, 62, 34, 160), 4)
    # chair back silhouette, far left behind the cat
    d = ImageDraw.Draw(img, "RGBA")
    for x in (66, 168):
        rrect(d, (x, 430, x + 26, 640), 12, fill=(104, 66, 40, 255))
    arc(d, (58, 396, 202, 500), 180, 360, (104, 66, 40, 255), 26)
    rrect(d, (72, 492, 188, 520), 12, fill=(116, 74, 44, 255))
    speckle(img, (0, 560, 1024, 940), 150, [(255, 230, 190), (110, 70, 40)], 1, 2.6, 24)


def draw_newspaper_and_plate(img):
    d = ImageDraw.Draw(img, "RGBA")
    # newspaper, bottom-left foreground: blank grey bars only, no letters
    soft_shadow(img, (28, 852, 320, 972), 70, 12)
    d = ImageDraw.Draw(img, "RGBA")
    poly(d, [(36, 872), (268, 838), (322, 938), (84, 978)], fill=(238, 236, 228, 255))
    poly(d, [(36, 872), (268, 838), (322, 938), (84, 978)], outline=(180, 176, 164, 255))
    line(d, [(152, 856), (202, 958)], (190, 186, 172, 255), 4)  # fold
    for i in range(6):
        y = 880 + i * 14
        line(d, [(58, y), (140, y - 8)], (168, 166, 156, 255), 6)
        line(d, [(172, y - 6), (262, y - 16)], (168, 166, 156, 255), 6)
    rrect(d, (58, 852, 140, 874), 4, fill=(196, 198, 194, 255))  # blank photo box
    # croissant on a small plate, far right, untouched
    soft_shadow(img, (798, 690, 994, 756), 115, 12)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, (812, 668, 982, 740), fill=(250, 247, 240, 255))
    ell(d, (812, 668, 982, 740), outline=(198, 190, 176, 255), width=sc(4))
    ell(d, (842, 680, 952, 728), outline=(214, 206, 192, 255), width=sc(3))
    for i, (cx, cy, rx, ry) in enumerate([(852, 704, 30, 20), (882, 690, 36, 26),
                                           (916, 690, 36, 26), (944, 706, 28, 19)]):
        ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), fill=(222, 160, 84, 255))
        arc(d, (cx - rx, cy - ry, cx + rx, cy + ry), 200, 330, (176, 112, 48, 255), 5)
        ell(d, (cx - rx * 0.5, cy - ry * 0.8, cx + rx * 0.2, cy - ry * 0.2),
            fill=(246, 196, 116, 200))


# ---------------------------------------------------------------- the spill
def draw_spill(img):
    d = ImageDraw.Draw(img, "RGBA")
    coffee = (66, 36, 20, 255)
    coffee_hi = (122, 72, 40, 255)
    # old coffee ring stain behind the mug
    ell(d, (874, 750, 974, 790), outline=(96, 58, 32, 140), width=sc(6))
    # main glossy puddle under / left of the mug, reaching toward the edge
    soft_shadow(img, (540, 806, 920, 940), 70, 14)
    d = ImageDraw.Draw(img, "RGBA")
    blob(d, 724, 862, 196, 58, 0.16, coffee, seed=11)
    blob(d, 640, 838, 110, 40, 0.2, coffee, seed=12)
    # drip trail running to the table edge
    for cx, cy, r in [(668, 896, 30), (660, 920, 20), (656, 938, 13)]:
        ell(d, (cx - r, cy - r * 0.55, cx + r, cy + r * 0.55), fill=coffee)
    # gloss highlights on the puddle: mid-brown body, then bright speculars
    blob(d, 706, 852, 150, 38, 0.18, (96, 54, 30, 255), seed=14)
    blob(d, 668, 844, 96, 20, 0.25, coffee_hi, seed=13)
    blob(d, 786, 876, 78, 16, 0.25, (140, 86, 48, 255), seed=15)
    ell(d, (592, 828, 706, 850), fill=(255, 240, 214, 150))
    ell(d, (618, 834, 684, 846), fill=(255, 250, 235, 170))
    ell(d, (756, 882, 858, 900), fill=(255, 240, 214, 110))
    arc(d, (556, 812, 892, 912), 18, 128, (176, 116, 68, 170), 5)
    # splashes
    for cx, cy, r in [(548, 806, 9), (576, 856, 6), (896, 824, 8), (918, 872, 5),
                       (620, 780, 5), (860, 770, 6), (530, 880, 5)]:
        ell(d, (cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=coffee)
        ell(d, (cx - r * 0.4, cy - r * 0.5, cx + r * 0.2, cy), fill=coffee_hi)
    # THE evidence: one paw print in the coffee, heading away toward the cat
    for cx, cy, rx, ry in [(586, 872, 17, 13), (566, 850, 8, 11), (586, 844, 8, 11),
                           (606, 850, 8, 11)]:
        ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), fill=(38, 20, 10, 255))
        ell(d, (cx - rx, cy - ry, cx + rx, cy + ry), outline=(150, 96, 56, 160), width=sc(2))
    # drip falling off the table edge
    d = ImageDraw.Draw(img, "RGBA")
    line(d, [(656, 940), (656, 974)], coffee, 6)
    ell(d, (643, 970, 669, 1002), fill=coffee)
    ell(d, (649, 977, 658, 991), fill=coffee_hi)
    # steam still rising from the puddle: warm-grey shadow pass under a
    # near-opaque white core, so the curls read against the pale tabletop
    steam = overlay()
    sd = ImageDraw.Draw(steam)
    for sx, ph in ((606, 0.0), (668, 1.6), (884, 3.1)):
        p = [(sx + 18 * math.sin(ph + t * 2.8), 830 - t * 132) for t in
             [i / 24 for i in range(25)]]
        line(sd, [(x + 5, y + 4) for x, y in p], (168, 138, 112, 130), 15)
        line(sd, p, (255, 253, 248, 225), 10)
    img.alpha_composite(steam.filter(ImageFilter.GaussianBlur(sc(4))))


def draw_mug(img):
    """Solid red mug lying on its side, drawn directly in scene space.

    Mouth (cream rim + dark coffee) faces lower-left into the puddle,
    base at the right, handle arcing up from the body's top edge with
    both feet buried in the body so it can never look detached.
    """
    soft_shadow(img, (606, 806, 902, 884), 95, 14)
    d = ImageDraw.Draw(img, "RGBA")
    red, red_dark, red_hi = (206, 62, 52, 255), (150, 38, 34, 255), (242, 122, 100, 255)
    coffee, coffee_hi = (62, 34, 18, 255), (140, 88, 50, 255)

    # handle first: thick arc whose feet land on the body top edge
    # (y=718); the body, drawn next, covers the feet = firmly attached.
    arc(d, (738, 660, 838, 822), 180, 360, red_dark, 28)
    arc(d, (738, 660, 838, 822), 180, 360, red, 19)
    arc(d, (744, 666, 832, 816), 200, 325, red_hi, 6)

    # solid red body lying on its side (no band, no stripe)
    rrect(d, (652, 718, 864, 842), 38, fill=red)
    rrect(d, (652, 718, 864, 842), 38, outline=red_dark, width=sc(5))
    # cylindrical shading: lit top, shaded underside, kept inside the body
    ell(d, (682, 728, 846, 762), fill=red_hi)
    ell(d, (682, 728, 846, 752), fill=(250, 160, 138, 255))
    ell(d, (676, 806, 852, 838), fill=(168, 44, 40, 255))
    # base end (right): solid darker flat cap, no inner ellipse/hole,
    # so the mouth at the left is the mug's only opening
    ell(d, (828, 720, 870, 840), fill=(146, 36, 32, 255))
    ell(d, (828, 720, 870, 840), outline=(120, 28, 26, 255), width=sc(5))

    # mouth (left): cream rim ring with dark coffee still inside it
    ell(d, (622, 714, 700, 846), fill=(250, 240, 220, 255))
    ell(d, (622, 714, 700, 846), outline=red_dark, width=sc(5))
    ell(d, (636, 728, 692, 832), fill=coffee)
    ell(d, (646, 742, 684, 800), fill=(88, 50, 28, 255))
    ell(d, (650, 748, 676, 786), fill=coffee_hi)
    arc(d, (630, 722, 694, 838), 100, 255, (255, 252, 244, 220), 6)

    # glossy coffee stream spilling from the mouth lip into the puddle
    stream = [(652, 814), (643, 844), (644, 868)]
    line(d, stream, coffee, 17)
    line(d, [(x - 4, y) for x, y in stream], coffee_hi, 5)
    ell(d, (622, 858, 668, 884), fill=coffee)
    ell(d, (632, 862, 656, 874), fill=coffee_hi)
    ell(d, (636, 864, 648, 870), fill=(255, 240, 214, 160))


# ---------------------------------------------------------------- the cat
def draw_cat(img):
    orange = (238, 150, 70, 255)
    orange_dark = (204, 112, 46, 255)
    stripe = (176, 92, 38, 255)
    cream = (252, 244, 228, 255)
    pink = (244, 150, 150, 255)
    soft_shadow(img, (150, 812, 590, 918), 100, 18)
    d = ImageDraw.Draw(img, "RGBA")

    # tail curled neatly around the feet (behind front paws)
    arc(d, (168, 742, 584, 922), -15, 195, orange_dark, 46)
    arc(d, (168, 742, 584, 922), -15, 195, orange, 36)
    for a_deg in (14, 166):
        a = math.radians(a_deg)
        cx, cy = 376 + math.cos(a) * 208, 832 + math.sin(a) * 90
        line(d, [(cx - 6, cy - 14), (cx + 6, cy + 14)], stripe, 9)
    ell(d, (150, 806, 224, 868), fill=cream)                  # white tail tip

    # haunches + pear body, statue upright
    ell(d, (168, 600, 360, 884), fill=orange)
    ell(d, (392, 600, 584, 884), fill=orange)
    blob(d, 376, 660, 176, 232, 0.03, orange, seed=21)
    # shaded right side / lit left side
    shade = overlay()
    sd = ImageDraw.Draw(shade)
    ell(sd, (420, 470, 580, 890), fill=(160, 84, 34, 90))
    ell(sd, (190, 470, 330, 860), fill=(255, 214, 150, 80))
    mask = Image.new("L", (SS, SS), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(box((200, 428, 552, 892)), fill=255)
    img.paste(Image.alpha_composite(img.crop((0, 0, SS, SS)), shade),
              (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # body stripes on the flanks
    for i, y in enumerate((560, 620, 680, 740)):
        arc(d, (206, y - 40, 330, y + 40), 110, 250, stripe, 11)
        arc(d, (422, y - 40, 546, y + 40), -70, 70, stripe, 11)
    # white chest
    blob(d, 376, 640, 92, 168, 0.05, cream, seed=22)
    blob(d, 376, 560, 70, 92, 0.05, cream, seed=23)
    # front legs placed primly together + white paws
    for x0 in (322, 384):
        rrect(d, (x0, 640, x0 + 52, 856), 24, fill=orange)
        rrect(d, (x0, 772, x0 + 52, 862), 24, fill=cream)
        line(d, [(x0 + 26, 700), (x0 + 26, 742)], stripe, 8)
    line(d, [(376, 660), (376, 856)], orange_dark, 5)         # neat centre seam
    for x0 in (314, 384):
        ell(d, (x0, 826, x0 + 72, 880), fill=cream)
        ell(d, (x0, 826, x0 + 72, 880), outline=(214, 196, 170, 255), width=sc(3))
        for tx in (x0 + 24, x0 + 48):
            line(d, [(tx, 852), (tx, 874)], (196, 176, 150, 255), 4)
    # the coffee drop on the paw it has not noticed
    ell(d, (428, 838, 446, 856), fill=(66, 36, 20, 255))
    ell(d, (432, 841, 440, 849), fill=(140, 88, 50, 255))

    # ---- head, tilted very slightly (features on a gentle diagonal)
    for (ex, ey, flip) in ((238, 238, 1), (470, 224, -1)):    # ears, neutral
        poly(d, [(ex, ey + 96), (ex + 34 * flip, ey - 66), (ex + 104 * flip, ey + 62)],
             fill=orange)
        poly(d, [(ex + 26 * flip, ey + 72), (ex + 40 * flip, ey - 26),
                 (ex + 78 * flip, ey + 52)], fill=pink)
    ell(d, (216, 196, 548, 512), fill=orange)                 # head
    ell(d, (216, 196, 548, 512), outline=(176, 92, 38, 160), width=sc(5))
    shade = overlay()
    sd = ImageDraw.Draw(shade)
    ell(sd, (420, 210, 560, 500), fill=(160, 84, 34, 70))
    ell(sd, (216, 210, 340, 470), fill=(255, 214, 150, 70))
    mask = Image.new("L", (SS, SS), 0)
    ImageDraw.Draw(mask).ellipse(box((216, 196, 548, 512)), fill=255)
    img.paste(Image.alpha_composite(img.crop((0, 0, SS, SS)), shade), (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # forehead stripes
    for i, dx in enumerate((-52, -18, 18, 52)):
        line(d, [(382 + dx, 214), (382 + dx * 1.15, 268)], stripe, 11)
    # cheek stripes
    for sgn in (-1, 1):
        for i, dy in enumerate((0, 34)):
            line(d, [(382 + sgn * 128, 392 + dy), (382 + sgn * 160, 384 + dy)], stripe, 9)
    # white muzzle
    ell(d, (300, 392, 468, 502), fill=cream)
    ell(d, (330, 372, 438, 452), fill=cream)
    # raised innocent brows
    arc(d, (262, 268, 348, 322), 200, 335, stripe, 8)
    arc(d, (420, 254, 506, 308), 205, 340, stripe, 8)
    # HUGE round innocent eyes, side-eye AWAY from the mug (to the left)
    for ex, ey in ((305, 352), (463, 338)):
        ell(d, (ex - 60, ey - 64, ex + 60, ey + 64), fill=(255, 255, 255, 255))
        ell(d, (ex - 60, ey - 64, ex + 60, ey + 64), outline=(120, 70, 36, 255), width=sc(6))
        ell(d, (ex - 52, ey - 36, ex + 2, ey + 32), fill=(86, 160, 96, 255))   # iris, left
        ell(d, (ex - 42, ey - 28, ex - 10, ey + 24), fill=(24, 22, 20, 255))   # pupil
        ell(d, (ex - 30, ey - 22, ex - 12, ey - 4), fill=(255, 255, 255, 255))
        ell(d, (ex - 8, ey + 8, ex + 4, ey + 20), fill=(255, 255, 255, 220))
    # tiny nose + tiny mouth
    poly(d, [(368, 420), (398, 420), (383, 440)], fill=(232, 110, 118, 255))
    arc(d, (356, 432, 384, 458), 15, 165, (150, 84, 60, 255), 5)
    arc(d, (384, 432, 412, 458), 15, 165, (150, 84, 60, 255), 5)
    # neat whiskers
    for sgn in (-1, 1):
        for i, dy in enumerate((-16, 2, 20)):
            x0 = 383 + sgn * 58
            line(d, [(x0, 430 + dy), (x0 + sgn * 128, 416 + dy * 1.7)],
                 (255, 250, 240, 235), 4)
    # blush of pure innocence
    for bx in (258, 506):
        ell(d, (bx - 30, 408, bx + 30, 442), fill=(248, 170, 140, 110))
    # faint halo: TOO innocent
    halo = overlay()
    hd = ImageDraw.Draw(halo)
    arc(hd, (292, 108, 478, 168), 0, 360, (255, 206, 80, 150), 22)
    arc(hd, (292, 108, 478, 168), 0, 360, (255, 226, 120, 255), 12)
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(sc(2))))


def finish(img):
    # vignette
    vig = Image.new("L", (SS, SS), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box((-180, -180, 1204, 1204)), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
    dark = Image.new("RGBA", (SS, SS), (52, 30, 16, 255))
    img.paste(dark, (0, 0), vig.point(lambda v: 255 - v).point(lambda v: v * 70 // 255))
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    # No full-frame grain: per-pixel noise defeats PNG compression and
    # pushed the file past 1 MiB. The flat illustration palette quantizes
    # cleanly to 256 adaptive colours with no dithering, keeping the
    # PNG deterministically well under 1 MiB.
    return out.quantize(colors=256, method=Image.MEDIANCUT,
                        dither=Image.Dither.NONE)


def main():
    img = Image.new("RGBA", (SS, SS), (250, 231, 196, 255))
    draw_kitchen(img)
    draw_table(img)
    draw_newspaper_and_plate(img)
    draw_spill(img)
    draw_cat(img)
    draw_mug(img)
    out = finish(img)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
