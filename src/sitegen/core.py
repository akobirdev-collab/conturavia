"""Umumiy yordamchilar: global holat, tarjima, manzillar, formatlash, rasmlar, ikonlar."""
import html
import json
import re
from datetime import date

# Build vaqtida build.py tomonidan toʻldiriladi (Site obyekti).
G = None

# Sahifa kalitlari -> URL qismi (har ikki tilda bir xil, lotincha slug)
PAGE_SLUGS = {
    "home": "",
    "tours": "turlar/",
    "destinations": "yonalishlar/",
    "services": "xizmatlar/",
    "about": "biz-haqimizda/",
    "gallery": "galereya/",
    "contacts": "aloqa/",
}
RESERVED_SLUGS = {s.strip("/") for s in PAGE_SLUGS.values() if s} | {"ru", "uz", "en", "assets", "api", "404"}

MEALS = ["RO", "BB", "HB", "FB", "AI", "UAI"]
BASES = ["per_person", "per_person_dbl", "per_room", "per_group", "total"]
CURRENCIES = ["USD", "EUR", "UZS"]
PHOTO_WIDTHS = [480, 800, 1200, 1600]


class BuildError(Exception):
    pass


# ---------------------------------------------------------------- matn
def e(value):
    """HTML uchun xavfsiz matn."""
    return html.escape("" if value is None else str(value), quote=True)


def L(obj, lang):
    """Ikki tilli maydondan kerakli tildagi qiymatni oladi."""
    if isinstance(obj, dict):
        return obj.get(lang) or ""
    return obj or ""


def t(lang, key, **kw):
    try:
        s = G.ui[lang][key]
    except KeyError:
        raise BuildError(f"src/data/i18n/{lang}.json: '{key}' kaliti topilmadi")
    if isinstance(s, str):
        for k, v in kw.items():
            s = s.replace("{" + k + "}", str(v))
    return s


def json_ld(block):
    """JSON-LD ni <script> ichiga xavfsiz joylash (</script> ni ekranlash)."""
    raw = json.dumps(block, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("</", "<\\/").replace("<!--", "<\\!--")


def plural(lang, n, key):
    forms = t(lang, key)
    if lang == "ru":
        n10, n100 = n % 10, n % 100
        if n10 == 1 and n100 != 11:
            return forms[0]
        if 2 <= n10 <= 4 and not 12 <= n100 <= 14:
            return forms[1]
        return forms[2]
    if lang == "en":
        return forms[0] if n == 1 else forms[1]
    return forms[0]


def nights_text(lang, nights, days=None):
    s = f"{nights} {plural(lang, nights, 'plural_night')}"
    if days:
        s += f" / {days} {plural(lang, days, 'plural_day')}"
    return s


def fmt_number(n):
    if isinstance(n, float) and n.is_integer():
        n = int(n)
    if isinstance(n, int):
        return f"{n:,}".replace(",", " ")
    return f"{n:,.2f}".replace(",", " ")


def fmt_price(lang, price, currency):
    sym = t(lang, "cur_" + currency)
    num = fmt_number(price)
    if currency == "USD" and lang == "en":
        return f"{sym}{num}"
    return f"{num}\u00a0{sym}"


def parse_date(s):
    try:
        return date.fromisoformat(str(s))
    except (TypeError, ValueError):
        return None


def fmt_date(lang, value):
    d = parse_date(value)
    if not d:
        return ""
    month = t(lang, "months")[d.month - 1]
    return t(lang, "date_format", d=d.day, month=month, y=d.year)


def split_words(text, start=0):
    """Animatsiya uchun soʻzlarni <span class="wd"> ga ajratadi (matn oʻqilishi oʻzgarmaydi)."""
    words = []
    for w in str(text).split():
        if w in ("—", "–", "-") and words:      # tire qator boshiga tushib qolmasin
            words[-1] += "\u00a0" + w
        else:
            words.append(w)
    out = [f'<span class="wd" style="--i:{start + i}">{e(w)}</span>' for i, w in enumerate(words)]
    return " ".join(out)


def split_chars(text, start=0):
    """Hero sarlavhasi uchun: soʻz -> harflar (ekran oʻqigichdan yashiriladi, toʻliq matn alohida beriladi)."""
    words, i = [], start
    for w in str(text).split():
        chars = []
        for ch in w:
            chars.append(f'<span class="ch" style="--i:{i}">{e(ch)}</span>')
            i += 1
        words.append(f'<span class="w">{"".join(chars)}</span>')
    return " ".join(words), i


# ---------------------------------------------------------------- manzillar
def prefix(lang):
    return "" if lang == G.default_lang else f"{lang}/"


def page_path(lang, key):
    return prefix(lang) + PAGE_SLUGS[key]


def dest_path(lang, slug):
    return prefix(lang) + slug + "/"


def tour_path(lang, slug):
    return prefix(lang) + PAGE_SLUGS["tours"] + slug + "/"


def abs_url(path):
    base = (G.url or "").rstrip("/")
    return f"{base}/{path}" if base else ""


class Ctx:
    """Bitta sahifa konteksti: til, sahifa yoʻli va nisbiy havolalar."""

    def __init__(self, lang, path, page_key=None, abs_root=False):
        self.lang = lang
        self.path = path
        self.depth = path.count("/")
        self.page_key = page_key
        self.abs_root = abs_root
        self.uses_unsplash = False

    def href(self, target):
        if G.artifact and (target == "" or target.endswith("/")):
            target += "index.html"       # papka havolalari aniq faylga (har qanday statik hostingda ishlaydi)
        if self.abs_root:
            return "/" + target
        return ("../" * self.depth + target) or "./"

    def t(self, key, **kw):
        return t(self.lang, key, **kw)

    def L(self, obj):
        return L(obj, self.lang)


# ---------------------------------------------------------------- kontaktlar
def contacts():
    return G.site.get("contacts", {})


def tg_url():
    h = contacts().get("telegram", "")
    return f"https://t.me/{h}" if h else ""


def ig_url():
    h = contacts().get("instagram", "")
    return f"https://instagram.com/{h}" if h else ""


def wa_url(text=""):
    digits = "".join(ch for ch in contacts().get("whatsapp", "") if ch.isdigit())
    if not digits:
        return ""
    from urllib.parse import quote
    return f"https://wa.me/{digits}" + (f"?text={quote(text)}" if text else "")


def tel_url():
    p = contacts().get("phone", "")
    return "tel:" + re.sub(r"[^\d+]", "", p) if p else ""


# ---------------------------------------------------------------- rasmlar
def _unsplash(pid, w, ratio=None, q=70):
    h = f"&h={round(w * ratio)}" if ratio else ""
    return f"https://images.unsplash.com/photo-{pid}?auto=format&fit=crop&w={w}{h}&q={q}"


def _local_variants(src):
    """assets/img/x/foo.jpg -> mavjud foo-480.webp ... variantlari."""
    p = G.src / src
    found = []
    for v in p.parent.glob(f"{p.stem}-*.webp"):
        suffix = v.stem[len(p.stem) + 1:]
        if suffix.isdigit():
            found.append((int(suffix), str(v.relative_to(G.src)).replace("\\", "/")))
    return sorted(found)


PH_COLORS = ["#2F6CAD", "#3E6597", "#2A5C9A", "#35609E"]   # bir xil toʻq koʻk oila — sayt uslubiga mos


def available(src):
    """Rasmni koʻrsatish mumkinmi? Onlayn (artifact) rejimida tashqi CDN rasmlari bloklanadi —
    faqat loyiha ichidagi fayllar (yoki fetch_images.py bilan yuklab olinganlar) ishlaydi."""
    if not src:
        return False
    if not G.artifact or not src.startswith("unsplash:"):
        return True
    pid = src.split(":", 1)[1]
    return any((G.src / "assets" / "img" / "photos" / f"{pid}-{w}.webp").exists() for w in PHOTO_WIDTHS)


# Surat mavjud boʻlmaganda (onlayn koʻrinishda tashqi rasmlar bloklanadi) — yoʻnalish illyustratsiyasi.
# Kalit: rasm manbasi, qiymat: yoʻnalish slugi. Galereyada ishlatilmaydi (u yerda faqat haqiqiy suratlar).
ART = {}


def register_art(site):
    from . import artgen
    ART.clear()
    by = {d["slug"]: d for d in site.destinations}
    for d in site.destinations:
        if d["slug"] in artgen.SCENES and d.get("image"):
            ART.setdefault(d["image"], d["slug"])
    for tr in site.tours:
        if tr.get("destination") in by and tr["destination"] in artgen.SCENES:
            for src in [tr.get("image")] + list(tr.get("gallery") or []):
                if src:
                    ART.setdefault(src, tr["destination"])


def art_path(src):
    """Surat oʻrniga ishlatiladigan illyustratsiya yoʻli ('' — yoʻq yoki kerak emas)."""
    if not src or available(src):
        return ""
    slug = ART.get(src)
    return f"assets/img/art/{slug}.svg" if slug else ""


def art_pos(src):
    from . import artgen
    return artgen.FOCUS.get(ART.get(src, ""), "")


def shown(src):
    """Sahifada biror rasm koʻrinadimi: surat yoki uning oʻrnidagi illyustratsiya."""
    return available(src) or bool(art_path(src))


def placeholder(src, cls=""):
    color = PH_COLORS[sum(ord(ch) for ch in src) % len(PH_COLORS)]
    return f'<span class="{(cls + " ph").strip()}" style="--ph:{color}" aria-hidden="true"></span>'


def image_set(ctx, src, ratio=None):
    """(default_url, srcset) qaytaradi. ratio = height/width (kesish uchun, faqat CDN)."""
    if not src:
        return "", ""
    if src.startswith("unsplash:"):
        pid = src.split(":", 1)[1]
        cache = G.src / "assets" / "img" / "photos"
        have = [w for w in PHOTO_WIDTHS if (cache / f"{pid}-{w}.webp").exists()]
        if have:
            srcset = ", ".join(f"{ctx.href(f'assets/img/photos/{pid}-{w}.webp')} {w}w" for w in have)
            default = ctx.href(f"assets/img/photos/{pid}-{1200 if 1200 in have else have[-1]}.webp")
            return default, srcset
        ctx.uses_unsplash = True
        srcset = ", ".join(f"{_unsplash(pid, w, ratio)} {w}w" for w in PHOTO_WIDTHS)
        return _unsplash(pid, 1200, ratio), srcset
    variants = _local_variants(src)
    if variants:
        srcset = ", ".join(f"{ctx.href(p)} {w}w" for w, p in variants)
        default = next((p for w, p in variants if w >= 1000), variants[-1][1])
        return ctx.href(default), srcset
    return ctx.href(src), ""


def full_image(ctx, src):
    """Lightbox uchun katta (kesilmagan) rasm ('' — rasm mavjud emas)."""
    if not available(src):
        return ""
    if src.startswith("unsplash:"):
        pid = src.split(":", 1)[1]
        cache = G.src / "assets" / "img" / "photos" / f"{pid}-1600.webp"
        if cache.exists():
            return ctx.href(f"assets/img/photos/{pid}-1600.webp")
        ctx.uses_unsplash = True
        return f"https://images.unsplash.com/photo-{pid}?auto=format&w=1800&q=75"
    variants = _local_variants(src)
    if variants:
        return ctx.href(variants[-1][1])
    return ctx.href(src)


def og_image(src):
    """Ijtimoiy tarmoqlar uchun absolyut rasm manzili (boʻlmasa '')."""
    if not src:
        return ""
    if src.startswith("unsplash:"):
        return _unsplash(src.split(":", 1)[1], 1200, 630 / 1200)
    return abs_url(src)


def img(ctx, src, cls="", sizes="100vw", alt="", eager=False, w=1200, h=800, crop=True, pos=""):
    if not src:
        return ""
    if not available(src):
        art = art_path(src)
        if art:   # yoʻnalish illyustratsiyasi (SVG)
            c = f' class="{cls} is-art"' if cls else ' class="is-art"'
            if art_pos(src):
                c += f' style="object-position:{art_pos(src)}"'
            load = 'loading="eager"' if eager else 'loading="lazy"'
            return f'<img{c} src="{e(ctx.href(art))}" alt="{e(alt)}" width="{w}" height="{h}" {load} decoding="async">'
        return placeholder(src, cls)
    default, srcset = image_set(ctx, src, (h / w) if crop else None)
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    ss = f' srcset="{e(srcset)}" sizes="{e(sizes)}"' if srcset else ""
    c = f' class="{cls}"' if cls else ""
    if pos:   # mahalliy rasm uchun kadrlash nuqtasi (masalan "50% 30%")
        c += f' style="object-position:{e(pos)}"'
    return (f'<img{c} src="{e(default)}"{ss} alt="{e(alt)}" width="{w}" height="{h}" '
            f'{load} decoding="async">')


# ---------------------------------------------------------------- ikonlar (Lucide uslubida, 24x24)
ICONS = {
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "suitcase": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2M2 13h20"/>',
    "bed": '<path d="M2 4v16M2 8h18a2 2 0 0 1 2 2v10M2 17h20M6 8v9"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>',
    "chat": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    "pin": '<path d="M20 10c0 4.99-5.54 10.19-7.4 11.8a1 1 0 0 1-1.2 0C9.54 20.19 4 14.99 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow_ne": '<path d="M7 17 17 7M8 7h9v9"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "minus": '<path d="M5 12h14"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "moon": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "utensils": '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 5L2 7"/>',
    "chevron_left": '<path d="m15 18-6-6 6-6"/>',
    "pause": '<path d="M9 5v14M15 5v14"/>',
    "play": '<path d="M7 4.5v15l12-7.5z" fill="currentColor"/>',
    "chevron_down": '<path d="m6 9 6 6 6-6"/>',
    "chevron_right": '<path d="m9 18 6-6-6-6"/>',
    "map": '<path d="M14.1 4.6 9.9 2.4a2 2 0 0 0-1.8 0L3.6 4.7A1 1 0 0 0 3 5.6v14.8a1 1 0 0 0 1.4.9l3.7-1.9a2 2 0 0 1 1.8 0l4.2 2.2a2 2 0 0 0 1.8 0l4.5-2.3a1 1 0 0 0 .6-.9V3.6a1 1 0 0 0-1.4-.9l-3.7 1.9a2 2 0 0 1-1.8 0z"/><path d="M15 5.8v15M9 3.2v15"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "expand": '<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>',
    "passport": '<rect x="4" y="2" width="16" height="20" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M8 17h8"/>',
    "bus": '<path d="M8 6v6M15 6v6M2 12h19.6M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/>',
    "camera": '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "building": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.5 13.5 17 22l-5-3-5 3 1.5-8.5"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    "ticket": '<path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2M13 17v2M13 11v2"/>',
    "refresh": '<path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "youtube": '<path d="M2.5 17a24.1 24.1 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.6 49.6 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24.1 24.1 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.6 49.6 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z"/>',
    "graduation": '<path d="M21.42 10.92a1 1 0 0 0-.02-1.84L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.83l8.57 3.91a2 2 0 0 0 1.66 0z"/><path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
}
FILLED = {
    "telegram": '<path d="M9.78 18.65l.28-4.23 7.68-6.92c.34-.31-.07-.46-.52-.19L7.74 13.3 3.64 12c-.88-.25-.89-.86.2-1.3l15.97-6.16c.73-.33 1.43.18 1.15 1.3l-2.72 12.81c-.19.91-.74 1.13-1.5.71L12.6 16.3l-1.99 1.93c-.23.23-.42.42-.83.42z"/>',
    "star": '<path d="M12 2.5l2.94 5.96 6.56.95-4.75 4.63 1.12 6.54L12 17.5l-5.87 3.08 1.12-6.54L2.5 9.41l6.56-.95z"/>',
}
SERVICE_ICONS = sorted(ICONS) + sorted(FILLED)


def icon(name, width=2, cls=""):
    c = f' class="{cls}"' if cls else ""
    if name in FILLED:
        return f'<svg{c} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">{FILLED[name]}</svg>'
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS.get(name, ICONS["info"])}</svg>')
