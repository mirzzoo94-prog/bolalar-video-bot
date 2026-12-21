"""Timeline + renderer. A lesson calls say()/wait()/fx() to lay out sound on a beat grid and
add_scene() to register a draw function; render() turns it into an mp4."""
import math
import os
import random
import subprocess
import tempfile
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import audio, fonlar
from .mascot import tobi
from .sprites import sprite

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shrift", "Fredoka.ttf")

THEMES = [  # (top colour, bottom colour) of the sky gradient
    ((255, 236, 200), (255, 205, 170)),
    ((200, 235, 255), (160, 210, 250)),
    ((220, 250, 210), (180, 230, 170)),
    ((250, 220, 245), (225, 195, 245)),
    ((255, 250, 205), (250, 225, 150)),
    ((210, 245, 245), (170, 225, 230)),
]
INK = (60, 40, 80)


@lru_cache(maxsize=64)
def font(size):
    f = ImageFont.truetype(FONT, max(8, int(size)))
    try:
        f.set_variation_by_name("Bold")
    except Exception:
        pass
    return f


def ease_pop(x):
    """0..1 -> scale with a small overshoot (cartoon pop)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


class Video:
    def __init__(self, W, H, bpm=100, seed=0, fps=30):
        self.W, self.H, self.fps, self.bpm, self.seed = W, H, fps, bpm, seed
        self.beat = 60.0 / bpm
        self.t = 0.0
        self.voices, self.effects, self.scenes = [], [], []
        self.rng = random.Random(seed)
        self.portrait = H > W
        self.theme = 0
        self.place = "meadow"
        self.waves = []  # (start, end) when Tobi waves
        self.mood = None  # (start, end, mood) overrides
        self.moods = []
        self._env = None

    # ---------------------------------------------------------- timeline
    def align(self, beats=1):
        b = self.beat * beats
        self.t = math.ceil(self.t / b - 1e-6) * b

    def say(self, text, beats=1, **kw):
        """Speak text starting on the next beat (or every `beats` beats). Returns (start, end)."""
        self.align(beats)
        pcm = audio.tts(text, **kw)
        st = self.t
        self.voices.append((st, pcm))
        self.t += len(pcm) / audio.SR
        return st, self.t

    # melody contours (scale steps) for sung lines; each word gets one note
    CONTOURS = [[0, 0, 2, 2, 3, 3, 2], [4, 4, 3, 3, 2, 2, 0], [0, 2, 4, 4, 3, 2, 0], [2, 3, 4, 3, 2, 1, 0],
                [0, 0, 4, 4, 5, 5, 4], [3, 3, 2, 2, 1, 1, 0]]
    STEP_HZ = [-20, -5, 10, 25, 40, 55]

    def sing(self, text, **kw):
        """A sung line starting on a bar. With melodic singing on, each word is voiced separately
        at the pitch of its note and placed on the half-beat grid, so the line follows a tune."""
        if not getattr(self, "melodic", False):
            return self.say(text, beats=4, pitch="+15Hz", rate="+5%", **kw)
        import re as _re
        words = [w for w in _re.findall(r"[A-Za-z']+[!?,.]?", text)]
        if not words:
            return self.say(text, beats=4, **kw)
        self.align(4)
        st = self.t
        if not hasattr(self, "_line_no"):
            self._line_no = 0
        contour = self.CONTOURS[(self.seed + self._line_no // 2) % len(self.CONTOURS)]
        self._line_no += 1
        half = self.beat / 2
        for i, w in enumerate(words):
            step = contour[min(i * len(contour) // max(1, len(words)), len(contour) - 1)]
            pcm = audio.tts(w.strip(",.!?"), pitch=f"{self.STEP_HZ[step]:+d}Hz", rate="-10%")
            self.align(0.5)
            self.voices.append((self.t, pcm))
            slots = max(1, math.ceil(len(pcm) / audio.SR / half - 0.15))
            if w[-1] in ",.!?" and i < len(words) - 1:
                slots += 1
            self.t += slots * half
        return st, self.t

    def wait(self, beats):
        self.t += beats * self.beat

    def fx(self, name, at=None):
        self.effects.append((self.t if at is None else at, name))

    def add_scene(self, start, draw, tobi="corner"):
        """tobi: corner | big | left | none"""
        self.scenes.append((start, self.t, draw, self.place, tobi))

    def wave(self, start, end):
        self.waves.append((start, end))

    def set_mood(self, start, end, mood):
        self.moods.append((start, end, mood))

    # ---------------------------------------------------------- Tobi
    def _envelope(self):
        if self._env is None:
            n = int(self.duration * 100) + 2
            env = np.zeros(n, np.float32)
            hop = audio.SR // 100
            for st, pcm in self.voices:
                k = len(pcm) // hop
                if k == 0:
                    continue
                rms = np.sqrt((pcm[: k * hop].reshape(k, hop) ** 2).mean(axis=1))
                i = int(st * 100)
                j = min(n, i + k)
                env[i:j] = np.maximum(env[i:j], rms[: j - i])
            self._env = env
        return self._env

    def draw_tobi(self, img, t, mode):
        if mode == "none":
            return
        env = self._envelope()
        i = int(t * 100)
        a = env[i] if 0 <= i < len(env) else 0
        mouth = 2 if a > 0.09 else (1 if a > 0.03 else 0)
        blink = (t % 3.7) < 0.14
        arm = "down"
        for st, en in self.waves:
            if st <= t < en:
                arm = "wave"
        mood = "happy"
        for st, en, m in self.moods:
            if st <= t < en:
                mood = m
                if m in ("happy", "surprised") and arm == "down":
                    arm = "up" if m == "happy" else "down"
        phase = int(t / self.beat * 2) % 4
        hop = abs(math.sin(math.pi * t / self.beat)) if a > 0.03 else 0
        W, H = self.W, self.H
        if mode == "big":
            h = int(H * (0.42 if self.portrait else 0.72)) // 4 * 4
            cx, bottom = (W * 0.5, H * 0.97) if self.portrait else (W * 0.5, H * 0.99)
        elif mode == "left":
            h = int(H * (0.4 if self.portrait else 0.75)) // 4 * 4
            cx, bottom = (W * 0.5, H * 0.97) if self.portrait else (W * 0.24, H * 0.99)
        else:
            h = int(H * (0.17 if self.portrait else 0.5)) // 4 * 4
            cx, bottom = (W * 0.15, H * 0.99) if self.portrait else (W * 0.105, H * 0.99)
        sp = tobi(h, mouth, blink, arm, mood, phase)
        bottom -= hop * h * 0.03
        img.paste(sp, (int(cx - sp.width / 2), int(bottom - sp.height)), sp)

    # ---------------------------------------------------------- drawing helpers
    def bounce(self, t, amount=1.0, phase=0.0):
        """Up-and-down hop in time with the music (0..1)."""
        return abs(math.sin(math.pi * (t / self.beat + phase))) * amount

    def text(self, img, s, cx, cy, size, fill=INK, stroke=(255, 255, 255), sw=None, scale=1.0):
        if scale <= 0.02 or not s:
            return
        size = size * scale
        f = font(size)
        d = ImageDraw.Draw(img)
        sw = int(size * 0.09) if sw is None else sw
        box = d.textbbox((0, 0), s, font=f, stroke_width=sw)
        w, h = box[2] - box[0], box[3] - box[1]
        # shrink to fit the width
        maxw = 2 * min(cx, self.W - cx) * 0.96
        if w > maxw:
            return self.text(img, s, cx, cy, size * maxw / w / scale * scale, fill, stroke, None, 1.0)
        d.text((cx - w / 2 - box[0], cy - h / 2 - box[1]), s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)

    def obj(self, img, name, cx, cy, size, color=None, scale=1.0, alpha=1.0, angle=0):
        if scale <= 0.02 or alpha <= 0.02:
            return
        s = int(size * scale) // 4 * 4
        if s < 8:
            return
        sp = sprite(name, s, color)
        if angle:
            sp = sp.rotate(angle, expand=True, resample=Image.BICUBIC)
        if alpha < 1:
            sp = sp.copy()
            sp.putalpha(sp.getchannel("A").point(lambda a: int(a * alpha)))
        img.paste(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)), sp)

    def grid(self, n, box):
        """Centres and cell size for n items inside box=(x0, y0, x1, y1)."""
        x0, y0, x1, y1 = box
        bw, bh = x1 - x0, y1 - y0
        best = None
        for cols in range(1, n + 1):
            rows = math.ceil(n / cols)
            cell = min(bw / cols, bh / rows)
            if best is None or cell > best[0]:
                best = (cell, cols, rows)
        cell, cols, rows = best
        pts = []
        oy = y0 + (bh - rows * cell) / 2
        for i in range(n):
            r, c = divmod(i, cols)
            in_row = min(cols, n - r * cols)
            ox = x0 + (bw - in_row * cell) / 2
            pts.append((ox + (c + 0.5) * cell, oy + (r + 0.5) * cell))
        return pts, cell

    # regions as fractions of the frame
    def region(self, name):
        W, H = self.W, self.H
        if self.portrait:
            r = {"title": (0.11, 0.20), "main": (0.23, 0.74), "cap": (0.77, 0.87)}[name]
            x0 = 0.3 if name == "cap" else 0.05
        else:
            r = {"title": (0.06, 0.18), "main": (0.21, 0.79), "cap": (0.82, 0.94)}[name]
            x0 = 0.21
        return (W * x0, H * r[0], W * 0.95, H * r[1])

    @property
    def cx(self):
        """Centre x of the lesson area (right of Tobi in landscape)."""
        x0, _, x1, _ = self.region("main")
        return (x0 + x1) / 2

    def row_x(self, i, n):
        x0, _, x1, _ = self.region("main")
        return x0 + (x1 - x0) * (i + 1) / (n + 1)

    def mid(self, name):
        x0, y0, x1, y1 = self.region(name)
        return (x0 + x1) / 2, (y0 + y1) / 2

    @property
    def unit(self):
        """Base text size."""
        return min(self.W, self.H) * 0.1

    # ---------------------------------------------------------- background
    @lru_cache(maxsize=16)
    def _bg(self, theme):
        top, bot = THEMES[theme]
        g = np.linspace(0, 1, self.H)[:, None]
        arr = (np.array(top)[None, :] * (1 - g) + np.array(bot)[None, :] * g)
        arr = np.repeat(arr[:, None, :], self.W, axis=1).astype(np.uint8)
        img = Image.fromarray(arr, "RGB")
        d = ImageDraw.Draw(img)
        # rolling green hills at the bottom
        for k, (col, hgt) in enumerate((((150, 215, 120), 0.10), ((120, 195, 100), 0.06))):
            pts = [(x, self.H * (1 - hgt) + math.sin(x / self.W * math.pi * 2 + k) * self.H * 0.02)
                   for x in range(0, self.W + 20, 20)]
            d.polygon(pts + [(self.W, self.H), (0, self.H)], fill=col)
        return img

    @lru_cache(maxsize=4)
    def _cloud(self, w):
        h = int(w * 0.55)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for cx, cy, r in ((.3, .62, .26), (.55, .45, .32), (.75, .62, .22), (.5, .7, .25)):
            d.ellipse([w * (cx - r), h * (cy - r * 1.6), w * (cx + r), h * (cy + r * 1.6)], fill=(255, 255, 255, 200))
        return im

    def background(self, t, place):
        return fonlar.frame(place, self.W, self.H, t)

    # ---------------------------------------------------------- render
    @property
    def duration(self):
        return self.t + 1.0

    def render(self, out_path, crf=23, preset="veryfast", progress=None):
        total = self.duration
        tmpdir = tempfile.mkdtemp()
        wav = os.path.join(tmpdir, "a.wav")
        audio.mix(total, self.bpm, self.seed, self.voices, self.effects, wav, getattr(self, "instrument", None))
        cmd = [audio.FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}",
               "-r", str(self.fps), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out_path]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        nframes = int(total * self.fps)
        scenes = sorted(self.scenes, key=lambda s: s[0])
        si = 0
        for i in range(nframes):
            t = i / self.fps
            while si + 1 < len(scenes) and t >= scenes[si + 1][0]:
                si += 1
            st, en, draw, place, tmode = scenes[si]
            img = self.background(t, place)
            draw(img, t)
            self.draw_tobi(img, t, tmode)
            p.stdin.write(img.tobytes())
            if progress and i % (self.fps * 10) == 0:
                progress(i / nframes)
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("ffmpeg failed")
        os.remove(wav)
        return out_path
