#!/usr/bin/env python3
"""Generate the 8 shots of 'Astral Age' as still frames.

Original procedural art: every pixel is drawn here from scratch with
PIL + numpy - nebula skies, chrome geometry, glowing sigils and one
hooded traveller who opens the video and is remembered by the last shot.
No borrowed images, no stock, no real people.

Outputs still-0.png .. still-7.png (1440x2560) in the repo root.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1440, 2560
OUT = "still-{}.png"


def vgrad(stops):
    """Vertical gradient. stops: list of (pos 0..1, (r,g,b))."""
    ys = np.linspace(0, 1, H)
    img = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        xs = [s[0] for s in stops]
        vs = [s[1][c] for s in stops]
        img[:, :, c] = np.interp(ys, xs, vs)[:, None]
    return Image.fromarray(img.astype(np.uint8), "RGB")


def add_blobs(base, seed, blobs, palette):
    """Soft glowing nebula blobs, drawn small then upscaled + blurred."""
    rng = random.Random(seed)
    small = Image.new("RGB", (W // 4, H // 4), (0, 0, 0))
    d = ImageDraw.Draw(small, "RGBA")
    for _ in range(blobs):
        cx = rng.uniform(0, W // 4)
        cy = rng.uniform(0, H // 4)
        rx = rng.uniform(40, 160)
        ry = rng.uniform(30, 120)
        col = rng.choice(palette)
        a = rng.randint(40, 110)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col + (a,))
    small = small.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(60))
    return Image.blend(base, Image.fromarray(
        np.clip(np.asarray(base, dtype=np.float32)
                + np.asarray(small, dtype=np.float32) * 0.9, 0, 255).astype(np.uint8)), 0.55)


def add_stars(img, seed, n=420):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(n):
        x = rng.uniform(0, W)
        y = rng.uniform(0, H)
        r = rng.uniform(0.6, 2.4)
        b = rng.randint(140, 255)
        tint = rng.choice([(255, 255, 255), (200, 220, 255), (255, 220, 240),
                           (255, 240, 200)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=tint + (b,))
        if r > 1.9:
            d.line([x - r * 4, y, x + r * 4, y], fill=tint + (90,), width=1)
            d.line([x, y - r * 4, x, y + r * 4], fill=tint + (90,), width=1)
    return img


def glow_circle(img, cx, cy, r, color, blur=40, alpha=200):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)
    return img


def poly_gradient(base, poly, stops):
    """Fill a polygon with a vertical metallic gradient."""
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    grad = vgrad(stops)
    base.paste(grad, (0, 0), mask)
    return base


def chrome_stops():
    return [(0.0, (235, 240, 250)), (0.25, (120, 130, 150)),
            (0.45, (250, 250, 255)), (0.6, (70, 80, 105)),
            (0.8, (200, 210, 230)), (1.0, (40, 45, 70))]


def draw_sigil(d, cx, cy, r, color, width=5):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=width)
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              outline=color, width=max(2, width - 2))
    for k in range(12):
        a = math.pi * 2 * k / 12
        x1 = cx + math.cos(a) * r * 0.78
        y1 = cy + math.sin(a) * r * 0.78
        x2 = cx + math.cos(a) * r * 0.98
        y2 = cy + math.sin(a) * r * 0.98
        d.line([x1, y1, x2, y2], fill=color, width=max(2, width - 2))
    for k in range(5):
        a = math.pi * 2 * k / 5 - math.pi / 2
        x = cx + math.cos(a) * r * 0.5
        y = cy + math.sin(a) * r * 0.5
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=color)


def sigil_glow(img, cx, cy, r, color):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_sigil(ImageDraw.Draw(layer), cx, cy, r, color + (255,), width=8)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(2)))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(14)))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([cx - r, cy - r, cx + r, cy + r],
                                 outline=color + (130,), width=30)
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(30)))
    return img


def draw_traveller(img, cx, feet_y, s, rim=(150, 200, 255), robe=(16, 10, 34),
                   staff=False, orb_color=(140, 240, 255)):
    """Hooded traveller silhouette, height ~ s px, feet at feet_y."""
    top = feet_y - s
    d = ImageDraw.Draw(img, "RGBA")
    # rim light: same cloak shifted a few px toward the light
    cloak = [(cx - 0.16 * s, feet_y), (cx - 0.20 * s, feet_y - 0.55 * s),
             (cx - 0.13 * s, feet_y - 0.82 * s), (cx - 0.10 * s, feet_y - 0.92 * s),
             (cx, top), (cx + 0.10 * s, feet_y - 0.92 * s),
             (cx + 0.13 * s, feet_y - 0.82 * s), (cx + 0.20 * s, feet_y - 0.55 * s),
             (cx + 0.16 * s, feet_y)]
    rim_poly = [(x + 7, y) for x, y in cloak]
    d.polygon(rim_poly, fill=rim + (255,))
    d.polygon(cloak, fill=robe + (255,))
    # hood
    d.ellipse([cx - 0.115 * s, top - 0.02 * s, cx + 0.115 * s, top + 0.20 * s],
              fill=robe + (255,))
    # face shadow with a faint starlit glint
    d.ellipse([cx - 0.06 * s, top + 0.05 * s, cx + 0.06 * s, top + 0.16 * s],
              fill=(4, 2, 10, 255))
    d.ellipse([cx - 0.028 * s, top + 0.09 * s, cx - 0.008 * s, top + 0.11 * s],
              fill=(190, 230, 255, 220))
    d.ellipse([cx + 0.008 * s, top + 0.09 * s, cx + 0.028 * s, top + 0.11 * s],
              fill=(190, 230, 255, 220))
    # cloak fold lines
    for f in (-0.07, 0.0, 0.07):
        d.line([cx + f * s, feet_y - 0.55 * s, cx + f * s * 0.8, feet_y - 0.06 * s],
               fill=(40, 26, 70, 255), width=4)
    if staff:
        sx = cx + 0.24 * s
        d.line([sx, feet_y - 0.02 * s, sx, top - 0.10 * s],
               fill=(90, 70, 50, 255), width=10)
        glow_circle(img, sx, top - 0.16 * s, 60, orb_color, blur=30)
        d.ellipse([sx - 26, top - 0.16 * s - 26, sx + 26, top - 0.16 * s + 26],
                  fill=(235, 250, 255, 255))
    return img


def ground(img, y, color=(10, 6, 24)):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, y, W, H], fill=color + (255,))
    return img


def finish(img, seed):
    """Airbrush vignette + faint scanlines + grain for the 80s finish."""
    rng = random.Random(seed + 999)
    img = img.convert("RGB")
    vig = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vig)
    dv.ellipse([-W * 0.25, -H * 0.2, W * 1.25, H * 1.2], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(220))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    img = Image.composite(img, black, vig.point(lambda v: 200 + v // 5))
    arr = np.asarray(img).astype(np.int16)
    noise = rng.randint(-7, 8, size=(H, W, 1)) if False else None
    n = np.random.RandomState(seed).randint(-6, 7, size=(H, W, 1))
    arr = np.clip(arr + n, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def shot0():
    img = vgrad([(0, (8, 4, 30)), (0.45, (48, 16, 88)), (0.75, (120, 40, 110)),
                 (1, (16, 8, 34))])
    img = add_blobs(img, 11, 9, [(150, 60, 180), (60, 120, 200), (220, 90, 140)])
    img = add_stars(img, 11).convert("RGBA")
    # ringed chrome planet low on the horizon
    glow_circle(img, W * 0.72, H * 0.60, 300, (255, 120, 190), blur=60)
    d = ImageDraw.Draw(img, "RGBA")
    poly_gradient(img, [(W * 0.55, H * 0.60), (W * 0.89, H * 0.60),
                        (W * 0.80, H * 0.66), (W * 0.64, H * 0.66)],
                   chrome_stops())
    d.ellipse([W * 0.58, H * 0.545, W * 0.86, H * 0.665], fill=(235, 225, 245, 255))
    d.ellipse([W * 0.50, H * 0.60, W * 0.94, H * 0.63], outline=(255, 200, 230, 200),
              width=8)
    ground(img, H * 0.78)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([0, H * 0.78, W, H * 0.78], fill=(255, 140, 200, 120), width=4)
    img = sigil_glow(img, W * 0.5, H * 0.28, 210, (170, 245, 255))
    draw_traveller(img, W * 0.5, H * 0.90, 700, staff=True)
    return finish(img, 11)


def shot1():
    img = vgrad([(0, (20, 6, 44)), (0.5, (110, 30, 110)), (1, (30, 8, 40))])
    img = add_blobs(img, 22, 8, [(200, 80, 160), (90, 60, 190)])
    img = add_stars(img, 22).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # chrome obelisks
    for cx, hgt, wd in [(0.12, 900, 130), (0.30, 1250, 170), (0.78, 1100, 150),
                        (0.92, 750, 110)]:
        x = W * cx
        poly_gradient(img, [(x - wd, H * 0.82), (x - wd * 0.55, H * 0.82 - hgt),
                            (x + wd * 0.55, H * 0.82 - hgt), (x + wd, H * 0.82)],
                      chrome_stops())
    ground(img, H * 0.82)
    # glowing crystals
    for cx, hgt, col in [(0.42, 260, (120, 240, 255)), (0.60, 340, (255, 130, 220)),
                         (0.68, 200, (150, 255, 200))]:
        x = W * cx
        glow_circle(img, x, H * 0.82 - hgt * 0.5, 90, col, blur=30)
        d.polygon([(x - 55, H * 0.82), (x, H * 0.82 - hgt), (x + 55, H * 0.82)],
                  fill=col + (230,))
    draw_traveller(img, W * 0.5, H * 0.88, 880)
    return finish(img, 22)


def shot2():
    img = vgrad([(0, (6, 4, 26)), (0.5, (60, 20, 100)), (1, (10, 6, 30))])
    img = add_blobs(img, 33, 7, [(160, 70, 200), (60, 140, 220)])
    img = add_stars(img, 33).convert("RGBA")
    # traveller close-up holding a glowing orb
    cx, feet_y, s = W * 0.5, H * 0.94, 1050
    d = ImageDraw.Draw(img, "RGBA")
    glow_circle(img, cx, H * 0.62, 260, (140, 230, 255), blur=70)
    ground(img, H * 0.90)
    draw_traveller(img, cx, feet_y, s)
    # orb held at the chest, in front of the cloak
    glow_circle(img, cx, H * 0.62, 130, (160, 240, 255), blur=40)
    d.ellipse([cx - 70, H * 0.62 - 70, cx + 70, H * 0.62 + 70],
              fill=(240, 250, 255, 255))
    d.ellipse([cx - 40, H * 0.62 - 40, cx + 10, H * 0.62 + 10],
              fill=(255, 255, 255, 255))
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        x1 = cx + math.cos(a) * 150
        y1 = H * 0.62 + math.sin(a) * 150
        x2 = cx + math.cos(a) * 200
        y2 = H * 0.62 + math.sin(a) * 200
        d.line([x1, y1, x2, y2], fill=(180, 240, 255, 230), width=5)
    img = sigil_glow(img, W * 0.20, H * 0.24, 120, (255, 150, 220))
    img = sigil_glow(img, W * 0.82, H * 0.30, 100, (150, 255, 220))
    return finish(img, 33)


def shot3():
    img = vgrad([(0, (4, 8, 40)), (0.5, (30, 60, 140)), (1, (8, 10, 36))])
    img = add_blobs(img, 44, 8, [(70, 110, 220), (150, 80, 200)])
    img = add_stars(img, 44).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # astral sea
    d.rectangle([0, H * 0.72, W, H], fill=(14, 22, 58, 255))
    for k in range(26):
        y = H * (0.74 + 0.24 * k / 26)
        d.line([0, y, W, y], fill=(90, 140, 255, 60), width=2)
    # floating chrome pyramid
    px, py = W * 0.5, H * 0.34
    glow_circle(img, px, py, 320, (120, 200, 255), blur=70)
    poly_gradient(img, [(px - 380, py + 260), (px, py - 280), (px + 380, py + 260)],
                  chrome_stops())
    d.line([px - 380, py + 260, px + 380, py + 260], fill=(240, 245, 255, 255), width=6)
    d.line([px, py - 280, px, py + 260], fill=(255, 255, 255, 180), width=4)
    img = sigil_glow(img, px, py - 60, 150, (160, 240, 255))
    draw_traveller(img, W * 0.5, H * 0.90, 620)
    return finish(img, 44)


def shot4():
    img = vgrad([(0, (10, 4, 34)), (0.5, (90, 30, 130)), (1, (20, 6, 40))])
    img = add_blobs(img, 55, 9, [(220, 90, 160), (80, 80, 200), (255, 170, 90)])
    img = add_stars(img, 55).convert("RGBA")
    # star gate: ring of light
    cx, cy, r = W * 0.5, H * 0.40, 430
    glow_circle(img, cx, cy, r + 120, (255, 170, 120), blur=80)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 220, 170, 255), width=22)
    d.ellipse([cx - r + 40, cy - r + 40, cx + r - 40, cy + r - 40],
              outline=(255, 190, 120, 160), width=8)
    for k in range(16):
        a = math.pi * 2 * k / 16
        x1 = cx + math.cos(a) * (r + 30)
        y1 = cy + math.sin(a) * (r + 30)
        x2 = cx + math.cos(a) * (r + 70)
        y2 = cy + math.sin(a) * (r + 70)
        d.line([x1, y1, x2, y2], fill=(255, 210, 150, 220), width=6)
    # swirling nebula inside the gate
    glow_circle(img, cx, cy, 200, (255, 140, 190), blur=50)
    ground(img, H * 0.82)
    draw_traveller(img, W * 0.5, H * 0.88, 800)
    return finish(img, 55)


def shot5():
    img = vgrad([(0, (4, 14, 34)), (0.45, (20, 70, 110)), (1, (6, 12, 30))])
    img = add_blobs(img, 66, 8, [(60, 160, 220), (90, 220, 190)])
    img = add_stars(img, 66).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # giant glowing crystals
    for cx, hgt, wd, col in [(0.14, 700, 150, (90, 220, 255)),
                             (0.30, 1000, 190, (140, 240, 255)),
                             (0.86, 850, 170, (120, 255, 220)),
                             (0.68, 520, 130, (170, 200, 255))]:
        x = W * cx
        glow_circle(img, x, H * 0.85 - hgt * 0.55, 130, col, blur=40)
        d.polygon([(x - wd, H * 0.88), (x - wd * 0.3, H * 0.88 - hgt),
                   (x + wd * 0.5, H * 0.88 - hgt * 0.85), (x + wd, H * 0.88)],
                  fill=col + (235,))
        d.line([x - wd * 0.3, H * 0.88 - hgt, x - wd * 0.3 + 30, H * 0.88],
               fill=(255, 255, 255, 200), width=5)
    ground(img, H * 0.88)
    draw_traveller(img, W * 0.5, H * 0.92, 760, staff=True)
    return finish(img, 66)


def shot6():
    img = vgrad([(0, (12, 4, 30)), (0.5, (70, 24, 110)), (1, (14, 8, 34))])
    img = add_blobs(img, 77, 8, [(180, 80, 200), (255, 150, 90)])
    img = add_stars(img, 77).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # chrome monolith
    mx = W * 0.5
    poly_gradient(img, [(mx - 200, H * 0.80), (mx - 150, H * 0.16),
                        (mx + 150, H * 0.16), (mx + 200, H * 0.80)],
                  chrome_stops())
    d.line([mx - 150, H * 0.16, mx + 150, H * 0.16], fill=(255, 255, 255, 255), width=6)
    # igniting sigil on the monolith
    img = sigil_glow(img, mx, H * 0.42, 210, (255, 190, 120))
    glow_circle(img, mx, H * 0.42, 260, (255, 180, 100), blur=60)
    ground(img, H * 0.80)
    draw_traveller(img, W * 0.30, H * 0.86, 700)
    return finish(img, 77)


def shot7():
    # Finale: same framing as shot 0, the traveller remembered - staff
    # raised, orb blazing, dawn light breaking over the nebula.
    img = vgrad([(0, (14, 6, 40)), (0.45, (90, 30, 120)), (0.75, (200, 90, 130)),
                 (1, (30, 10, 44))])
    img = add_blobs(img, 88, 9, [(220, 110, 180), (100, 150, 230), (255, 190, 120)])
    img = add_stars(img, 88).convert("RGBA")
    glow_circle(img, W * 0.72, H * 0.60, 320, (255, 170, 140), blur=60)
    d = ImageDraw.Draw(img, "RGBA")
    poly_gradient(img, [(W * 0.55, H * 0.60), (W * 0.89, H * 0.60),
                        (W * 0.80, H * 0.66), (W * 0.64, H * 0.66)],
                   chrome_stops())
    d.ellipse([W * 0.58, H * 0.545, W * 0.86, H * 0.665], fill=(245, 235, 250, 255))
    d.ellipse([W * 0.50, H * 0.60, W * 0.94, H * 0.63], outline=(255, 210, 230, 220),
              width=8)
    ground(img, H * 0.78)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([0, H * 0.78, W, H * 0.78], fill=(255, 170, 120, 120), width=4)
    img = sigil_glow(img, W * 0.5, H * 0.28, 210, (255, 215, 150))
    # dawn rays
    for k in range(7):
        a = math.radians(-70 + k * 23)
        x2 = W * 0.5 + math.cos(a) * 1400
        y2 = H * 0.28 + math.sin(a) * 1400
        ImageDraw.Draw(img, "RGBA").line([W * 0.5, H * 0.28, x2, y2],
                                         fill=(255, 220, 170, 26), width=26)
    draw_traveller(img, W * 0.5, H * 0.90, 700, staff=True,
                   orb_color=(255, 210, 130))
    return finish(img, 88)


SHOTS = [shot0, shot1, shot2, shot3, shot4, shot5, shot6, shot7]

if __name__ == "__main__":
    for i, fn in enumerate(SHOTS):
        img = fn()
        img.save(OUT.format(i))
        print("wrote", OUT.format(i), img.size)
