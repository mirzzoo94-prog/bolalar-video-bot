"""Lesson scenes (counting, adding, subtracting, colours, quizzes, songs) and the Short / Long episode builders."""
import math
import random

from .engine import Video, ease_pop, INK
from .sprites import OBJECTS, COLORS, COLORABLE, dark

WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]
BRIGHT = [(235, 64, 52), (52, 120, 235), (250, 150, 20), (70, 175, 80), (150, 80, 200), (240, 90, 160)]
THIRD = {"get eaten": "gets eaten", "twinkle away": "twinkles away", "bounce away": "bounces away",
         "fly away": "flies away", "swim away": "swims away", "get picked": "gets picked",
         "drive away": "drives away"}


def W(n):
    return WORDS[n]


def Wc(n):
    return WORDS[n].capitalize()


def nm(obj, k):
    return OBJECTS[obj][2] if k == 1 else OBJECTS[obj][3]


def leave(obj, k):
    verb = OBJECTS[obj][4]
    return THIRD[verb] if k == 1 else verb


def art(word):
    return "An" if word[0] in "aeiou" else "A"


def col(i):
    return BRIGHT[i % len(BRIGHT)]


def text_color(cname):
    c = COLORS[cname]
    return (c, (255, 255, 255)) if cname != "white" else ((255, 255, 255), INK)


def wrap(s, maxlen=18):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > maxlen:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


# ====================================================================== scenes
def header(v, line1, line2, objs, speech):
    """Big title card, e.g. 'Let's learn' / 'COLORS!'."""
    s0 = v.t
    v.fx("tada", v.t + 0.05)
    st, en = v.say(speech)
    v.wave(st, en)
    v.wait(3)
    sing = [o for o in objs]

    def draw(img, t):
        lt = t - s0
        cx = v.cx
        y1 = v.H * (0.30 if v.portrait else 0.30)
        y2 = v.H * (0.42 if v.portrait else 0.50)
        v.text(img, line1, cx, y1, v.unit * 0.9, scale=ease_pop((lt - 0.1) / 0.4))
        v.text(img, line2, cx, y2, v.unit * 1.6, fill=col(len(line2)), scale=ease_pop((lt - 0.35) / 0.4) * (1 + 0.04 * math.sin(lt * 6)))
        n = len(sing)
        x0, y0, x1, y1b = v.region("main")
        yb = v.H * (0.68 if v.portrait else 0.76)
        size = min(v.W / (n + 1), v.H * 0.18) * 0.9
        for i, o in enumerate(sing):
            x = v.row_x(i, n)
            v.obj(img, o, x, yb - v.bounce(t, size * 0.15, i * 0.3), size, scale=ease_pop((lt - 0.5 - i * 0.12) / 0.35))
    v.add_scene(s0, draw)
    return s0


def count(v, obj, n, color=None, speech=None):
    s0 = v.t
    plur = nm(obj, 2)
    v.say(speech or f"Let's count the {plur}!")
    marks = []
    for i in range(1, n + 1):
        st, _ = v.say(Wc(i) + "!", beats=2 if n <= 10 else 1)
        v.fx("pop", st)
        marks.append(st)
    fin, _ = v.say(f"{Wc(n)} {nm(obj, n)}!", beats=2)
    v.fx("ding", fin)
    v.wait(3)
    pts, cell = v.grid(n, v.region("main"))

    def draw(img, t):
        k = sum(1 for m in marks if t >= m)
        cx, cy = v.mid("title")
        if k:
            pulse = 1 + 0.3 * max(0.0, 1 - (t - marks[k - 1]) / 0.3)
            v.text(img, str(k), cx, cy, v.unit * 1.5, fill=col(k), scale=pulse)
        else:
            v.text(img, f"Count the {plur}!", cx, cy, v.unit * 0.8, scale=ease_pop((t - s0) / 0.4))
        for i, (x, y) in enumerate(pts):
            if t < marks[i]:
                continue
            sc = ease_pop((t - marks[i]) / 0.35)
            hop = v.bounce(t, cell * 0.06, i * 0.25) if t >= fin else 0
            big = 1 + 0.15 * max(0.0, 1 - (t - marks[i]) / 0.4)
            v.obj(img, obj, x, y - cell * 0.08 - hop, cell * 0.78, color, scale=sc * big)
            v.text(img, str(i + 1), x, y + cell * 0.42, cell * 0.17, fill=col(i + 1), scale=sc)
        cap = (f"{n} {nm(obj, n).upper()}!" if t >= fin else (W(k).upper() if k else ""))
        v.text(img, cap, *v.mid("cap"), v.unit * 0.85, fill=col(k), scale=1 + 0.1 * max(0.0, 1 - (t - (marks[k - 1] if k else s0)) / 0.3))
    v.add_scene(s0, draw)


def _split_boxes(v):
    x0, y0, x1, y1 = v.region("main")
    if v.portrait:
        my = (y0 + y1) / 2
        return (x0, y0, x1, my - v.H * 0.03), (x0, my + v.H * 0.03, x1, y1), ((x0 + x1) / 2, my)
    mx = (x0 + x1) / 2
    return (x0, y0, mx - v.W * 0.05, y1), (mx + v.W * 0.05, y0, x1, y1), (mx, (y0 + y1) / 2)


def add(v, obj, a, b, color=None):
    s0 = v.t
    c = a + b
    m_a, _ = v.say(f"{Wc(a)} {nm(obj, a)}.")
    v.fx("pop", m_a)
    m_b, _ = v.say(f"Plus {W(b)} more!")
    v.fx("pop", m_b)
    m_q, _ = v.say("How many altogether?")
    v.wait(1)
    marks = []
    for i in range(1, c + 1):
        st, _ = v.say(Wc(i) + "!")
        marks.append(st)
    m_e, end = v.say(f"{Wc(a)} plus {W(b)} equals {W(c)}!", beats=2)
    v.fx("tada", end - 0.4)
    v.wait(3)
    box_a, box_b, plus_at = _split_boxes(v)
    pa, ca = v.grid(a, box_a)
    pb, cb = v.grid(b, box_b)
    cell = min(ca, cb)
    pts = [(p, m_a) for p in pa] + [(p, m_b) for p in pb]

    def draw(img, t):
        eq = f"{a}"
        if t >= m_b:
            eq += f" + {b}"
        if t >= m_q:
            eq += " = ?" if t < end - 0.4 else f" = {c}"
        v.text(img, eq, *v.mid("title"), v.unit * 1.3, fill=INK, scale=1 + 0.12 * max(0.0, 1 - (t - (end - 0.4)) / 0.4))
        if t >= m_b:
            v.text(img, "+", *plus_at, v.unit * 1.2, fill=col(3), scale=ease_pop((t - m_b) / 0.3))
        k = sum(1 for m in marks if t >= m)
        for i, ((x, y), ts) in enumerate(pts):
            if t < ts:
                continue
            j = i if i < a else i - a
            sc = ease_pop((t - ts - j * 0.08) / 0.35)
            hop = v.bounce(t, cell * 0.06, i * 0.2) if t >= end - 0.4 else 0
            v.obj(img, obj, x, y - cell * 0.08 - hop, cell * 0.76, color, scale=sc)
            if i < k:
                v.text(img, str(i + 1), x, y + cell * 0.42, cell * 0.18, fill=col(i + 1), scale=ease_pop((t - marks[i]) / 0.25))
        if t >= end - 0.4:
            v.text(img, f"{a} + {b} = {c}", *v.mid("cap"), v.unit * 0.9, fill=col(c))
        elif k:
            v.text(img, W(k).upper(), *v.mid("cap"), v.unit * 0.85, fill=col(k))
        elif t >= m_q:
            v.text(img, "How many?", *v.mid("cap"), v.unit * 0.8, scale=1 + 0.06 * math.sin(t * 8))
    v.add_scene(s0, draw)


def sub(v, obj, a, b, color=None):
    s0 = v.t
    c = a - b
    m_a, _ = v.say(f"{Wc(a)} {nm(obj, a)}.")
    v.fx("pop", m_a)
    m_b, _ = v.say(f"{Wc(b)} {leave(obj, b)}!")
    for j in range(b):
        v.fx("whoosh", m_b + 0.3 + j * 0.25)
    m_q, _ = v.say("How many are left?")
    v.wait(1)
    marks = []
    for i in range(1, c + 1):
        st, _ = v.say(Wc(i) + "!")
        marks.append(st)
    m_e, end = v.say(f"{Wc(a)} minus {W(b)} equals {W(c)}!", beats=2)
    v.fx("tada", end - 0.4)
    v.wait(3)
    pts, cell = v.grid(a, v.region("main"))

    def draw(img, t):
        eq = f"{a}"
        if t >= m_b:
            eq += f" - {b}"
        if t >= m_q:
            eq += " = ?" if t < end - 0.4 else f" = {c}"
        v.text(img, eq, *v.mid("title"), v.unit * 1.3, scale=1 + 0.12 * max(0.0, 1 - (t - (end - 0.4)) / 0.4))
        k = sum(1 for m in marks if t >= m)
        for i, (x, y) in enumerate(pts):
            if t < m_a:
                continue
            sc = ease_pop((t - m_a - i * 0.08) / 0.35)
            dy, alpha, rot = 0.0, 1.0, 0
            if i >= c:  # leaving ones
                dep = m_b + 0.3 + (i - c) * 0.25
                p = max(0.0, (t - dep) / 0.9)
                if p >= 1:
                    continue
                dy = -p * p * v.H * 0.35
                alpha = 1 - p
                rot = 25 * p
            hop = v.bounce(t, cell * 0.06, i * 0.2) if t >= end - 0.4 else 0
            v.obj(img, obj, x, y - cell * 0.08 + dy - hop, cell * 0.76, color, scale=sc, alpha=alpha, angle=rot)
            if i < k:
                v.text(img, str(i + 1), x, y + cell * 0.42, cell * 0.18, fill=col(i + 1), scale=ease_pop((t - marks[i]) / 0.25))
        if t >= end - 0.4:
            v.text(img, f"{a} - {b} = {c}", *v.mid("cap"), v.unit * 0.9, fill=col(c))
        elif k:
            v.text(img, W(k).upper(), *v.mid("cap"), v.unit * 0.85, fill=col(k))
        elif t >= m_q:
            v.text(img, "How many left?", *v.mid("cap"), v.unit * 0.8, scale=1 + 0.06 * math.sin(t * 8))
    v.add_scene(s0, draw)


def color_lesson(v, cname, objs):
    s0 = v.t
    m0, _ = v.say(f"This color is {cname}!")
    v.fx("ding", m0)
    marks = []
    for o in objs:
        st, _ = v.say(f"{art(cname)} {cname} {nm(o, 1)}!", beats=2)
        v.fx("pop", st)
        marks.append(st)
    m_c, _ = v.sing(f"{cname.capitalize()}! {cname.capitalize()}! I see {cname}!")
    v.wait(3)
    fill, stroke = text_color(cname)
    pts, cell = v.grid(len(objs), v.region("main"))

    def draw(img, t):
        lt = t - s0
        cx, cy = v.mid("title")
        v.text(img, cname.upper(), cx, cy, v.unit * 1.5, fill=fill, stroke=stroke,
               scale=ease_pop(lt / 0.4) * (1 + (0.08 * v.bounce(t) if t >= m_c else 0)))
        mx, my = v.mid("main")
        if t < marks[0] + 0.4:  # paint blob before the objects
            p = 1 - max(0.0, (t - marks[0]) / 0.4) if t >= marks[0] else 1
            r = min(v.W, v.H) * 0.22 * ease_pop((t - m0) / 0.4) * p
            if r > 2:
                from PIL import ImageDraw
                ImageDraw.Draw(img).ellipse([mx - r, my - r, mx + r, my + r], fill=COLORS[cname], outline=dark(COLORS[cname]), width=6)
        for i, (x, y) in enumerate(pts):
            if t < marks[i]:
                continue
            hop = v.bounce(t, cell * 0.06, i * 0.3) if t >= m_c else 0
            v.obj(img, objs[i], x, y - hop, cell * 0.8, cname, scale=ease_pop((t - marks[i]) / 0.35))
        k = sum(1 for m in marks if t >= m)
        cap = (f"{cname.upper()}!" if t >= m_c else (f"{cname} {nm(objs[k - 1], 1)}" if k else ""))
        v.text(img, cap, *v.mid("cap"), v.unit * 0.8, fill=fill, stroke=stroke)
    v.add_scene(s0, draw)


def _countdown(v):
    ticks = []
    for k in (3, 2, 1):
        v.align()
        ticks.append((v.t, k))
        v.fx("tick")
        v.wait(1)
    return ticks


def quiz_count(v, obj, n, color=None):
    s0 = v.t
    m0, _ = v.say(f"How many {nm(obj, 2)} can you see?")
    v.fx("pop", m0)
    ticks = _countdown(v)
    m_a, end = v.say(f"{Wc(n)}! {Wc(n)} {nm(obj, n)}!")
    v.fx("ding", m_a)
    v.wait(3)
    pts, cell = v.grid(n, v.region("main"))
    rng = random.Random(n * 31 + len(obj))
    jit = [(rng.uniform(-.1, .1) * cell, rng.uniform(-.1, .1) * cell) for _ in pts]

    def draw(img, t):
        v.text(img, "How many?", *v.mid("title"), v.unit * 1.0, scale=ease_pop((t - s0) / 0.4))
        for i, ((x, y), (jx, jy)) in enumerate(zip(pts, jit)):
            hop = v.bounce(t, cell * 0.05, i * 0.2) if t >= m_a else 0
            v.obj(img, obj, x + jx, y + jy - cell * 0.05 - hop, cell * 0.76, color, scale=ease_pop((t - m0 - i * 0.06) / 0.35))
            if t >= m_a:
                v.text(img, str(i + 1), x + jx, y + jy + cell * 0.42, cell * 0.17, fill=col(i + 1), scale=ease_pop((t - m_a - i * 0.1) / 0.25))
        cx, cy = v.mid("cap")
        if t >= m_a:
            v.text(img, f"{n}!", cx, cy, v.unit * 1.2, fill=col(n), scale=ease_pop((t - m_a) / 0.35))
        else:
            for ts, k in ticks:
                if ts <= t < ts + v.beat:
                    v.text(img, str(k), cx, cy, v.unit * 1.1, fill=col(k), scale=ease_pop((t - ts) / 0.25))
    v.add_scene(s0, draw)


def quiz_color(v, obj, cname):
    s0 = v.t
    m0, _ = v.say(f"What color is this {nm(obj, 1)}?")
    v.fx("pop", m0)
    ticks = _countdown(v)
    m_a, _ = v.say(f"{cname.capitalize()}! It is {cname}!")
    v.fx("ding", m_a)
    v.wait(3)
    fill, stroke = text_color(cname)

    def draw(img, t):
        v.text(img, "What color?", *v.mid("title"), v.unit * 1.0, scale=ease_pop((t - s0) / 0.4))
        mx, my = v.mid("main")
        size = min(v.W, v.H) * 0.45
        hop = v.bounce(t, size * 0.05) if t >= m_a else 0
        v.obj(img, obj, mx, my - hop, size, cname, scale=ease_pop((t - m0) / 0.4))
        cx, cy = v.mid("cap")
        if t >= m_a:
            v.text(img, cname.upper() + "!", cx, cy, v.unit * 1.1, fill=fill, stroke=stroke, scale=ease_pop((t - m_a) / 0.35))
        else:
            for ts, k in ticks:
                if ts <= t < ts + v.beat:
                    v.text(img, str(k), cx, cy, v.unit * 1.1, fill=col(k), scale=ease_pop((t - ts) / 0.25))
    v.add_scene(s0, draw)


def song(v, title, lines, objs, colors=None, counts=None):
    """Sing-along: each line starts on a bar; the words show big on screen; the objects dance."""
    s0 = v.t
    v.fx("tada", v.t)
    v.wait(2)
    marks = []
    for ln in lines:
        st, en = v.sing(ln)
        marks.append((st, en, ln))
    v.wait(2)
    n = len(objs)

    def draw(img, t):
        v.text(img, title, *v.mid("title"), v.unit * 0.75, fill=col(2), scale=ease_pop((t - s0) / 0.4))
        cur, li = None, -1
        for j, (st, en, ln) in enumerate(marks):
            if t >= st - 0.15:
                cur, li = (st, ln), j
        x0, y0, x1, y1 = v.region("main")
        ylab = y0 + (y1 - y0) * (0.28 if v.portrait else 0.30)
        if cur:
            st, ln = cur
            parts = wrap(ln, 16 if v.portrait else 24)
            for j, p in enumerate(parts):
                v.text(img, p, v.cx, ylab + (j - (len(parts) - 1) / 2) * v.unit * 1.0, v.unit * 0.85,
                       fill=col(marks.index(next(m for m in marks if m[0] == st))), scale=ease_pop((t - st + 0.15) / 0.3))
        yb = y0 + (y1 - y0) * 0.78
        size = min(v.W / (n + 1), v.H * 0.2) * 0.9
        vis = counts[max(li, 0)] if counts else n
        for i, o in enumerate(objs):
            if i >= vis:
                continue
            x = v.row_x(i, n)
            c = colors[i] if colors else None
            v.obj(img, o, x, yb - v.bounce(t, size * 0.2, i * 0.5), size, c,
                  scale=ease_pop((t - s0 - i * 0.1) / 0.35), angle=8 * math.sin(math.pi * t / v.beat + i))
    v.add_scene(s0, draw)


def outro(v, objs):
    s0 = v.t
    v.fx("tada", v.t)
    v.say("Great job, friends!")
    v.say("You are so smart!", beats=2)
    st, en = v.say("See you next time! Bye bye!", beats=2)
    v.wave(st, en + 2)
    v.wait(4)
    rng = random.Random(7)
    stars = [(rng.random(), rng.random(), rng.uniform(.5, 1.2), rng.choice(list(COLORS)[:7])) for _ in range(14)]

    def draw(img, t):
        lt = t - s0
        v.text(img, "GREAT JOB!", v.cx, v.H * 0.3, v.unit * 1.5, fill=col(int(lt * 2)), scale=ease_pop(lt / 0.4))
        v.text(img, "Bye bye!", v.cx, v.H * (0.45 if v.portrait else 0.52), v.unit * 1.0, scale=ease_pop((lt - 2.5) / 0.4))
        for i, (x, y, s, c) in enumerate(stars):
            yy = (y * v.H + lt * 60 * s) % v.H
            v.obj(img, "star", x * v.W, yy, v.unit * 0.6 * s, c, scale=ease_pop((lt - i * 0.05) / 0.3), angle=lt * 40 * s)
        n = len(objs)
        size = min(v.W / (n + 1), v.H * 0.18) * 0.9
        for i, o in enumerate(objs):
            v.obj(img, o, v.row_x(i, n), v.H * 0.72 - v.bounce(t, size * 0.2, i * 0.4), size, scale=ease_pop((lt - 0.4 - i * 0.1) / 0.3))
    v.add_scene(s0, draw, tobi="corner")


# ====================================================================== songs (original lyrics)
def count_song(n):
    nums = [Wc(i) for i in range(1, n + 1)]
    if n <= 5:
        return [", ".join(nums) + "!", "Count with me, count with me!", ", ".join(nums) + "!", "Counting is fun for you and me!"]
    return [", ".join(nums[:5]) + "!", "Count with me, it's counting time!", ", ".join(nums[5:]) + "!",
            "Let's count it all again!", ", ".join(nums[:5]) + "!", ", ".join(nums[5:]) + "!"]


def color_song(cnames):
    lines = [f"{c.capitalize()}, {c}, I see {c}!" for c in cnames]
    return lines + ["Colors, colors, everywhere!", "Colors, colors, I see them there!"]


def add_song(pairs):
    lines = [f"{Wc(a)} plus {W(b)} is {W(a + b)}!" for a, b in pairs]
    return lines + ["Adding is so much fun!", "Put them together, everyone!"]


def sub_song(obj, start):
    lines = []
    for k in range(start, 0, -1):
        lines.append(f"{Wc(k)} little {nm(obj, k)}, one {leave(obj, 1)}!")
    lines.append(f"No more {nm(obj, 2)}! Bye bye!")
    return lines


# ====================================================================== episodes
def _short_once(seed, kind, level):
    rng = random.Random(seed)
    v = Video(1080, 1920, bpm=rng.choice([96, 100, 104, 108]), seed=seed, fps=30)
    v.theme = rng.randrange(6)
    objs = list(OBJECTS)
    rng.shuffle(objs)
    o = objs[0]
    meta = {}
    if kind == "count":
        n = max(3, rng.choice([5, 6, 7, 8, 10]) - level)
        header(v, "Let's count", f"1 to {n}!", objs[:3], f"Let's count to {W(n)}!")
        count(v, o, n)
        song(v, "Sing along!", count_song(n)[:4], [o] * min(n, 5))
        meta = dict(title=f"Count to {n} with {nm(o, 2).capitalize()}! 🔢 Counting for Kids",
                    topic=f"counting to {n}", tags=["counting", f"count to {n}", "numbers"])
    elif kind == "add":
        k = max(1, 2 - level // 2)
        pairs = [(rng.randint(1, 4), rng.randint(1, 4)) for _ in range(k)]
        header(v, "Let's", "ADD!", objs[:3], "Let's add!")
        for (a, b), ob in zip(pairs, objs):
            add(v, ob, a, b)
        if level < 2:
            song(v, "Sing along!", add_song(pairs)[:3], objs[:3])
        meta = dict(title=f"{pairs[0][0]} + {pairs[0][1]} = ? 🍎 Adding for Kids", topic="addition", tags=["addition", "adding", "plus"])
    elif kind == "sub":
        k = max(1, 2 - level // 2)
        pairs = []
        for _ in range(k):
            a = rng.randint(3, 6)
            pairs.append((a, rng.randint(1, a - 1)))
        header(v, "Let's", "SUBTRACT!", objs[:3], "Let's subtract!")
        for (a, b), ob in zip(pairs, objs):
            sub(v, ob, a, b)
        if level < 2:
            so = rng.choice(["duck", "balloon", "fish", "car"])
            song(v, "Sing along!", sub_song(so, 3), [so] * 3, counts=[3, 2, 1, 0])
        meta = dict(title=f"{pairs[0][0]} - {pairs[0][1]} = ? 🦆 Subtraction for Kids", topic="subtraction", tags=["subtraction", "minus", "take away"])
    elif kind == "color":
        cnames = rng.sample(["red", "blue", "yellow", "green", "orange", "purple", "pink"], max(1, 2 - level // 2))
        header(v, "Let's learn", "COLORS!", objs[:3], "Let's learn colors!")
        for c in cnames:
            color_lesson(v, c, rng.sample(COLORABLE, 3 - min(level, 1)))
        if level < 2:
            song(v, "Sing along!", color_song(cnames)[: len(cnames) + 1], rng.sample(COLORABLE, len(cnames)), cnames)
        meta = dict(title=f"Learn the Color {cnames[0].capitalize()}! 🎨 Colors for Kids", topic="colors", tags=["colors", "learn colors", cnames[0]])
    else:  # quiz
        header(v, "Quiz", "TIME!", objs[:3], "It's quiz time!")
        quiz_count(v, o, rng.randint(3, 8 - level))
        if level < 2:
            quiz_color(v, rng.choice(COLORABLE), rng.choice(["red", "blue", "yellow", "green", "orange", "purple"]))
        if level < 1:
            quiz_count(v, objs[1], rng.randint(2, 6))
        meta = dict(title="Kids Quiz! How Many Can You See? 🤔", topic="a counting and colors quiz", tags=["quiz", "counting quiz", "colors quiz"])
    v.say("Bye bye!", beats=2)
    v.wait(2)
    return v, meta


def short(seed, kind):
    for level in range(5):
        v, meta = _short_once(seed, kind, level)
        if v.duration <= 58:
            break
    meta["title"] = meta["title"][:90] + " #shorts"
    meta["description"] = (
        f"Learn {meta['topic']} with cute cartoons and a fun sing-along! 🎶\n"
        "Perfect for toddlers, preschool and kindergarten kids.\n\n"
        "#kids #learning #preschool #kindergarten #toddlers #shorts #" + " #".join(t.replace(' ', '') for t in meta["tags"]))
    meta["tags"] = meta["tags"] + ["kids learning", "preschool", "toddler learning", "educational videos for kids", "shorts"]
    return v, meta


LONG_TARGET = 470  # seconds; the outro pushes it to about 8 minutes


def long(seed, episode):
    rng = random.Random(seed)
    v = Video(1920, 1080, bpm=rng.choice([96, 100, 104]), seed=seed, fps=24)
    v.theme = rng.randrange(6)
    objs = list(OBJECTS)
    rng.shuffle(objs)
    chapters = []

    def chap(name):
        chapters.append((v.t, name))

    chap("Hello song")
    header(v, "Count, Add", "& COLORS!", objs[:4], "Hello friends! Today we will count, add, subtract, and learn colors!")
    song(v, "Hello song!", ["Hello, hello, how are you?", "Let's learn numbers, me and you!",
                            "Clap your hands and count with me!", "One, two, three, it's fun, you see!"], objs[:4])

    chap("Counting 1 to 10")
    header(v, "Let's", "COUNT!", objs[:3], "Let's count!")
    count(v, objs[0], 10)
    song(v, "Counting song!", count_song(10), [objs[0]] * 5)
    quiz_count(v, objs[1], rng.randint(3, 6))
    quiz_count(v, objs[2], rng.randint(5, 9))

    chap("Colors")
    cnames = rng.sample(["red", "blue", "yellow", "green", "orange", "purple", "pink"], 4)
    header(v, "Let's learn", "COLORS!", rng.sample(COLORABLE, 3), "Let's learn colors!")
    for c in cnames:
        color_lesson(v, c, rng.sample(COLORABLE, 3))
    song(v, "Color song!", color_song(cnames), rng.sample(COLORABLE, 4), cnames)
    for c in rng.sample(cnames, 2):
        quiz_color(v, rng.choice(COLORABLE), c)

    chap("Adding")
    header(v, "Let's", "ADD!", objs[3:6], "Let's add!")
    pairs = [(rng.randint(1, 5), rng.randint(1, 4)) for _ in range(4)]
    for (a, b), ob in zip(pairs, objs[3:7]):
        add(v, ob, a, b)
    song(v, "Adding song!", add_song(pairs[:3]), objs[3:6])

    chap("Subtracting")
    header(v, "Let's", "SUBTRACT!", objs[5:8], "Let's subtract!")
    for ob in objs[5:9]:
        a = rng.randint(3, 7)
        sub(v, ob, a, rng.randint(1, a - 1))
    sub_obj = rng.choice(["duck", "balloon", "fish", "car"])
    song(v, "Sing along!", sub_song(sub_obj, 5), [sub_obj] * 5, counts=[5, 4, 3, 2, 1, 0])

    chap("Review quiz")
    header(v, "Quiz", "TIME!", objs[:3], "Now it's quiz time!")
    i = 0
    while v.t < LONG_TARGET:
        kind = i % 4
        ob = objs[i % len(objs)]
        if kind == 0:
            quiz_count(v, ob, rng.randint(3, 9))
        elif kind == 1:
            quiz_color(v, rng.choice(COLORABLE), rng.choice(cnames))
        elif kind == 2:
            add(v, ob, rng.randint(1, 5), rng.randint(1, 5))
        else:
            a = rng.randint(4, 8)
            sub(v, ob, a, rng.randint(1, a - 2))
        i += 1

    chap("Goodbye")
    outro(v, objs[:4])

    def ts(s):
        s = int(s)
        return f"{s // 60}:{s % 60:02d}"
    title = f"Learn to Count, Add, Subtract & Colors | Fun Songs for Kids | Episode {episode}"
    desc = ("Count, add, subtract and learn colors with cute cartoon friends and fun sing-along songs! 🎶\n"
            "Made for toddlers, preschool and kindergarten kids.\n\n"
            + "\n".join(f"{ts(t)} {n}" for t, n in chapters)
            + "\n\n#kidslearning #counting #colors #preschool #kindergarten #nurseryrhymes #math")
    tags = ["counting for kids", "colors for kids", "addition for kids", "subtraction for kids", "kids songs",
            "preschool learning", "toddler learning", "learn numbers", "educational videos for kids", "kindergarten math"]
    return v, dict(title=title, description=desc, tags=tags, objs=objs[:4])


# ====================================================================== new topics (with Tobi)
from .hayvonlar import ANIMALS, SHAPES, SHAPE_FACTS, LETTERS  # noqa: E402  (registers the new objects)


def ring(img, x, y, r, color=(255, 80, 120), w=None):
    from PIL import ImageDraw
    w = w or max(4, int(r * 0.08))
    ImageDraw.Draw(img).ellipse([x - r, y - r, x + r, y + r], outline=color, width=w)


def talk(v, lines, objs=None, mood=None):
    """Tobi talks to the kids (story, intro, transitions). Big Tobi, words in a bubble."""
    s0 = v.t
    marks = []
    for k, ln in enumerate(lines):
        st, en = v.say(ln, beats=2 if k else 1)
        marks.append((st, en, ln))
        if k == 0:
            v.wave(st, min(en, st + 2.5))
    v.wait(2)
    if mood:
        v.set_mood(s0, v.t, mood)
    objs = objs or []

    def draw(img, t):
        cur = None
        for st, en, ln in marks:
            if t >= st - 0.1:
                cur = (st, ln)
        if v.portrait:
            bx0, by0, bx1, by1 = v.W * 0.06, v.H * 0.1, v.W * 0.94, v.H * 0.4
        else:
            bx0, by0, bx1, by1 = v.W * 0.44, v.H * 0.1, v.W * 0.96, v.H * 0.6
        if cur:
            from PIL import ImageDraw
            st, ln = cur
            sc = ease_pop((t - st + 0.1) / 0.3)
            d = ImageDraw.Draw(img)
            cxb, cyb = (bx0 + bx1) / 2, (by0 + by1) / 2
            hw, hh = (bx1 - bx0) / 2 * sc, (by1 - by0) / 2 * sc
            d.rounded_rectangle([cxb - hw, cyb - hh, cxb + hw, cyb + hh], radius=int(40 * sc) + 1, fill=(255, 255, 255), outline=(90, 70, 110), width=6)
            if not v.portrait:
                d.polygon([(bx0 + 10, by1 - 60), (bx0 - 60, by1 + 20), (bx0 + 70, by1 - 20)], fill=(255, 255, 255))
            parts = wrap(ln, 18 if v.portrait else 20)
            size = v.unit * (0.85 if len(parts) <= 2 else (0.72 if len(parts) <= 3 else 0.6))
            for j, p in enumerate(parts):
                v.text(img, p, cxb, cyb + (j - (len(parts) - 1) / 2) * size * 1.25, size, fill=INK, stroke=(255, 255, 255), sw=0, scale=sc)
        n = len(objs)
        for i, o in enumerate(objs):
            if v.portrait:
                x, y, sz = v.W * (i + 1) / (n + 1), v.H * 0.5, min(v.W / (n + 1), v.H * 0.14) * 0.9
            else:
                x, y, sz = v.W * (0.44 + 0.52 * (i + 1) / (n + 1)), v.H * 0.78, min(v.W * 0.5 / (n + 1), v.H * 0.25) * 0.9
            v.obj(img, o, x, y - v.bounce(t, sz * 0.12, i * 0.3), sz, scale=ease_pop((t - s0 - 0.3 - i * 0.12) / 0.35))
    v.add_scene(s0, draw, tobi="left")


def shape_lesson(v, shape, color, others):
    s0 = v.t
    m0, _ = v.say(f"This is {art(shape).lower()} {shape}!")
    v.fx("ding", m0)
    v.say(SHAPE_FACTS[shape], beats=2)
    rng = random.Random(len(v.voices) * 7 + len(shape))
    k = rng.randint(2, 4)
    items = [shape] * k + [rng.choice(others) for _ in range(rng.randint(3, 4))]
    rng.shuffle(items)
    m_q, _ = v.say(f"Can you find the {shape}s?", beats=2)
    v.wait(2)
    marks = []
    for i in range(1, k + 1):
        st, _ = v.say(Wc(i) + "!")
        v.fx("pop", st)
        marks.append(st)
    fin, _ = v.say(f"{Wc(k)} {shape}s!", beats=2)
    v.fx("tada", fin)
    v.wait(2)
    pts, cell = v.grid(len(items), v.region("main"))
    cols = [c for c in ("red", "blue", "yellow", "green", "orange", "purple", "pink") if c != color]
    icol = [color if it == shape else cols[i % len(cols)] for i, it in enumerate(items)]
    target_idx = [i for i, it in enumerate(items) if it == shape]

    def draw(img, t):
        v.text(img, shape.upper(), *v.mid("title"), v.unit * 1.3, fill=COLORS[color], scale=ease_pop((t - s0) / 0.4))
        if t < m_q:
            mx, my = v.mid("main")
            v.obj(img, shape, mx, my, min(v.W, v.H) * 0.45, color, scale=ease_pop((t - m0) / 0.4) * (1 + 0.04 * math.sin(t * 5)))
            v.text(img, SHAPE_FACTS[shape].replace("!", ""), *v.mid("cap"), v.unit * 0.55, fill=INK)
            return
        found = sum(1 for m in marks if t >= m)
        for i, ((x, y), it) in enumerate(zip(pts, items)):
            sc = ease_pop((t - m_q - i * 0.06) / 0.3)
            hit = i in target_idx[:found]
            hop = v.bounce(t, cell * 0.08, i * 0.3) if hit else 0
            v.obj(img, it, x, y - hop, cell * 0.7, icol[i], scale=sc)
            if hit:
                ring(img, x, y, cell * 0.45)
        v.text(img, f"{found} {shape}s!" if t >= fin else (W(found).upper() if found else f"Find the {shape}s!"), *v.mid("cap"), v.unit * 0.75, fill=col(found))
    v.add_scene(s0, draw)


def letter_lesson(v, letter, obj):
    s0 = v.t
    name = nm(obj, 1)
    m0, _ = v.say(f"The letter {letter}!")
    v.fx("ding", m0)
    m1, _ = v.say(f"{letter} is for {name}!", beats=2)
    v.fx("pop", m1)
    m2, _ = v.sing(f"{letter}, {letter}, {name}! {letter} is for {name}!")
    v.wait(2)
    c = col(ord(letter))

    def draw(img, t):
        mx, my = v.mid("main")
        if v.portrait:
            lx, ly, ox, oy = v.cx, v.H * 0.3, v.cx, v.H * 0.56
        else:
            lx, ly, ox, oy = v.cx - v.W * 0.17, my, v.cx + v.W * 0.17, my
        big = 1 + 0.06 * v.bounce(t) if t >= m2 else 1
        v.text(img, f"{letter}{letter.lower()}", lx, ly, v.unit * 2.6, fill=c, scale=ease_pop((t - m0) / 0.4) * big, sw=int(v.unit * 0.2))
        if t >= m1:
            v.obj(img, obj, ox, oy - v.bounce(t, v.unit * 0.2), min(v.W, v.H) * 0.36, scale=ease_pop((t - m1) / 0.4))
        if t >= m1:
            v.text(img, f"{letter} is for {name}", *v.mid("cap"), v.unit * 0.75, fill=c, scale=ease_pop((t - m1) / 0.4))
    v.add_scene(s0, draw)


def animal_sound(v, animal):
    s0 = v.t
    snd = ANIMALS[animal][1]
    m0, _ = v.say(f"This is {art(animal).lower()} {animal}!")
    v.fx("pop", m0)
    m1, _ = v.say(f"What does the {animal} say?", beats=2)
    ticks = _countdown(v)
    m2, _ = v.sing(f"{snd.capitalize()}! {snd.capitalize()}! The {animal} says {snd}!")
    v.fx("ding", m2)
    v.wait(2)

    def draw(img, t):
        v.text(img, animal.upper(), *v.mid("title"), v.unit * 1.2, fill=col(len(animal)), scale=ease_pop((t - s0) / 0.4))
        mx, my = v.mid("main")
        loud = t >= m2
        wob = 6 * math.sin(t * 18) if loud and (t - m2) % 2 < 1.2 else 0
        v.obj(img, animal, mx, my - (v.bounce(t, v.unit * 0.3) if loud else 0), min(v.W, v.H) * 0.5, scale=ease_pop((t - m0) / 0.4), angle=wob)
        cx, cy = v.mid("cap")
        if loud:
            v.text(img, snd.upper() + "!", cx, cy, v.unit * 1.1, fill=col(3), scale=1 + 0.1 * v.bounce(t))
        elif t >= m1:
            shown = False
            for ts, k in ticks:
                if ts <= t < ts + v.beat:
                    v.text(img, str(k), cx, cy, v.unit * 1.1, fill=col(k), scale=ease_pop((t - ts) / 0.25))
                    shown = True
            if not shown:
                v.text(img, "?", cx, cy, v.unit * 1.1, fill=col(2), scale=1 + 0.08 * math.sin(t * 8))
    v.add_scene(s0, draw)


def big_small(v, obj, color=None):
    s0 = v.t
    m0, _ = v.say(f"Look! A big {nm(obj, 1)}!")
    m1, _ = v.say(f"And a small {nm(obj, 1)}!", beats=2)
    m2, _ = v.sing(f"Big, big, big! Small, small, small!")
    v.wait(2)

    def draw(img, t):
        x0, y0, x1, y1 = v.region("main")
        if v.portrait:
            bx, by, sx, sy = v.cx, y0 + (y1 - y0) * 0.33, v.cx, y0 + (y1 - y0) * 0.82
            bs = min(v.W, v.H) * 0.55
        else:
            bx, by, sx, sy = x0 + (x1 - x0) * 0.3, (y0 + y1) / 2, x0 + (x1 - x0) * 0.78, y0 + (y1 - y0) * 0.75
            bs = (y1 - y0) * 0.9
        beat_big = (t >= m2) and int((t - m2) / (v.beat * 2)) % 2 == 0
        v.obj(img, obj, bx, by, bs, color, scale=ease_pop((t - m0) / 0.4) * (1.06 if beat_big else 1))
        if t >= m1:
            v.obj(img, obj, sx, sy, bs * 0.3, color, scale=ease_pop((t - m1) / 0.4) * (1.15 if (t >= m2 and not beat_big) else 1))
        cap = "BIG" if t < m1 else ("small" if t < m2 else ("BIG!" if beat_big else "small!"))
        v.text(img, cap, *v.mid("cap"), v.unit * (1.1 if cap.startswith("BIG") else 0.7), fill=col(4 if cap.startswith("BIG") else 1))
        v.text(img, "Big and small", *v.mid("title"), v.unit * 0.8, scale=ease_pop((t - s0) / 0.4))
    v.add_scene(s0, draw)


def more_less(v, obj, a, b, color=None):
    s0 = v.t
    hi = max(a, b)
    lo = min(a, b)
    m0, _ = v.say(f"Which side has more {nm(obj, 2)}?")
    ticks = _countdown(v)
    m1, _ = v.say(f"This side! {Wc(hi)} is more than {W(lo)}!")
    v.fx("tada", m1)
    v.wait(3)
    box_a, box_b, mid_at = _split_boxes(v)
    pa, ca = v.grid(a, box_a)
    pb, cb = v.grid(b, box_b)
    cell = min(ca, cb)
    win = 0 if a > b else 1

    def draw(img, t):
        v.text(img, "Which has MORE?", *v.mid("title"), v.unit * 0.85, scale=ease_pop((t - s0) / 0.4))
        for side, pts in enumerate((pa, pb)):
            good = t >= m1 and side == win
            for i, (x, y) in enumerate(pts):
                hop = v.bounce(t, cell * 0.08, i * 0.25) if good else 0
                v.obj(img, obj, x, y - hop, cell * 0.72, color, scale=ease_pop((t - m0 - i * 0.06 - side * 0.3) / 0.35),
                      alpha=0.45 if (t >= m1 and not good) else 1)
            if good:
                bx = box_a if side == 0 else box_b
                from PIL import ImageDraw
                ImageDraw.Draw(img).rounded_rectangle(bx, radius=30, outline=(255, 80, 120), width=10)
        v.text(img, "VS", *mid_at, v.unit * 0.7, fill=col(5))
        cx, cy = v.mid("cap")
        if t >= m1:
            v.text(img, f"{hi} is more than {lo}!", cx, cy, v.unit * 0.75, fill=col(hi))
        else:
            for ts, k in ticks:
                if ts <= t < ts + v.beat:
                    v.text(img, str(k), cx, cy, v.unit * 1.1, fill=col(k), scale=ease_pop((t - ts) / 0.25))
    v.add_scene(s0, draw)


EMOTION_LINES = {
    "happy": ["Tobi is happy!", "When I am happy, I smile and jump!", "Can you make a happy face?"],
    "sad": ["Oh no. Tobi is sad.", "When I am sad, a big hug helps.", "Can you make a sad face?"],
    "surprised": ["Wow! Tobi is surprised!", "Surprise! My eyes get so big!", "Can you make a surprised face?"],
    "angry": ["Grr! Tobi is angry.", "When I am angry, I take a deep breath.", "Can you take a deep breath with me?"],
    "sleepy": ["Yawn! Tobi is sleepy.", "When I am sleepy, I go to bed.", "Can you make a sleepy face?"],
}


def emotion(v, mood):
    s0 = v.t
    lines = EMOTION_LINES[mood]
    marks = []
    for k, ln in enumerate(lines):
        st, en = v.say(ln, beats=2 if k else 1)
        marks.append(st)
    v.wait(3)
    v.set_mood(s0, v.t, mood)
    word = mood.upper()

    def draw(img, t):
        if v.portrait:
            v.text(img, word, v.W / 2, v.H * 0.22, v.unit * 1.6, fill=col(len(mood)), scale=ease_pop((t - s0) / 0.4))
            if t >= marks[2]:
                v.text(img, "Your turn!", v.W / 2, v.H * 0.36, v.unit * 0.8, scale=ease_pop((t - marks[2]) / 0.4))
        else:
            v.text(img, word, v.W * 0.68, v.H * 0.35, v.unit * 1.8, fill=col(len(mood)), scale=ease_pop((t - s0) / 0.4))
            if t >= marks[2]:
                v.text(img, "Your turn!", v.W * 0.68, v.H * 0.6, v.unit * 0.9, scale=ease_pop((t - marks[2]) / 0.4))
    v.add_scene(s0, draw, tobi="left")


def odd_one_out(v, obj, odd, color=None):
    s0 = v.t
    rng = random.Random(len(v.voices) * 13 + len(obj))
    n = 5
    pos = rng.randrange(n)
    m0, _ = v.say("Which one is different?")
    ticks = _countdown(v)
    m1, _ = v.say(f"The {nm(odd, 1)}! The {nm(odd, 1)} is different!")
    v.fx("ding", m1)
    v.wait(3)
    pts, cell = v.grid(n, v.region("main"))

    def draw(img, t):
        v.text(img, "Which one is different?", *v.mid("title"), v.unit * 0.7, scale=ease_pop((t - s0) / 0.4))
        for i, (x, y) in enumerate(pts):
            o = odd if i == pos else obj
            good = t >= m1 and i == pos
            v.obj(img, o, x, y - (v.bounce(t, cell * 0.1) if good else 0), cell * 0.72, color, scale=ease_pop((t - m0 - i * 0.08) / 0.3))
            if good:
                ring(img, x, y, cell * 0.46)
        cx, cy = v.mid("cap")
        if t >= m1:
            v.text(img, f"The {nm(odd, 1)}!", cx, cy, v.unit * 0.8, fill=col(2))
        else:
            for ts, k in ticks:
                if ts <= t < ts + v.beat:
                    v.text(img, str(k), cx, cy, v.unit * 1.1, fill=col(k), scale=ease_pop((t - ts) / 0.25))
    v.add_scene(s0, draw)


def pattern(v, a, b, c=None):
    s0 = v.t
    seq = [a, b] * 3 if c is None else [a, b, c] * 2
    shown = seq[:5]
    nxt = seq[5]
    st0, _ = v.say("Look at the pattern!")
    names = ", ".join(nm(o, 1) for o in shown)
    m0, _ = v.say(names + "...", beats=2)
    m1, _ = v.say("What comes next?", beats=2)
    ticks = _countdown(v)
    m2, _ = v.say(f"{art(nm(nxt, 1))} {nm(nxt, 1)}! Great job!")
    v.fx("tada", m2)
    v.wait(3)
    pts, cell = v.grid(6, v.region("main"))
    step = (m1 - m0) / 5

    def draw(img, t):
        v.text(img, "What comes next?", *v.mid("title"), v.unit * 0.8, scale=ease_pop((t - s0) / 0.4))
        for i, (x, y) in enumerate(pts):
            if i < 5:
                ts = m0 + i * step
                hl = ts <= t < ts + step
                v.obj(img, shown[i], x, y - (cell * 0.08 if hl else 0), cell * 0.72, scale=ease_pop((t - st0 - i * 0.08) / 0.3) * (1.12 if hl else 1))
            elif t >= m2:
                v.obj(img, nxt, x, y - v.bounce(t, cell * 0.1), cell * 0.72, scale=ease_pop((t - m2) / 0.35))
                ring(img, x, y, cell * 0.46)
            else:
                v.text(img, "?", x, y, cell * 0.7, fill=col(5), scale=1 + 0.08 * math.sin(t * 8))
        cx, cy = v.mid("cap")
        for ts, k in ticks:
            if ts <= t < ts + v.beat:
                v.text(img, str(k), cx, cy, v.unit * 1.1, fill=col(k), scale=ease_pop((t - ts) / 0.25))
    v.add_scene(s0, draw)
