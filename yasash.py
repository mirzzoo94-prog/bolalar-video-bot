"""Make one video locally.
   python yasash.py short count 5 out.mp4      (kind: count | add | sub | color | quiz; 5 = seed)
   python yasash.py long 1 out.mp4             (1 = episode)
   add --preview to save a few still frames instead of the video."""
import os
import sys
import time

from kanal import darslar

args = [a for a in sys.argv[1:] if a != "--preview"]
preview = "--preview" in sys.argv
if args[0] == "plan":
    import json
    from kanal import reja, epizod
    p = reja.plan(args[1], int(args[2]), {})
    print(json.dumps(p, indent=1)[:3000])
    v, meta = epizod.build(p)
    out = args[3]
elif args[0] == "short":
    v, meta = darslar.short(int(args[2]), args[1])
    out = args[3]
else:
    v, meta = darslar.long(int(args[1]) * 7919, int(args[1]))
    out = args[2]
print(f"duration {v.duration:.1f}s  scenes {len(v.scenes)}")
print(meta["title"])
if preview:
    base = os.path.splitext(out)[0]
    for i, (st, en, draw, place, tmode) in enumerate(sorted(v.scenes, key=lambda s: s[0])):
        t = st + (en - st) * 0.8
        img = v.background(t, place)
        draw(img, t)
        v.draw_tobi(img, t, tmode)
        img.save(f"{base}_{i:02d}.png")
else:
    t0 = time.time()
    v.render(out, progress=lambda p: print(f"  {p * 100:.0f}%  {time.time() - t0:.0f}s", flush=True))
    print(f"done in {time.time() - t0:.0f}s, {os.path.getsize(out) / 1e6:.1f} MB")
