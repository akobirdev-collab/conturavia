#!/usr/bin/env python3
"""ConTur sayti — yigʻuvchi (build) skript.

Ishlatish:
    python3 src/build.py            # dist/ — hostingga yuklanadigan tayyor sayt
    python3 src/build.py --demo     # preview/ — namunaviy tur paketlari bilan koʻrish (hostingga EMAS)
    python3 src/build.py --presentation  # taqdimot/ — koʻrsatish uchun toza demo (namunaviy turlar bilan)
    python3 src/build.py --check    # faqat maʼlumotlarni tekshirish, fayl yozmaydi
    python3 src/build.py --url https://contur.uz   # domenni vaqtincha berib koʻrish (sitemap/canonical testi)
    python3 src/build.py --strict   # ogohlantirishlar ham xato hisoblanadi

Barcha matn va maʼlumotlar: src/data/*.json (qarang: docs/DATA.md).
Faqat Python 3.8+ standart kutubxonasi kerak.
"""
import argparse
import hashlib
import re
import shutil
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
sys.path.insert(0, str(SRC))

from sitegen import artgen, core, mapgen, pages, seo  # noqa: E402
from sitegen.core import BuildError, dest_path, page_path, tour_path  # noqa: E402
from sitegen.data import Site  # noqa: E402


# ---------------------------------------------------------------- assetlar
def bundle_css(local_fonts=True):
    parts = sorted((SRC / "assets" / "css").glob("*.css"))
    if not local_fonts:   # file:// (taqdimot) da brauzer shrift fayllarini CORS sababli bloklaydi — Google Fonts ishlatiladi
        parts = [p for p in parts if p.name != "00-fonts.css"]
    css = "\n".join(p.read_text(encoding="utf-8") for p in parts)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)          # izohlar
    css = re.sub(r"\n\s*\n+", "\n", css)                       # boʻsh qatorlar
    css = re.sub(r"^[ \t]+", "", css, flags=re.M)              # qator boshidagi boʻshliqlar
    return css.strip() + "\n"


def bundle_js():
    parts = sorted((SRC / "assets" / "js").glob("*.js"))
    body = "\n\n".join(f"/* --- {p.name} --- */\n" + p.read_text(encoding="utf-8").strip() for p in parts)
    return "/* ConTur — sayt skriptlari (kutubxonasiz). Manba: src/assets/js/ */\n" + body + "\n"


def csp():
    g = core.G
    an = {} if (g.demo or g.presentation or g.artifact) else g.site.get("analytics", {})
    script = ["'self'"]
    img = ["'self'", "data:", "https://images.unsplash.com"]
    connect = ["'self'"]
    frame = []
    if str(an.get("google_tag_id") or "").strip():
        script.append("https://www.googletagmanager.com")
        img += ["https://www.googletagmanager.com", "https://*.google-analytics.com"]
        connect += ["https://*.google-analytics.com", "https://*.analytics.google.com", "https://www.googletagmanager.com"]
    if str(an.get("yandex_metrica_id") or "").strip():
        script += ["https://mc.yandex.ru", "https://yastatic.net"]
        img += ["https://mc.yandex.ru", "https://mc.yandex.com"]
        connect += ["https://mc.yandex.ru", "https://mc.yandex.com", "wss://mc.yandex.com"]
        frame += ["https://mc.yandex.ru", "https://mc.yandex.com"]   # Metrica: sessiya sinxronlash (match.html)
    m = re.match(r"^(https://[^/]+)", (g.site.get("contacts") or {}).get("map_embed_url", ""))
    if m:
        frame.append(m.group(1))
    parts = [
        "default-src 'self'",
        "script-src " + " ".join(script),
        "style-src 'self' 'unsafe-inline'",
        "font-src 'self'",
        "img-src " + " ".join(img),
        "connect-src " + " ".join(connect),
        "frame-src " + (" ".join(frame) if frame else "'none'"),
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'self'",
    ]
    return "; ".join(parts)


def htaccess_text(site):
    """src/htaccess.txt -> .htaccess: CSP va asosiy domen qoʻyiladi. Domen boʻlmasa HTTPS/www yoʻnaltirish oʻchiriladi."""
    from urllib.parse import urlparse
    text = (SRC / "htaccess.txt").read_text(encoding="utf-8").replace("%%CSP%%", csp())
    host = urlparse(site.url or "").hostname if site.url else None
    start, end = text.find("  # @@CANON_BEGIN"), text.find("  # @@CANON_END")
    block = text[start:end]
    text = text.replace("%%BASE%%", f"https://{host}" if (host and not site.demo) else "")
    start, end = text.find("  # @@CANON_BEGIN"), text.find("  # @@CANON_END")
    block = text[start:end]
    if host and not site.demo:
        new_block = block.replace("  # @@CANON_BEGIN\n", "").replace("%%HOST%%", host)
        text = text[:start] + new_block + text[end + len("  # @@CANON_END\n"):]
    else:
        commented = "\n".join(("  # " + ln.strip()) if ln.strip() and not ln.strip().startswith("#") else ln
                               for ln in block.replace("  # @@CANON_BEGIN\n", "").splitlines())
        text = (text[:start] + "  # site.json → url boʻsh: HTTPS/www yoʻnaltirish oʻchirilgan\n" + commented + "\n"
                + text[end + len("  # @@CANON_END\n"):])
    return text


def write(out: Path, rel_path: str, content: str):
    p = out / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def to_fragment(html_text, site):
    """Toʻliq HTML hujjatni artifact sahifasi uchun fragmentga aylantiradi
    (hosting oʻzi <!doctype>, <html>, <head>, <body> qoʻshadi)."""
    head = html_text[html_text.index("<head>") + 6:html_text.index("</head>")]
    body_open = re.search(r"<body([^>]*)>", html_text)
    body = html_text[body_open.end():html_text.rindex("</body>")]
    cls = re.search(r'class="([^"]*)"', body_open.group(1))
    lang = re.search(r'<html lang="([^"]+)"', html_text).group(1)
    head = re.sub(r"<title>.*?</title>\s*", "", head, flags=re.S)
    head = re.sub(r'<meta charset="[^"]*">\s*|<meta name="viewport"[^>]*>\s*|<link rel="manifest"[^>]*>\s*', "", head)
    title = f"{site.site.get('name', 'ConTur')} turagentlik sayti"
    return (f"<title>{title}</title>\n{head.strip()}\n"
            f'<div class="{cls.group(1) if cls else ""}" lang="{lang}">\n{body.strip()}\n</div>\n')


def finalize(ctx, html_text):
    pre = '<link rel="preconnect" href="https://images.unsplash.com">' if ctx.uses_unsplash else ""
    return html_text.replace("%%PRECONNECT_IMAGES%%", pre)


# ---------------------------------------------------------------- build
def build(args):
    try:
        site = Site(SRC, demo=args.demo, url_override=args.url, presentation=args.presentation, artifact=args.online)
    except BuildError as exc:
        print(f"XATO: {exc}", file=sys.stderr)
        return 1
    core.G = site
    core.register_art(site)

    if site.errors:
        print(f"Maʼlumotlarda {len(site.errors)} ta xato topildi:", file=sys.stderr)
        for x in site.errors:
            print("  ✗ " + x, file=sys.stderr)
        return 1
    if args.check:
        print(f"Maʼlumotlar toʻgʻri. Yoʻnalishlar: {len(site.destinations)}, turlar: {len(site.tours)}, "
              f"galereya: {len(site.gallery)}, FAQ: {len(site.faq)}.")
        for w in site.warnings:
            print("  ! " + w)
        return 1 if (args.strict and site.warnings) else 0

    default_out = "online" if args.online else ("taqdimot" if args.presentation else ("preview" if args.demo else "dist"))
    out = Path(args.out).resolve() if args.out else ROOT / default_out
    if out == ROOT or ROOT not in out.parents:
        print(f"XATO: chiqish papkasi loyiha ichida boʻlishi kerak: {out}", file=sys.stderr)
        return 1

    css, js = bundle_css(local_fonts=not site.presentation), bundle_js()
    js_boot = (SRC / "assets" / "js" / "boot" / "boot.js").read_text(encoding="utf-8")
    site.version = hashlib.md5((css + js + js_boot).encode("utf-8")).hexdigest()[:8]

    try:
        rendered = []   # (fayl yoʻli, ctx, html)
        sitemap = []
        today = site.today.isoformat()
        for lang in site.langs:
            for key, fn in [("home", pages.home), ("tours", pages.tours_page), ("destinations", pages.destinations_page),
                            ("services", pages.services_page), ("about", pages.about_page),
                            ("gallery", pages.gallery_page), ("contacts", pages.contacts_page)]:
                ctx, html = fn(lang)
                rendered.append((page_path(lang, key) + "index.html", ctx, html))
            for i, d in enumerate(site.destinations):
                ctx, html = pages.destination_page(lang, d, i)
                rendered.append((dest_path(lang, d["slug"]) + "index.html", ctx, html))
            for tr in site.tours:
                if lang in tr["_langs"]:
                    ctx, html = pages.tour_page(lang, tr)
                    rendered.append((tour_path(lang, tr["slug"]) + "index.html", ctx, html))
        if not site.artifact:
            ctx, html = pages.not_found()
            rendered.append(("404.html", ctx, html))
    except BuildError as exc:
        print(f"XATO: {exc}", file=sys.stderr)
        return 1

    for key in ["home", "tours", "destinations", "services", "about", "gallery", "contacts"]:
        sitemap.append({"alts": {lg: page_path(lg, key) for lg in site.langs}, "lastmod": today})
    for d in site.destinations:
        sitemap.append({"alts": {lg: dest_path(lg, d["slug"]) for lg in site.langs}, "lastmod": today})
    for tr in site.tours:
        if not tr.get("_demo"):
            sitemap.append({"alts": {lg: tour_path(lg, tr["slug"]) for lg in tr["_langs"]},
                            "lastmod": tr.get("price_updated") or today})

    # --- yozish
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SRC / "assets", out / "assets",
                    ignore=shutil.ignore_patterns(".gitkeep", ".DS_Store", "css", "js", "originals"))
    write(out, "assets/css/style.css", css)
    write(out, "assets/js/main.js", js)
    write(out, "assets/js/boot.js", (SRC / "assets" / "js" / "boot" / "boot.js").read_text(encoding="utf-8"))
    write(out, "assets/img/map-dots.svg", mapgen.dots_svg())
    for d in site.destinations:   # surat boʻlmaganda ishlatiladigan bir xil uslubdagi illyustratsiyalar
        svg = artgen.scene_svg(d["slug"])
        if svg:
            write(out, f"assets/img/art/{d['slug']}.svg", svg)
            # bosh sahifa foni uchun — samolyotsiz (u yerda katta samolyot bor)
            write(out, f"assets/img/art/{d['slug']}-bg.svg", artgen.scene_svg(d["slug"], plane=False))
    for rel_path, ctx, html in rendered:
        html = finalize(ctx, html)
        if site.artifact and rel_path == "index.html":
            html = to_fragment(html, site)
        write(out, rel_path, html)
    if site.artifact:
        # Claude artifact hostingi uchun: bosh sahifa — fragment, qolgan fayllar roʻyxati _files.json da
        files = sorted(str(p.relative_to(out)).replace("\\", "/") for p in out.rglob("*")
                       if p.is_file() and p.name not in ("index.html", "_files.json") or (p.is_file() and p.parent != out and p.name == "index.html"))
        write(out, "_files.json", __import__("json").dumps(files, ensure_ascii=False, indent=1))
        print(f"Tayyor [ONLAYN koʻrinish]: {len(rendered)} ta sahifa, {len(files)} ta qoʻshimcha fayl -> {out.relative_to(ROOT)}/")
        for w in site.warnings:
            print("  ! " + w)
        return 0
    write(out, "robots.txt", seo.robots())
    write(out, "site.webmanifest", seo.manifest())
    if site.url and not site.demo:
        write(out, "sitemap.xml", seo.sitemap(sitemap))
    write(out, ".htaccess", htaccess_text(site))
    if site.site.get("lead_form", {}).get("enabled"):
        # Maxfiy config.php hech qachon dist/ ga koʻchirilmaydi — u serverda, public_html dan TASHQARIDA yaratiladi
        # (qarang: src/api/config.example.php).
        shutil.copytree(SRC / "api", out / "api",
                        ignore=shutil.ignore_patterns("config.php", "config.example.php", "*.log", ".DS_Store"))

    mode = "TAQDIMOT (namunaviy turlar bilan)" if site.presentation else ("DEMO (hostingga yuklamang!)" if site.demo else "production")
    print(f"Tayyor [{mode}]: {len(rendered)} ta sahifa -> {out.relative_to(ROOT)}/")
    print(f"  Yoʻnalishlar: {len(site.destinations)}, tur paketlari: {len(site.tours)}, galereya: {len(site.gallery)} ta rasm")
    for w in site.warnings:
        print("  ! " + w)
    return 1 if (args.strict and site.warnings) else 0


def main():
    ap = argparse.ArgumentParser(description="ConTur sayti generatori")
    ap.add_argument("--demo", action="store_true", help="namunaviy tur paketlari bilan preview/ papkasiga yigʻish")
    ap.add_argument("--presentation", action="store_true",
                    help="taqdimot versiyasi: namunaviy turlar bilan, ichki belgilarsiz -> taqdimot/ papkasi")
    ap.add_argument("--online", action="store_true",
                    help="onlayn koʻrinish (Claude artifact): aniq index.html havolalari, faqat mahalliy rasmlar -> online/")
    ap.add_argument("--check", action="store_true", help="faqat maʼlumotlarni tekshirish")
    ap.add_argument("--strict", action="store_true", help="ogohlantirishlarni ham xato deb hisoblash")
    ap.add_argument("--url", default=None, help="site.url ni vaqtincha almashtirish (masalan https://contur.uz)")
    ap.add_argument("--out", default=None, help="chiqish papkasi (standart: dist/ yoki preview/)")
    sys.exit(build(ap.parse_args()))


if __name__ == "__main__":
    main()
