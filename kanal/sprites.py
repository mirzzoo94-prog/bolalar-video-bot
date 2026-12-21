"""Cute cartoon objects drawn with Pillow (no outside images, so nothing to license)."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw

SS = 3  # supersampling for smooth edges

COLORS = {
    "red": (235, 64, 52), "blue": (52, 120, 235), "yellow": (250, 205, 40),
    "green": (70, 185, 80), "orange": (250, 140, 30), "purple": (150, 80, 200),
    "pink": (245, 120, 180), "brown": (150, 95, 55), "black": (45, 45, 55),
    "white": (250, 250, 250),
}


_DARK = [False]


def dark(c, f=0.62):
    return tuple(int(v * f) for v in c[:3])


def light(c, f=0.45):
    return tuple(int(v + (255 - v) * f) for v in c[:3])


def _face(d, cx, cy, r, eye_col=(40, 30, 40), body=None):
    """Two shiny eyes, a smile and pink cheeks centred at (cx, cy); r is the face radius."""
    if _DARK[0]:
        eye_col = (250, 250, 250)
    ex, ey, er = r * 0.38, r * 0.12, r * 0.17
    for sx in (-1, 1):
        x = cx + sx * ex
        d.ellipse([x - er, cy - ey - er * 1.25, x + er, cy - ey + er * 1.25], fill=eye_col)
        hr = er * 0.42
        d.ellipse([x - er * 0.45 - hr, cy - ey - er * 0.7 - hr, x - er * 0.45 + hr, cy - ey - er * 0.7 + hr], fill="white")
        cr = r * 0.16
        d.ellipse([x + sx * r * 0.18 - cr, cy + r * 0.22 - cr * 0.6, x + sx * r * 0.18 + cr, cy + r * 0.22 + cr * 0.6], fill=(255, 140, 160))
    w = max(2, int(r * 0.07))
    d.arc([cx - r * 0.26, cy + r * 0.02, cx + r * 0.26, cy + r * 0.42], 15, 165, fill=eye_col, width=w)


def _canvas(size):
    n = size * SS
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img), n


def _done(img, size):
    return img.resize((size, size), Image.LANCZOS)


def apple(size, color=COLORS["red"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.rounded_rectangle([n * .47, n * .06, n * .53, n * .26], radius=n * .02, fill=(110, 70, 40))
    leaf = Image.new("RGBA", (int(n * .3), int(n * .16)), (0, 0, 0, 0))
    ImageDraw.Draw(leaf).ellipse([0, 0, leaf.width - 1, leaf.height - 1], fill=(80, 180, 70), outline=(40, 110, 40), width=ow)
    leaf = leaf.rotate(25, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(leaf, (int(n * .52), int(n * .05)))
    d.ellipse([n * .10, n * .22, n * .62, n * .92], fill=color, outline=dark(color), width=ow)
    d.ellipse([n * .38, n * .22, n * .90, n * .92], fill=color, outline=dark(color), width=ow)
    d.ellipse([n * .16, n * .26, n * .84, n * .90], fill=color)
    d.ellipse([n * .22, n * .32, n * .34, n * .48], fill=light(color, .6))
    _face(d, n * .5, n * .58, n * .3)
    return _done(img, size)


def star(size, color=COLORS["yellow"]):
    img, d, n = _canvas(size)
    cx, cy, R, r = n / 2, n * .53, n * .47, n * .22
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color, outline=dark(color), width=max(3, n // 40))
    _face(d, cx, cy + n * .03, n * .2)
    return _done(img, size)


def ball(size, color=COLORS["blue"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.ellipse([n * .06, n * .06, n * .94, n * .94], fill=color, outline=dark(color), width=ow)
    d.chord([n * .06, n * .06, n * .94, n * .94], 205, 335, fill=light(color, .35))
    d.line([(n * .13, n * .31), (n * .87, n * .31)], fill="white", width=n // 22)
    d.ellipse([n * .22, n * .18, n * .36, n * .30], fill=light(color, .7))
    _face(d, n * .5, n * .52, n * .3)
    return _done(img, size)


def balloon(size, color=COLORS["red"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    pts = [(n * .5 + n * .02 * math.sin(i / 3), n * .70 + i * n * .012) for i in range(25)]
    d.line(pts, fill=(90, 90, 90), width=max(2, n // 90))
    d.polygon([(n * .44, n * .74), (n * .56, n * .74), (n * .5, n * .68)], fill=dark(color))
    d.ellipse([n * .18, n * .02, n * .82, n * .72], fill=color, outline=dark(color), width=ow)
    d.ellipse([n * .28, n * .10, n * .40, n * .26], fill=light(color, .65))
    _face(d, n * .5, n * .38, n * .24)
    return _done(img, size)


def duck(size, color=COLORS["yellow"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    od = dark(color)
    d.ellipse([n * .10, n * .45, n * .88, n * .92], fill=color, outline=od, width=ow)
    d.ellipse([n * .30, n * .10, n * .74, n * .54], fill=color, outline=od, width=ow)
    d.ellipse([n * .32, n * .40, n * .70, n * .62], fill=color)
    d.ellipse([n * .68, n * .30, n * .94, n * .42], fill=(250, 140, 30), outline=(190, 90, 20), width=ow)
    d.ellipse([n * .22, n * .56, n * .56, n * .76], fill=light(color, .25), outline=od, width=ow)
    er = n * .045
    d.ellipse([n * .58 - er, n * .26 - er * 1.2, n * .58 + er, n * .26 + er * 1.2], fill=(40, 30, 40))
    d.ellipse([n * .565 - er * .4, n * .24 - er * .4, n * .565 + er * .4, n * .24 + er * .4], fill="white")
    d.ellipse([n * .62, n * .34, n * .68, n * .38], fill=(255, 140, 160))
    return _done(img, size)


def fish(size, color=COLORS["orange"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    od = dark(color)
    d.polygon([(n * .30, n * .5), (n * .04, n * .26), (n * .08, n * .5), (n * .04, n * .74)], fill=light(color, .15), outline=od, width=ow)
    d.polygon([(n * .45, n * .28), (n * .62, n * .14), (n * .66, n * .30)], fill=light(color, .15), outline=od, width=ow)
    d.ellipse([n * .20, n * .24, n * .96, n * .78], fill=color, outline=od, width=ow)
    for k in range(3):
        x = n * (.42 + k * .1)
        d.arc([x - n * .06, n * .40, x + n * .06, n * .62], 300, 60, fill=od, width=ow)
    er = n * .055
    d.ellipse([n * .78 - er, n * .44 - er, n * .78 + er, n * .44 + er], fill="white", outline=(40, 30, 40), width=ow)
    d.ellipse([n * .79 - er * .5, n * .44 - er * .5, n * .79 + er * .5, n * .44 + er * .5], fill=(40, 30, 40))
    d.arc([n * .78, n * .52, n * .90, n * .64], 100, 200, fill=(40, 30, 40), width=ow)
    return _done(img, size)


def flower(size, color=COLORS["pink"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.rectangle([n * .47, n * .55, n * .53, n * .98], fill=(70, 160, 70))
    d.ellipse([n * .52, n * .72, n * .78, n * .84], fill=(80, 180, 70))
    cx, cy, pr = n * .5, n * .36, n * .15
    for i in range(6):
        a = i * math.pi / 3
        x, y = cx + math.cos(a) * n * .2, cy + math.sin(a) * n * .2
        d.ellipse([x - pr, y - pr, x + pr, y + pr], fill=color, outline=dark(color), width=ow)
    d.ellipse([cx - n * .16, cy - n * .16, cx + n * .16, cy + n * .16], fill=(250, 210, 60), outline=(200, 150, 30), width=ow)
    _face(d, cx, cy, n * .14)
    return _done(img, size)


def car(size, color=COLORS["blue"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    od = dark(color)
    d.rounded_rectangle([n * .24, n * .28, n * .76, n * .55], radius=n * .1, fill=color, outline=od, width=ow)
    d.rounded_rectangle([n * .31, n * .33, n * .48, n * .48], radius=n * .03, fill=(190, 230, 255))
    d.rounded_rectangle([n * .52, n * .33, n * .69, n * .48], radius=n * .03, fill=(190, 230, 255))
    d.rounded_rectangle([n * .05, n * .46, n * .95, n * .74], radius=n * .1, fill=color, outline=od, width=ow)
    d.ellipse([n * .84, n * .52, n * .93, n * .60], fill=(255, 230, 120))
    for x in (.27, .73):
        d.ellipse([n * (x - .12), n * .62, n * (x + .12), n * .86], fill=(50, 50, 60))
        d.ellipse([n * (x - .05), n * .69, n * (x + .05), n * .79], fill=(200, 200, 210))
    _face(d, n * .5, n * .58, n * .14)
    return _done(img, size)


def cupcake(size, color=COLORS["pink"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.polygon([(n * .18, n * .52), (n * .82, n * .52), (n * .72, n * .94), (n * .28, n * .94)], fill=(110, 190, 230), outline=(60, 120, 170), width=ow)
    for k in range(1, 5):
        x0 = n * (.18 + k * .128)
        d.line([(x0, n * .54), (n * (.28 + k * .088), n * .92)], fill=(60, 120, 170), width=ow)
    for cx, cy, r in ((.3, .48, .14), (.5, .44, .17), (.7, .48, .14), (.4, .32, .14), (.6, .32, .14), (.5, .22, .12)):
        d.ellipse([n * (cx - r), n * (cy - r), n * (cx + r), n * (cy + r)], fill=color)
    d.ellipse([n * .44, n * .02, n * .56, n * .14], fill=(230, 40, 60))
    _face(d, n * .5, n * .78, n * .14)
    return _done(img, size)


# name -> (draw function, default color, singular, plural, way it leaves in subtraction)
OBJECTS = {
    "apple": (apple, "red", "apple", "apples", "get eaten"),
    "star": (star, "yellow", "star", "stars", "twinkle away"),
    "ball": (ball, "blue", "ball", "balls", "bounce away"),
    "balloon": (balloon, "red", "balloon", "balloons", "fly away"),
    "duck": (duck, "yellow", "duck", "ducks", "swim away"),
    "fish": (fish, "orange", "fish", "fish", "swim away"),
    "flower": (flower, "pink", "flower", "flowers", "get picked"),
    "car": (car, "blue", "car", "cars", "drive away"),
    "cupcake": (cupcake, "pink", "cupcake", "cupcakes", "get eaten"),
}
# objects that look right in any colour (used in colour lessons)
COLORABLE = ["ball", "balloon", "star", "car", "flower", "fish"]


@lru_cache(maxsize=512)
def sprite(name, size, color=None):
    fn, default, *_ = OBJECTS[name]
    c = COLORS[color or default]
    _DARK[0] = sum(c) < 200
    try:
        return fn(max(8, int(size)), c)
    finally:
        _DARK[0] = False
