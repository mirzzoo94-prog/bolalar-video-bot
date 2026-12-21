"""Endless episode ideas. The code picks the skeleton at random (topics, place, objects, numbers), avoiding
what was used lately, so the maths is always right; Gemini writes Tobi's story lines, the songs and the title.
If Gemini is not available, built-in templates are used."""
import json
import os
import random
import re
import time
import urllib.error
import urllib.request

from . import hayvonlar  # noqa: F401  (registers objects)
from .audio import INSTRUMENTS
from .fonlar import PLACES, PLACE_NAMES
from .hayvonlar import ANIMALS, SHAPES, LETTERS
from .sprites import COLORABLE, OBJECTS

TOPICS = ["counting", "adding", "subtracting", "colors", "shapes", "letters", "animal sounds",
          "big and small", "more or less", "feelings", "odd one out", "patterns"]
TOPIC_TITLES = {"counting": ("Let's", "COUNT!"), "adding": ("Let's", "ADD!"), "subtracting": ("Let's", "SUBTRACT!"),
                "colors": ("Let's learn", "COLORS!"), "shapes": ("Let's learn", "SHAPES!"), "letters": ("Let's learn", "ABC!"),
                "animal sounds": ("Animal", "SOUNDS!"), "big and small": ("Big and", "SMALL!"),
                "more or less": ("More or", "LESS?"), "feelings": ("How do you", "FEEL?"),
                "odd one out": ("Spot the", "DIFFERENT!"), "patterns": ("Fun", "PATTERNS!")}
COLOR_NAMES = ["red", "blue", "yellow", "green", "orange", "purple", "pink"]
MOODS = ["happy", "sad", "surprised", "angry", "sleepy"]
PLACE_OBJECTS = {
    "farm": ["cow", "pig", "sheep", "chick", "dog", "cat", "duck", "carrot", "egg", "apple"],
    "ocean": ["fish", "boat", "duck", "star", "ball"],
    "space": ["rocket", "star", "moon", "sun", "balloon"],
    "forest": ["owl", "bunny", "tree", "bee", "flower", "frog", "monkey"],
    "winter": ["house", "star", "moon", "ball", "cupcake", "bunny"],
    "beach": ["fish", "boat", "sun", "ice_cream", "ball", "kite", "umbrella"],
    "candy": ["cupcake", "ice_cream", "balloon", "star", "heart", "apple"],
    "meadow": ["flower", "bee", "bunny", "kite", "balloon", "duck", "frog"],
}
COUNTABLE = [o for o in OBJECTS if o not in SHAPES] + ["heart", "star"]


def _least_recent(items, recent, rng, k=1):
    """Pick k items, unused ones first, then the ones used longest ago."""
    def score(it):
        idx = max((i for i, r in enumerate(recent) if r == it), default=-1)
        return (idx, rng.random())
    return sorted(items, key=score)[:k]


def _objs(rng, place, k):
    local = [o for o in PLACE_OBJECTS[place] if o in OBJECTS]
    out = rng.sample(local, min(k, len(local)))
    while len(out) < k:
        o = rng.choice(COUNTABLE)
        if o not in out:
            out.append(o)
    return out


def _segment(topic, rng, place, long):
    o = _objs(rng, place, 3)
    if topic == "counting":
        if rng.random() < 0.6:
            return {"type": "count", "obj": o[0], "n": rng.randint(4, 20 if long and rng.random() < 0.3 else 10)}
        return {"type": "quiz_count", "obj": o[0], "n": rng.randint(3, 9)}
    if topic == "adding":
        return {"type": "add", "obj": o[0], "a": rng.randint(1, 5), "b": rng.randint(1, 4)}
    if topic == "subtracting":
        a = rng.randint(3, 8)
        return {"type": "sub", "obj": o[0], "a": a, "b": rng.randint(1, a - 1)}
    if topic == "colors":
        c = rng.choice(COLOR_NAMES)
        if rng.random() < 0.7:
            return {"type": "color", "color": c, "objs": rng.sample(COLORABLE, 3)}
        return {"type": "quiz_color", "obj": rng.choice(COLORABLE), "color": c}
    if topic == "shapes":
        s = rng.choice(SHAPES)
        return {"type": "shape", "shape": s, "color": rng.choice(COLOR_NAMES), "others": rng.sample([x for x in SHAPES if x != s], 3)}
    if topic == "letters":
        L = rng.choice(sorted(LETTERS))
        return {"type": "letter", "letter": L, "obj": rng.choice(LETTERS[L])}
    if topic == "animal sounds":
        return {"type": "animal", "animal": rng.choice([a for a, (_, s) in ANIMALS.items() if s])}
    if topic == "big and small":
        return {"type": "big_small", "obj": o[0]}
    if topic == "more or less":
        a = rng.randint(1, 6)
        b = rng.choice([x for x in range(1, 7) if x != a])
        return {"type": "more_less", "obj": o[0], "a": a, "b": b}
    if topic == "feelings":
        return {"type": "emotion", "mood": rng.choice(MOODS)}
    if topic == "odd one out":
        return {"type": "odd", "obj": o[0], "odd": o[1]}
    if topic == "patterns":
        return {"type": "pattern", "a": o[0], "b": o[1], "c": o[2] if rng.random() < 0.3 else None}
    raise KeyError(topic)


def _dedupe(segs):
    seen, out = set(), []
    for s in segs:
        key = json.dumps(s, sort_keys=True)
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


def skeleton(kind, seed, history, topic=None):
    rng = random.Random(seed)
    recent_topics = history.get("topics", [])
    recent_places = history.get("places", [])
    place = _least_recent(PLACES, recent_places[-5:], rng)[0]
    long = kind == "long"
    topics = _least_recent(TOPICS, recent_topics[-14:], rng, 4 if long else 1)
    if topic in TOPICS:
        topics = [topic] + [t for t in topics if t != topic][: (3 if long else 0)]
    if long:
        # keep maths in every long episode
        if not any(t in topics for t in ("counting", "adding", "subtracting")):
            topics[-1] = rng.choice(["counting", "adding", "subtracting"])
    sections = []
    for tp in topics:
        n = 3 if long else (2 if tp not in ("counting", "feelings") else 1)
        segs = _dedupe([_segment(tp, rng, place, long) for _ in range(n)])
        sections.append({"topic": tp, "header": list(TOPIC_TITLES[tp]), "segments": segs,
                         "song_objs": _objs(rng, place, 4)})
    return {"kind": kind, "seed": seed, "place": place, "bpm": rng.choice([92, 96, 100, 104, 108]),
            "instrument": rng.randrange(len(INSTRUMENTS)), "sections": sections}


# ------------------------------------------------------------------ Gemini
MODELS = [m.strip() for m in os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite,gemini-3.5-flash,gemini-flash-lite-latest").split(",") if m.strip()]
SYSTEM = """You write scripts for a YouTube channel for kids aged 2-5 in the USA. The host is Tobi,
a friendly little brown bear with a red scarf (an original character). Rules:
- Very simple, warm, positive American English. Short sentences (max 12 words). No scary or sad themes,
  no brand names, no existing cartoon characters, no real people, no websites.
- Never state a number fact or count that is not given to you. Do not mention specific quantities in
  stories or songs unless they are given.
- Songs must be original, simple and repetitive (like nursery rhymes), 4 to 6 lines, max 8 words per line,
  rhyming where you can.
Return only JSON."""


def gemini(prompt):
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        return None
    body = {"systemInstruction": {"parts": [{"text": SYSTEM}]}, "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 1.0, "responseMimeType": "application/json"}}
    for rnd in range(3):  # when Google is busy (503), wait and go round the models again
        if rnd:
            time.sleep(90)
        ans = _gemini_round(body, key)
        if ans is not None:
            return ans
    return None


def _gemini_round(body, key):
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
                    "Content-Type": "application/json", "x-goog-api-key": key})
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.loads(r.read())
                text = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
                return json.loads(text)
            except urllib.error.HTTPError as e:
                print(f"Gemini {model} {e.code}: {e.read().decode(errors='ignore')[:200]}")
                if e.code in (429, 500, 503):
                    time.sleep(10 * (attempt + 1))
                    continue
                break
            except Exception as e:
                print(f"Gemini {model} bad answer: {e}")
                time.sleep(3)
    return None


def _clean(s, maxlen=110):
    if not isinstance(s, str):
        return None
    s = re.sub(r"[^A-Za-z0-9 ,.!?'\-]", "", s.replace("’", "'")).strip()
    s = re.sub(r"\s+", " ", s)
    if not s or len(s) > maxlen:
        return None
    if re.search(r"\d", s):  # numbers only come from the code
        return None
    return s


def _lines(x, k, maxlen=110):
    if not isinstance(x, list):
        return []
    out = [c for c in (_clean(i, maxlen) for i in x) if c]
    return out[:k]


def _describe(seg):
    t = seg["type"]
    if t == "count":
        return f"count {seg['n']} {OBJECTS[seg['obj']][3]}"
    if t == "quiz_count":
        return f"quiz: how many {OBJECTS[seg['obj']][3]}"
    if t == "add":
        return f"{seg['a']} + {seg['b']} with {OBJECTS[seg['obj']][3]}"
    if t == "sub":
        return f"{seg['a']} - {seg['b']} with {OBJECTS[seg['obj']][3]}"
    if t == "color":
        return f"the color {seg['color']}"
    if t == "quiz_color":
        return f"quiz: what color ({seg['color']})"
    if t == "shape":
        return f"the {seg['shape']}"
    if t == "letter":
        return f"letter {seg['letter']} for {OBJECTS[seg['obj']][2]}"
    if t == "animal":
        return f"the {seg['animal']} and its sound"
    if t == "big_small":
        return f"big and small {OBJECTS[seg['obj']][3]}"
    if t == "more_less":
        return f"which group has more {OBJECTS[seg['obj']][3]}"
    if t == "emotion":
        return f"feeling {seg['mood']}"
    if t == "odd":
        return f"which one is different ({OBJECTS[seg['odd']][2]} among {OBJECTS[seg['obj']][3]})"
    if t == "pattern":
        return "a picture pattern"
    return t


FALLBACK_SONGS = {
    "counting": ["Count with me, count with me!", "Numbers are fun, you see!", "Clap your hands and count along!", "Counting is our happy song!"],
    "adding": ["Put them together, one more friend!", "Adding is fun from start to end!", "Plus, plus, plus, we add today!", "Adding numbers, hip hooray!"],
    "subtracting": ["Some go away, wave bye bye!", "Take some away, oh my, oh my!", "Count what is left, one by one!", "Subtracting is so much fun!"],
    "colors": ["Colors, colors, everywhere!", "Colors here and colors there!", "Look around and you will see!", "Pretty colors, you and me!"],
    "shapes": ["Shapes, shapes, look around!", "Shapes are everywhere we found!", "Round and square and pointy too!", "Shapes for me and shapes for you!"],
    "letters": ["A, B, C, sing with me!", "Letters make the words we see!", "Say the sound and say it loud!", "Letters make us very proud!"],
    "animal sounds": ["Animals, animals, what do you say?", "Animals sing and play all day!", "Moo and baa and quack, quack, quack!", "Animal friends, come back, come back!"],
    "big and small": ["Big, big, big, so very tall!", "Small, small, small, so very small!", "Big and small, we know them all!", "Big and small, big and small!"],
    "more or less": ["More or less, can you guess?", "Look and count, you are the best!", "More is many, less is few!", "Counting more is fun to do!"],
    "feelings": ["Happy, sad, it is okay!", "Feelings come and go each day!", "Take a breath and give a hug!", "Snuggle, snuggle, like a bug!"],
    "odd one out": ["Look, look, look with me!", "Which one is different, can you see?", "Use your eyes and find it now!", "You found it! Wow, wow, wow!"],
    "patterns": ["Pattern, pattern, what comes next?", "Look and think, you are the best!", "Red and blue and red again!", "Patterns are our happy friend!"],
}


def plan(kind, seed, history, topic=None):
    sk = skeleton(kind, seed, history, topic)
    place = PLACE_NAMES[sk["place"]]
    desc = []
    for i, sec in enumerate(sk["sections"]):
        desc.append(f"Section {i + 1}: {sec['topic']} ({'; '.join(_describe(s) for s in sec['segments'])})")
    recent = "\n".join("- " + t for t in history.get("titles", [])[-20:]) or "(none yet)"
    prompt = f"""Make a {'8-minute video' if kind == 'long' else 'YouTube Short (under 1 minute)'} episode.
Setting: Tobi is at {place}.
{chr(10).join(desc)}

Invent a tiny, fun story reason for Tobi to be there and learn these things (a picnic, helping a friend,
a treasure hunt, a birthday...), different from these recent titles:
{recent}

Return JSON:
{{"title": "catchy YouTube title, max 60 characters, mention the topic, no numbers, no emoji",
 "intro": ["{'2 or 3' if kind == 'long' else '1'} short lines Tobi says to start the story (he introduces himself as Tobi)"],
 "sections": [{{"lead": ["1 or 2 short lines leading into this section, part of the story"],
               "song": ["4-6 line original sing-along song about this section's topic"]}}  (one per section, same order)],
 "outro": "one short goodbye line that ends the story",
 "description": "2 sentences for the YouTube description"}}"""
    g = gemini(prompt) or {}
    secs = g.get("sections") if isinstance(g.get("sections"), list) else []
    title = _clean(g.get("title"), 70)
    intro = _lines(g.get("intro"), 3 if kind == "long" else 1)
    for i, sec in enumerate(sk["sections"]):
        gs = secs[i] if i < len(secs) and isinstance(secs[i], dict) else {}
        song = _lines(gs.get("song"), 6, 60)
        sec["lead"] = _lines(gs.get("lead"), 2) or [f"Now let's learn about {sec['topic']}!"]
        sec["song"] = song if len(song) >= 3 else FALLBACK_SONGS[sec["topic"]]
    sk["title"] = title or f"Learn {', '.join(s['topic'].title() for s in sk['sections'])} with Tobi"
    sk["intro"] = intro or [f"Hi friends! I'm Tobi! Today I am at {place}!"]
    sk["outro"] = _clean(g.get("outro")) or "That was so much fun! Bye bye, friends!"
    sk["description"] = _clean(g.get("description"), 300) or "Learn and sing along with Tobi the bear!"
    sk["ai"] = bool(g)
    return sk
