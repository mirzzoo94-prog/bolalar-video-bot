"""Telegram bot, run every 10 minutes by GitHub Actions.
Every day it makes 4 Shorts and 2 long (8-minute) videos on a timetable, and more on request.
Each video comes with a ready YouTube title, description and tags; long ones also with a thumbnail."""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback

import requests

from . import epizod, reja
from .audio import FF
from .engine import Video
from .mascot import tobi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOLAT = os.path.join(ROOT, "data", "holat.json")
TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
OWNERS = {int(x) for x in os.environ.get("OWNER_ID", "").replace(" ", "").split(",") if x}
API = f"https://api.telegram.org/bot{TOKEN}/"
TZ = dt.timezone(dt.timedelta(hours=5))  # Tashkent

# Tashkent-time timetable: (hour, kind)
SLOTS = [(7, "short"), (9, "long"), (11, "short"), (15, "short"), (17, "long"), (19, "short")]

TOPIC_BUTTONS = {
    "🔢 Sanash": "counting", "➕ Qo'shish": "adding", "➖ Ayirish": "subtracting", "🎨 Ranglar": "colors",
    "🔷 Shakllar": "shapes", "🔤 Alifbo": "letters", "🐮 Hayvonlar": "animal sounds", "🐘 Katta-kichik": "big and small",
    "⚖️ Ko'p-oz": "more or less", "😊 His-tuyg'ular": "feelings", "🔍 Farqini top": "odd one out", "🔁 Naqsh": "patterns",
}
KEYBOARD = {"keyboard": [["🎲 Yangi Short", "📺 Yangi uzun video"],
                         ["🔢 Sanash", "➕ Qo'shish", "➖ Ayirish"], ["🎨 Ranglar", "🔷 Shakllar", "🔤 Alifbo"],
                         ["🐮 Hayvonlar", "🐘 Katta-kichik", "⚖️ Ko'p-oz"], ["😊 His-tuyg'ular", "🔍 Farqini top", "🔁 Naqsh"],
                         ["ℹ️ Yordam"]], "resize_keyboard": True}
HELP = ("Salom! Men Tobi ayiqcha bilan bolalar uchun ingliz tilida o'quv videolari yasayman 🐻🎬\n\n"
        "🤖 Har kuni o'zim yuboraman (Toshkent vaqti bilan):\n"
        "• 4 ta Short (07:00, 11:00, 15:00, 19:00)\n"
        "• 2 ta 8 daqiqalik uzun video (09:00, 17:00)\n\n"
        "Qo'shimcha video kerak bo'lsa:\n"
        "🎲 Yangi Short: tasodifiy mavzuda\n"
        "📺 Yangi uzun video: 4 ta mavzu, qo'shiqlar va viktorina\n"
        "Mavzu tugmasi (🔢 Sanash, 🎨 Ranglar...): shu mavzuda Short\n\n"
        "Har gal joy, hikoya, qo'shiq va buyumlar yangi bo'ladi, yaqinda ishlatilganlar takrorlanmaydi.\n"
        "Har video bilan YouTube uchun sarlavha, tavsif va teglar keladi.\n\n"
        "⏱ Men har 10 daqiqada tekshiraman: video 10-20 daqiqada keladi.\n"
        "⚠️ YouTube'ga yuklaganda \"Yes, it's made for kids\" ni belgilang.")
THUMB_WORDS = {"counting": "COUNT", "adding": "ADD", "subtracting": "SUBTRACT", "colors": "COLORS", "shapes": "SHAPES",
               "letters": "ABC", "animal sounds": "ANIMALS", "big and small": "BIG & SMALL", "more or less": "MORE & LESS",
               "feelings": "FEELINGS", "odd one out": "SPOT IT", "patterns": "PATTERNS"}


# ---------------------------------------------------------------- telegram
def tg(method, files=None, **params):
    """files: {field: (filename, path, mime)}; each attempt opens the files again."""
    for attempt in range(4):
        opened = {}
        try:
            if files:
                opened = {k: (fn, open(p, "rb"), mime) for k, (fn, p, mime) in files.items()}
            r = requests.post(API + method, data=params if files else None, json=None if files else params,
                              files=opened or None, timeout=(30, 900) if files else 60)
            j = r.json()
            if j.get("ok"):
                return j["result"]
            if r.status_code == 429:
                time.sleep(j.get("parameters", {}).get("retry_after", 5) + 1)
                continue
            print("telegram error", method, j, file=sys.stderr)
            return None
        except requests.RequestException as e:
            print("telegram network", e, file=sys.stderr)
            time.sleep(5)
        finally:
            for _, fh, _ in opened.values():
                fh.close()
    return None


def send(chat, text, **kw):
    return tg("sendMessage", chat_id=chat, text=text, reply_markup=KEYBOARD, **kw)


def send_video(chat, path, caption, w, h, dur):
    return tg("sendVideo", files={"video": (os.path.basename(path), path, "video/mp4")}, chat_id=str(chat),
              caption=caption[:1000], width=str(w), height=str(h), duration=str(int(dur)), supports_streaming="true")


def send_photo(chat, path, caption):
    return tg("sendPhoto", files={"photo": (os.path.basename(path), path, "image/png")}, chat_id=str(chat), caption=caption)


# ---------------------------------------------------------------- state
def load():
    try:
        with open(HOLAT, encoding="utf8") as f:
            st = json.load(f)
    except FileNotFoundError:
        st = {}
    st.setdefault("offset", 0)
    st.setdefault("episode", 0)
    st.setdefault("short_n", 0)
    st.setdefault("queue", [])
    st.setdefault("slots", {})
    st.setdefault("history", {"topics": [], "places": [], "titles": []})
    return st


def save(st, msg="holat"):
    os.makedirs(os.path.dirname(HOLAT), exist_ok=True)
    with open(HOLAT, "w", encoding="utf8") as f:
        json.dump(st, f, indent=1, ensure_ascii=False)
    if os.environ.get("GITHUB_ACTIONS"):
        subprocess.run(["git", "add", HOLAT], cwd=ROOT)
        if subprocess.run(["git", "commit", "-q", "-m", msg], cwd=ROOT).returncode == 0:
            for _ in range(3):
                if subprocess.run(["git", "push", "-q"], cwd=ROOT).returncode == 0:
                    break
                subprocess.run(["git", "pull", "-q", "--rebase"], cwd=ROOT)


def remember(st, p):
    h = st["history"]
    h["topics"] = (h["topics"] + [s["topic"] for s in p["sections"]])[-40:]
    h["places"] = (h["places"] + [p["place"]])[-12:]
    h["titles"] = (h["titles"] + [p["title"]])[-30:]


# ---------------------------------------------------------------- video jobs
def shrink(path, dur, limit=48e6):
    """Telegram bots may send up to 50 MB; re-encode at a lower bitrate if needed."""
    if os.path.getsize(path) <= limit:
        return path
    kbps = int(limit * 8 / dur / 1000) - 140
    out = path.replace(".mp4", "_s.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-i", path, "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{kbps}k",
                    "-maxrate", f"{kbps}k", "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
                    "-movflags", "+faststart", out], check=True)
    return out


def thumbnail(p, meta, path):
    v = Video(1280, 720, seed=1)
    img = v.background(2.0, p["place"])
    words = [THUMB_WORDS[t] for t in meta["topics"][:2]]
    v.text(img, words[0] + (" &" if len(words) > 1 else "!"), 820, 150, 120, fill=(235, 64, 52), sw=12)
    if len(words) > 1:
        v.text(img, words[1] + "!", 820, 290, 120, fill=(52, 120, 235), sw=12)
    sp = tobi(560, 2, False, "wave", "happy", 1)
    img.paste(sp, (10, 720 - sp.height), sp)
    for i, o in enumerate(meta["objs"][:3]):
        v.obj(img, o, 560 + i * 230, 560, 210, angle=(-8, 6, -5)[i])
    img.save(path)
    return path


def make(chat, kind, topic, st):
    tmp = tempfile.mkdtemp()
    if kind == "long":
        st["episode"] += 1
        num = st["episode"]
        label = f"📺 Uzun video, {num}-qism"
    else:
        st["short_n"] += 1
        num = st["short_n"]
        label = f"🎬 Short #{num}"
    seed = int(time.time()) % 1_000_000 + num * 7919
    p = reja.plan(kind, seed, st["history"], topic)
    remember(st, p)
    save(st, "reja")
    v, meta = epizod.build(p)
    topics_uz = ", ".join(next((k for k, t in TOPIC_BUTTONS.items() if t == x), x) for x in meta["topics"])
    send(chat, f"⏳ {label} tayyorlanyapti ({int(v.duration)} soniya)\nMavzu: {topics_uz}\nJoy: {p['place']}"
               + ("" if p.get("ai") else "\n(Gemini javob bermadi, tayyor matnlar ishlatildi)"))
    out = os.path.join(tmp, f"{kind}_{num}.mp4")
    t0 = time.time()
    v.render(out, crf=24 if kind == "long" else 22)
    print(f"rendered {out} in {time.time() - t0:.0f}s, {os.path.getsize(out) / 1e6:.1f} MB")
    out = shrink(out, v.duration)
    if not send_video(chat, out, f"{label}\n\n{meta['title']}", v.W, v.H, v.duration):
        send(chat, "❌ Videoni yuborib bo'lmadi.")
        return
    if kind == "long":
        send_photo(chat, thumbnail(p, meta, os.path.join(tmp, "thumb.png")), "🖼 YouTube uchun muqova (Thumbnail)")
    send(chat, f"📋 YouTube uchun (nusxa olib qo'ying):\n\nSARLAVHA (Title):\n{meta['title']}\n\n"
               f"TAVSIF (Description):\n{meta['description']}\n\nTEGLAR (Tags):\n{', '.join(meta['tags'])}\n\n"
               f"✅ \"Made for kids\" ni belgilashni unutmang.")


# ---------------------------------------------------------------- main
def due_slots(st, now):
    today = now.strftime("%Y-%m-%d")
    done = st["slots"].setdefault(today, [])
    st["slots"] = {k: v for k, v in st["slots"].items() if k >= (now - dt.timedelta(days=3)).strftime("%Y-%m-%d")}
    st["slots"].setdefault(today, done)
    out = []
    for hour, kind in SLOTS:
        key = f"{hour:02d}-{kind}"
        if now.hour >= hour and key not in done:
            done.append(key)
            out.append(kind)
    return out


def main():
    if not TOKEN:
        sys.exit("TELEGRAM_TOKEN is not set")
    st = load()
    ups = tg("getUpdates", offset=st["offset"], timeout=0, allowed_updates=["message"]) or []
    for u in ups:
        st["offset"] = u["update_id"] + 1
        m = u.get("message") or {}
        chat = m.get("chat", {}).get("id")
        uid = m.get("from", {}).get("id")
        text = (m.get("text") or "").strip()
        if not chat:
            continue
        if uid not in OWNERS:
            tg("sendMessage", chat_id=chat, text="Bu shaxsiy bot. / This is a private bot.")
            continue
        job = None
        if text == "🎲 Yangi Short":
            job = [chat, "short", None]
        elif text == "📺 Yangi uzun video":
            job = [chat, "long", None]
        elif text in TOPIC_BUTTONS:
            job = [chat, "short", TOPIC_BUTTONS[text]]
        if job:
            st["queue"].append(job)
            send(chat, f"👍 Qabul qilindi! Navbatda: {len(st['queue'])} ta video.")
        else:
            send(chat, HELP)
    if ups:
        save(st, "buyruqlar")

    if OWNERS:
        for kind in due_slots(st, dt.datetime.now(TZ)):
            st["queue"].append([min(OWNERS), kind, None])
        save(st, "jadval")

    while st["queue"]:
        chat, kind, topic = st["queue"].pop(0)
        save(st, "navbat")  # taken off the queue first, so a crash cannot repeat it forever
        try:
            make(chat, kind, topic, st)
        except Exception:
            traceback.print_exc()
            send(chat, "❌ Xatolik yuz berdi, video chiqmadi. Qaytadan bosib ko'ring.")
        save(st, "tayyor")


if __name__ == "__main__":
    main()
