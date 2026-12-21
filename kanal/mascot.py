"""Tobi the bear: the channel's host. Drawn in code; poses for talking (mouth), blinking, waving and moods."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw

SS = 3
FUR = (196, 132, 78)
FUR_D = (130, 82, 45)
BELLY = (240, 205, 160)
INNER = (250, 170, 170)
INK = (45, 30, 35)
SCARF = (230, 60, 70)
SCARF_D = (160, 35, 45)


def _ell(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def _arm(d, n, shoulder, side, angle, length, width):
    """Capsule arm from the shoulder; angle 0 = straight down, 180 = straight up; side -1 left, 1 right (outward)."""
    a = math.radians(angle)
    hx = shoulder[0] + side * length * math.sin(a)
    hy = shoulder[1] + length * math.cos(a)
    ow = max(3, n // 90)
    for col, wd in ((FUR_D, width + ow * 2), (FUR, width)):
        d.line([shoulder, (hx, hy)], fill=col, width=int(wd))
        for (x, y) in (shoulder, (hx, hy)):
            _ell(d, x, y, wd / 2, wd / 2, fill=col)
    _ell(d, hx, hy, width * 0.32, width * 0.28, fill=BELLY)


@lru_cache(maxsize=256)
def tobi(height, mouth=0, blink=False, arm="down", mood="happy", arm_phase=0):
    """mouth: 0 closed smile, 1 half open, 2 wide open. arm: down | wave | point | up.
    mood: happy | sad | surprised | angry | sleepy. arm_phase: 0..3 waving frame."""
    n = height * SS
    w = int(n * 1.0)
    img = Image.new("RGBA", (w, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ow = max(3, n // 90)
    cx = w / 2

    # feet + body
    for sx in (-1, 1):
        _ell(d, cx + sx * n * .13, n * .93, n * .12, n * .06, fill=FUR, outline=FUR_D, width=ow)
        _ell(d, cx + sx * n * .13, n * .935, n * .07, n * .035, fill=BELLY)
    # arms
    shoulder_l = (cx - n * .22, n * .58)
    shoulder_r = (cx + n * .22, n * .58)
    left_ang, right_ang = 30, 30
    if arm == "wave":
        right_ang = 150 + (-18, 0, 18, 0)[arm_phase % 4]
    elif arm == "point":
        right_ang = 95
    elif arm == "up":
        left_ang = right_ang = 150 + (-10, 0, 10, 0)[arm_phase % 4]
    _arm(d, n, shoulder_l, -1, left_ang, n * .17, n * .1)
    _arm(d, n, shoulder_r, 1, right_ang, n * .17, n * .1)

    _ell(d, cx, n * .72, n * .27, n * .24, fill=FUR, outline=FUR_D, width=ow)
    _ell(d, cx, n * .75, n * .18, n * .17, fill=BELLY)

    # scarf
    d.rounded_rectangle([cx - n * .2, n * .47, cx + n * .2, n * .54], radius=n * .03, fill=SCARF, outline=SCARF_D, width=ow)
    d.polygon([(cx + n * .08, n * .52), (cx + n * .17, n * .52), (cx + n * .19, n * .64), (cx + n * .1, n * .63)],
              fill=SCARF, outline=SCARF_D, width=ow)

    # ears
    for sx in (-1, 1):
        _ell(d, cx + sx * n * .2, n * .1, n * .085, n * .085, fill=FUR, outline=FUR_D, width=ow)
        _ell(d, cx + sx * n * .2, n * .1, n * .045, n * .045, fill=INNER)
    # head
    _ell(d, cx, n * .28, n * .29, n * .24, fill=FUR, outline=FUR_D, width=ow)
    _ell(d, cx, n * .36, n * .13, n * .095, fill=BELLY)
    # nose
    _ell(d, cx, n * .315, n * .04, n * .028, fill=INK)
    _ell(d, cx - n * .012, n * .307, n * .012, n * .008, fill=(255, 255, 255))

    # eyes
    ey = n * .24
    for sx in (-1, 1):
        ex = cx + sx * n * .11
        if blink or mood == "sleepy":
            d.arc([ex - n * .035, ey - n * .02, ex + n * .035, ey + n * .03], 200, 340, fill=INK, width=ow + 1)
        else:
            r = n * (.04 if mood == "surprised" else .032)
            _ell(d, ex, ey, r, r * 1.2, fill=INK)
            _ell(d, ex - r * .35, ey - r * .45, r * .38, r * .38, fill=(255, 255, 255))
        # cheeks
        _ell(d, cx + sx * n * .19, n * .33, n * .035, n * .02, fill=(250, 150, 150))
        # brows
        bw = n * .04
        if mood == "sad":
            d.line([(ex - sx * bw, ey - n * .08), (ex + sx * bw, ey - n * .05)], fill=INK, width=ow)
        elif mood == "angry":
            d.line([(ex - sx * bw, ey - n * .045), (ex + sx * bw, ey - n * .08)], fill=INK, width=ow + 1)
        elif mood == "surprised":
            d.arc([ex - bw, ey - n * .11, ex + bw, ey - n * .05], 200, 340, fill=INK, width=ow)

    # mouth
    my = n * .37
    if mood == "sad" and mouth == 0:
        d.arc([cx - n * .05, my + n * .01, cx + n * .05, my + n * .06], 200, 340, fill=INK, width=ow)
    elif mood == "surprised" and mouth == 0:
        _ell(d, cx, my + n * .025, n * .025, n * .03, fill=INK)
    elif mood == "angry" and mouth == 0:
        d.line([(cx - n * .04, my + n * .03), (cx + n * .04, my + n * .03)], fill=INK, width=ow)
    elif mouth == 0:
        d.arc([cx - n * .05, my - n * .02, cx + n * .05, my + n * .04], 20, 160, fill=INK, width=ow)
    else:
        h = n * (.03 if mouth == 1 else .055)
        d.chord([cx - n * .05, my - h * .3, cx + n * .05, my + h * 1.4], 0, 180, fill=(120, 30, 45), outline=INK, width=ow)
        _ell(d, cx, my + h * .95, n * .025, h * .3, fill=(240, 110, 120))
    return img.resize((w // SS, height), Image.LANCZOS)
