#!/usr/bin/env python3
"""Tayyor saytni tekshirish: ichki havolalar, rasmlar, takroriy ID, SEO teglari, JSON-LD
va qulaylik (accessibility): havola/tugma nomi, sarlavhalar tartibi, forma yorliqlari, aria-* havolalari.

Ishlatish:
    python3 src/tools/check_site.py            # dist/ ni tekshiradi
    python3 src/tools/check_site.py preview    # preview/ ni tekshiradi
Xato topilsa 1 kodi bilan tugaydi.
"""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.srcs, self.ids, self.imgs, self.ext = [], [], [], [], []
        self.title = 0
        self.desc = 0
        self.h1 = 0
        self.lang = None
        self.ld = []
        self._in_ld = False
        self._buf = ""
        self._svg = 0
        self.html_tag = False
        self.heads = []          # sarlavha darajalari ketma-ketligi
        self.named = []          # (teg, attrs, matn) — havola va tugmalar
        self._stack = []
        self.refs = []           # (atribut, id) — aria-labelledby / describedby / controls, label[for]
        self.controls = []       # (attrs, label ichidami)
        self._label = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
            self.html_tag = True
        for k in ("aria-labelledby", "aria-describedby", "aria-controls", "for"):
            if a.get(k):
                self.refs.extend((k, v) for v in a[k].split())
        if tag in ("a", "button"):
            self._stack.append([tag, a, ""])
        if tag == "title" and self._svg and self._stack:
            self._stack[-1][2] += " "      # SVG havolasi nomi <title> dan olinadi
        if tag == "img" and self._stack:
            self._stack[-1][2] += a.get("alt", "")
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and not self._svg:
            self.heads.append(int(tag[1]))
        if tag == "label":
            self._label += 1
        if tag in ("input", "select", "textarea") and a.get("type") not in ("hidden", "submit", "button"):
            self.controls.append((a, self._label > 0))
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
            if a.get("target") == "_blank":
                self.ext.append((a["href"], a.get("rel", "")))
        if tag == "link" and a.get("href") and a.get("rel") in ("stylesheet", "icon", "apple-touch-icon", "manifest"):
            self.srcs.append(a["href"])
        if tag == "script" and a.get("src"):
            self.srcs.append(a["src"])
        if tag == "img":
            self.imgs.append(a)
            if a.get("src"):
                self.srcs.append(a["src"])
        if tag == "image" and a.get("href"):
            self.srcs.append(a["href"])
        if tag == "svg":
            self._svg += 1
        if tag == "title" and not self._svg:   # SVG ichidagi <title> hisobga olinmaydi
            self.title += 1
        if tag == "meta" and a.get("name") == "description" and a.get("content"):
            self.desc += 1
        if tag == "h1":
            self.h1 += 1
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld, self._buf = True, ""

    def handle_data(self, data):
        if self._in_ld:
            self._buf += data
        if self._stack:
            self._stack[-1][2] += data

    def handle_endtag(self, tag):
        if tag == "label":
            self._label = max(0, self._label - 1)
        if tag in ("a", "button") and self._stack:
            t, a, txt = self._stack.pop()
            self.named.append((t, a, txt))
            if self._stack:
                self._stack[-1][2] += txt
        if tag == "svg":
            self._svg -= 1
        if tag == "script" and self._in_ld:
            self.ld.append(self._buf)
            self._in_ld = False


def resolve(page_file: Path, base: Path, href: str):
    u = urlparse(href)
    if u.scheme or href.startswith(("#", "mailto:", "tel:", "//")):
        return None
    path = unquote(u.path)
    if not path:
        return None
    target = (base / path.lstrip("/")) if path.startswith("/") else (page_file.parent / path)
    if path.endswith("/"):
        target = target / "index.html"
    return target


def main():
    out = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "dist")
    errors, warnings = [], []
    pages = sorted(out.rglob("*.html"))
    for f in pages:
        rel = f.relative_to(out)
        p = Page()
        p.feed(f.read_text(encoding="utf-8"))
        for href in p.links + p.srcs:
            t = resolve(f, out, href)
            if t is not None and not t.resolve().exists():
                errors.append(f"{rel}: topilmadi → {href}")
        dup = {i for i in p.ids if p.ids.count(i) > 1}
        if dup:
            errors.append(f"{rel}: takroriy id: {', '.join(sorted(dup))}")
        if p.title != 1:
            errors.append(f"{rel}: <title> soni {p.title}")
        if not p.desc:
            errors.append(f"{rel}: meta description yoʻq")
        if p.h1 != 1:
            errors.append(f"{rel}: <h1> soni {p.h1}")
        if not p.lang and p.html_tag:
            errors.append(f"{rel}: <html lang> yoʻq")
        elif not p.html_tag and str(rel) == "index.html" and (out / "_files.json").exists():
            warnings.append(f"{rel}: onlayn koʻrinish uchun qism (fragment) — <html> qobigʻini xosting qoʻshadi")
        elif not p.lang:
            errors.append(f"{rel}: <html lang> yoʻq")
        # --- qulaylik (accessibility)
        ids = set(p.ids)
        for k, v in p.refs:
            if v not in ids:
                errors.append(f"{rel}: {k}=\"{v}\" — bunday id yoʻq")
        for t, a, txt in p.named:
            if not (txt.strip() or a.get("aria-label") or a.get("aria-labelledby") or a.get("title")):
                errors.append(f"{rel}: nomsiz <{t}> {str(a)[:80]}")
        prev = 0
        for h in p.heads:
            if prev and h > prev + 1:
                errors.append(f"{rel}: sarlavha tartibi buzilgan h{prev} → h{h}")
                break
            prev = h
        for a, in_label in p.controls:
            if not (in_label or a.get("aria-label") or a.get("aria-labelledby") or (a.get("id") and ("for", a["id"]) in p.refs)):
                errors.append(f"{rel}: yorliqsiz forma maydoni {str(a)[:80]}")
        for im in p.imgs:
            if "alt" not in im:
                errors.append(f"{rel}: alt atributisiz rasm {im.get('src', '')[:60]}")
            if not (im.get("width") and im.get("height")):
                warnings.append(f"{rel}: width/height yoʻq {im.get('src', '')[:60]}")
        for href, r in p.ext:
            if "noopener" not in r:
                errors.append(f"{rel}: target=_blank havolada rel=noopener yoʻq → {href}")
        for raw in p.ld:
            try:
                json.loads(raw.replace("<\\/", "</"))
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: JSON-LD xato: {exc}")
    print(f"Tekshirildi: {len(pages)} ta sahifa ({out.name}/)")
    for w in warnings:
        print("  ! " + w)
    for x in errors:
        print("  ✗ " + x)
    print("Natija: " + ("XATOLAR BOR" if errors else "hammasi joyida"))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
