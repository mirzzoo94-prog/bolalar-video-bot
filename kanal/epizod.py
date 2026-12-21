"""Turn a plan from reja.py into a Video plus YouTube texts."""
import random

from . import darslar as D
from .audio import INSTRUMENTS
from .engine import Video
from .fonlar import PLACE_NAMES
from .reja import _segment

SHORT_MAX = 58.0
LONG_TARGET = 470.0


def run_segment(v, s):
    t = s["type"]
    if t == "count":
        D.count(v, s["obj"], s["n"])
    elif t == "quiz_count":
        D.quiz_count(v, s["obj"], s["n"])
    elif t == "add":
        D.add(v, s["obj"], s["a"], s["b"])
    elif t == "sub":
        D.sub(v, s["obj"], s["a"], s["b"])
    elif t == "color":
        D.color_lesson(v, s["color"], s["objs"])
    elif t == "quiz_color":
        D.quiz_color(v, s["obj"], s["color"])
    elif t == "shape":
        D.shape_lesson(v, s["shape"], s["color"], s["others"])
    elif t == "letter":
        D.letter_lesson(v, s["letter"], s["obj"])
    elif t == "animal":
        D.animal_sound(v, s["animal"])
    elif t == "big_small":
        D.big_small(v, s["obj"])
    elif t == "more_less":
        D.more_less(v, s["obj"], s["a"], s["b"])
    elif t == "emotion":
        D.emotion(v, s["mood"])
    elif t == "odd":
        D.odd_one_out(v, s["obj"], s["odd"])
    elif t == "pattern":
        D.pattern(v, s["a"], s["b"], s.get("c"))


def _colors_for(sec):
    return [s["color"] for s in sec["segments"] if s["type"] in ("color", "quiz_color")]


def _new_video(p):
    if p["kind"] == "long":
        v = Video(1920, 1080, bpm=p["bpm"], seed=p["seed"], fps=24)
    else:
        v = Video(1080, 1920, bpm=p["bpm"], seed=p["seed"], fps=30)
    v.place = p["place"]
    v.instrument = INSTRUMENTS[p["instrument"]]
    return v


def build_short(p):
    """Try the full plan, then drop parts until it fits in a Short."""
    sec = p["sections"][0]
    variants = [
        dict(intro=True, lead=True, segs=len(sec["segments"]), song=4),
        dict(intro=True, lead=False, segs=len(sec["segments"]), song=3),
        dict(intro=True, lead=False, segs=1, song=4),
        dict(intro=False, lead=False, segs=1, song=3),
        dict(intro=False, lead=False, segs=1, song=0),
    ]
    for var in variants:
        v = _new_video(p)
        if var["intro"]:
            D.talk(v, p["intro"][:1] + (sec["lead"][:1] if var["lead"] else []), sec["song_objs"][:3])
        else:
            D.header(v, *sec["header"], sec["song_objs"][:3], "Hi! I'm Tobi! " + " ".join(sec["header"]).replace("!", "") + "!")
        for s in sec["segments"][: var["segs"]]:
            run_segment(v, s)
        if var["song"]:
            objs = sec["song_objs"][:3]
            D.song(v, "Sing along!", sec["song"][: var["song"]], objs, colors=None)
        st, en = v.say("Bye bye!", beats=2)
        v.wave(st, en + 1)
        v.wait(2)
        if v.duration <= SHORT_MAX:
            break
    chapters = []
    return v, chapters


def build_long(p):
    v = _new_video(p)
    rng = random.Random(p["seed"] + 1)
    chapters = [(0.0, "Hello from Tobi")]
    all_objs = [o for sec in p["sections"] for o in sec["song_objs"]]
    D.talk(v, p["intro"], all_objs[:3])
    D.song(v, "Hello song!", ["Hello, hello, how are you?", "I am Tobi, I learn with you!",
                              "Clap your hands and stomp your feet!", "Learning with friends is really neat!"], all_objs[:4])
    for sec in p["sections"]:
        chapters.append((v.t, sec["topic"].title()))
        D.header(v, *sec["header"], sec["song_objs"][:3], " ".join(sec["header"]).replace("!", "").capitalize() + "!")
        D.talk(v, sec["lead"], sec["song_objs"][:2])
        for s in sec["segments"]:
            run_segment(v, s)
        D.song(v, "Sing along!", sec["song"], sec["song_objs"][:4])
    chapters.append((v.t, "Quiz time"))
    D.header(v, "Quiz", "TIME!", all_objs[:3], "Now it's quiz time!")
    i = 0
    quizable = ["counting", "adding", "subtracting", "colors", "animal sounds", "more or less", "odd one out", "patterns"]
    topics = [sec["topic"] for sec in p["sections"] if sec["topic"] in quizable] or ["counting", "colors"]
    extra = [t for t in quizable if t not in topics]
    rng.shuffle(extra)
    topics = topics + extra[:2]
    while v.t < LONG_TARGET:
        seg = _segment(topics[i % len(topics)], rng, p["place"], True)
        if seg["type"] == "count":  # in the quiz, counting is a question
            seg = {"type": "quiz_count", "obj": seg["obj"], "n": min(seg["n"], 9)}
        run_segment(v, seg)
        i += 1
    chapters.append((v.t, "Goodbye"))
    D.talk(v, [p["outro"]], all_objs[:3])
    D.outro(v, all_objs[:4])
    return v, chapters


def _ts(s):
    s = int(s)
    return f"{s // 60}:{s % 60:02d}"


def build(p):
    if p["kind"] == "long":
        v, chapters = build_long(p)
    else:
        v, chapters = build_short(p)
    topics = [sec["topic"] for sec in p["sections"]]
    tags = ["kids learning", "preschool", "toddler learning", "educational videos for kids", "Tobi the bear",
            "learning songs", "kindergarten"] + topics + [f"{t} for kids" for t in topics]
    hashtags = " ".join("#" + t.replace(" ", "") for t in topics)
    title = p["title"]
    if p["kind"] == "long":
        title = f"{title} | Tobi the Bear | Learning Songs for Kids"[:100]
        desc = (f"{p['description']}\n\nJoin Tobi the bear at {PLACE_NAMES[p['place']]} and learn with fun sing-along songs! 🎶\n"
                "Made for toddlers, preschool and kindergarten kids.\n\n"
                + "\n".join(f"{_ts(t)} {n}" for t, n in chapters)
                + f"\n\n#kidslearning #preschool #kindergarten #toddlers #TobiTheBear {hashtags}")
    else:
        title = f"{title} #shorts"[:100]
        desc = (f"{p['description']}\nLearn with Tobi the bear! 🐻🎶\n\n"
                f"#shorts #kids #learning #preschool #TobiTheBear {hashtags}")
    meta = dict(title=title, description=desc, tags=tags + (["shorts"] if p["kind"] != "long" else []),
                objs=[o for sec in p["sections"] for o in sec["song_objs"]][:4], topics=topics)
    return v, meta
