#!/usr/bin/env python3
"""Unsplash rasmlarini lokal papkaga yuklab olish (ixtiyoriy, lekin tavsiya etiladi).

Ishlatish (internet bor kompyuterda):
    python3 src/tools/fetch_images.py
    python3 src/build.py

src/data/ ichidagi barcha "unsplash:..." havolalari topiladi va har biri 4 oʻlchamda
(480, 800, 1200, 1600 px) WebP formatida src/assets/img/photos/<ID>-<oʻlcham>.webp ga saqlanadi.
Shundan keyin build.py avtomatik ravishda lokal rasmlardan foydalanadi.

ESLATMA: Unsplash rasmlari — vaqtinchalik namunaviy rasmlar (kompaniyaning oʻz suratlari emas).
Ularni oʻz suratlaringiz bilan almashtirish tavsiya etiladi (README → "Rasmlar").
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
OUT = SRC / "assets" / "img" / "photos"
WIDTHS = [480, 800, 1200, 1600]


def collect(node, found):
    if isinstance(node, str) and node.startswith("unsplash:"):
        found.add(node.split(":", 1)[1])
    elif isinstance(node, dict):
        for v in node.values():
            collect(v, found)
    elif isinstance(node, list):
        for v in node:
            collect(v, found)


def main():
    found = set()
    for f in (SRC / "data").rglob("*.json"):
        if "demo" in f.parts:
            continue
        collect(json.loads(f.read_text(encoding="utf-8")), found)
    OUT.mkdir(parents=True, exist_ok=True)
    ok = fail = 0
    for pid in sorted(found):
        for w in WIDTHS:
            dest = OUT / f"{pid}-{w}.webp"
            if dest.exists() and dest.stat().st_size > 0:
                continue
            url = f"https://images.unsplash.com/photo-{pid}?auto=format&fit=crop&w={w}&q=72&fm=webp"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "ConTur-site-build/2.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    dest.write_bytes(r.read())
                ok += 1
                print(f"  + {dest.name}")
                time.sleep(0.2)
            except Exception as exc:  # noqa: BLE001
                fail += 1
                print(f"  ! {pid} ({w}px): {exc}", file=sys.stderr)
    print(f"Rasmlar: {len(found)} ta. Yuklandi: {ok}, xato: {fail}. Endi: python3 src/build.py")


if __name__ == "__main__":
    main()
