"""More things to draw: animals (with their sounds), shapes and everyday objects. They register
themselves in sprites.OBJECTS so every lesson can use them."""
import math
from PIL import Image, ImageDraw

from .sprites import OBJECTS, COLORS, COLORABLE, _canvas, _done, _face, dark, light

INK = (40, 30, 40)


def _e(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def _eyes(d, n, cx, cy, gap, r):
    for sx in (-1, 1):
        x = cx + sx * gap
        _e(d, x, cy, r, r * 1.2, fill=INK)
        _e(d, x - r * .35, cy - r * .45, r * .38, r * .38, fill="white")


def _smile(d, n, cx, cy, w, ow):
    d.arc([cx - w, cy - w * .6, cx + w, cy + w * .8], 20, 160, fill=INK, width=ow)


def _cheeks(d, n, cx, cy, gap):
    for sx in (-1, 1):
        _e(d, cx + sx * gap, cy, n * .045, n * .028, fill=(250, 150, 160))


# ------------------------------------------------------------------ animals (cute heads)
def cow(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    for sx in (-1, 1):
        d.polygon([(n * .5 + sx * n * .22, n * .2), (n * .5 + sx * n * .3, n * .04), (n * .5 + sx * n * .14, n * .17)], fill=(240, 220, 170), outline=(170, 140, 90), width=ow)
        _e(d, n * .5 + sx * n * .38, n * .32, n * .12, n * .06, fill=(245, 245, 245), outline=(90, 90, 90), width=ow)
    _e(d, n * .5, n * .48, n * .33, n * .36, fill=(250, 250, 250), outline=(90, 90, 90), width=ow)
    _e(d, n * .36, n * .3, n * .1, n * .08, fill=(50, 50, 55))
    _e(d, n * .68, n * .45, n * .07, n * .06, fill=(50, 50, 55))
    _e(d, n * .5, n * .7, n * .25, n * .16, fill=(250, 175, 185), outline=(200, 120, 130), width=ow)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .09, n * .69, n * .03, n * .045, fill=(170, 80, 95))
    _eyes(d, n, n * .5, n * .42, n * .12, n * .04)
    return _done(img, size)


def pig(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    pk, pd = (250, 175, 190), (200, 110, 130)
    for sx in (-1, 1):
        d.polygon([(n * .5 + sx * n * .14, n * .2), (n * .5 + sx * n * .36, n * .08), (n * .5 + sx * n * .32, n * .32)], fill=pk, outline=pd, width=ow)
    _e(d, n * .5, n * .52, n * .38, n * .34, fill=pk, outline=pd, width=ow)
    _e(d, n * .5, n * .62, n * .14, n * .1, fill=(245, 140, 165), outline=pd, width=ow)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .05, n * .62, n * .025, n * .04, fill=(170, 70, 100))
    _eyes(d, n, n * .5, n * .44, n * .14, n * .035)
    _cheeks(d, n, n * .5, n * .6, n * .25)
    return _done(img, size)


def cat(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd = (250, 170, 80), (190, 110, 40)
    for sx in (-1, 1):
        d.polygon([(n * .5 + sx * n * .12, n * .26), (n * .5 + sx * n * .34, n * .06), (n * .5 + sx * n * .38, n * .38)], fill=c, outline=cd, width=ow)
        d.polygon([(n * .5 + sx * n * .2, n * .27), (n * .5 + sx * n * .32, n * .14), (n * .5 + sx * n * .34, n * .32)], fill=(250, 180, 190))
    _e(d, n * .5, n * .55, n * .38, n * .32, fill=c, outline=cd, width=ow)
    d.polygon([(n * .47, n * .58), (n * .53, n * .58), (n * .5, n * .62)], fill=(240, 110, 130))
    _smile(d, n, n * .46, n * .63, n * .04, ow)
    _smile(d, n, n * .54, n * .63, n * .04, ow)
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            d.line([(n * .5 + sx * n * .16, n * .62 + k * n * .03), (n * .5 + sx * n * .34, n * .6 + k * n * .05)], fill=INK, width=max(2, ow // 2))
    _eyes(d, n, n * .5, n * .47, n * .14, n * .04)
    return _done(img, size)


def dog(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd, ear = (230, 190, 130), (160, 115, 60), (140, 90, 50)
    _e(d, n * .5, n * .52, n * .34, n * .34, fill=c, outline=cd, width=ow)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .33, n * .5, n * .1, n * .24, fill=ear, outline=dark(ear), width=ow)
    _e(d, n * .5, n * .66, n * .17, n * .12, fill=(250, 235, 210))
    _e(d, n * .5, n * .6, n * .06, n * .045, fill=INK)
    d.chord([n * .44, n * .66, n * .56, n * .8], 0, 180, fill=(240, 100, 120))
    _eyes(d, n, n * .5, n * .44, n * .13, n * .04)
    return _done(img, size)


def sheep(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    for k in range(10):
        a = k * math.pi / 5
        _e(d, n * .5 + math.cos(a) * n * .3, n * .5 + math.sin(a) * n * .3, n * .15, n * .15, fill=(250, 250, 245), outline=(190, 190, 190), width=ow)
    _e(d, n * .5, n * .5, n * .32, n * .32, fill=(250, 250, 245))
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .25, n * .45, n * .1, n * .05, fill=(80, 75, 80))
    _e(d, n * .5, n * .55, n * .19, n * .24, fill=(80, 75, 80))
    for sx in (-1, 1):
        x = n * .5 + sx * n * .08
        _e(d, x, n * .5, n * .035, n * .042, fill="white")
        _e(d, x, n * .51, n * .02, n * .025, fill=INK)
    d.arc([n * .44, n * .58, n * .56, n * .7], 20, 160, fill="white", width=ow)
    return _done(img, size)


def frog(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd = (110, 200, 90), (60, 130, 50)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .2, n * .3, n * .13, n * .13, fill=c, outline=cd, width=ow)
        _e(d, n * .5 + sx * n * .2, n * .3, n * .08, n * .08, fill="white")
        _e(d, n * .5 + sx * n * .2, n * .31, n * .045, n * .05, fill=INK)
    _e(d, n * .5, n * .58, n * .4, n * .28, fill=c, outline=cd, width=ow)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .2, n * .3, n * .08, n * .08, fill="white")
        _e(d, n * .5 + sx * n * .2, n * .31, n * .045, n * .05, fill=INK)
    d.arc([n * .28, n * .48, n * .72, n * .74], 20, 160, fill=INK, width=ow)
    _cheeks(d, n, n * .5, n * .6, n * .27)
    return _done(img, size)


def lion(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    for k in range(12):
        a = k * math.pi / 6
        _e(d, n * .5 + math.cos(a) * n * .32, n * .52 + math.sin(a) * n * .32, n * .14, n * .14, fill=(220, 120, 40), outline=(160, 80, 20), width=ow)
    _e(d, n * .5, n * .52, n * .3, n * .3, fill=(250, 200, 90), outline=(190, 140, 40), width=ow)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .2, n * .27, n * .06, n * .06, fill=(250, 200, 90), outline=(190, 140, 40), width=ow)
    _e(d, n * .5, n * .64, n * .13, n * .09, fill=(255, 235, 180))
    d.polygon([(n * .46, n * .58), (n * .54, n * .58), (n * .5, n * .63)], fill=(150, 80, 50))
    _smile(d, n, n * .5, n * .66, n * .05, ow)
    _eyes(d, n, n * .5, n * .47, n * .11, n * .035)
    return _done(img, size)


def owl(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd = (150, 105, 70), (100, 65, 40)
    for sx in (-1, 1):
        d.polygon([(n * .5 + sx * n * .14, n * .2), (n * .5 + sx * n * .3, n * .04), (n * .5 + sx * n * .32, n * .25)], fill=c, outline=cd, width=ow)
    _e(d, n * .5, n * .55, n * .34, n * .4, fill=c, outline=cd, width=ow)
    _e(d, n * .5, n * .7, n * .2, n * .2, fill=(230, 200, 160))
    for sx in (-1, 1):
        x = n * .5 + sx * n * .14
        _e(d, x, n * .38, n * .13, n * .13, fill="white", outline=cd, width=ow)
        _e(d, x, n * .39, n * .065, n * .07, fill=INK)
        _e(d, x - n * .02, n * .37, n * .022, n * .022, fill="white")
    d.polygon([(n * .46, n * .47), (n * .54, n * .47), (n * .5, n * .56)], fill=(250, 160, 40), outline=(190, 110, 20), width=ow)
    return _done(img, size)


def chick(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd = (255, 220, 70), (210, 160, 30)
    for k in (-1, 0, 1):
        _e(d, n * .5 + k * n * .04, n * .12, n * .03, n * .07, fill=c, outline=cd, width=ow)
    _e(d, n * .5, n * .55, n * .36, n * .38, fill=c, outline=cd, width=ow)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .33, n * .62, n * .08, n * .13, fill=c, outline=cd, width=ow)
    d.polygon([(n * .44, n * .5), (n * .56, n * .5), (n * .5, n * .58)], fill=(250, 140, 30), outline=(200, 90, 10), width=ow)
    _eyes(d, n, n * .5, n * .4, n * .12, n * .04)
    _cheeks(d, n, n * .5, n * .52, n * .2)
    return _done(img, size)


def monkey(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd, sk = (150, 95, 55), (100, 60, 30), (245, 210, 170)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .37, n * .48, n * .12, n * .12, fill=c, outline=cd, width=ow)
        _e(d, n * .5 + sx * n * .37, n * .48, n * .07, n * .07, fill=sk)
    _e(d, n * .5, n * .52, n * .33, n * .34, fill=c, outline=cd, width=ow)
    _e(d, n * .4, n * .45, n * .12, n * .13, fill=sk)
    _e(d, n * .6, n * .45, n * .12, n * .13, fill=sk)
    _e(d, n * .5, n * .65, n * .2, n * .14, fill=sk)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .03, n * .6, n * .015, n * .02, fill=cd)
    _smile(d, n, n * .5, n * .68, n * .08, ow)
    _eyes(d, n, n * .5, n * .45, n * .1, n * .035)
    return _done(img, size)


def elephant(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd = (165, 175, 200), (105, 115, 140)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .3, n * .45, n * .2, n * .25, fill=c, outline=cd, width=ow)
        _e(d, n * .5 + sx * n * .3, n * .45, n * .12, n * .17, fill=(245, 190, 200))
    _e(d, n * .5, n * .45, n * .26, n * .26, fill=c, outline=cd, width=ow)
    d.line([(n * .5, n * .55), (n * .5, n * .78), (n * .58, n * .9)], fill=cd, width=int(n * .1) + ow * 2, joint="curve")
    d.line([(n * .5, n * .55), (n * .5, n * .78), (n * .58, n * .9)], fill=c, width=int(n * .1), joint="curve")
    _eyes(d, n, n * .5, n * .4, n * .1, n * .035)
    _cheeks(d, n, n * .5, n * .52, n * .16)
    return _done(img, size)


def bee(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .16, n * .25, n * .14, n * .12, fill=(220, 240, 255), outline=(150, 180, 210), width=ow)
        d.line([(n * .5 + sx * n * .06, n * .3), (n * .5 + sx * n * .14, n * .1)], fill=INK, width=ow)
        _e(d, n * .5 + sx * n * .14, n * .1, n * .025, n * .025, fill=INK)
    body = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    _e(bd, n * .5, n * .58, n * .36, n * .28, fill=(255, 205, 40))
    for x in (.45, .6, .75):
        bd.rectangle([n * (x - .045), 0, n * (x + .045), n], fill=INK)
    m = Image.new("L", (n, n), 0)
    _e(ImageDraw.Draw(m), n * .5, n * .58, n * .36, n * .28, fill=255)
    body.putalpha(m)
    img.alpha_composite(body)
    _e(d, n * .5, n * .58, n * .36, n * .28, outline=(190, 140, 20), width=ow)
    _e(d, n * .3, n * .55, n * .14, n * .14, fill=(255, 205, 40))
    _eyes(d, n, n * .3, n * .52, n * .06, n * .025)
    _smile(d, n, n * .3, n * .6, n * .035, ow)
    return _done(img, size)


def bunny(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    c, cd = (250, 250, 250), (180, 180, 190)
    for sx in (-1, 1):
        _e(d, n * .5 + sx * n * .13, n * .2, n * .08, n * .2, fill=c, outline=cd, width=ow)
        _e(d, n * .5 + sx * n * .13, n * .2, n * .04, n * .14, fill=(250, 185, 195))
    _e(d, n * .5, n * .6, n * .3, n * .28, fill=c, outline=cd, width=ow)
    _e(d, n * .5, n * .64, n * .035, n * .025, fill=(240, 120, 140))
    _smile(d, n, n * .47, n * .68, n * .03, ow)
    _smile(d, n, n * .53, n * .68, n * .03, ow)
    _eyes(d, n, n * .5, n * .55, n * .11, n * .035)
    _cheeks(d, n, n * .5, n * .66, n * .18)
    return _done(img, size)


# ------------------------------------------------------------------ shapes (colourable, with faces)
def _shape(kind):
    def fn(size, color=COLORS["blue"]):
        img, d, n = _canvas(size)
        ow = max(3, n // 30)
        kw = dict(fill=color, outline=dark(color), width=ow)
        if kind == "circle":
            _e(d, n * .5, n * .5, n * .42, n * .42, **kw)
        elif kind == "square":
            d.rounded_rectangle([n * .1, n * .1, n * .9, n * .9], radius=n * .04, **kw)
        elif kind == "triangle":
            d.polygon([(n * .5, n * .08), (n * .94, n * .88), (n * .06, n * .88)], **kw)
        elif kind == "rectangle":
            d.rounded_rectangle([n * .04, n * .24, n * .96, n * .76], radius=n * .04, **kw)
        elif kind == "oval":
            _e(d, n * .5, n * .5, n * .3, n * .44, **kw)
        elif kind == "diamond":
            d.polygon([(n * .5, n * .04), (n * .88, n * .5), (n * .5, n * .96), (n * .12, n * .5)], **kw)
        elif kind == "heart":
            _e(d, n * .32, n * .36, n * .22, n * .22, fill=color)
            _e(d, n * .68, n * .36, n * .22, n * .22, fill=color)
            d.polygon([(n * .11, n * .42), (n * .89, n * .42), (n * .5, n * .9)], fill=color)
            d.arc([n * .1, n * .14, n * .54, n * .58], 140, 300, fill=dark(color), width=ow)
            d.arc([n * .46, n * .14, n * .9, n * .58], 240, 40, fill=dark(color), width=ow)
            d.line([(n * .13, n * .5), (n * .5, n * .9), (n * .87, n * .5)], fill=dark(color), width=ow)
        elif kind == "hexagon":
            pts = [(n * .5 + n * .44 * math.cos(math.pi / 3 * k), n * .5 + n * .44 * math.sin(math.pi / 3 * k)) for k in range(6)]
            d.polygon(pts, **kw)
        cy = {"triangle": .6, "heart": .45}.get(kind, .5)
        _face(d, n * .5, n * cy, n * .2)
        return _done(img, size)
    return fn


# ------------------------------------------------------------------ everyday things
def sun(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(n * .5 + math.cos(a) * n * .3, n * .5 + math.sin(a) * n * .3), (n * .5 + math.cos(a) * n * .46, n * .5 + math.sin(a) * n * .46)], fill=(250, 170, 30), width=int(n * .05))
    _e(d, n * .5, n * .5, n * .3, n * .3, fill=(255, 210, 50), outline=(230, 150, 20), width=ow)
    _face(d, n * .5, n * .52, n * .24)
    return _done(img, size)


def moon(size, color=None):
    img, d, n = _canvas(size)
    _e(d, n * .48, n * .5, n * .4, n * .4, fill=(250, 230, 130))
    _e(d, n * .7, n * .4, n * .34, n * .36, fill=(0, 0, 0, 0))
    m = Image.new("L", (n, n), 0)
    md = ImageDraw.Draw(m)
    _e(md, n * .48, n * .5, n * .4, n * .4, fill=255)
    _e(md, n * .72, n * .38, n * .34, n * .36, fill=0)
    out = Image.new("RGBA", (n, n), (250, 230, 130, 255))
    out.putalpha(m)
    od = ImageDraw.Draw(out)
    _e(od, n * .25, n * .55, n * .035, n * .042, fill=INK)
    od.arc([n * .2, n * .6, n * .34, n * .72], 20, 160, fill=INK, width=max(3, n // 40))
    _e(od, n * .22, n * .66, n * .03, n * .02, fill=(250, 160, 150))
    return _done(out, size)


def tree(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.rectangle([n * .43, n * .6, n * .57, n * .95], fill=(140, 90, 50), outline=(90, 55, 25), width=ow)
    for cx, cy, r in ((.5, .3, .25), (.3, .45, .2), (.7, .45, .2), (.5, .5, .22)):
        _e(d, n * cx, n * cy, n * r, n * r, fill=(80, 180, 80), outline=(45, 120, 45), width=ow)
    for cx, cy, r in ((.5, .3, .23), (.3, .45, .18), (.7, .45, .18), (.5, .5, .2)):
        _e(d, n * cx, n * cy, n * r, n * r, fill=(80, 180, 80))
    for x, y in ((.35, .35), (.62, .28), (.6, .52), (.38, .55)):
        _e(d, n * x, n * y, n * .035, n * .035, fill=(230, 60, 60))
    _face(d, n * .5, n * .42, n * .14)
    return _done(img, size)


def umbrella(size, color=COLORS["purple"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.line([(n * .5, n * .45), (n * .5, n * .85)], fill=(90, 70, 60), width=int(n * .04))
    d.arc([n * .5, n * .78, n * .66, n * .94], 0, 180, fill=(90, 70, 60), width=int(n * .04))
    d.pieslice([n * .06, n * .1, n * .94, n * .9], 180, 360, fill=color, outline=dark(color), width=ow)
    for x in (.28, .5, .72):
        d.line([(n * .5, n * .12), (n * x, n * .5)], fill=dark(color), width=ow)
    _face(d, n * .5, n * .36, n * .12)
    return _done(img, size)


def banana(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.chord([n * .05, n * -.25, n * .95, n * .78], 30, 150, fill=(255, 220, 60), outline=(200, 160, 30), width=ow)
    d.chord([n * .15, n * -.15, n * .85, n * .62], 30, 150, fill=(0, 0, 0, 0))
    m = Image.new("L", (n, n), 0)
    md = ImageDraw.Draw(m)
    md.chord([n * .05, n * -.25, n * .95, n * .78], 30, 150, fill=255)
    md.chord([n * .17, n * -.2, n * .83, n * .58], 30, 150, fill=0)
    b = Image.new("RGBA", (n, n), (255, 220, 60, 255))
    b.putalpha(m)
    bd = ImageDraw.Draw(b)
    _face(bd, n * .5, n * .66, n * .1)
    return _done(b, size)


def carrot(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    for a in (-25, 0, 25):
        leaf = Image.new("RGBA", (int(n * .14), int(n * .3)), (0, 0, 0, 0))
        ImageDraw.Draw(leaf).ellipse([0, 0, leaf.width - 1, leaf.height - 1], fill=(80, 180, 70))
        leaf = leaf.rotate(a, expand=True)
        img.alpha_composite(leaf, (int(n * .5 - leaf.width / 2 + a * n * .003), int(n * .02)))
    d.polygon([(n * .3, n * .3), (n * .7, n * .3), (n * .52, n * .96), (n * .48, n * .96)], fill=(250, 140, 40), outline=(200, 90, 20), width=ow)
    for y in (.45, .6, .75):
        d.line([(n * .4, n * y), (n * .48, n * y)], fill=(200, 90, 20), width=ow)
    _face(d, n * .5, n * .42, n * .12)
    return _done(img, size)


def rocket(size, color=COLORS["red"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.polygon([(n * .5, n * .78), (n * .42, n * .98), (n * .5, n * .9), (n * .58, n * .98)], fill=(255, 170, 40))
    for sx in (-1, 1):
        d.polygon([(n * .5 + sx * n * .14, n * .55), (n * .5 + sx * n * .3, n * .82), (n * .5 + sx * n * .14, n * .78)], fill=color, outline=dark(color), width=ow)
    _e(d, n * .5, n * .47, n * .16, n * .38, fill=(240, 240, 245), outline=(140, 140, 160), width=ow)
    d.chord([n * .34, n * .09, n * .66, n * .6], 200, 340, fill=color)
    _e(d, n * .5, n * .48, n * .08, n * .08, fill=(150, 210, 250), outline=(100, 120, 150), width=ow)
    _face(d, n * .5, n * .68, n * .08)
    return _done(img, size)


def boat(size, color=COLORS["red"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.line([(n * .5, n * .12), (n * .5, n * .62)], fill=(120, 80, 50), width=int(n * .03))
    d.polygon([(n * .52, n * .14), (n * .84, n * .56), (n * .52, n * .56)], fill=(250, 250, 250), outline=(170, 170, 170), width=ow)
    d.polygon([(n * .48, n * .22), (n * .2, n * .56), (n * .48, n * .56)], fill=(255, 220, 80), outline=(200, 160, 40), width=ow)
    d.polygon([(n * .08, n * .62), (n * .92, n * .62), (n * .78, n * .86), (n * .22, n * .86)], fill=color, outline=dark(color), width=ow)
    _face(d, n * .5, n * .73, n * .1)
    return _done(img, size)


def kite(size, color=COLORS["green"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    pts = [(n * .55 - i * n * .014 + n * .04 * math.sin(i / 2.5), n * .7 + i * n * .012) for i in range(24)]
    d.line(pts, fill=(90, 90, 90), width=max(2, n // 90))
    for k in (6, 14):
        x, y = pts[k]
        d.polygon([(x, y), (x + n * .08, y - n * .04), (x + n * .08, y + n * .04)], fill=(240, 80, 90))
    d.polygon([(n * .55, n * .05), (n * .88, n * .38), (n * .55, n * .7), (n * .22, n * .38)], fill=color, outline=dark(color), width=ow)
    d.line([(n * .55, n * .05), (n * .55, n * .7)], fill=dark(color), width=ow)
    d.line([(n * .22, n * .38), (n * .88, n * .38)], fill=dark(color), width=ow)
    _face(d, n * .55, n * .4, n * .12)
    return _done(img, size)


def ice_cream(size, color=COLORS["pink"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.polygon([(n * .28, n * .5), (n * .72, n * .5), (n * .5, n * .97)], fill=(230, 180, 110), outline=(170, 120, 60), width=ow)
    for k in range(-2, 3):
        d.line([(n * (.5 + k * .08), n * .5), (n * (.5 + k * .03), n * .75)], fill=(170, 120, 60), width=max(2, ow // 2))
    _e(d, n * .5, n * .36, n * .25, n * .22, fill=color, outline=dark(color), width=ow)
    _e(d, n * .5, n * .14, n * .05, n * .05, fill=(230, 40, 60))
    _face(d, n * .5, n * .38, n * .13)
    return _done(img, size)


def egg(size, color=None):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    _e(d, n * .5, n * .52, n * .3, n * .4, fill=(252, 248, 235), outline=(200, 190, 170), width=ow)
    _face(d, n * .5, n * .58, n * .18)
    return _done(img, size)


def house(size, color=COLORS["red"]):
    img, d, n = _canvas(size)
    ow = max(3, n // 40)
    d.rectangle([n * .18, n * .45, n * .82, n * .92], fill=(250, 225, 170), outline=(180, 140, 90), width=ow)
    d.polygon([(n * .08, n * .48), (n * .5, n * .1), (n * .92, n * .48)], fill=color, outline=dark(color), width=ow)
    d.rounded_rectangle([n * .42, n * .66, n * .58, n * .92], radius=n * .03, fill=(150, 95, 55))
    _face(d, n * .5, n * .55, n * .1)
    return _done(img, size)


# (fn, default colour, singular, plural, leave-verb, sound or None)
ANIMALS = {
    "cow": (cow, "moo"), "pig": (pig, "oink"), "cat": (cat, "meow"), "dog": (dog, "woof"),
    "sheep": (sheep, "baa"), "frog": (frog, "ribbit"), "lion": (lion, "roar"), "owl": (owl, "hoo hoo"),
    "chick": (chick, "cheep"), "monkey": (monkey, "ooh ooh ah ah"), "elephant": (elephant, "toot"),
    "bee": (bee, "buzz"), "bunny": (bunny, None),
}
PLURAL = {"sheep": "sheep", "bunny": "bunnies", "fish": "fish"}
LEAVE = {"cow": "walk away", "pig": "run away", "cat": "run away", "dog": "run away", "sheep": "walk away",
         "frog": "hop away", "lion": "run away", "owl": "fly away", "chick": "run away", "monkey": "swing away",
         "elephant": "walk away", "bee": "fly away", "bunny": "hop away"}
SHAPES = ["circle", "square", "triangle", "rectangle", "oval", "diamond", "heart", "hexagon"]
SHAPE_FACTS = {"circle": "A circle is round.", "square": "A square has four sides that are the same.",
               "triangle": "A triangle has three sides.", "rectangle": "A rectangle has four sides, two long and two short.",
               "oval": "An oval looks like an egg.", "diamond": "A diamond has four pointy corners.",
               "heart": "A heart means love!", "hexagon": "A hexagon has six sides."}
THINGS = {
    "sun": (sun, "yellow", "sun", "suns", "go away"), "moon": (moon, "yellow", "moon", "moons", "go away"),
    "tree": (tree, "green", "tree", "trees", "fall down"), "umbrella": (umbrella, "purple", "umbrella", "umbrellas", "blow away"),
    "banana": (banana, "yellow", "banana", "bananas", "get eaten"), "carrot": (carrot, "orange", "carrot", "carrots", "get eaten"),
    "rocket": (rocket, "red", "rocket", "rockets", "blast off"), "boat": (boat, "red", "boat", "boats", "sail away"),
    "kite": (kite, "green", "kite", "kites", "fly away"), "ice_cream": (ice_cream, "pink", "ice cream", "ice creams", "get eaten"),
    "egg": (egg, "white", "egg", "eggs", "roll away"), "house": (house, "red", "house", "houses", "go away"),
}

for name, (fn, snd) in ANIMALS.items():
    OBJECTS[name] = (fn, "brown", name, PLURAL.get(name, name + "s"), LEAVE[name])
for s in SHAPES:
    OBJECTS[s] = (_shape(s), "blue", s, s + "s", "roll away")
OBJECTS.update(THINGS)
for x in ("umbrella", "rocket", "boat", "kite", "ice_cream", "house"):
    COLORABLE.append(x)
COLORABLE.extend(SHAPES)

# letters with a picture that starts with that letter (only things we can draw)
LETTERS = {
    "A": ["apple"], "B": ["ball", "balloon", "bee", "banana", "boat", "bunny"], "C": ["cat", "cow", "car", "carrot", "cupcake", "chick", "circle"],
    "D": ["dog", "duck", "diamond"], "E": ["elephant", "egg"], "F": ["fish", "frog", "flower"], "H": ["house", "heart", "hexagon"],
    "I": ["ice_cream"], "K": ["kite"], "L": ["lion"], "M": ["monkey", "moon"], "O": ["owl", "oval"], "P": ["pig"],
    "R": ["rocket", "rectangle"], "S": ["sun", "star", "sheep", "square"], "T": ["tree", "triangle"], "U": ["umbrella"],
}
