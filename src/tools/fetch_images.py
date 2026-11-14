#!/usr/bin/env python3
"""Unsplash rasmlarini lokal papkaga yuklab olish (ixtiyoriy, lekin tavsiya etiladi).

Ishlatish (internet bor kompyuterda):
    python3 src/tools/fetch_images.py
    python3 src/build.py

Har bir rasm 4 oʻlchamda (480, 800, 1200, 1600 px) WebP formatida
src/assets/img/photos/ papkasiga saqlanadi. Shundan keyin build.py avtomatik
ravishda lokal rasmlardan foydalanadi va sayt Unsplash'ga bogʻliq boʻlmay qoladi.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
OUT = SRC / "assets" / "img" / "photos"
WIDTHS = [480, 800, 1200, 1600]


def targets(data):
    items = {}
    for key, src in (data.get("images") or {}).items():
        items[key] = src
    for d in data.get("destinations", []):
        items[d["slug"]] = d["image"]
    about_photo = (data.get("about") or {}).get("photo", "")
    if about_photo:
        items["about"] = about_photo
    return {k: v for k, v in items.items() if isinstance(v, str) and v.startswith("unsplash:")}


def main():
    data = json.loads((SRC / "data.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = targets(data)
    ok = fail = 0
    for key, src in jobs.items():
        pid = src.split(":", 1)[1]
        for w in WIDTHS:
            dest = OUT / f"{key}-{w}.webp"
            if dest.exists() and dest.stat().st_size > 0:
                continue
            url = f"https://images.unsplash.com/photo-{pid}?auto=format&fit=crop&w={w}&q=72&fm=webp"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "ConTur-site-build/1.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    dest.write_bytes(r.read())
                ok += 1
                print(f"  + {dest.name}")
                time.sleep(0.2)
            except Exception as exc:  # noqa: BLE001
                fail += 1
                print(f"  ! {key} ({w}px): {exc}", file=sys.stderr)
    print(f"Yuklandi: {ok}, xato: {fail}. Endi: python3 src/build.py")


if __name__ == "__main__":
    main()
