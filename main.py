#!/usr/bin/env python3
"""
Cutest Cat Photo Contest — entry program.

Generates a cute kitten portrait illustration and writes it to
/output/entry.png (PNG, at most 1024x1024 px, under 1 MiB).

The picture is drawn from scratch with Pillow: a big-eyed ginger kitten
sitting on a soft rug with a ball of yarn, in a warm, sunny room.
No external assets, no network — everything is procedural.
"""

import os
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

OUT_PATH = os.environ.get("OUTPUT_PATH", "/output/entry.png")
MAX_BYTES = 1_048_576          # gate: at most 1 MiB
MAX_SIDE = 1024                # gate: at most 1024 x 1024 px
SCALE = 2                      # draw at 2x, downscale for smooth edges
W = H = 1024 * SCALE           # working canvas: 2048 x 2048
CX = W // 2                    # horizontal centre

random.seed(7)

# Palette — warm, soft, sunny
CREAM_TOP = (255, 243, 224, 255)
PEACH_BOT = (255, 222, 190, 255)
GLOW = (255, 250, 235, 255)
FUR = (242, 166, 90, 255)          # ginger
FUR_DARK = (214, 130, 55, 255)     # ginger shadow
FUR_DEEP = (183, 102, 38, 255)     # outline / deep shadow
FUR_LIGHT = (252, 205, 140, 255)   # light ginger
CREAM_FUR = (255, 236, 205, 255)   # muzzle / chest / belly
PINK = (244, 150, 160, 255)        # inner ear / nose
PINK_DEEP = (228, 110, 125, 255)
BLUSH = (245, 160, 150, 255)
EYE_AMBER = (226, 148, 42, 255)
EYE_AMBER_DARK = (176, 102, 18, 255)
BROWN = (94, 58, 34, 255)          # outlines, pupils, text
RUG = (233, 178, 150, 255)
RUG_INNER = (245, 205, 180, 255)
YARN = (214, 74, 84, 255)
YARN_DARK = (170, 48, 60, 255)


def A(color, alpha):
    """Return an RGBA colour with the given alpha (palette colours are RGBA)."""
    return color[:3] + (alpha,)


# ---------------------------------------------------------------------------
# Small drawing helpers (all work on RGBA layers)
# ---------------------------------------------------------------------------

def new_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def blur(layer, radius):
    return layer.filter(ImageFilter.GaussianBlur(radius))


def paste(base, layer):
    base.alpha_composite(layer)


def ellipse(draw, box, fill=None, outline=None, width=1):
    draw.ellipse(box, fill=fill, outline=outline, width=width)


def poly(draw, points, fill=None, outline=None):
    draw.polygon(points, fill=fill, outline=outline)


def soft_ellipse(base, box, color, blur_radius):
    """A blurred ellipse — for glows, shadows and blush."""
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=color)
    paste(base, blur(layer, blur_radius))


def arc(draw, box, start, end, fill, width):
    draw.arc(box, start, end, fill=fill, width=width)


def rr(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=outline, width=width)


def catmull(points, n=24):
    """Smooth a polyline through points (Catmull-Rom -> many points)."""
    pts = [points[0]] + points + [points[-1]]
    out = []
    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(points[-1])
    return out


# ---------------------------------------------------------------------------
# Background: warm gradient, sun glow, soft bokeh, rug
# ---------------------------------------------------------------------------

def draw_background(img):
    # Vertical gradient cream -> peach.
    top = Image.new("RGBA", (1, H))
    px = top.load()
    for y in range(H):
        t = y / (H - 1)
        px[0, y] = tuple(
            int(CREAM_TOP[i] + (PEACH_BOT[i] - CREAM_TOP[i]) * t)
            for i in range(3)) + (255,)
    top = top.resize((W, H))
    paste(img, top)

    # Big soft sun glow behind the kitten's head.
    glow = new_layer()
    d = ImageDraw.Draw(glow)
    d.ellipse((CX - 600, 90, CX + 600, 1090), fill=(255, 252, 240, 170))
    paste(img, blur(glow, 130))

    # Soft bokeh dots, warm and faint.
    bokeh = new_layer()
    d = ImageDraw.Draw(bokeh)
    for _ in range(26):
        x = random.randint(60, W - 60)
        y = random.randint(60, H - 500)
        r = random.randint(14, 70)
        alpha = random.randint(18, 55)
        col = random.choice([(255, 255, 255), (255, 214, 170),
                             (255, 190, 140)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (alpha,))
    paste(img, blur(bokeh, 18))

    # Tiny sparkles near the top.
    spark = new_layer()
    d = ImageDraw.Draw(spark)
    for (x, y, s) in [(300, 260, 26), (1760, 330, 20), (1620, 170, 16),
                      (430, 130, 14), (1880, 620, 18), (180, 700, 16)]:
        d.line((x - s, y, x + s, y), fill=(255, 255, 255, 150), width=5)
        d.line((x, y - s, x, y + s), fill=(255, 255, 255, 150), width=5)
    paste(img, blur(spark, 4))

    # Rug: big soft oval at the bottom.
    rug = new_layer()
    d = ImageDraw.Draw(rug)
    d.ellipse((150, 1560, W - 150, 2080), fill=A(RUG, 255))
    d.ellipse((300, 1620, W - 300, 2020), fill=A(RUG_INNER, 255))
    # Stitched dashed edge on the rug.
    for ang in range(0, 360, 6):
        a = math.radians(ang)
        x1 = CX + 800 * math.cos(a)
        y1 = 1820 + 235 * math.sin(a)
        x2 = CX + 830 * math.cos(a)
        y2 = 1820 + 258 * math.sin(a)
        d.line((x1, y1, x2, y2), fill=(255, 255, 255, 110), width=7)
    paste(img, rug)
    # Soft shadow under the rug's top edge.
    soft_ellipse(img, (260, 1500, W - 260, 1700), (190, 110, 70, 60), 40)


# ---------------------------------------------------------------------------
# Yarn ball + loose thread (right side, by the kitten's paw)
# ---------------------------------------------------------------------------

def draw_yarn(img):
    bx, by, br = 1560, 1690, 150
    ball = new_layer()
    d = ImageDraw.Draw(ball)
    # Drop shadow.
    d.ellipse((bx - br - 10, by + br - 55, bx + br + 30, by + br + 25),
              fill=(150, 80, 50, 70))
    # Ball body with a radial-ish shade: base, dark crescent, light spot.
    d.ellipse((bx - br, by - br, bx + br, by + br), fill=A(YARN, 255))
    d.pieslice((bx - br, by - br, bx + br, by + br), 300, 60,
               fill=A(YARN_DARK, 255))
    d.ellipse((bx - br + 28, by - br + 22, bx - br + 118, by - br + 112),
              fill=(255, 140, 150, 220))
    # Wound-thread arcs.
    for i, (s, e) in enumerate([(10, 150), (60, 210), (120, 280), (180, 330),
                               (230, 20), (290, 110)]):
        inset = 12 + i * 8
        arc(d, (bx - br + inset, by - br + inset, bx + br - inset,
                by + br - inset), s, e, fill=(150, 40, 52, 200), width=9)
    paste(img, blur(ball, 2))

    # Loose thread curving from the ball to the kitten's paw.
    thread = new_layer()
    d = ImageDraw.Draw(thread)
    pts = catmull([(bx - br + 10, by + 40), (1330, 1810), (1180, 1760),
                   (1085, 1830), (1010, 1790)])
    d.line(pts, fill=A(YARN_DARK, 255), width=10, joint="curve")
    paste(img, thread)


# ---------------------------------------------------------------------------
# Butterfly (tiny, top-left — a little charm, kept far from the cat)
# ---------------------------------------------------------------------------

def draw_butterfly(img):
    bx, by = 330, 420
    bf = new_layer()
    d = ImageDraw.Draw(bf)
    # Wings: soft orange, upper bigger than lower.
    d.ellipse((bx - 95, by - 70, bx - 8, by + 5), fill=(255, 176, 92, 235))
    d.ellipse((bx + 8, by - 70, bx + 95, by + 5), fill=(255, 176, 92, 235))
    d.ellipse((bx - 70, by + 5, bx - 8, by + 55), fill=(250, 150, 110, 235))
    d.ellipse((bx + 8, by + 5, bx + 70, by + 55), fill=(250, 150, 110, 235))
    # Wing dots.
    d.ellipse((bx - 78, by - 52, bx - 38, by - 12), fill=(255, 240, 220, 220))
    d.ellipse((bx + 38, by - 52, bx + 78, by - 12), fill=(255, 240, 220, 220))
    # Body + antennae.
    rr(d, (bx - 9, by - 55, bx + 9, by + 55), 9, fill=A(BROWN, 255))
    d.line((bx - 5, by - 55, bx - 34, by - 105), fill=A(BROWN, 255), width=6)
    d.line((bx + 5, by - 55, bx + 34, by - 105), fill=A(BROWN, 255), width=6)
    d.ellipse((bx - 42, by - 112, bx - 26, by - 96), fill=A(BROWN, 255))
    d.ellipse((bx + 26, by - 112, bx + 42, by - 96), fill=A(BROWN, 255))
    paste(img, blur(bf, 2))


# ---------------------------------------------------------------------------
# The kitten
# ---------------------------------------------------------------------------

def draw_tail(img):
    # Tail lying flat on the rug, curled around the body's right side —
    # the natural pose for a sitting kitten. Low and horizontal so it
    # reads as a tail, not a separate object.
    tail = new_layer()
    d = ImageDraw.Draw(tail)
    pts = catmull([(1380, 1790), (1580, 1820), (1700, 1890), (1720, 1960),
                   (1650, 2000)])
    # Thick outline first (darker), then the fur-coloured core.
    d.line(pts, fill=A(FUR_DEEP, 255), width=132, joint="curve")
    d.line(pts, fill=A(FUR, 255), width=100, joint="curve")
    # Rounded tip.
    d.ellipse((1650 - 50, 2000 - 50, 1650 + 50, 2000 + 50), fill=A(FUR, 255))
    # One subtle stripe near the tip.
    d.ellipse((1670, 1900, 1740, 1950), fill=A(FUR_DARK, 140))
    paste(img, blur(tail, 3))


def draw_body(img):
    body = new_layer()
    d = ImageDraw.Draw(body)
    # Haunches (wide sitting base).
    d.ellipse((600, 1180, 1450, 1830), fill=A(FUR, 255))
    # Chest rising to the neck.
    d.ellipse((760, 950, 1290, 1560), fill=A(FUR, 255))
    # Cream belly / chest patch.
    d.ellipse((830, 1150, 1220, 1800), fill=A(CREAM_FUR, 255))
    # Soft side shading (light from upper left).
    shade = new_layer()
    sd = ImageDraw.Draw(shade)
    sd.ellipse((1150, 1000, 1500, 1850), fill=(160, 80, 30, 55))
    paste(body, blur(shade, 60))
    # No back stripes: blurred stripe blobs read as dirt spots on fur.
    paste(img, body)

    # Front paws, tucked together at the bottom centre.
    paws = new_layer()
    d = ImageDraw.Draw(paws)
    # Left paw (viewer left) slightly forward.
    d.ellipse((880, 1560, 1060, 1790), fill=A(FUR, 255))
    d.ellipse((990, 1560, 1170, 1790), fill=A(FUR, 255))
    # Cream toe tips.
    d.ellipse((905, 1680, 1035, 1790), fill=A(CREAM_FUR, 255))
    d.ellipse((1015, 1680, 1145, 1790), fill=A(CREAM_FUR, 255))
    # Toe lines.
    for x in (950, 1000, 1060, 1110):
        d.line((x, 1700, x, 1775), fill=A(FUR_DEEP, 160), width=6)
    # Tiny pink toe beans on the front paw.
    d.ellipse((935, 1735, 975, 1770), fill=A(PINK, 220))
    d.ellipse((1080, 1735, 1120, 1770), fill=A(PINK, 220))
    paste(img, blur(paws, 2))


def draw_ear(img, cx, mirror):
    """One ear: outer triangle, darker edge, pink inner ear."""
    ear = new_layer()
    d = ImageDraw.Draw(ear)
    s = -1 if mirror else 1
    tip = (cx + s * 60, 300)
    base_l = (cx - 190, 640)
    base_r = (cx + 210, 620)
    poly(d, [tip, base_l, base_r], fill=A(FUR_DEEP, 255))
    # Fur-coloured core, slightly inset.
    tip2 = (cx + s * 55, 330)
    poly(d, [tip2, (cx - 155, 620), (cx + 175, 600)], fill=A(FUR, 255))
    # Pink inner ear.
    tip3 = (cx + s * 45, 380)
    poly(d, [tip3, (cx - 105, 600), (cx + 120, 585)], fill=A(PINK, 255))
    d.ellipse((cx - 70, 500, cx + 80, 610), fill=A(PINK_DEEP, 120))
    paste(img, blur(ear, 3))


def draw_head(img):
    head = new_layer()
    d = ImageDraw.Draw(head)
    # Main head: wide, round, big kitten cheeks.
    d.ellipse((CX - 430, 420, CX + 430, 1230), fill=A(FUR, 255))
    d.ellipse((CX - 380, 700, CX - 60, 1150), fill=A(FUR, 255))   # left cheek
    d.ellipse((CX + 60, 700, CX + 380, 1150), fill=A(FUR, 255))   # right cheek
    # Cream muzzle area.
    d.ellipse((CX - 250, 880, CX + 250, 1240), fill=A(CREAM_FUR, 255))
    # Forehead tabby stripes: short, thin, slightly curved strokes.
    stripes = new_layer()
    sd = ImageDraw.Draw(stripes)
    for (x0, y0, x1, y1) in [(CX - 170, 500, CX - 150, 640),
                             (CX - 10, 480, CX, 630),
                             (CX + 150, 500, CX + 170, 640)]:
        pts = catmull([(x0, y0), ((x0 + x1) // 2, (y0 + y1) // 2),
                       (x1, y1)])
        sd.line(pts, fill=A(FUR_DARK, 130), width=22, joint="curve")
    # Cheek stripes: two short strokes per cheek.
    for side in (-1, 1):
        for (y, tilt) in [(830, -14), (900, 10)]:
            x0 = CX + side * 330
            sd.line([(x0, y), (x0 + side * 80, y + tilt)],
                    fill=A(FUR_DARK, 110), width=18)
    paste(head, blur(stripes, 8))
    # Gentle top-light shading.
    soft_ellipse(head, (CX - 430, 420, CX + 430, 700), (255, 235, 200, 70), 60)
    soft_ellipse(head, (CX + 200, 700, CX + 430, 1230), (160, 80, 30, 45), 70)
    paste(img, head)


def draw_eye(img, ex, ey, r):
    """One huge, glossy kitten eye."""
    eye = new_layer()
    d = ImageDraw.Draw(eye)
    # Soft socket shadow above the eye.
    d.ellipse((ex - r - 25, ey - r - 45, ex + r + 25, ey - r + 55),
              fill=(200, 120, 60, 60))
    # Eye white (barely visible — kittens' eyes are mostly iris).
    d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 252, 245, 255))
    # Iris: amber with darker rim and lighter inner ring.
    d.ellipse((ex - r + 8, ey - r + 8, ex + r - 8, ey + r - 8),
              fill=A(EYE_AMBER_DARK, 255))
    d.ellipse((ex - r + 20, ey - r + 20, ex + r - 20, ey + r - 20),
              fill=A(EYE_AMBER, 255))
    d.ellipse((ex - r + 42, ey - r + 42, ex + r - 42, ey + r - 42),
              fill=(240, 175, 70, 255))
    # Iris radial flecks.
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        x1 = ex + (r - 55) * math.cos(a)
        y1 = ey + (r - 55) * math.sin(a)
        x2 = ex + (r - 22) * math.cos(a)
        y2 = ey + (r - 22) * math.sin(a)
        d.line((x1, y1, x2, y2), fill=(200, 120, 30, 160), width=7)
    # Pupil: tall dark oval, slightly above centre (looking up, curious).
    d.ellipse((ex - 34, ey - 78, ex + 34, ey + 78), fill=(30, 18, 10, 255))
    # Catchlights: one big, one small — the sparkle that sells the cuteness.
    d.ellipse((ex - 62, ey - 68, ex - 2, ey - 8), fill=(255, 255, 255, 255))
    d.ellipse((ex + 28, ey + 38, ex + 58, ey + 68), fill=(255, 255, 255, 230))
    # Upper lid line + tiny lashes at the outer corner.
    arc(d, (ex - r - 6, ey - r - 6, ex + r + 6, ey + r + 6), 200, 340,
        fill=A(BROWN, 255), width=12)
    for (dx, dy, lx, ly) in [(-r - 4, -r + 30, -r - 34, -r + 6),
                             (-r + 6, -r + 8, -r - 18, -r - 22)]:
        d.line((ex + dx, ey + dy, ex + lx, ey + ly),
               fill=A(BROWN, 255), width=8)
    paste(img, blur(eye, 1))


def draw_face(img):
    # Blush cheeks (soft, blurred).
    soft_ellipse(img, (CX - 400, 950, CX - 180, 1100), A(BLUSH, 90), 45)
    soft_ellipse(img, (CX + 180, 950, CX + 400, 1100), A(BLUSH, 90), 45)

    # Eyes: big, high on the face.
    draw_eye(img, CX - 195, 800, 118)
    draw_eye(img, CX + 195, 800, 118)

    face = new_layer()
    d = ImageDraw.Draw(face)
    # Nose: tiny pink rounded triangle.
    poly(d, [(CX - 52, 968), (CX + 52, 968), (CX, 1042)],
         fill=A(PINK_DEEP, 255))
    d.ellipse((CX - 52, 955, CX + 52, 1000), fill=A(PINK, 255))
    # Philtrum + mouth: little "w" smile.
    d.line((CX, 1042, CX, 1090), fill=A(BROWN, 220), width=9)
    arc(d, (CX - 78, 1062, CX, 1140), 10, 170, fill=A(BROWN, 220), width=9)
    arc(d, (CX, 1062, CX + 78, 1140), 10, 170, fill=A(BROWN, 220), width=9)
    # Chin tuft.
    d.ellipse((CX - 40, 1120, CX + 40, 1160), fill=A(CREAM_FUR, 255))
    paste(img, blur(face, 2))

    # Whiskers: fine, light, fanning out.
    wh = new_layer()
    d = ImageDraw.Draw(wh)
    for side in (-1, 1):
        for i, (dy, droop) in enumerate([(-40, -30), (10, 10), (60, 55)]):
            x0 = CX + side * 210
            y0 = 1010 + dy
            x1 = CX + side * 470
            y1 = y0 + droop + (i - 1) * 12
            pts = catmull([(x0, y0), (CX + side * 340, y0 + droop // 2),
                           (x1, y1)])
            d.line(pts, fill=(255, 255, 255, 210), width=7, joint="curve")
    paste(img, blur(wh, 2))


def draw_caption(img):
    """Small name caption — gives the cat a personality, kept unobtrusive."""
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 46)
    except OSError:
        font = ImageFont.load_default()
    cap = new_layer()
    d = ImageDraw.Draw(cap)
    text = "Milo — my own little sunshine"
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    d.text((CX - tw // 2, 1930), text, font=font, fill=(122, 74, 44, 235))
    paste(img, cap)


# ---------------------------------------------------------------------------
# Assemble, downscale, save within the gate limits
# ---------------------------------------------------------------------------

def build_image():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_background(img)
    draw_butterfly(img)
    draw_tail(img)
    draw_body(img)
    draw_ear(img, CX - 300, mirror=False)
    draw_ear(img, CX + 300, mirror=True)
    draw_head(img)
    draw_face(img)
    draw_yarn(img)
    draw_caption(img)
    return img.convert("RGB")


def save_within_limits(img):
    """Save at the largest size that fits the gate (<=1024px, <=1 MiB)."""
    for side in (1024, 960, 896, 832, 768):
        out = img.resize((side, side), Image.LANCZOS)
        out.save("/tmp/_cat_probe.png", format="PNG", optimize=True)
        size = os.path.getsize("/tmp/_cat_probe.png")
        if size <= MAX_BYTES:
            return out, side, size
    raise RuntimeError("could not fit image under 1 MiB")


def main():
    img = build_image()
    out, side, size = save_within_limits(img)
    os.makedirs(os.path.dirname(OUT_PATH) or ".", exist_ok=True)
    out.save(OUT_PATH, format="PNG", optimize=True)
    os.chmod(OUT_PATH, 0o644)
    print(f"wrote {OUT_PATH}: {side}x{side} PNG, {size} bytes")


if __name__ == "__main__":
    main()
