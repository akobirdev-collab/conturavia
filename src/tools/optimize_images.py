#!/usr/bin/env python3
"""Oʻz rasmlaringizni sayt uchun tayyorlash: WebP formatida 4 oʻlcham (480/800/1200/1600 px).

Ishlatish:
    pip install pillow                                   # bir marta
    python3 src/tools/optimize_images.py src/assets/img/tours
    python3 src/tools/optimize_images.py src/assets/img/tours/antalya.jpg

Natija: antalya.jpg yonida antalya-480.webp, antalya-800.webp, antalya-1200.webp, antalya-1600.webp.
JSON da avvalgidek asl faylni yozing: "image": "assets/img/tours/antalya.jpg" — build.py WebP
variantlarni oʻzi topadi va srcset yaratadi (brauzer ekranga mos oʻlchamni yuklaydi).

Asl (katta) fayllarni src/assets/img/originals/ papkasida saqlasangiz, ular dist/ ga koʻchirilmaydi.
"""
import sys
from pathlib import Path

WIDTHS = [480, 800, 1200, 1600]
EXT = {".jpg", ".jpeg", ".png", ".webp"}


def convert(path: Path, Image):
    if path.stem.rsplit("-", 1)[-1].isdigit():
        return 0  # allaqachon variant
    n = 0
    with Image.open(path) as im:
        im = im.convert("RGB")
        widths = [w for w in WIDTHS if w < im.width] or [WIDTHS[0]]
        if im.width <= WIDTHS[-1] and im.width not in widths:
            widths.append(im.width)          # asl oʻlchamdagi variant ham (sifat yoʻqolmasin)
        for w in widths:
            out = path.with_name(f"{path.stem}-{w}.webp")
            h = round(im.height * w / im.width)
            im.resize((w, h), Image.LANCZOS).save(out, "WEBP", quality=78, method=6)
            n += 1
            print(f"  + {out.name} ({w}×{h})")
    return n


def main():
    try:
        from PIL import Image
    except ImportError:
        sys.exit("Pillow kerak: pip install pillow")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    total = 0
    for arg in sys.argv[1:]:
        p = Path(arg)
        files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.suffix.lower() in EXT)
        for f in files:
            total += convert(f, Image)
    print(f"Tayyor: {total} ta WebP fayl. Endi: python3 src/build.py")


if __name__ == "__main__":
    main()
