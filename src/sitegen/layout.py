"""Sahifa qolipi: <head>, header, footer, breadcrumbs, mobil aloqa paneli."""
import json
from datetime import date

from . import core
from .core import (abs_url, contacts, e, icon, ig_url, json_ld, page_path, split_words, tel_url, tg_url, wa_url)


# ---------------------------------------------------------------- tugmalar / havolalar
def ext(ctx, href, inner, cls, track, place, label=None):
    """Tashqi havola (Telegram, Instagram, WhatsApp) — yangi oynada, xavfsiz."""
    if not href:
        return ""
    aria = f' aria-label="{e(label)}"' if label else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<a{c} href="{e(href)}" target="_blank" rel="noopener noreferrer" data-track="{track}" '
            f'data-place="{place}"{aria}>{inner}<span class="sr-only"> {e(ctx.t("new_tab"))}</span></a>')


def tg_btn(ctx, place, cls="btn btn--primary", text_key="cta_write"):
    if not tg_url():
        return ""
    return ext(ctx, tg_url(), icon("telegram") + f"<span>{e(ctx.t(text_key))}</span>", cls, "telegram", place)


def call_btn(ctx, place, cls="btn btn--ghost", text_key="cta_call"):
    return (f'<a class="{cls}" href="{e(tel_url())}" data-track="phone" data-place="{place}">'
            f'{icon("phone")}<span>{e(ctx.t(text_key))}</span></a>')


def wa_btn(ctx, place, cls="btn btn--ghost", text=""):
    if not wa_url():
        return ""
    return ext(ctx, wa_url(text), icon("chat") + "<span>WhatsApp</span>", cls, "whatsapp", place)


def phone_display():
    return contacts().get("phone_display") or contacts().get("phone", "")


# ---------------------------------------------------------------- head
def head(ctx, title, desc, alternates, ld=None, og_img="", preload="", noindex=False):
    G = core.G
    lang = ctx.lang
    r = ctx.href
    brand = G.site.get("brand", {})
    locale = G.lang_meta.get(lang, {}).get("locale", lang)
    og_img = og_img or (abs_url(brand.get("og_image", "")) if G.url else "")
    parts = [
        "<!DOCTYPE html>",
        f'<html lang="{lang}" class="no-js">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">',
        f'<meta name="theme-color" content="{e(brand.get("theme_color", "#00408B"))}">',
    ]
    if noindex or G.demo:
        parts.append('<meta name="robots" content="noindex, nofollow">')
    parts += [
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{e(G.site.get("name", "ConTur"))}">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:locale" content="{e(locale)}">',
    ]
    for other, p in alternates.items():
        if other != lang:
            parts.append(f'<meta property="og:locale:alternate" content="{e(G.lang_meta.get(other, {}).get("locale", other))}">')
    parts += [
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(title)}">',
        f'<meta name="twitter:description" content="{e(desc)}">',
    ]
    if og_img:
        parts += [f'<meta property="og:image" content="{e(og_img)}">', f'<meta name="twitter:image" content="{e(og_img)}">']
    if G.url and not ctx.abs_root:
        parts += [f'<link rel="canonical" href="{e(abs_url(ctx.path))}">',
                  f'<meta property="og:url" content="{e(abs_url(ctx.path))}">']
        if len(alternates) > 1:
            for lg, p in alternates.items():
                parts.append(f'<link rel="alternate" hreflang="{lg}" href="{e(abs_url(p))}">')
            default = alternates.get(G.default_lang)
            if default is not None:
                parts.append(f'<link rel="alternate" hreflang="x-default" href="{e(abs_url(default))}">')
    parts += [
        f'<link rel="icon" type="image/svg+xml" href="{r("assets/img/favicon.svg")}">',
        f'<link rel="icon" type="image/png" sizes="64x64" href="{r("assets/img/favicon.png")}">',
        f'<link rel="apple-touch-icon" href="{r("assets/img/apple-touch-icon.png")}">',
        "" if G.artifact else f'<link rel="manifest" href="{r("site.webmanifest")}">',
    ]
    if G.presentation:
        # taqdimot index.html ni ikki marta bosib ochiladi (file://) — u yerda mahalliy shriftlar CORS bilan bloklanadi
        parts += ['<link rel="preconnect" href="https://fonts.googleapis.com">',
                  '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
                  '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&amp;display=swap">']
    else:
        parts.append(f'<link rel="preload" href="{r("assets/fonts/manrope-latin.woff2")}" as="font" type="font/woff2" crossorigin>')
        if lang == "ru":
            parts.append(f'<link rel="preload" href="{r("assets/fonts/manrope-cyrillic.woff2")}" as="font" type="font/woff2" crossorigin>')
    parts += [
        "%%PRECONNECT_IMAGES%%",
    ]
    if preload:
        parts.append(preload)
    parts += [
        f'<script src="{r("assets/js/boot.js")}?v={G.version}"></script>',
        f'<link rel="stylesheet" href="{r("assets/css/style.css")}?v={G.version}">',
    ]
    # Analitika faqat production yigʻmada (demo, taqdimot va onlayn koʻrinish statistikani buzmasin)
    an = {} if (G.demo or G.presentation or G.artifact) else G.site.get("analytics", {})
    cfg = {"ym": None, "ga": None}
    ym_id = str(an.get("yandex_metrica_id") or "").strip()
    if ym_id.isdigit():
        cfg["ym"] = int(ym_id)
    gid = str(an.get("google_tag_id") or "").strip()
    if gid and all(ch.isalnum() or ch == "-" for ch in gid):
        cfg["ga"] = gid
    # Konfiguratsiya — bajarilmaydigan JSON blok (CSP bilan mos, inline skript yoʻq)
    parts.append('<script type="application/json" id="contur-config">' + json_ld(cfg) + "</script>")
    for block in (ld or []):
        parts.append('<script type="application/ld+json">' + json_ld(block) + "</script>")
    parts.append(f'<script src="{r("assets/js/main.js")}?v={G.version}" defer></script>')
    parts.append("</head>")
    return "\n".join(parts)


# ---------------------------------------------------------------- header
def lang_switch(ctx, alternates, cls="lang"):
    G = core.G
    items = []
    for lg in G.langs:
        meta = G.lang_meta.get(lg, {})
        short = meta.get("short", lg.upper())
        if lg == ctx.lang:
            items.append(f'<a class="lang__item" href="{ctx.href(ctx.path)}" aria-current="true" lang="{lg}">'
                         f'<span aria-hidden="true">{e(short)}</span><span class="sr-only">{e(meta.get("label", short))}</span></a>')
        else:
            target = alternates.get(lg, page_path(lg, "home"))
            items.append(f'<a class="lang__item" href="{ctx.href(target)}" hreflang="{lg}" lang="{lg}">'
                         f'<span aria-hidden="true">{e(short)}</span><span class="sr-only">{e(meta.get("label", short))}</span></a>')
    return f'<div class="{cls}" role="group" aria-label="{e(ctx.t("lang_label"))}">{"".join(items)}</div>'


def lang_dropdown(ctx, alternates):
    """Sarlavhadagi ixcham til tanlash: "UZ ▾" -> UZ / EN / RU (JS boʻlmasa ham <details> ishlaydi)."""
    G = core.G
    cur = G.lang_meta.get(ctx.lang, {})
    items = []
    for lg in G.langs:
        meta = G.lang_meta.get(lg, {})
        short = meta.get("short", lg.upper())
        label = meta.get("label", short)
        if lg == ctx.lang:
            items.append(f'<li><a href="{ctx.href(ctx.path)}" aria-current="true" lang="{lg}"><b>{e(short)}</b><span>{e(label)}</span>{icon("check", 2.4)}</a></li>')
        else:
            target = alternates.get(lg, page_path(lg, "home"))
            items.append(f'<li><a href="{ctx.href(target)}" hreflang="{lg}" lang="{lg}"><b>{e(short)}</b><span>{e(label)}</span></a></li>')
    return f"""<details class="langdd" data-langdd>
        <summary class="langdd__btn" aria-label="{e(ctx.t("lang_label"))}: {e(cur.get("label", ""))}">{icon("globe", 1.8)}<span>{e(cur.get("short", ctx.lang.upper()))}</span>{icon("chevron_down", 2.4, "langdd__chev")}</summary>
        <ul class="langdd__list">{"".join(items)}</ul>
      </details>"""


def social_icons(ctx, place="header", cls="hsocial"):
    """Instagram / Telegram (va social roʻyxatidagi Facebook, YouTube) — doira ichidagi belgilar."""
    G = core.G
    links = []
    if ig_url():
        links.append(ext(ctx, ig_url(), icon("instagram", 2), "hsocial__btn hsocial__btn--ig", "instagram", place, "Instagram"))
    if tg_url():
        links.append(ext(ctx, tg_url(), icon("telegram"), "hsocial__btn hsocial__btn--tg", "telegram", place, "Telegram"))
    for s in G.site.get("social", []):
        kind = s.get("type", "")
        if kind in ("facebook", "youtube"):
            links.append(ext(ctx, s["url"], icon(kind, 2), f"hsocial__btn hsocial__btn--{kind}", kind, place, s.get("label") or kind.title()))
    return f'<div class="{cls}">{"".join(links)}</div>' if links else ""


def header(ctx, alternates, overlay=False):
    G = core.G
    brand = G.site.get("brand", {})
    home = ctx.href(page_path(ctx.lang, "home"))
    links = []
    for key in G.site.get("navigation", []):
        cur = ' aria-current="page"' if key == ctx.page_key else ""
        links.append(f'<li><a class="nav__link" href="{ctx.href(page_path(ctx.lang, key))}"{cur}>{e(ctx.t("nav_" + key))}</a></li>')
    cls = "header header--overlay" if overlay else "header"
    return f"""<a class="skip-link" href="#main">{e(ctx.t("skip"))}</a>
<header class="{cls}" data-header>
  <div class="container header__inner">
    <a class="header__logo" href="{home}" aria-label="{e(G.site.get('name', 'ConTur'))} — {e(ctx.t("nav_home"))}">
      <img class="logo logo--color" src="{ctx.href(brand.get("logo", "assets/img/logo.svg"))}" alt="" width="172" height="30">
      <img class="logo logo--white" src="{ctx.href(brand.get("logo_white", "assets/img/logo-white.svg"))}" alt="" width="172" height="30">
    </a>
    <nav class="nav" id="site-nav" aria-label="{e(ctx.t("nav_label"))}">
      <ul class="nav__list">{"".join(links)}</ul>
      <div class="nav__extra">
        {lang_switch(ctx, alternates, "lang lang--menu")}
        {social_icons(ctx, "menu", "hsocial hsocial--menu")}
        {tg_btn(ctx, "menu", "btn btn--primary btn--block")}
        {call_btn(ctx, "menu", "btn btn--ghost btn--block")}
      </div>
    </nav>
    <div class="header__actions">
      {lang_dropdown(ctx, alternates)}
      {social_icons(ctx)}
      <button type="button" class="burger" aria-expanded="false" aria-controls="site-nav"
              data-open="{e(ctx.t("nav_menu_open"))}" data-close="{e(ctx.t("nav_menu_close"))}" aria-label="{e(ctx.t("nav_menu_open"))}">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>"""


# ---------------------------------------------------------------- footer
def footer(ctx):
    G = core.G
    c = contacts()
    co = G.company
    brand = G.site.get("brand", {})
    nav = "".join(f'<li><a href="{ctx.href(page_path(ctx.lang, k))}">{e(ctx.t("nav_" + k))}</a></li>'
                  for k in G.site.get("navigation", []))
    dests = "".join(f'<li><a href="{ctx.href(core.dest_path(ctx.lang, d["slug"]))}">{e(ctx.L(d["name"]))}</a></li>'
                    for d in G.destinations)
    items = [f'<li><a class="footer__phone" href="{e(tel_url())}" data-track="phone" data-place="footer">{e(phone_display())}</a></li>']
    if tg_url():
        items.append(f'<li>{ext(ctx, tg_url(), "Telegram: @" + e(c["telegram"]), "", "telegram", "footer")}</li>')
    if ig_url():
        items.append(f'<li>{ext(ctx, ig_url(), "Instagram: @" + e(c["instagram"]), "", "instagram", "footer")}</li>')
    if wa_url():
        items.append(f'<li>{ext(ctx, wa_url(), "WhatsApp", "", "whatsapp", "footer")}</li>')
    if c.get("email"):
        items.append(f'<li><a href="mailto:{e(c["email"])}" data-track="email" data-place="footer">{e(c["email"])}</a></li>')
    for s in G.site.get("social", []):
        items.append(f'<li>{ext(ctx, s["url"], e(s.get("label") or s.get("type", "").title()), "", "social", "footer")}</li>')
    if ctx.L(c.get("address")):
        items.append(f"<li>{e(ctx.L(c['address']))}</li>")
    if ctx.L(c.get("hours")):
        items.append(f"<li>{e(ctx.L(c['hours']))}</li>")
    legal = []
    if co.get("legal_name"):
        legal.append(e(ctx.t("footer_legal", name=co["legal_name"])))
    lic = (co.get("license") or {}).get("number")
    if lic:
        legal.append(e(ctx.t("about_license", n=lic)))
    legal_html = f'<p class="footer__legal">{"<br>".join(legal)}</p>' if legal else ""
    year = date.today().year
    return f"""<footer class="footer">
  <div class="container">
    <div class="footer__grid">
      <div class="footer__brand">
        <a class="footer__logo" href="{ctx.href(page_path(ctx.lang, "home"))}" aria-label="{e(G.site.get('name', 'ConTur'))}"><img src="{ctx.href(brand.get("logo_white", "assets/img/logo-white.svg"))}" alt="" width="196" height="34" loading="lazy"></a>
        <p>{e(ctx.t("footer_about"))}</p>
        {legal_html}
      </div>
      <nav aria-label="{e(ctx.t("footer_nav"))}"><h2>{e(ctx.t("footer_nav"))}</h2><ul>{nav}</ul></nav>
      <div><h2>{e(ctx.t("footer_dest"))}</h2><ul>{dests}</ul></div>
      <div><h2>{e(ctx.t("footer_contacts"))}</h2><ul>{"".join(items)}</ul></div>
    </div>
    <div class="footer__bottom"><span>© {year} {e(G.site.get('name', 'ConTur'))} — {e(ctx.L(G.site.get("tagline")))}</span><span>{e(ctx.t("footer_rights"))}</span></div>
  </div>
</footer>"""


def quick_bar(ctx):
    """Mobil pastki aloqa paneli + desktop uchun suzuvchi Telegram tugmasi."""
    tg = ext(ctx, tg_url(), icon("telegram") + f'<span>Telegram</span>', "qbar__btn qbar__btn--tg", "telegram", "mobile_bar") if tg_url() else ""
    fab = ext(ctx, tg_url(), icon("telegram"), "fab", "telegram", "fab", ctx.t("cta_write")) if tg_url() else ""
    return f"""<div class="qbar" role="region" aria-label="{e(ctx.t("quick_contact"))}">
  <a class="qbar__btn" href="{e(tel_url())}" data-track="phone" data-place="mobile_bar">{icon("phone")}<span>{e(ctx.t("cta_call_short"))}</span></a>
  {tg}
</div>
{fab}"""


def demo_banner(ctx):
    if not core.G.demo:
        return ""
    if core.G.presentation:
        return f'<div class="demo-banner demo-banner--soft" role="note">{icon("info")}<span>{e(ctx.t("presentation_banner"))}</span></div>'
    return f'<div class="demo-banner" role="note">{icon("info")}<span>{e(ctx.t("demo_banner"))}</span></div>'


def crumbs(ctx, items):
    """items: [(label, path|None)] — oxirgisi joriy sahifa."""
    lis = [f'<li><a href="{ctx.href(page_path(ctx.lang, "home"))}">{e(ctx.t("crumb_home"))}</a></li>']
    for label, path in items:
        if path is None:
            lis.append(f'<li aria-current="page">{e(label)}</li>')
        else:
            lis.append(f'<li><a href="{ctx.href(path)}">{e(label)}</a></li>')
    return f'<nav class="crumbs" aria-label="{e(ctx.t("crumbs_label"))}"><ol>{"".join(lis)}</ol></nav>'


def crumbs_ld(ctx, items):
    G = core.G
    els = [{"@type": "ListItem", "position": 1, "name": ctx.t("crumb_home")}]
    if G.url:
        els[0]["item"] = abs_url(page_path(ctx.lang, "home"))
    for i, (label, path) in enumerate(items, start=2):
        el = {"@type": "ListItem", "position": i, "name": label}
        p = path if path is not None else ctx.path
        if G.url:
            el["item"] = abs_url(p)
        els.append(el)
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": els}


def page_head(ctx, title, lead="", crumb_items=None, extra=""):
    cr = crumbs(ctx, crumb_items) if crumb_items else ""
    lead_html = f'<p class="page-head__lead">{e(lead)}</p>' if lead else ""
    return f"""<section class="page-head">
  <div class="container">
    {cr}
    <h1 class="page-head__title">{split_words(title)}</h1>
    {lead_html}{extra}
  </div>
</section>"""


def missing(ctx, what, where):
    """Demo rejimida yetishmayotgan maʼlumot belgisi; prod rejimida hech narsa."""
    if not core.G.demo or core.G.presentation:   # taqdimotda ichki belgilar koʻrinmaydi
        return ""
    return (f'<div class="missing" role="note"><b>{e(ctx.t("missing"))}:</b> {e(what)} '
            f'<code>{e(where)}</code></div>')


def page(ctx, title, desc, main, alternates, ld=None, overlay=False, og_img="", preload="", noindex=False, extra=""):
    body_cls = (' class="is-demo is-presentation"' if core.G.presentation else ' class="is-demo"') if core.G.demo else ""
    return "\n".join([
        head(ctx, title, desc, alternates, ld, og_img, preload, noindex),
        f"<body{body_cls}>",
        demo_banner(ctx),
        header(ctx, alternates, overlay),
        f'<main id="main" tabindex="-1">\n{main}\n</main>',
        footer(ctx),
        quick_bar(ctx),
        extra,
        "</body>",
        "</html>",
    ])
