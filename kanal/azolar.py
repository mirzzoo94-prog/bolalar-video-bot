"""People the owner let in. The repository is public, so the list is kept encrypted (key made from the bot token)
and the job queue holds a short code instead of a chat id."""
import hashlib
import hmac
import json
import os
import subprocess

FAYL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "azolar.bin")


def _ssl(data, *args):
    env = {**os.environ, "AZO_KALIT": hashlib.sha256(("azolar" + os.environ["TELEGRAM_TOKEN"]).encode()).hexdigest()}
    r = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", *args, "-pass", "env:AZO_KALIT"], input=data, capture_output=True, env=env)
    if r.returncode:
        raise RuntimeError("azolar fayli ochilmadi")
    return r.stdout


def load():
    if not os.path.exists(FAYL):
        return {"azo": {}, "sorov": {}}
    with open(FAYL, "rb") as f:
        return json.loads(_ssl(f.read(), "-d"))


def save(d):
    b = _ssl(json.dumps(d).encode(), "-salt")
    with open(FAYL, "wb") as f:
        f.write(b)


def kod(chat):
    return "k" + hmac.new(os.environ["TELEGRAM_TOKEN"].encode(), str(chat).encode(), "sha256").hexdigest()[:16]


def chat_of(code, owners, d):
    """code -> chat id; plain numbers come from queues saved before this change; None if the person was removed"""
    if isinstance(code, int):
        return code
    return next((int(x) for x in [*owners, *d["azo"]] if kod(x) == code), None)
