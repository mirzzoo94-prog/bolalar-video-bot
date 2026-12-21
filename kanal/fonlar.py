"""Backgrounds ("places") with a light animated layer: clouds, bubbles, snow, twinkling stars, leaves."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

PLACES = ["meadow", "farm", "ocean", "space", "forest", "winter", "beach", "candy"]
PLACE_NAMES = {"meadow": "a sunny meadow", "farm": "the farm", "ocean": "under the sea", "space": "outer space",
               "forest": "the forest", "winter": "a snowy winter land", "beach": "the beach", "candy": "candy land"}


def _grad(W, H, top, bot):
    g = np.linspace(0, 1, H)[:, None]
    arr = np.array(top)[None, :] * (1 - g) + np.array(bot)[None, :] * g
    return Image.fromarray(np.repeat(arr[:, None, :], W, axis=1).astype(np.uint8), "RGB")


def _hills(d, W, H, cols, base=0.1, amp=0.02, seed=0):
    for k, col in enumerate(cols):
        hgt = base - k * 0.035
        pts = [(x, H * (1 - hgt) + math.sin(x / W * math.pi * 2 + k + seed) * H * amp) for x in range(0, W + 20, 20)]
        d.polygon(pts + [(W, H), (0, H)], fill=col)


@lru_cache(maxsize=16)
def static(place, W, H):
    u = min(W, H)
    rng = random.Random(hash(place) & 0xffff)
    if place == "farm":
        img = _grad(W, H, (190, 230, 255), (230, 245, 255))
        d = ImageDraw.Draw(img)
        _hills(d, W, H, [(150, 210, 110), (125, 190, 90)], 0.14)
        # barn on the right edge
        bx, by, bw, bh = W * 0.86, H * 0.78, u * 0.22, u * 0.18
        d.rectangle([bx - bw / 2, by - bh, bx + bw / 2, by], fill=(200, 60, 50), outline=(130, 35, 30), width=4)
        d.polygon([(bx - bw * .6, by - bh), (bx, by - bh * 1.7), (bx + bw * .6, by - bh)], fill=(160, 45, 40), outline=(110, 30, 25), width=4)
        d.rectangle([bx - bw * .18, by - bh * .6, bx + bw * .18, by], fill=(250, 240, 220))
        # fence
        fy = H * 0.86
        for x in range(0, int(W * 0.75), int(u * 0.06)):
            d.rectangle([x, fy - u * .06, x + u * .015, fy + u * .02], fill=(240, 225, 200), outline=(170, 140, 100), width=2)
        d.rectangle([0, fy - u * .045, W * 0.75, fy - u * .035], fill=(240, 225, 200))
        d.rectangle([0, fy - u * .015, W * 0.75, fy - u * .005], fill=(240, 225, 200))
    elif place == "ocean":
        img = _grad(W, H, (90, 190, 230), (20, 80, 150))
        d = ImageDraw.Draw(img)
        d.rectangle([0, H * 0.9, W, H], fill=(235, 210, 150))
        for k in range(9):
            x = rng.uniform(0, W)
            h = rng.uniform(0.12, 0.25) * H
            pts = [(x + math.sin(i / 2) * u * 0.02, H * 0.92 - i / 12 * h) for i in range(13)]
            d.line(pts, fill=(60, 160, 90), width=int(u * 0.018), joint="curve")
        for k in range(6):
            x, y = rng.uniform(0, W), H * rng.uniform(0.9, 0.97)
            d.ellipse([x - u * .02, y - u * .012, x + u * .02, y + u * .012], fill=(250, 150, 140))
    elif place == "space":
        img = _grad(W, H, (20, 15, 60), (60, 30, 100))
        d = ImageDraw.Draw(img)
        for _ in range(150):
            x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 230))
        px, py, pr = W * 0.88, H * 0.15, u * 0.09
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(250, 170, 90))
        d.arc([px - pr * 1.7, py - pr * .45, px + pr * 1.7, py + pr * .45], 160, 380, fill=(250, 220, 150), width=6)
        d.ellipse([W * .06 - pr * .5, H * .85 - pr * .5, W * .06 + pr * .5, H * .85 + pr * .5], fill=(120, 200, 250))
    elif place == "forest":
        img = _grad(W, H, (200, 240, 220), (160, 215, 170))
        d = ImageDraw.Draw(img)
        for k in range(14):
            x = (k + 0.5) * W / 14 + rng.uniform(-20, 20)
            h = H * rng.uniform(0.25, 0.4)
            base = H * 0.9
            d.rectangle([x - u * .012, base - h * .3, x + u * .012, base], fill=(120, 80, 50))
            col = rng.choice([(60, 150, 80), (50, 130, 70), (80, 170, 90)])
            d.polygon([(x - u * .07, base - h * .25), (x, base - h), (x + u * .07, base - h * .25)], fill=col)
        _hills(d, W, H, [(110, 180, 90), (90, 160, 75)], 0.1)
    elif place == "winter":
        img = _grad(W, H, (190, 215, 245), (230, 240, 255))
        d = ImageDraw.Draw(img)
        _hills(d, W, H, [(250, 252, 255), (235, 242, 252)], 0.14)
        sx, sy = W * 0.88, H * 0.8
        for r, yy in ((u * .06, 0), (u * .045, -u * .09), (u * .032, -u * .16)):
            d.ellipse([sx - r, sy + yy - r, sx + r, sy + yy + r], fill="white", outline=(190, 200, 220), width=3)
        d.polygon([(sx, sy - u * .16), (sx + u * .05, sy - u * .155), (sx, sy - u * .145)], fill=(250, 140, 40))
    elif place == "beach":
        img = _grad(W, H, (130, 210, 250), (200, 240, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([0, H * 0.74, W, H * 0.84], fill=(60, 170, 220))
        d.rectangle([0, H * 0.84, W, H], fill=(245, 220, 160))
        sx, sy, sr = W * 0.12, H * 0.12, u * 0.07
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 215, 60))
        px = W * 0.9
        d.line([(px, H * .95), (px - u * .03, H * .62)], fill=(150, 100, 60), width=int(u * .025))
        for a in range(5):
            ang = math.pi * (0.9 + a * 0.3)
            d.line([(px - u * .03, H * .62), (px - u * .03 + math.cos(ang) * u * .14, H * .62 + math.sin(ang) * u * .07 + u * .04)],
                   fill=(70, 170, 80), width=int(u * .03))
    elif place == "candy":
        img = _grad(W, H, (255, 215, 235), (250, 235, 255))
        d = ImageDraw.Draw(img)
        _hills(d, W, H, [(250, 170, 210), (240, 140, 190)], 0.12)
        for k in range(5):
            x = W * (0.08 + k * 0.21) + rng.uniform(-20, 20)
            d.line([(x, H * .92), (x, H * .78)], fill=(255, 255, 255), width=int(u * .012))
            r = u * .035
            col = rng.choice([(240, 80, 120), (120, 200, 240), (250, 200, 60)])
            d.ellipse([x - r, H * .78 - r, x + r, H * .78 + r], fill=col, outline="white", width=4)
    else:  # meadow
        img = _grad(W, H, (200, 235, 255), (225, 245, 255))
        d = ImageDraw.Draw(img)
        _hills(d, W, H, [(150, 215, 120), (120, 195, 100)], 0.1)
        for _ in range(25):
            x, y = rng.uniform(0, W), H * rng.uniform(0.93, 0.99)
            c = rng.choice([(250, 120, 160), (255, 220, 60), (255, 255, 255)])
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
    return img


@lru_cache(maxsize=4)
def _cloud(w):
    h = int(w * 0.55)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for cx, cy, r in ((.3, .62, .26), (.55, .45, .32), (.75, .62, .22), (.5, .7, .25)):
        d.ellipse([w * (cx - r), h * (cy - r * 1.6), w * (cx + r), h * (cy + r * 1.6)], fill=(255, 255, 255, 210))
    return im


def frame(place, W, H, t):
    img = static(place, W, H).copy()
    u = min(W, H)
    portrait = H > W
    if place in ("meadow", "farm", "beach", "winter", "candy"):
        cw = int(u * 0.28)
        cl = _cloud(cw)
        for k in range(3):
            x = (k * W * 0.42 + t * (18 + k * 9)) % (W + cw) - cw
            y = H * (0.02 + 0.035 * k) if portrait else H * (0.03 + 0.07 * k)
            img.paste(cl, (int(x), int(y)), cl)
    d = ImageDraw.Draw(img)
    if place == "ocean":
        for k in range(18):
            x = (k * 137.5) % W + math.sin(t * 1.5 + k) * 12
            y = H - ((t * (40 + k % 5 * 12) + k * 211) % (H * 1.1))
            r = 4 + k % 4 * 3
            d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 245, 255), width=2)
    elif place == "winter":
        for k in range(40):
            x = (k * 97.3 + math.sin(t + k) * 25) % W
            y = (t * (50 + k % 6 * 10) + k * 173) % H
            r = 3 + k % 3 * 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    elif place == "space":
        for k in range(12):
            x, y = (k * 311.7) % W, (k * 197.3) % H
            s = 3 + 5 * abs(math.sin(t * 2 + k))
            d.line([(x - s, y), (x + s, y)], fill=(255, 250, 200), width=2)
            d.line([(x, y - s), (x, y + s)], fill=(255, 250, 200), width=2)
    elif place == "forest":
        for k in range(10):
            x = (k * 181.3 + math.sin(t * 1.2 + k) * 40) % W
            y = (t * (35 + k % 4 * 8) + k * 233) % H
            d.ellipse([x - 7, y - 4, x + 7, y + 4], fill=(240, 160, 60) if k % 2 else (200, 90, 50))
    return img
