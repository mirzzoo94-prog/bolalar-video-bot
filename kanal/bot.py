"""Telegram bot, run every few minutes by GitHub Actions.
Reads the owner's button presses, makes the videos they asked for, and once a day makes a new Short
on its own (and a long video on Mondays and Thursdays). Videos come back with a ready title,
description and tags for YouTube / Instagram."""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback

import requests

from . import darslar
from .audio import FF
from .engine import Video, ease_pop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOLAT = os.path.join(ROOT, "data", "holat.json")
TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
OWNERS = {int(x) for x in os.environ.get("OWNER_ID", "").replace(" ", "").split(",") if x}
API = f"https://api.telegram.org/bot{TOKEN}/"
TZ = dt.timezone(dt.timedelta(hours=5))  # Tashkent

BUTTONS = {
    "🔢 Sanash": ("short", "count"),
    "➕ Qo'shish": ("short", "add"),
    "➖ Ayirish": ("short", "sub"),
    "🎨 Ranglar": ("short", "color"),
    "❓ Viktorina": ("short", "quiz"),
    "📺 Uzun video (8 daqiqa)": ("long", None),
}
KEYBOARD = {"keyboard": [["🔢 Sanash", "➕ Qo'shish", "➖ Ayirish"], ["🎨 Ranglar", "❓ Viktorina"],
                         ["📺 Uzun video (8 daqiqa)"], ["ℹ️ Yordam"]], "resize_keyboard": True}
AUTO_KINDS = ["count", "color", "add", "quiz", "sub"]
HELP = ("Salom! Men bolalar kanali uchun video yasayman 🎬\n\n"
        "Pastdagi tugmalardan birini bosing:\n"
        "🔢 Sanash, ➕ Qo'shish, ➖ Ayirish, 🎨 Ranglar, ❓ Viktorina: Shorts/Reels uchun 30-60 soniyalik vertikal video\n"
        "📺 Uzun video: YouTube uchun 8 daqiqalik gorizontal video\n\n"
        "Har bir video bilan YouTube uchun tayyor sarlavha, tavsif va teglar ham keladi.\n\n"
        "⏱ Men har 10 daqiqada tekshiraman, shuning uchun video 10-30 daqiqada keladi (uzun video biroz ko'proq).\n"
        "🤖 O'zim ham har kuni bitta Short, dushanba va payshanba kunlari bitta uzun video yuboraman.\n\n"
        "⚠️ YouTube'ga yuklaganda \"Yes, it's made for kids\" (bolalar uchun) ni albatta belgilang.")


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
            return json.load(f)
    except FileNotFoundError:
        return {"offset": 0, "episode": 0, "short_n": 0, "auto_short": "", "auto_long": "", "queue": []}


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


def thumbnail(meta, path):
    v = Video(1280, 720, seed=1)
    img = v.background(3.0, 3)
    v.text(img, "COUNT & COLORS!", 640, 150, 120, fill=(235, 64, 52), sw=12)
    v.text(img, "1 + 2 = 3", 640, 300, 110, fill=(52, 120, 235), sw=12)
    for i, o in enumerate(meta["objs"]):
        v.obj(img, o, 1280 * (i + 1) / 5, 520, 230, scale=1.0, angle=(-8, 6, -5, 8)[i])
    img.save(path)
    return path


def make(chat, kind, sub, st):
    tmp = tempfile.mkdtemp()
    if kind == "long":
        st["episode"] += 1
        ep = st["episode"]
        v, meta = darslar.long(ep * 7919, ep)
        label = f"📺 Uzun video, {ep}-qism"
    else:
        st["short_n"] += 1
        v, meta = darslar.short(1000 + st["short_n"] * 13, sub)
        label = f"🎬 Short #{st['short_n']}"
    save(st, "raqam")
    send(chat, f"⏳ {label} tayyorlanyapti ({int(v.duration)} soniya)...")
    out = os.path.join(tmp, ("long" if kind == "long" else "short") + f"_{st['episode'] if kind == 'long' else st['short_n']}.mp4")
    t0 = time.time()
    v.render(out, crf=24 if kind == "long" else 22)
    print(f"rendered {out} in {time.time() - t0:.0f}s, {os.path.getsize(out) / 1e6:.1f} MB")
    out = shrink(out, v.duration)
    if not send_video(chat, out, f"{label}\n\n{meta['title']}", v.W, v.H, v.duration):
        send(chat, "❌ Videoni yuborib bo'lmadi (hajmi katta bo'lishi mumkin).")
        return
    if kind == "long":
        send_photo(chat, thumbnail(meta, os.path.join(tmp, "thumb.png")), "🖼 YouTube uchun muqova (Thumbnail)")
    text = (f"📋 YouTube uchun (nusxa olib qo'ying):\n\n"
            f"SARLAVHA (Title):\n{meta['title']}\n\n"
            f"TAVSIF (Description):\n{meta['description']}\n\n"
            f"TEGLAR (Tags):\n{', '.join(meta['tags'])}\n\n"
            f"✅ \"Made for kids\" ni belgilashni unutmang.")
    send(chat, text)


# ---------------------------------------------------------------- main
def main():
    if not TOKEN:
        sys.exit("TELEGRAM_TOKEN is not set")
    st = load()
    st.setdefault("queue", [])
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
        if text in BUTTONS:
            kind, sub = BUTTONS[text]
            st["queue"].append([chat, kind, sub])
            send(chat, "👍 Qabul qilindi! Navbatda: " + str(len(st["queue"])) + " ta video.")
        else:
            send(chat, HELP)
    if ups:
        save(st, "buyruqlar")

    now = dt.datetime.now(TZ)
    today = now.strftime("%Y-%m-%d")
    if OWNERS and now.hour >= 9 and st.get("auto_short") != today:
        kind = AUTO_KINDS[st["short_n"] % len(AUTO_KINDS)]
        st["queue"].append([min(OWNERS), "short", kind])
        st["auto_short"] = today
        save(st, "kunlik short")
    if OWNERS and now.weekday() in (0, 3) and now.hour >= 10 and st.get("auto_long") != today:
        st["queue"].append([min(OWNERS), "long", None])
        st["auto_long"] = today
        save(st, "uzun video")

    while st["queue"]:
        chat, kind, sub = st["queue"].pop(0)
        save(st, "navbat")  # taken off the queue first, so a crash cannot repeat it forever
        try:
            make(chat, kind, sub, st)
        except Exception:
            traceback.print_exc()
            send(chat, "❌ Xatolik yuz berdi, video chiqmadi. Qaytadan tugmani bosib ko'ring.")
        save(st, "tayyor")


if __name__ == "__main__":
    main()
