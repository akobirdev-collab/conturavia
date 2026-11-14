#!/usr/bin/env python3
"""ConTur sayti — yig'uvchi (build) skript.

Ishlatish:   python3 src/build.py
Natija:      dist/ papkasi (hostingga shu papka yuklanadi)

Barcha matn va maʼlumotlar src/data.json faylida.
Boʻsh maydonlar saytda koʻrinmaydi (masalan, manzil kiritilmasa — manzil bloki chiqmaydi).
Faqat Python 3 standart kutubxonasi ishlatiladi.
"""
import hashlib
import html
import json
import shutil
import sys
from datetime import date
from pathlib import Path

SRC = Path(__file__).resolve().parent
DIST = SRC.parent / "dist"
DATA = json.loads((SRC / "data.json").read_text(encoding="utf-8"))
SITE = DATA["site"]
LANGS = ["uz", "ru"]
OTHER = {"uz": "ru", "ru": "uz"}
LOCALE = {"uz": "uz_UZ", "ru": "ru_RU"}
WARNINGS = []


# ---------------------------------------------------------------- helpers
def e(value):
    return html.escape(str(value), quote=True)


def L(obj, lang):
    """Ikki tilli maydondan kerakli tildagi matnni oladi."""
    if isinstance(obj, dict):
        return obj.get(lang) or ""
    return obj or ""


def t(lang, key, **kw):
    s = DATA["ui"][lang][key]
    for k, v in kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def rel(depth):
    return "../" * depth


def home_path(lang):
    return "" if lang == "uz" else "ru/"


def dest_path(lang, slug):
    return f"{slug}/" if lang == "uz" else f"ru/{slug}/"


def link(depth, target):
    return (rel(depth) + target) or "./"


def abs_url(path):
    base = SITE.get("url", "").rstrip("/")
    return f"{base}/{path}" if base else ""


def tg_url():
    return f"https://t.me/{SITE['telegram']}"


def ig_url():
    return f"https://instagram.com/{SITE['instagram']}"


def wa_url():
    digits = "".join(ch for ch in SITE.get("whatsapp", "") if ch.isdigit())
    return f"https://wa.me/{digits}" if digits else ""


def tel_url():
    return "tel:" + SITE["phone"]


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
}
TG_PATH = '<path d="M9.78 18.65l.28-4.23 7.68-6.92c.34-.31-.07-.46-.52-.19L7.74 13.3 3.64 12c-.88-.25-.89-.86.2-1.3l15.97-6.16c.73-.33 1.43.18 1.15 1.3l-2.72 12.81c-.19.91-.74 1.13-1.5.71L12.6 16.3l-1.99 1.93c-.23.23-.42.42-.83.42z"/>'


def icon(name, width=2):
    if name == "telegram":
        return f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{TG_PATH}</svg>'
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


PHOTO_WIDTHS = [480, 800, 1200, 1600]
USES_UNSPLASH = False


def photo(src, key, depth, cls, sizes, alt="", eager=False, w=1200, h=800):
    """Rasm tegi. Agar src/assets/img/photos/<key>-800.webp mavjud boʻlsa — lokal fayllar,
    aks holda Unsplash CDN (avtomatik WebP/AVIF va oʻlcham)."""
    global USES_UNSPLASH
    r = rel(depth)
    srcset = ""
    if src.startswith("unsplash:"):
        local = SRC / "assets" / "img" / "photos"
        have = [x for x in PHOTO_WIDTHS if (local / f"{key}-{x}.webp").exists()]
        if have:
            srcset = ", ".join(f"{r}assets/img/photos/{key}-{x}.webp {x}w" for x in have)
            default = f"{r}assets/img/photos/{key}-{1200 if 1200 in have else have[-1]}.webp"
        else:
            USES_UNSPLASH = True
            pid = src.split(":", 1)[1]
            u = lambda x: f"https://images.unsplash.com/photo-{pid}?auto=format&fit=crop&w={x}&q=70"
            srcset = ", ".join(f"{u(x)} {x}w" for x in PHOTO_WIDTHS)
            default = u(1200)
    else:
        default = r + src
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    ss = f' srcset="{e(srcset)}" sizes="{e(sizes)}"' if srcset else ""
    return (f'<img class="{cls}" src="{e(default)}"{ss} alt="{e(alt)}" width="{w}" height="{h}" '
            f'{load} decoding="async">')


def ext(lang, href, inner, cls, track, place, label=None):
    """Tashqi havola (Telegram, Instagram, WhatsApp) — yangi oynada."""
    aria = f' aria-label="{e(label)}"' if label else ""
    return (f'<a class="{cls}" href="{e(href)}" target="_blank" rel="noopener" data-track="{track}" '
            f'data-place="{place}"{aria}>{inner}<span class="sr-only"> {e(t(lang, "new_tab"))}</span></a>')


def tg_btn(lang, place, cls="btn btn--primary", text_key="cta_write"):
    return ext(lang, tg_url(), icon("telegram") + e(t(lang, text_key)), cls, "telegram", place)


def call_btn(lang, place, cls="btn btn--ghost"):
    return (f'<a class="{cls}" href="{tel_url()}" data-track="phone" data-place="{place}">'
            f'{icon("phone")}{e(t(lang, "cta_call"))}</a>')


def asset_version():
    h = hashlib.md5()
    for p in sorted((SRC / "assets").rglob("*")):
        if p.is_file() and p.suffix in (".css", ".js"):
            h.update(p.read_bytes())
    return h.hexdigest()[:8]


VERSION = asset_version()
DESTS = DATA["destinations"]
DEST_BY_SLUG = {d["slug"]: d for d in DESTS}
FALLBACK = ["#3E78B8", "#1C9AA8", "#B07A3A", "#4A6FA0", "#3E7D57", "#34507A", "#1F8A8A"]


# ---------------------------------------------------------------- layout
def head(lang, depth, path, alt_path, title, desc, ld=None, root_abs=False):
    r = "/" if root_abs else rel(depth)
    parts = [
        "<!DOCTYPE html>",
        f'<html lang="{lang}">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">',
        '<meta name="theme-color" content="#00408B">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="ConTur">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:locale" content="{LOCALE[lang]}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if SITE.get("url") and path is not None:
        parts += [
            f'<link rel="canonical" href="{e(abs_url(path))}">',
            f'<meta property="og:url" content="{e(abs_url(path))}">',
            f'<meta property="og:image" content="{e(abs_url("assets/img/og-image.jpg"))}">',
        ]
        if alt_path is not None:
            uz_p, ru_p = (path, alt_path) if lang == "uz" else (alt_path, path)
            parts += [
                f'<link rel="alternate" hreflang="uz" href="{e(abs_url(uz_p))}">',
                f'<link rel="alternate" hreflang="ru" href="{e(abs_url(ru_p))}">',
                f'<link rel="alternate" hreflang="x-default" href="{e(abs_url(uz_p))}">',
            ]
    parts += [
        f'<link rel="icon" type="image/svg+xml" href="{r}assets/img/favicon.svg">',
        f'<link rel="icon" type="image/png" href="{r}assets/img/favicon.png">',
        f'<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        "%%PRECONNECT_IMAGES%%",
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&amp;display=swap">',
        f'<link rel="stylesheet" href="{r}assets/css/style.css?v={VERSION}">',
    ]
    an = DATA.get("analytics", {})
    ym_id = str(an.get("yandex_metrica_id") or "").strip()
    parts.append("<script>window.CONTUR=" + json.dumps({"ym": int(ym_id) if ym_id.isdigit() else None}) + "</script>")
    gid = str(an.get("google_tag_id") or "").strip()
    if gid:
        parts.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={e(gid)}"></script>')
        parts.append("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
                     "gtag('js',new Date());gtag('config'," + json.dumps(gid) + ");</script>")
    if ym_id.isdigit():
        parts.append(
            '<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};'
            'm[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}'
            'k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})'
            '(window,document,"script","https://mc.yandex.ru/metrika/tag.js","ym");'
            'ym(' + ym_id + ',"init",{clickmap:true,trackLinks:true,accurateTrackBounce:true});</script>')
    for block in (ld or []):
        parts.append('<script type="application/ld+json">' + json.dumps(block, ensure_ascii=False) + "</script>")
    parts.append(f'<script src="{r}assets/js/main.js?v={VERSION}" defer></script>')
    parts.append("</head>")
    return "\n".join(parts)


def header(lang, depth, alt_path, on_home):
    home = link(depth, home_path(lang))
    a = (lambda anchor: f"#{anchor}") if on_home else (lambda anchor: f"{home}#{anchor}")
    other = OTHER[lang]
    lang_href = link(depth, alt_path) if alt_path is not None else link(depth, home_path(other))
    nav_items = [("destinations", "nav_dest"), ("services", "nav_services"), ("how", "nav_how"),
                 ("faq", "nav_faq"), ("contacts", "nav_contacts")]
    nav = "".join(f'<a href="{a(i)}">{e(t(lang, k))}</a>' for i, k in nav_items)
    return f"""<a class="skip-link" href="#main">{e(t(lang, "skip"))}</a>
<header class="header">
  <div class="container header__inner">
    <a class="header__logo" href="{home}" aria-label="ConTur — {e(t(lang, "crumb_home"))}"><img src="{rel(depth)}assets/img/logo.svg" alt="ConTur" width="184" height="32"></a>
    <nav class="nav" id="nav" aria-label="{e(t(lang, "nav_label"))}">
      {nav}
      <div class="nav__extra">{tg_btn(lang, "menu", "btn btn--primary btn--block")}{call_btn(lang, "menu", "btn btn--ghost btn--block")}</div>
    </nav>
    <div class="header__actions">
      <a class="header__phone" href="{tel_url()}" data-track="phone" data-place="header">{icon("phone")}{e(SITE["phone_display"])}</a>
      <a class="lang-switch" href="{lang_href}" hreflang="{other}" lang="{other}" aria-label="{e(t(lang, "lang_other_label"))}">{e(t(lang, "lang_other_code"))}</a>
      {tg_btn(lang, "header", "btn btn--primary btn--sm header__cta", "cta_short")}
      <button type="button" class="burger" aria-expanded="false" aria-controls="nav" aria-label="{e(t(lang, "nav_menu"))}"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>"""


def footer(lang, depth, on_home):
    home = link(depth, home_path(lang))
    a = (lambda anchor: f"#{anchor}") if on_home else (lambda anchor: f"{home}#{anchor}")
    nav_items = [("destinations", "nav_dest"), ("services", "nav_services"), ("how", "nav_how"),
                 ("faq", "nav_faq"), ("contacts", "nav_contacts")]
    nav = "".join(f'<li><a href="{a(i)}">{e(t(lang, k))}</a></li>' for i, k in nav_items)
    dests = "".join(f'<li><a href="{link(depth, dest_path(lang, d["slug"]))}">{e(L(d["name"], lang))}</a></li>' for d in DESTS)
    contacts = [f'<li><a class="footer__phone" href="{tel_url()}" data-track="phone" data-place="footer">{e(SITE["phone_display"])}</a></li>',
                f'<li>{ext(lang, tg_url(), "Telegram: @" + e(SITE["telegram"]), "", "telegram", "footer")}</li>',
                f'<li>{ext(lang, ig_url(), "Instagram: @" + e(SITE["instagram"]), "", "instagram", "footer")}</li>']
    if wa_url():
        contacts.append(f'<li>{ext(lang, wa_url(), "WhatsApp", "", "whatsapp", "footer")}</li>')
    if SITE.get("email"):
        contacts.append(f'<li><a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a></li>')
    if L(SITE.get("address"), lang):
        contacts.append(f"<li>{e(L(SITE['address'], lang))}</li>")
    if L(SITE.get("hours"), lang):
        contacts.append(f"<li>{e(L(SITE['hours'], lang))}</li>")
    legal = []
    if SITE.get("legal_name"):
        legal.append(e(t(lang, "footer_legal", name=SITE["legal_name"])))
    if SITE.get("license"):
        legal.append(e(t(lang, "about_license", n=SITE["license"])))
    legal_html = f'<p class="footer__about">{"<br>".join(legal)}</p>' if legal else ""
    year = date.today().year
    return f"""<footer class="footer">
  <div class="container">
    <div class="footer__grid">
      <div>
        <a class="footer__logo" href="{home}" aria-label="ConTur"><img src="{rel(depth)}assets/img/logo-white.svg" alt="ConTur" width="196" height="34" loading="lazy"></a>
        <p class="footer__about">{e(t(lang, "footer_about"))}</p>
        {legal_html}
      </div>
      <div><h2>{e(t(lang, "footer_nav"))}</h2><ul>{nav}</ul></div>
      <div><h2>{e(t(lang, "footer_dest"))}</h2><ul>{dests}</ul></div>
      <div><h2>{e(t(lang, "footer_contacts"))}</h2><ul>{"".join(contacts)}</ul></div>
    </div>
    <div class="footer__bottom"><span>© {year} ConTur — Air tickets &amp; travel agency</span><span>{e(t(lang, "footer_rights"))}</span></div>
  </div>
</footer>
{ext(lang, tg_url(), icon("telegram"), "fab", "telegram", "fab", t(lang, "cta_write"))}"""


def page(lang, depth, path, alt_path, title, desc, main, on_home=False, ld=None):
    return "\n".join([
        head(lang, depth, path, alt_path, title, desc, ld),
        "<body>",
        header(lang, depth, alt_path, on_home),
        f'<main id="main">\n{main}\n</main>',
        footer(lang, depth, on_home),
        "</body>",
        "</html>",
    ])


# ---------------------------------------------------------------- blocks
def dest_card(lang, d, depth, cls, i, sizes):
    tags = " ".join(d.get("tags", []))
    return (f'<a class="pcard {cls} reveal" href="{link(depth, dest_path(lang, d["slug"]))}" data-tags="{e(tags)}" '
            f'style="--fb:{FALLBACK[i % len(FALLBACK)]}">'
            f'{photo(d["image"], d["slug"], depth, "pcard__img", sizes)}'
            f'<div class="pcard__body"><span class="pcard__line"></span>'
            f'<h3 class="pcard__title">{e(L(d["name"], lang))}</h3>'
            f'<p class="pcard__text">{e(L(d["short"], lang))}</p></div>'
            f'<span class="pcard__arrow" aria-hidden="true">{icon("arrow_ne", 2.2)}</span></a>')


def offer_cards(lang, depth, offers):
    out = []
    for o in offers:
        d = DEST_BY_SLUG.get(o.get("destination", ""))
        img_src = o.get("image") or (d["image"] if d else "")
        key = o.get("destination", "offer")
        img = photo(img_src, key, depth, "offer__img", "(max-width: 700px) 100vw, 380px") if img_src else ""
        meta = [L(o.get("dates"), lang), L(o.get("includes"), lang)]
        meta_html = "".join(f'<p class="offer__meta">{e(m)}</p>' for m in meta if m)
        price = o.get("price", "")
        price_html = f'<span class="offer__price">{e(t(lang, "price_from", price=price))}</span>' if price else ""
        out.append(f"""<article class="offer reveal">{img}<div class="offer__body">
<span class="offer__dest">{e(L(d["name"], lang)) if d else ""}</span>
<h3 class="offer__title">{e(L(o.get("title"), lang))}</h3>{meta_html}
<div class="offer__foot">{price_html}{tg_btn(lang, "offer", "btn btn--navy btn--sm", "offers_ask")}</div></div></article>""")
    return "\n".join(out)


def flight_svg(lang):
    return f"""<svg class="flight__route" viewBox="0 0 520 300" aria-hidden="true">
  <path id="route" class="flight__dash" d="M30 250 C 150 30, 340 30, 430 170" fill="none" stroke="rgba(255,255,255,.6)" stroke-width="2" stroke-dasharray="6 10"/>
  <circle cx="30" cy="250" r="8" fill="#FE6A00"/>
  <circle cx="430" cy="170" r="8" fill="#fff"/>
  <text x="30" y="286" fill="#fff" font-size="15" font-weight="700" text-anchor="middle" font-family="Manrope, sans-serif">{e(t(lang, "flight_from"))}</text>
  <text x="430" y="206" fill="#fff" font-size="15" font-weight="700" text-anchor="middle" font-family="Manrope, sans-serif">{e(t(lang, "flight_to"))}</text>
  <g><path d="M16 0 L-4 -5 L-9 -14 L-14 -14 L-10 -4 L-17 -3 L-20 -8 L-23 -8 L-21 0 L-23 8 L-20 8 L-17 3 L-10 4 L-14 14 L-9 14 L-4 5 Z" fill="#fff"/>
    <animateMotion dur="7s" repeatCount="indefinite" rotate="auto" keyPoints="0;1" keyTimes="0;1" calcMode="spline" keySplines=".45 0 .55 1"><mpath href="#route"/></animateMotion></g>
</svg>"""


def contacts_block(lang, depth):
    info = []
    if L(SITE.get("address"), lang):
        info.append(f'<li>{icon("pin")}<span><b>{e(t(lang, "c_address"))}</b>{e(L(SITE["address"], lang))}</span></li>')
    if L(SITE.get("hours"), lang):
        info.append(f'<li>{icon("clock")}<span><b>{e(t(lang, "c_hours"))}</b>{e(L(SITE["hours"], lang))}</span></li>')
    info_html = f'<ul class="contact-info">{"".join(info)}</ul>' if info else ""
    btns = [tg_btn(lang, "contacts", "btn btn--primary"),
            ext(lang, ig_url(), icon("instagram") + "Instagram", "btn btn--light", "instagram", "contacts")]
    if wa_url():
        btns.append(ext(lang, wa_url(), icon("chat") + "WhatsApp", "btn btn--light", "whatsapp", "contacts"))
    r = rel(depth)
    qr = f"""<a class="qr-card" href="{e(tg_url())}" target="_blank" rel="noopener" data-track="telegram" data-place="qr">
  <span class="qr-card__name">Telegram</span>
  <img src="{r}assets/img/qr-telegram.webp" alt="QR: @{e(SITE["telegram"])}" width="170" height="170" loading="lazy">
  <span class="qr-card__handle">@{e(SITE["telegram"])}</span><span class="qr-card__hint">{e(t(lang, "c_scan"))}</span>
</a>
<a class="qr-card" href="{e(ig_url())}" target="_blank" rel="noopener" data-track="instagram" data-place="qr">
  <span class="qr-card__name">Instagram</span>
  <img src="{r}assets/img/qr-instagram.webp" alt="QR: @{e(SITE["instagram"])}" width="170" height="170" loading="lazy">
  <span class="qr-card__handle">@{e(SITE["instagram"])}</span><span class="qr-card__hint">{e(t(lang, "c_scan"))}</span>
</a>"""
    map_html = ""
    if SITE.get("map_embed_url"):
        map_html = (f'<iframe class="map reveal" src="{e(SITE["map_embed_url"])}" title="{e(t(lang, "c_map"))}" '
                    f'loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>')
    form_html = lead_form(lang, depth) if DATA.get("lead_form", {}).get("enabled") else ""
    return f"""<div class="contacts">
  <div class="contact-main reveal">
    <span class="contact-main__label">{e(t(lang, "c_phone"))}</span>
    <a class="contact-main__phone" href="{tel_url()}" data-track="phone" data-place="contacts">{e(SITE["phone_display"])}</a>
    {info_html}
    <div class="contact-main__btns">{"".join(btns)}</div>
  </div>
  {qr}
</div>
{map_html}
{form_html}"""


def lead_form(lang, depth):
    endpoint = link(depth, DATA["lead_form"].get("endpoint", "api/lead.php"))
    opts = f'<option value="">{e(t(lang, "form_dest_any"))}</option>' + "".join(
        f'<option>{e(L(d["name"], lang))}</option>' for d in DESTS)
    return f"""<div class="lead reveal">
  <div><h3>{e(t(lang, "form_title"))}</h3><p class="lead__text">{e(t(lang, "form_text"))}</p></div>
  <form class="form" id="lead-form" action="{endpoint}" method="post" novalidate
        data-ok="{e(t(lang, "form_ok"))}" data-err="{e(t(lang, "form_err"))}" data-invalid="{e(t(lang, "form_invalid"))}" data-sending="{e(t(lang, "form_sending"))}">
    <div class="field"><label for="f-name">{e(t(lang, "form_name"))} *</label><input id="f-name" name="name" autocomplete="name" required maxlength="80"></div>
    <div class="field"><label for="f-phone">{e(t(lang, "form_phone"))} *</label><input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+998" required maxlength="20"></div>
    <div class="field"><label for="f-dest">{e(t(lang, "form_dest"))}</label><select id="f-dest" name="destination">{opts}</select></div>
    <div class="field"><label for="f-dates">{e(t(lang, "form_dates"))}</label><input id="f-dates" name="dates" placeholder="{e(t(lang, "form_dates_ph"))}" maxlength="80"></div>
    <div class="field field--full"><label for="f-msg">{e(t(lang, "form_msg"))}</label><textarea id="f-msg" name="message" maxlength="1000"></textarea></div>
    <div class="form__hp" aria-hidden="true"><label for="f-web">Website</label><input id="f-web" name="website" tabindex="-1" autocomplete="off"></div>
    <input type="hidden" name="ts" value=""><input type="hidden" name="lang" value="{lang}">
    <div class="form__foot"><button class="btn btn--primary" type="submit">{e(t(lang, "form_submit"))}</button><p class="form__status" role="status" aria-live="polite"></p></div>
  </form>
</div>"""


def faq_items(lang):
    items = [f for f in DATA["faq"] if L(f.get("a"), lang) and L(f.get("q"), lang)]
    return "".join(f'<details class="reveal"><summary>{e(L(f["q"], lang))}</summary><p>{e(L(f["a"], lang))}</p></details>'
                   for f in items), items


def org_ld(lang):
    ld = {
        "@context": "https://schema.org",
        "@type": "TravelAgency",
        "name": "ConTur",
        "description": t(lang, "meta_desc_home"),
        "telephone": SITE["phone"],
        "sameAs": [tg_url(), ig_url()],
        "areaServed": "UZ",
    }
    if SITE.get("url"):
        ld["url"] = abs_url(home_path(lang))
        ld["logo"] = abs_url("assets/img/logo.png")
        ld["image"] = abs_url("assets/img/og-image.jpg")
    addr = L(SITE.get("address"), lang)
    if addr:
        ld["address"] = {"@type": "PostalAddress", "streetAddress": addr, "addressLocality": "Tashkent", "addressCountry": "UZ"}
    if SITE.get("email"):
        ld["email"] = SITE["email"]
    if SITE.get("founded_year"):
        ld["foundingDate"] = str(SITE["founded_year"])
    return ld


# ---------------------------------------------------------------- pages
def home_page(lang):
    depth = 0 if lang == "uz" else 1
    path = home_path(lang)
    alt = home_path(OTHER[lang])
    blocks = []

    blocks.append(f"""<section class="hero">
  <svg class="hero__swoosh" viewBox="0 0 640 220" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 150 C 160 172 340 202 610 220 L560 220 C 330 206 150 186 0 168 Z" fill="#FE6A00"/>
    <path d="M0 186 C 140 200 300 212 470 220 L0 220 Z" fill="#00408B"/>
  </svg>
  <div class="container hero__grid">
    <div>
      <span class="kicker">{e(t(lang, "hero_kicker"))}</span>
      <h1>{e(t(lang, "hero_line1"))} <span>{e(t(lang, "hero_line2"))}</span></h1>
      <p class="hero__text">{e(t(lang, "hero_text"))}</p>
      <div class="hero__btns">{tg_btn(lang, "hero")}<a class="btn btn--ghost" href="#destinations">{e(t(lang, "hero_dest_btn"))}{icon("arrow")}</a></div>
      <p class="hero__call">{e(t(lang, "hero_call_prefix"))} <a href="{tel_url()}" data-track="phone" data-place="hero">{e(SITE["phone_display"])}</a></p>
    </div>
    <div class="hero__media">
      {photo(DATA["images"]["hero"], "hero", depth, "hero__img", "(max-width: 900px) 100vw, 560px", eager=True, w=1000, h=1200)}
      <div class="ticket" aria-hidden="true">
        <div class="ticket__main">
          <div class="ticket__code"><b>TAS</b><span>{e(t(lang, "flight_from"))}</span></div>
          <div class="ticket__route"><i></i>{icon("plane", 1.8)}<i></i></div>
          <div class="ticket__code"><b>•••</b><span>{e(t(lang, "flight_to"))}</span></div>
        </div>
        <div class="ticket__stub">ConTur</div>
      </div>
    </div>
  </div>
</section>""")

    offers = DATA.get("offers") or []
    if offers:
        blocks.append(f"""<section class="section" id="offers" aria-labelledby="offers-title"><div class="container">
  <div class="section-head reveal"><h2 id="offers-title">{e(t(lang, "offers_title"))}</h2><p>{e(t(lang, "offers_text"))}</p></div>
  <div class="offers">{offer_cards(lang, depth, offers)}</div>
</div></section>""")

    spans = ["s-7", "s-5", "s-4", "s-4", "s-4", "s-6", "s-6"]
    cards = []
    for i, d in enumerate(DESTS):
        cls = spans[i % len(spans)]
        sizes = "(max-width: 560px) 100vw, (max-width: 900px) 50vw, " + ("700px" if cls == "s-7" else "500px")
        cards.append(dest_card(lang, d, depth, cls, i, sizes))
    used_tags = []
    for d in DESTS:
        for tg in d.get("tags", []):
            if tg not in used_tags:
                used_tags.append(tg)
    order = [x for x in ["sea", "city", "family", "adventure"] if x in used_tags]
    chips = [f'<button type="button" class="chip" data-filter="all" aria-pressed="true">{e(t(lang, "filter_all"))}</button>']
    chips += [f'<button type="button" class="chip" data-filter="{x}" aria-pressed="false">{e(t(lang, "filter_" + x))}</button>' for x in order]
    blocks.append(f"""<section class="section section--soft" id="destinations" aria-labelledby="dest-title"><div class="container">
  <div class="section-head reveal"><h2 id="dest-title">{e(t(lang, "dest_title"))}</h2><p>{e(t(lang, "dest_text"))}</p></div>
  <div class="filters reveal" role="group" aria-label="{e(t(lang, "filter_label"))}">{"".join(chips)}</div>
  <p id="filter-status" class="sr-only" aria-live="polite" data-tpl="{e(t(lang, "filter_status"))}"></p>
  <div class="bento">{"".join(cards)}</div>
  <div class="dest-missing reveal"><span>{e(t(lang, "dest_missing"))}</span>{tg_btn(lang, "dest_missing", "btn btn--ghost btn--sm", "dest_missing_btn")}</div>
</div></section>""")

    blocks.append(f"""<section class="section" aria-labelledby="flight-title"><div class="container">
  <div class="flight reveal">
    {photo(DATA["images"]["flight"], "flight", depth, "flight__img", "(max-width: 1240px) 100vw, 1200px")}
    {flight_svg(lang)}
    <div class="flight__content">
      <span class="kicker kicker--light">{e(t(lang, "flight_kicker"))}</span>
      <h2 id="flight-title">{e(t(lang, "flight_title"))}</h2>
      <p>{e(t(lang, "flight_text"))}</p>
      {tg_btn(lang, "flight", "btn btn--primary", "flight_btn")}
    </div>
  </div>
</div></section>""")

    rest = []
    services = "".join(f'<div class="service reveal" style="--delay:{i * 0.06:.2f}s"><span class="service__icon">{icon(s["icon"], 1.8)}</span>'
                       f'<h3>{e(L(s["title"], lang))}</h3><p>{e(L(s["text"], lang))}</p></div>'
                       for i, s in enumerate(DATA["services"]))
    rest.append(("services", f"""<div class="section-head reveal"><h2 id="services-title">{e(t(lang, "services_title"))}</h2><p>{e(t(lang, "services_text"))}</p></div>
<div class="services">{services}</div>"""))

    steps = "".join(f'<li class="step reveal" style="--delay:{i * 0.08:.2f}s"><h3>{e(L(s["title"], lang))}</h3><p>{e(L(s["text"], lang))}</p></li>'
                    for i, s in enumerate(DATA["steps"]))
    rest.append(("how", f"""<div class="section-head section-head--stack reveal"><h2 id="how-title">{e(t(lang, "how_title"))}</h2></div>
<ol class="steps">{steps}</ol>"""))

    about = DATA.get("about", {})
    about_text = L(about.get("text"), lang)
    stats = DATA.get("stats") or []
    if about_text or about.get("photo") or SITE.get("founded_year") or stats:
        badges = []
        if SITE.get("founded_year"):
            badges.append(f'<span class="badge">{icon("check", 2.4)}{e(t(lang, "about_since", year=SITE["founded_year"]))}</span>')
        if SITE.get("license"):
            badges.append(f'<span class="badge">{icon("shield", 2)}{e(t(lang, "about_license", n=SITE["license"]))}</span>')
        stats_html = ""
        if stats:
            stats_html = '<div class="stats">' + "".join(
                f'<div class="stat"><b>{e(s.get("value", ""))}</b><span>{e(L(s.get("label"), lang))}</span></div>' for s in stats) + "</div>"
        photo_html = photo(about["photo"], "about", depth, "about__photo reveal", "(max-width: 860px) 100vw, 560px", w=1200, h=900) if about.get("photo") else ""
        text_html = f'<p class="about__text">{e(about_text)}</p>' if about_text else ""
        rest.append(("about", f"""<div class="about">
  <div class="reveal"><h2 id="about-title">{e(t(lang, "about_title"))}</h2>{text_html}
    {('<div class="about__badges">' + "".join(badges) + "</div>") if badges else ""}{stats_html}</div>
  {photo_html}
</div>"""))

    reviews = DATA.get("reviews") or []
    if reviews:
        items = "".join(f'<figure class="review reveal"><blockquote>{e(r.get("text", ""))}</blockquote>'
                        f'<figcaption><b>{e(r.get("name", ""))}</b>{e(L(r.get("trip"), lang))}</figcaption></figure>' for r in reviews)
        rest.append(("reviews", f"""<div class="section-head section-head--stack reveal"><h2 id="reviews-title">{e(t(lang, "reviews_title"))}</h2></div>
<div class="reviews">{items}</div>"""))

    faq_html, faq_list = faq_items(lang)
    rest.append(("faq", f"""<div class="faq-wrap">
  <div class="faq-aside reveal"><h2 id="faq-title">{e(t(lang, "faq_title"))}</h2><p>{e(t(lang, "faq_more"))}</p>{tg_btn(lang, "faq", "btn btn--navy")}</div>
  <div class="faq">{faq_html}</div>
</div>"""))

    rest.append(("contacts", f"""<div class="section-head reveal"><h2 id="contacts-title">{e(t(lang, "contacts_title"))}</h2><p>{e(t(lang, "contacts_text"))}</p></div>
{contacts_block(lang, depth)}"""))

    for i, (sid, inner) in enumerate(rest):
        soft = " section--soft" if i % 2 == 1 else ""
        blocks.append(f'<section class="section{soft}" id="{sid}" aria-labelledby="{sid}-title"><div class="container">\n{inner}\n</div></section>')

    ld = [org_ld(lang)]
    if faq_list:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": L(f["q"], lang), "acceptedAnswer": {"@type": "Answer", "text": L(f["a"], lang)}}
            for f in faq_list]})
    return page(lang, depth, path, alt, t(lang, "meta_title_home"), t(lang, "meta_desc_home"),
                "\n".join(blocks), on_home=True, ld=ld)


def dest_page(lang, d, idx):
    depth = 1 if lang == "uz" else 2
    path = dest_path(lang, d["slug"])
    alt = dest_path(OTHER[lang], d["slug"])
    name = L(d["name"], lang)
    home = link(depth, home_path(lang))
    places = "".join(f'<li>{icon("pin")}{e(p)}</li>' for p in L(d.get("places"), lang) or [])
    help_items = "".join(f'<li>{icon(s["icon"], 1.8)}<span><b>{e(L(s["title"], lang))}</b><span>{e(L(s["text"], lang))}</span></span></li>'
                         for s in DATA["services"])
    sections = [f'<section class="reveal"><p class="dest-lead">{e(L(d.get("about"), lang))}</p></section>']
    if places:
        sections.append(f'<section class="reveal" aria-labelledby="places-title"><h2 id="places-title">{e(t(lang, "dest_places"))}</h2><ul class="places">{places}</ul></section>')
    if L(d.get("season"), lang):
        sections.append(f'<section class="reveal" aria-labelledby="season-title"><h2 id="season-title">{e(t(lang, "dest_season"))}</h2>'
                        f'<div class="season">{icon("sun")}<p>{e(L(d["season"], lang))}</p></div></section>')
    sections.append(f'<section class="reveal" aria-labelledby="help-title"><h2 id="help-title">{e(t(lang, "dest_help"))}</h2><ul class="help-list">{help_items}</ul></section>')
    dest_offers = [o for o in (DATA.get("offers") or []) if o.get("destination") == d["slug"]]
    if dest_offers:
        sections.append(f'<section aria-labelledby="doffers-title"><h2 id="doffers-title">{e(t(lang, "dest_offers"))}</h2>'
                        f'<div class="offers">{offer_cards(lang, depth, dest_offers)}</div></section>')
    others = [x for x in DESTS if x["slug"] != d["slug"]][:6]
    other_cards = "".join(dest_card(lang, x, depth, "", i + idx + 1, "(max-width: 560px) 100vw, (max-width: 960px) 50vw, 400px") for i, x in enumerate(others))
    to = L(d.get("to"), lang) or name
    main = f"""<div class="container">
  <nav aria-label="Breadcrumb"><ol class="crumbs">
    <li><a href="{home}">{e(t(lang, "crumb_home"))}</a></li>
    <li><a href="{home}#destinations">{e(t(lang, "nav_dest"))}</a></li>
    <li aria-current="page">{e(name)}</li>
  </ol></nav>
  <div class="dest-hero" style="--fb:{FALLBACK[idx % len(FALLBACK)]}">
    {photo(d["image"], d["slug"], depth, "", "(max-width: 1240px) 100vw, 1200px", alt=L(d["short"], lang), eager=True, w=1600, h=900)}
    <div class="dest-hero__body"><h1>{e(name)}</h1><p>{e(L(d["short"], lang))}</p></div>
  </div>
  <div class="dest-layout">
    <div class="dest-main">{"".join(sections)}</div>
    <aside class="aside-cta" aria-labelledby="cta-title">
      <h2 id="cta-title">{e(t(lang, "dest_cta_title", to=to))}</h2>
      <p>{e(t(lang, "dest_cta_text"))}</p>
      {tg_btn(lang, "dest_aside", "btn btn--primary btn--block")}
      <a class="aside-cta__phone" href="{tel_url()}" data-track="phone" data-place="dest_aside">{e(SITE["phone_display"])}</a>
    </aside>
  </div>
  <section class="other-wrap" aria-labelledby="other-title">
    <div class="section-head"><h2 id="other-title">{e(t(lang, "dest_other"))}</h2><p><a class="btn btn--ghost btn--sm" href="{home}#destinations">{e(t(lang, "dest_back"))}{icon("arrow")}</a></p></div>
    <div class="other-dest">{other_cards}</div>
  </section>
</div>"""
    crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": t(lang, "crumb_home"), **({"item": abs_url(home_path(lang))} if SITE.get("url") else {})},
        {"@type": "ListItem", "position": 2, "name": name, **({"item": abs_url(path)} if SITE.get("url") else {})},
    ]}
    title = t(lang, "meta_title_dest", to=to)
    title = title[0].upper() + title[1:]
    desc = L(d.get("about"), lang)[:160]
    return page(lang, depth, path, alt, title, desc, main, ld=[crumbs_ld])


def not_found_page():
    lang = "uz"
    body = f"""<div class="nf"><b>404</b><h1>{e(t("uz", "nf_title"))} · {e(t("ru", "nf_title"))}</h1>
<p>{e(t("uz", "nf_text"))}</p>
<p><a class="btn btn--primary" href="/">{e(t("uz", "nf_btn"))}</a> <a class="btn btn--ghost" href="/ru/">{e(t("ru", "nf_btn"))}</a></p></div>"""
    return "\n".join([head(lang, 0, None, None, "404 — ConTur", t(lang, "nf_text"), root_abs=True),
                      '<body><main id="main">', body, "</main></body></html>"])


# ---------------------------------------------------------------- build
def write(rel_path, content):
    out = DIST / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def finalize(html_text):
    pre = '<link rel="preconnect" href="https://images.unsplash.com">' if USES_UNSPLASH else ""
    return html_text.replace("%%PRECONNECT_IMAGES%%", pre)


def main():
    global USES_UNSPLASH
    slugs = [d["slug"] for d in DESTS]
    if len(slugs) != len(set(slugs)):
        sys.exit("XATO: destinations ichida bir xil slug bor.")
    for o in DATA.get("offers") or []:
        if o.get("destination") not in DEST_BY_SLUG:
            WARNINGS.append(f"offers: '{o.get('destination')}' degan yoʻnalish topilmadi.")

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC / "assets", DIST / "assets", ignore=shutil.ignore_patterns(".gitkeep", ".DS_Store"))

    pages = {}
    for lang in LANGS:
        USES_UNSPLASH = False
        html_text = home_page(lang)
        pages[home_path(lang) + "index.html"] = finalize(html_text)
        for i, d in enumerate(DESTS):
            USES_UNSPLASH = False
            html_text = dest_page(lang, d, i)
            pages[dest_path(lang, d["slug"]) + "index.html"] = finalize(html_text)
    USES_UNSPLASH = False
    pages["404.html"] = finalize(not_found_page())
    for p, c in pages.items():
        write(p, c)

    if DATA.get("lead_form", {}).get("enabled"):
        shutil.copytree(SRC / "api", DIST / "api")
        if not (SRC / "api" / "config.php").exists():
            WARNINGS.append("Ariza formasi yoqilgan, lekin src/api/config.php yoʻq (config.example.php dan nusxa oling).")
    shutil.copy(SRC / "htaccess.txt", DIST / ".htaccess")

    base = SITE.get("url", "").rstrip("/")
    robots = "User-agent: *\nAllow: /\n"
    if base:
        urls = [home_path(l) for l in LANGS] + [dest_path(l, d["slug"]) for l in LANGS for d in DESTS]
        today = date.today().isoformat()
        sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        sm += [f"  <url><loc>{e(base + '/' + u)}</loc><lastmod>{today}</lastmod></url>" for u in urls]
        sm.append("</urlset>")
        write("sitemap.xml", "\n".join(sm) + "\n")
        robots += f"Sitemap: {base}/sitemap.xml\n"
    else:
        WARNINGS.append("site.url boʻsh — canonical, hreflang, og:image va sitemap.xml yaratilmadi. Domen tayyor boʻlsa kiriting.")
    write("robots.txt", robots)

    for key, label in [("address", "manzil"), ("hours", "ish vaqti")]:
        if not L(SITE.get(key), "uz"):
            WARNINGS.append(f"site.{key} boʻsh — {label} saytda koʻrsatilmaydi.")
    if not SITE.get("license"):
        WARNINGS.append("site.license boʻsh — litsenziya raqami koʻrsatilmaydi.")
    if not DATA.get("offers"):
        WARNINGS.append("offers boʻsh — 'Takliflar' boʻlimi yashirilgan.")

    print(f"Tayyor: {len(pages)} ta sahifa -> {DIST}")
    for w in WARNINGS:
        print("  ! " + w)


if __name__ == "__main__":
    main()
