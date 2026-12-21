"""Voice (free edge-tts), synthesised background music and sound effects. Everything is made here,
so there is no copyrighted audio in the videos."""
import asyncio
import hashlib
import os
import random
import subprocess
import time

import edge_tts
import imageio_ffmpeg
import numpy as np

SR = 44100
FF = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "tts_cache")
VOICE = "en-US-AnaNeural"  # a child's voice


# ---------------------------------------------------------------- voice
def decode(path):
    out = subprocess.run([FF, "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def _trim(x, thr=0.012):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(0.01 * SR))
    b = min(len(x), idx[-1] + int(0.06 * SR))
    return x[a:b]


def tts(text, voice=VOICE, rate="+0%", pitch="+0Hz"):
    key = hashlib.md5(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()
    mp3 = os.path.join(CACHE, key + ".mp3")
    if not os.path.exists(mp3):
        os.makedirs(CACHE, exist_ok=True)
        err = None
        for attempt in range(6):
            try:
                asyncio.run(edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(mp3 + ".tmp"))
                os.replace(mp3 + ".tmp", mp3)
                break
            except Exception as e:  # network hiccups
                err = e
                time.sleep(2 + attempt * 2)
        else:
            raise RuntimeError(f"TTS failed for {text!r}: {err}")
    return _trim(decode(mp3))


# ---------------------------------------------------------------- synth helpers
def _midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _env(n, decay, attack=0.004):
    t = np.arange(n) / SR
    e = np.exp(-t / decay)
    a = max(1, int(attack * SR))
    e[:a] *= np.linspace(0, 1, a)
    return e


def tone(freq, dur, kind="pluck"):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if kind == "bell":  # glockenspiel-ish
        w = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t / 0.08)
        return w * _env(n, 0.35)
    if kind == "bass":
        w = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)
        return w * _env(n, 0.30, 0.01)
    if kind == "marimba":
        w = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t / 0.03)
        return w * _env(n, 0.18, 0.002)
    if kind == "piano":
        w = sum(np.sin(2 * np.pi * freq * k * t) * np.exp(-t * k * 1.5) / k ** 1.3 for k in range(1, 7))
        return w * _env(n, 0.6, 0.003)
    if kind == "flute":
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t)
        w = np.sin(2 * np.pi * freq * vib * t) + 0.15 * np.sin(2 * np.pi * 2 * freq * t)
        e = np.minimum(1, t / 0.04) * np.minimum(1, np.maximum(0, (dur - t) / 0.08))
        return w * e * 0.8
    if kind == "pad":
        w = sum(np.sin(2 * np.pi * freq * k * t) / k ** 1.6 for k in range(1, 5))
        e = np.minimum(1, t / 0.05) * np.exp(-t / 0.5)
        return w * e
    # pluck (ukulele-like)
    w = sum(np.sin(2 * np.pi * freq * k * t) * np.exp(-t * k * 3) / k for k in range(1, 6))
    return w * _env(n, 0.22)


def _noise(n, rng):
    return rng.uniform(-1, 1, n)


def kick():
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.07)


def clap(rng):
    n = int(0.12 * SR)
    x = np.diff(_noise(n + 1, rng)) * _env(n, 0.035)
    return x * 0.5


def shaker(rng):
    n = int(0.05 * SR)
    return np.diff(_noise(n + 1, rng)) * _env(n, 0.012) * 0.3


def _add(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i] * gain


# ---------------------------------------------------------------- music
PROGRESSIONS = [[0, 7, 9, 5], [0, 5, 7, 0], [0, 9, 5, 7], [0, 5, 0, 7], [0, 4, 5, 7]]
MINOR_DEGREES = {2, 4, 9}
RHYTHMS = [[1, 1, 1, 1], [.5, .5, 1, 1, 1], [1, .5, .5, 2], [1.5, .5, 1, 1], [.5, .5, .5, .5, 2], [2, 1, 1]]


INSTRUMENTS = [("bell", "pluck"), ("marimba", "pluck"), ("piano", "piano"), ("flute", "marimba"),
               ("bell", "piano"), ("marimba", "marimba"), ("flute", "pluck")]


def music(total, bpm, seed, instrument=None):
    """A cheerful, repeating 4-bar tune (original, generated from the seed) for `total` seconds."""
    rng = random.Random(seed)
    lead, comp = instrument or INSTRUMENTS[seed % len(INSTRUMENTS)]
    nrng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    bar = beat * 4
    key = rng.choice([60, 62, 65, 67, 57])
    prog = rng.choice(PROGRESSIONS)
    pent = [0, 2, 4, 7, 9, 12, 14, 16]

    # a 4-bar melody motif, built once and repeated so it is catchy
    motif = []
    prev = 4
    for b in range(4):
        root = prog[b]
        chord = [root, root + (3 if root in MINOR_DEGREES else 4), root + 7]
        pos = 0.0
        for dur in rng.choice(RHYTHMS):
            if pos == 0:
                note = rng.choice(chord) % 12 + 12
            else:
                cand = sorted(pent, key=lambda p: abs(p - prev))[:3]
                note = rng.choice(cand)
            prev = note
            motif.append((b * 4 + pos, dur, note))
            pos += dur

    buf = np.zeros(int((total + 2) * SR), np.float32)
    nbars = int(total / bar) + 1
    for bi in range(nbars):
        t0 = bi * bar
        root = prog[bi % 4]
        third = 3 if root in MINOR_DEGREES else 4
        triad = [key + root, key + root + third, key + root + 7]
        # bass on 1 and 3
        for k in (0, 2):
            _add(buf, tone(_midi(key + root - 24), beat * 1.6, "bass"), t0 + k * beat, 0.32)
        # ukulele strum on every beat, quieter off-beats
        for k in range(4):
            for j, m in enumerate(triad):
                _add(buf, tone(_midi(m), beat * 1.2, comp), t0 + k * beat + j * 0.012, (0.09 if k % 2 == 0 else 0.06) * (0.8 if comp == "piano" else 1))
        # drums
        for k in range(4):
            if k % 2 == 0:
                _add(buf, kick(), t0 + k * beat, 0.5)
            else:
                _add(buf, clap(nrng), t0 + k * beat, 0.35)
            _add(buf, shaker(nrng), t0 + k * beat + beat / 2, 0.5)
        # melody: plays 8 bars, rests 8 bars (keeps it from getting tiring)
        if (bi // 8) % 2 == 0:
            for pos, dur, note in motif:
                if int(pos // 4) == bi % 4:
                    _add(buf, tone(_midi(key + note + 12), dur * beat + (0.02 if lead == "flute" else 0.3), lead), t0 + (pos % 4) * beat, 0.16)
    return buf[: int(total * SR)]


# ---------------------------------------------------------------- sound effects
def sfx(name, seed=0):
    rng = np.random.default_rng(seed)
    if name == "pop":
        n = int(0.09 * SR)
        t = np.arange(n) / SR
        f = 500 + 900 * t / 0.09
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.03) * 0.5
    if name == "ding":
        return (tone(_midi(84), 0.9, "bell") + 0.6 * tone(_midi(91), 0.9, "bell")) * 0.35
    if name == "tada":
        out = np.zeros(int(1.2 * SR))
        for i, m in enumerate([72, 76, 79, 84]):
            _add(out, tone(_midi(m), 0.8, "bell"), i * 0.09, 0.3)
        return out
    if name == "whoosh":
        n = int(0.45 * SR)
        x = np.convolve(_noise(n, rng), np.ones(12) / 12, "same")
        t = np.arange(n) / n
        return x * np.sin(np.pi * t) ** 2 * 0.6
    if name == "tick":
        return tone(_midi(96), 0.08, "bell") * 0.3
    raise KeyError(name)


# ---------------------------------------------------------------- mixing
def mix(total, bpm, seed, voices, effects, path, instrument=None):
    """voices: [(start, pcm)], effects: [(start, name)]. Writes a wav file to path."""
    n = int(total * SR)
    v = np.zeros(n, np.float32)
    for st, pcm in voices:
        _add(v, pcm, st)
    fx = np.zeros(n, np.float32)
    for i, (st, name) in enumerate(effects):
        _add(fx, sfx(name, i), st)
    m = music(total, bpm, seed, instrument)[:n]
    if len(m) < n:
        m = np.pad(m, (0, n - len(m)))
    # duck the music under the voice
    env = np.abs(v)
    k = int(0.15 * SR)
    env = np.convolve(env, np.ones(k) / k, "same")
    duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
    out = m * 0.55 * duck + v * 1.0 + fx * 0.8
    # fade in/out
    f = int(0.5 * SR)
    out[:f] *= np.linspace(0, 1, f)
    out[-f * 3:] *= np.linspace(1, 0, f * 3)
    peak = np.max(np.abs(out)) or 1
    out = (out / peak * 0.92).astype(np.float32)
    subprocess.run([FF, "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", path],
                   input=out.tobytes(), check=True)
