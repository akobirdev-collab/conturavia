"""Sahifalar: bosh sahifa, tur paketlari, yoʻnalishlar, xizmatlar, biz haqimizda, galereya, aloqa, 404."""
from . import core
from .components import (contact_band, contact_cards, dest_card, dest_grid, faq_list, gallery_items,
                         lead_form, lightbox_strings, more_link, price_html, reviews_list, section_head,
                         package_block, services_row, stars, steps, tour_card, tours_empty, tours_list)
from .core import (Ctx, contacts, dest_path, e, fmt_date, icon, image_set, img, nights_text, og_image,
                   page_path, split_chars, split_words, tour_path, wa_url)
from .layout import call_btn, crumbs, crumbs_ld, missing, page, page_head, tg_btn, wa_btn
from .mapgen import route_map
from . import artgen, mapgen
from . import seo


def G():
    return core.G


def alts_for(key):
    return {lg: page_path(lg, key) for lg in G().langs}


def paragraphs(text, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "".join(f"<p{c}>{e(p.strip())}</p>" for p in (text or "").split("\n\n") if p.strip())


def featured_tours(limit=3):
    tours = G().tours
    feat = [t for t in tours if t.get("featured")]
    return (feat or tours)[:limit]


def tours_for_lang(lang, tours=None):
    return [t for t in (tours if tours is not None else G().tours) if lang in t["_langs"]]


# ================================================================ BOSH SAHIFA
HOME_DESTS = 6   # bosh sahifa va tabloda koʻrsatiladigan yoʻnalishlar soni (destinations.json tartibida)

PLANE_SVG = ('<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
             '<path d="M60 28.6 37.5 26 25 4h-6l6.5 22L11 24.5 6 17H2l3.2 15L2 47h4l5-7.5 14.5-1.5L19 60h6l12.5-22L60 35.4c2.6-.4 2.6-6.4 0-6.8Z" fill="currentColor"/>'
             '</svg>')


# Bosh sahifadagi samolyot: yuqoridan koʻrinish, orqasida kondensat izlari (overflow="visible" — izlar chegaradan chiqadi)
HERO_JET_SVG = ('<svg class="jet" viewBox="0 0 200 200" overflow="visible" aria-hidden="true" focusable="false">'
                '<defs>'
                '<linearGradient id="jet-body" x1="0" y1="91.5" x2="0" y2="108.5" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#b9c8da"/><stop offset=".34" stop-color="#fff"/><stop offset=".6" stop-color="#f3f6fa"/><stop offset="1" stop-color="#9fb1c7"/></linearGradient>'
                '<linearGradient id="jet-wing-a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6f9fc"/><stop offset="1" stop-color="#dbe4ee"/></linearGradient>'
                '<linearGradient id="jet-wing-b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfd9e5"/><stop offset="1" stop-color="#eef3f8"/></linearGradient>'
                '<linearGradient id="jet-eng" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a63a8"/><stop offset=".45" stop-color="#00408b"/><stop offset="1" stop-color="#00224d"/></linearGradient>'
                '<linearGradient id="jet-trail" x1="98" y1="0" x2="-250" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".3" stop-color="#fff" stop-opacity=".38"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                '<filter id="jet-shadow" x="-25%" y="-25%" width="150%" height="160%" color-interpolation-filters="sRGB"><feDropShadow dx="4" dy="14" stdDeviation="6" flood-color="#00142e" flood-opacity=".5"/></filter>'
                '</defs>'
                '<g class="jet__trails"><path d="M99 64.4 L-250 59 L-250 73 L99 67.6Z" fill="url(#jet-trail)"/><path d="M99 132.4 L-250 127 L-250 141 L99 135.6Z" fill="url(#jet-trail)"/></g>'
                '<g filter="url(#jet-shadow)">'
                '<path d="M44 94 L19.5 62.5 L12.5 63 L25 94.6Z" fill="url(#jet-wing-a)"/>'
                '<path d="M44 106 L19.5 137.5 L12.5 137 L25 105.4Z" fill="url(#jet-wing-b)"/>'
                '<path d="M127 93 L67.5 11.5 L58 12 L77.5 71 L86.5 93Z" fill="url(#jet-wing-a)"/>'
                '<path d="M127 107 L67.5 188.5 L58 188 L77.5 129 L86.5 107Z" fill="url(#jet-wing-b)"/>'
                '<path d="M80.5 76 L65.5 30 M86 90 L79.5 73 M80.5 124 L65.5 170 M86 110 L79.5 127" fill="none" stroke="#a9b8ca" stroke-width=".9"/>'
                '<path d="M58 12 L67.5 11.5 L66.2 9.8 L57.3 10.4Z M58 188 L67.5 188.5 L66.2 190.2 L57.3 189.6Z" fill="#fe6a00"/>'
                '<rect x="98" y="61" width="28" height="10" rx="4.6" fill="url(#jet-eng)"/>'
                '<rect x="98" y="129" width="28" height="10" rx="4.6" fill="url(#jet-eng)"/>'
                '<rect x="122.6" y="62.4" width="2.4" height="7.2" rx="1.2" fill="#8fb4e4"/>'
                '<rect x="122.6" y="130.4" width="2.4" height="7.2" rx="1.2" fill="#8fb4e4"/>'
                '<path d="M194 100 C194 94 187 91.6 173 91.6 L45 92.2 C29 92.2 15.5 95.8 8.5 100 C15.5 104.2 29 107.8 45 107.8 L173 108.4 C187 108.4 194 106 194 100Z" fill="url(#jet-body)"/>'
                '<path d="M54 97 L168 96.6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>'
                '<path d="M52 100 L17.5 98.1 L9.5 100 L17.5 101.9Z" fill="#fe6a00"/>'
                '<path d="M183.5 95.4 Q190.2 97.1 190.8 100 Q190.2 102.9 183.5 104.6 Q185.9 100 183.5 95.4Z" fill="#0b2b55"/>'
                '<circle cx="60.5" cy="12.6" r="1.6" fill="#ff4646"/>'
                '<circle cx="60.5" cy="187.4" r="1.6" fill="#33d67f"/>'
                '</g>'
                '</svg>')


def hero_slides():
    """Almashib turadigan fon rasmlari (site.json → hero_slides). Mavjud boʻlmaganlari tashlab ketiladi."""
    site = G().site
    slides = [s for s in (site.get("hero_slides") or []) if core.shown(s.get("image"))]
    # surat oʻrniga illyustratsiya chiqsa va oʻsha davlatning haqiqiy surati ham bor boʻlsa — takrorlamaymiz
    photo_of = {d["image"]: d["slug"] for d in G().destinations if d.get("image")}
    have = {photo_of.get(s["image"]) for s in slides if core.available(s["image"])}
    slides = [s for s in slides if core.available(s["image"]) or core.ART.get(s["image"]) not in have]
    if not slides:
        imgs = site.get("images") or {}
        for key in ("hero", "story_b", "story_a"):
            if core.available(imgs.get(key)):
                slides = [{"image": imgs[key]}]
                break
    return slides


def home_hero_src():
    slides = hero_slides()
    return slides[0]["image"] if slides else ""


def slides_html(ctx):
    """Hero fon slayderi: birinchi rasm darhol, qolganlari JS bilan navbat kelganda yuklanadi."""
    slides = hero_slides()
    figs, dots = [], []
    for i, s in enumerate(slides):
        cap = ctx.L(s.get("caption"))
        pos = s.get("position", "")
        if i == 0:
            pic = img(ctx, s["image"], "hslide__img", "100vw", eager=True, w=1920, h=1080, crop=False, pos=pos)
        else:
            art = core.art_path(s["image"]).replace(".svg", "-bg.svg")
            default, srcset = (ctx.href(art), "") if art else image_set(ctx, s["image"])
            pos = pos or (core.art_pos(s["image"]) if art else "")
            style = f' style="object-position:{e(pos)}"' if pos else ""
            pic = (f'<img class="hslide__img" data-src="{e(default)}" data-srcset="{e(srcset)}" sizes="100vw" alt="" '
                   f'width="1920" height="1080" decoding="async"{style}>')
        active = " is-active" if i == 0 else ""
        figs.append(f'<figure class="hslide{active}" data-caption="{e(cap)}">{pic}</figure>')
        cur = ' aria-current="true"' if i == 0 else ""
        dots.append(f'<button type="button" class="hdots__dot" data-go="{i}"{cur} aria-label="{e(ctx.t("slide_label", n=i + 1))}{(": " + e(cap)) if cap else ""}"><i></i></button>')
    seconds = G().site.get("hero_slide_seconds", 6)
    first_cap = ctx.L(slides[0].get("caption")) if slides else ""
    controls = ""
    if len(slides) > 1:
        controls = (f'<div class="hdots" data-slides-ui style="--slide-ms:{int(seconds * 1000)}ms">'
                    f'<button type="button" class="hdots__pause" data-pause data-l-pause="{e(ctx.t("slide_pause"))}" data-l-play="{e(ctx.t("slide_play"))}" aria-label="{e(ctx.t("slide_pause"))}">'
                    f'{icon("pause", 2.4, "i-pause")}{icon("play", 2.4, "i-play")}</button>'
                    f'<div class="hdots__list" role="group" aria-label="{e(ctx.t("slides_label"))}">{"".join(dots)}</div>'
                    f'<p class="hdots__cap"{"" if first_cap else " hidden"}>{icon("pin", 2)}<span>{e(first_cap)}</span></p></div>')
    media = (f'<div class="hero__media-in" data-slides data-interval="{int(seconds * 1000)}" style="--slide-ms:{int(seconds * 1000)}ms">'
             f'{"".join(figs)}</div>')
    return media, controls


def popup_dests():
    g = G()
    cfg = g.site.get("welcome_popup") or {}
    by = {d["slug"]: d for d in g.destinations}
    slugs = cfg.get("destinations") or [d["slug"] for d in g.destinations[:6]]
    return [by[s] for s in slugs if s in by]


def route_visual(ctx, d):
    """Rasm boʻlmasa (masalan, onlayn versiyada): nuqtali xaritada Toshkentdan shu davlatgacha yoʻnalish."""
    m = d.get("map")
    if not m:
        return ""
    hub = G().site.get("hub") or {}
    hx, hy = mapgen.xy(hub.get("lon", 69.28), hub.get("lat", 41.26))
    x, y = mapgen.xy(m["lon"], m["lat"])
    dx, dy = x - hx, y - hy
    dist = (dx * dx + dy * dy) ** 0.5 or 1
    nx, ny = -dy / dist, dx / dist
    if ny > 0:
        nx, ny = -nx, -ny
    bend = 0.24 * dist
    cx, cy = (hx + x) / 2 + nx * bend, (hy + y) / 2 + ny * bend
    px, py = 150, 90   # yozuvlar sigʻishi uchun chetdan joy; tepada — vaqt chiziqlari va tugmalar uchun koʻproq
    x0, x1 = min(hx, x, cx) - px, max(hx, x, cx) + px
    y0, y1 = min(hy, y, cy) - py - 70, max(hy, y, cy) + py
    w, h = x1 - x0, y1 - y0
    if w / h < 1.4:
        w2 = h * 1.4
        x0 -= (w2 - w) / 2
        w = w2
    else:
        h2 = w / 1.4
        y0 -= (h2 - h) / 2
        h = h2
    # xarita chetidan chiqib ketmasin (quruqlik nuqtalari kesilgan joy koʻrinmasin)
    x0 = max(0.0, min(x0, mapgen.W - w)) if w < mapgen.W else x0
    y0 = max(0.0, min(y0, mapgen.H - h)) if h < mapgen.H else y0
    lab = lambda px, py, txt, cls: (f'<text class="wroute__lab {cls}" x="{px:.0f}" y="{py - 22:.0f}" text-anchor="middle">{e(txt)}</text>' if txt else "")
    return (f'<svg class="wroute" viewBox="{x0:.0f} {y0:.0f} {w:.0f} {h:.0f}" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">'
            f'<image href="{ctx.href("assets/img/map-dots.svg")}" x="0" y="0" width="{mapgen.W:.0f}" height="{mapgen.H:.0f}" preserveAspectRatio="none"/>'
            f'<path class="wroute__arc" d="M{hx:.1f} {hy:.1f} Q{cx:.1f} {cy:.1f} {x:.1f} {y:.1f}" pathLength="1"/>'
            f'<circle class="wroute__hub" cx="{hx:.1f}" cy="{hy:.1f}" r="8"/>'
            f'<circle class="wroute__halo" cx="{x:.1f}" cy="{y:.1f}" r="22"/><circle class="wroute__dot" cx="{x:.1f}" cy="{y:.1f}" r="9"/>'
            f'{lab(hx, hy, ctx.L(hub.get("name")) or hub.get("iata", ""), "")}{lab(x, y, ctx.L(d["name"]), "wroute__lab--to")}</svg>')


def welcome_popup(ctx):
    """Kirish oynasi — "bort chiptasi": yoʻnalishlar (site.json → welcome_popup.destinations) har 2 soniyada almashadi.
    Har birida: rasm (boʻlmasa — xaritada yoʻnalish), aeroport kodi, sarlavha, shaharlar, mavsum, "Batafsil" havolasi.
    JS boʻlmasa oyna umuman koʻrinmaydi."""
    g = G()
    cfg = g.site.get("welcome_popup") or {}
    dests = popup_dests()
    if not cfg.get("enabled") or not dests:
        return ""
    lang = ctx.lang
    hub = g.site.get("hub") or {}
    images = cfg.get("images") or {}
    seconds = float(cfg.get("slide_seconds", 2))
    ms = int(seconds * 1000)
    media, tos, texts, segs = [], [], [], []
    for i, d in enumerate(dests):
        on = " is-on" if i == 0 else ""
        name = ctx.L(d["name"])
        src = images.get(d["slug"]) or d.get("image", "")
        art = f"assets/img/art/{d['slug']}.svg" if d["slug"] in artgen.SCENES else ""
        if core.available(src):
            default, srcset = image_set(ctx, src)
            pos = d.get("image_position", "")
            style = f' style="object-position:{e(pos)}"' if pos else ""
            # surat ostida illyustratsiya (yoki xarita) turadi: internet boʻlmasa yoki surat ochilmasa — u koʻrinadi
            under = (f'<span class="wslide__under" style="background-image:url(&quot;{e(ctx.href(art))}&quot;);background-position:{artgen.FOCUS.get(d["slug"], "50% 55%")}"></span>' if art
                     else route_visual(ctx, d))
            vis = under + (f'<img class="wslide__img" data-src="{e(default)}" data-srcset="{e(srcset)}" '
                           f'sizes="(max-width: 760px) 100vw, 460px" alt="" width="900" height="1000" decoding="async"{style}>')
        elif art:
            vis = (f'<img class="wslide__img is-art" data-src="{e(ctx.href(art))}" alt="" width="1200" height="800" decoding="async" '
                   f'style="object-position:{artgen.FOCUS.get(d["slug"], "50% 55%")}">')
        else:
            vis = route_visual(ctx, d)
        cap = "" if "<img" not in vis else f'<figcaption class="wslide__cap">{icon("pin", 2)}{e(name)}</figcaption>'
        media.append(f'<figure class="wslide{on}" data-href="{e(ctx.href(dest_path(lang, d["slug"])))}" data-name="{e(name)}">{vis}{cap}</figure>')
        code = d.get("iata", "")
        letters = ("".join(f'<span style="--j:{j}">{e(ch)}</span>' for j, ch in enumerate(code)) if code
                   else f'<span class="wpop__globe">{icon("globe", 1.8)}</span>')
        tos.append(f'<span class="wto{on}"><b class="wto__code">{letters}</b><small>{e(name)}</small></span>')
        places = (ctx.L(d.get("places")) or [])[:3] if isinstance(ctx.L(d.get("places")), list) else []
        fields = []
        if places:
            fields.append(f'<div><dt>{e(ctx.t("popup_cities"))}</dt><dd>{e(", ".join(places))}</dd></div>')
        season = ctx.L(d.get("season_short"))
        if season:
            fields.append(f'<div><dt>{e(ctx.t("season_label"))}</dt><dd>{e(season)}</dd></div>')
        texts.append(f'<div class="wtx{on}"><h2 class="wtx__title">{e(ctx.t("popup_title", to=ctx.L(d.get("to")) or name))}</h2>'
                     f'<p class="wtx__text">{e(ctx.L(d.get("short")))}</p>'
                     f'{'<dl class="wtx__fields">' + "".join(fields) + "</dl>" if fields else ""}</div>')
        cur = ' aria-current="true"' if i == 0 else ""
        segs.append(f'<button type="button" class="wseg" data-go="{i}"{cur} aria-label="{e(name)}"><i></i></button>')
    first = dests[0]
    tg = tg_btn(ctx, "welcome", "btn btn--ghost wpop__tg", "popup_tg")
    delay = int(cfg.get("delay_ms", 1500))
    return f"""<dialog class="wpop" data-welcome data-delay="{delay}" data-interval="{ms}" style="--wp-ms:{ms}ms" aria-label="{e(ctx.t("popup_label"))}">
  <div class="wpop__bg" aria-hidden="true"></div>
  <div class="wpop__card" tabindex="-1" autofocus>
    <div class="wpop__media" data-hold>
      {"".join(media)}
      <div class="wpop__top">
        <div class="wpop__prog" role="group" aria-label="{e(ctx.t("popup_label"))}">{"".join(segs)}</div>
        <button type="button" class="wpop__pause" data-wpause aria-pressed="false" data-l-pause="{e(ctx.t("slide_pause"))}" data-l-play="{e(ctx.t("slide_play"))}" aria-label="{e(ctx.t("slide_pause"))}">{icon("pause", 2.4, "i-pause")}{icon("play", 2.4, "i-play")}</button>
        <button class="wpop__x" type="button" data-close aria-label="{e(ctx.t("popup_close"))}">{icon("x", 2.2)}</button>
      </div>
    </div>
    <div class="wpop__ticket">
      <div class="wpop__route" aria-hidden="true">
        <span class="wfrom"><b>{e(hub.get("iata", ""))}</b><small>{e(ctx.L(hub.get("name")))}</small></span>
        <span class="wpath"><i class="wpath__line"></i><span class="wpath__fly">{PLANE_SVG}</span></span>
        <span class="wtos">{"".join(tos)}</span>
      </div>
      <div class="wtxs">{"".join(texts)}</div>
      <div class="wpop__btns">
        <a class="btn btn--primary wpop__go" href="{e(ctx.href(dest_path(lang, first["slug"])))}" data-go-link><span>{e(ctx.t("dest_more"))}</span><b class="sr-only" data-go-name>{e(ctx.L(first["name"]))}</b>{icon("arrow")}</a>
        {tg}
      </div>
      <button class="wpop__later" type="button" data-close>{e(ctx.t("popup_later"))}</button>
    </div>
  </div>
</dialog>"""


def hero_block(ctx):
    g = G()
    site = g.site
    lang = ctx.lang
    slides_media, slides_ui = slides_html(ctx)
    hub = site.get("hub") or {}
    slogan = ctx.L(g.company.get("slogan")) or ctx.L(site.get("tagline"))
    l1, n = split_chars(ctx.t("hero_title_1"))
    l2, _ = split_chars(ctx.t("hero_title_2"), n)
    rows = []
    for d in g.destinations[:HOME_DESTS]:
        code = (f'<span class="board__code">{e(d["iata"])}</span>' if d.get("iata")
                else f'<span class="board__code board__code--icon">{icon("globe", 1.8)}</span>')
        rows.append(f'<li><a class="board__row" href="{ctx.href(dest_path(lang, d["slug"]))}">{code}'
                    f'<span class="board__name">{e(ctx.L(d["name"]))}</span>'
                    f'<span class="board__season">{e(ctx.L(d.get("season_short")))}</span>{icon("arrow_ne", 2)}</a></li>')
    return f"""<section class="hero" data-scroll="exit" data-pointer aria-labelledby="hero-title">
  <div class="hero__media">{slides_media}</div>
  <svg class="hero__trail" viewBox="0 0 1000 600" preserveAspectRatio="none" aria-hidden="true"><path d="M-20 560 C 220 520, 420 420, 600 300 S 900 120, 1040 60" pathLength="1"/></svg>
  <div class="hero__plane" aria-hidden="true"><div class="hero__plane-in">{HERO_JET_SVG}</div></div>
  <div class="container hero__inner">
    <div class="hero__content">
      <p class="hero__tag anim" style="--d:0">{e(slogan)}</p>
      <h1 id="hero-title" class="hero__title"><span class="sr-only">{e(ctx.t("hero_title_1"))} {e(ctx.t("hero_title_2"))}</span><span class="hero__line hero__line--1" aria-hidden="true">{l1}</span> <span class="hero__line hero__line--2" aria-hidden="true">{l2}</span></h1>
      <p class="hero__text anim" style="--d:3">{e(ctx.t("hero_text"))}</p>
      <div class="hero__btns anim" style="--d:4">
        <a class="btn btn--primary btn--lg" href="{ctx.href(page_path(lang, "tours"))}">{e(ctx.t("hero_btn_tours"))}{icon("arrow")}</a>
        <a class="btn btn--glass btn--lg" href="{ctx.href(page_path(lang, "contacts"))}">{e(ctx.t("hero_btn_contact"))}</a>
      </div>
      {slides_ui}
    </div>
    <div class="hero__side anim" style="--d:5">
      <nav class="board" data-tilt aria-label="{e(ctx.t("board_label"))}">
        <p class="board__head"><span>{e(ctx.t("board_title"))} <b>{e(hub.get("iata", ""))}</b></span><span>{e(ctx.t("season_label"))}</span></p>
        <ul class="board__list">{"".join(rows)}</ul>
        <span class="glare" aria-hidden="true"></span>
      </nav>
    </div>
  </div>
  <a class="hero__scroll" href="#dest-title"><span class="hero__scroll-line" aria-hidden="true"></span>{e(ctx.t("scroll_hint"))}</a>
</section>"""


def marquee_block(ctx):
    """Scroll bilan siljiydigan katta matn (dekorativ; slogan sahifada boshqa joyda ham bor)."""
    g = G()
    slogan = ctx.L(g.company.get("slogan"))
    if not slogan:
        return ""
    plane = f'<span class="mq__sep">{PLANE_SVG}</span>'
    row_a = (f"<span>{e(slogan)}</span>{plane}") * 3
    names = "".join(f"<span>{e(ctx.L(d['name']))}</span><span class=\"mq__dot\">✦</span>" for d in g.destinations) * 2
    return f"""<section class="mq" data-scroll="through" aria-hidden="true">
  <p class="mq__row mq__row--a">{row_a}</p>
  <p class="mq__row mq__row--b">{names}</p>
</section>"""


def story_block(ctx):
    """Apple-uslubidagi 'yopishqoq' 3D hikoya: slogan, kompaniya haqida, rasmlar va bilet."""
    g = G()
    co = g.company
    about = ctx.L(co.get("about"))
    slogan = ctx.L(co.get("slogan"))
    imgs = g.site.get("images") or {}
    a, b = imgs.get("story_a"), imgs.get("story_b")
    if not (about and slogan and a and b):
        return ""
    words = about.split()
    n = len(words)
    about_html = " ".join(f'<span class="sw" style="--i:{i}">{e(w)}</span>' for i, w in enumerate(words))
    first = g.destinations[0] if g.destinations else None
    hub = g.site.get("hub") or {}
    to_code = (first or {}).get("iata", "")
    to_name = ctx.L((first or {}).get("name"))
    return f"""<section class="story3d" data-scroll="pin" aria-labelledby="story-title">
  <div class="story3d__sticky">
    <div class="container story3d__grid">
      <div class="story3d__text">
        <p class="story3d__brand">{e(co.get("name") or g.site.get("name", ""))}</p>
        <h2 id="story-title" class="story3d__title">{split_words(slogan)}</h2>
        <p class="story3d__about" style="--n:{n}">{about_html}</p>
        <a class="link-more" href="{ctx.href(page_path(ctx.lang, "about"))}">{e(ctx.t("story_more"))}{icon("arrow")}</a>
      </div>
      <div class="story3d__stage" aria-hidden="true">
        <figure class="s3 s3--a">{img(ctx, a, "", "(max-width: 900px) 70vw, 420px", alt="", w=800, h=1100)}</figure>
        <figure class="s3 s3--b">{img(ctx, b, "", "(max-width: 900px) 70vw, 460px", alt="", w=900, h=560)}</figure>
        <div class="s3 s3--ticket">
          <div class="tk tk--front">
            <span class="tk__row"><b>{e(hub.get("iata", ""))}</b><i>{PLANE_SVG}</i><b>{e(to_code)}</b></span>
            <span class="tk__cities"><span>{e(ctx.L(hub.get("name")))}</span><span>{e(to_name)}</span></span>
          </div>
          <div class="tk tk--back"><span class="tk__brand"><i>{PLANE_SVG}</i>{e(co.get("name") or g.site.get("name", ""))}</span></div>
        </div>
      </div>
    </div>
  </div>
</section>"""


def home(lang):
    ctx = Ctx(lang, page_path(lang, "home"), "home")
    g = G()
    site = g.site
    hero_src = home_hero_src()
    default, srcset = image_set(ctx, hero_src)
    preload = (f'<link rel="preload" as="image" href="{e(default)}" imagesrcset="{e(srcset)}" imagesizes="100vw" fetchpriority="high">'
               if srcset else "")
    blocks = [hero_block(ctx), marquee_block(ctx)]

    blocks.append(f"""<section class="section" aria-labelledby="dest-title"><div class="container">
  {section_head("dest-title", ctx.t("dest_title"), ctx.t("dest_text"), more_link(ctx.href(page_path(lang, "destinations")), ctx.t("dest_all")))}
  <div class="reveal reveal--stagger">{dest_grid(ctx, g.destinations[:HOME_DESTS], "bento")}</div>
</div></section>""")

    blocks.append(story_block(ctx))

    tours = tours_for_lang(lang, featured_tours())
    if tours:
        tours_html = f"""{section_head("tours-title", ctx.t("tours_title"), ctx.t("tours_text"), more_link(ctx.href(page_path(lang, "tours")), ctx.t("tours_all")))}
  <div class="reveal reveal--stagger">{tours_list(ctx, tours)}</div>"""
    else:
        tours_html = f"""{section_head("tours-title", ctx.t("tours_title"), ctx.t("tours_text"))}
  {tours_empty(ctx, "home_tours", "h3")}"""
    blocks.append(f'<section class="section section--soft" aria-labelledby="tours-title"><div class="container">{tours_html}{package_block(ctx, "home-pkg")}</div></section>')

    blocks.append(f"""<section class="section section--night" aria-labelledby="map-title"><div class="container mapsec">
  <div class="mapsec__text reveal">
    <h2 id="map-title" class="section-title">{split_words(ctx.t("map_title"))}</h2>
    <p>{e(ctx.t("map_text"))}</p>
    {tg_btn(ctx, "map", "btn btn--primary", "map_btn")}
  </div>
  <div class="mapsec__map reveal" data-scroll="enter">{route_map(ctx, g.destinations)}</div>
</div></section>""")

    blocks.append(f"""<section class="section" aria-labelledby="services-title"><div class="container">
  {section_head("services-title", ctx.t("services_title"), ctx.t("services_text"), more_link(ctx.href(page_path(lang, "services")), ctx.t("services_all")))}
  {services_row(ctx, g.services)}
</div></section>""")

    process = g.company.get("process") or []
    if process:
        blocks.append(f"""<section class="section section--soft" aria-labelledby="how-title"><div class="container">
  {section_head("how-title", ctx.t("how_title"), ctx.t("how_text"))}
  {steps(ctx, process)}
</div></section>""")

    if g.reviews:
        blocks.append(f"""<section class="section" aria-labelledby="reviews-title"><div class="container">
  {section_head("reviews-title", ctx.t("reviews_title"))}
  {reviews_list(ctx, g.reviews)}
</div></section>""")

    ld = [seo.org_ld(ctx), seo.website_ld(ctx)]
    if g.faq:
        blocks.append(f"""<section class="section" id="faq" aria-labelledby="faq-title"><div class="container faq-wrap">
  <div class="faq-aside reveal"><h2 id="faq-title" class="section-title">{split_words(ctx.t("faq_title"))}</h2><p>{e(ctx.t("faq_more"))}</p>{tg_btn(ctx, "faq", "btn btn--navy")}</div>
  <div class="reveal">{faq_list(ctx, g.faq)}</div>
</div></section>""")
        ld.append(seo.faq_ld(ctx, g.faq))

    blocks.append(contact_band(ctx, "home_band"))
    html = page(ctx, ctx.t("meta_title_home"), ctx.t("meta_desc_home"), "\n".join(b for b in blocks if b), alts_for("home"),
                ld=ld, overlay=True, og_img=og_image(site.get("brand", {}).get("og_image")) if g.url else "",
                preload=preload, extra=welcome_popup(ctx))
    return ctx, html


# ================================================================ TUR PAKETLARI (katalog)
def tours_page(lang):
    ctx = Ctx(lang, page_path(lang, "tours"), "tours")
    tours = tours_for_lang(lang)
    title = ctx.t("nav_tours")
    blocks = [page_head(ctx, title, ctx.t("tours_text"), [(title, None)])]
    pkg = package_block(ctx, "tours-pkg", "h2")
    if pkg:
        blocks.append(f'<section class="section section--pkg"><div class="container">{pkg}</div></section>')
    if tours:
        countries = []
        for tr in tours:
            if tr["destination"] not in countries:
                countries.append(tr["destination"])
        chips = [f'<button type="button" class="chip" data-country="all" aria-pressed="true">{e(ctx.t("tours_filter_all"))} <span class="chip__n">{len(tours)}</span></button>']
        for slug in countries:
            n = sum(1 for tr in tours if tr["destination"] == slug)
            chips.append(f'<button type="button" class="chip" data-country="{e(slug)}" aria-pressed="false">'
                         f'{e(ctx.L(G().dest_by_slug[slug]["name"]))} <span class="chip__n">{n}</span></button>')
        has_price = sum(1 for tr in tours if tr.get("price") is not None) >= 2
        opts = [("default", "sort_default")]
        if has_price:
            opts += [("price-asc", "sort_price_asc"), ("price-desc", "sort_price_desc")]
        opts += [("nights-asc", "sort_nights_asc"), ("nights-desc", "sort_nights_desc")]
        options = "".join(f'<option value="{v}">{e(ctx.t(k))}</option>' for v, k in opts)
        blocks.append(f"""<section class="section section--tight" aria-label="{e(title)}"><div class="container" data-catalog>
  <div class="catalog-bar js-only">
    <div class="chips" role="group" aria-label="{e(ctx.t("tours_filter_country"))}">{"".join(chips)}</div>
    <label class="sort"><span>{e(ctx.t("tours_sort"))}</span><select data-sort>{options}</select></label>
  </div>
  <p class="catalog-count" data-count aria-live="polite" data-tpl="{e(ctx.t("tours_count"))}">{e(ctx.t("tours_count", n=len(tours)))}</p>
  {tours_list(ctx, tours, "h2")}
  <div class="catalog-empty" data-empty hidden><p>{e(ctx.t("tours_none_filtered"))}</p><button type="button" class="btn btn--ghost btn--sm" data-reset>{e(ctx.t("tours_reset"))}</button></div>
</div></section>""")
    else:
        blocks.append(f"""<section class="section section--tight"><div class="container">
  {tours_empty(ctx, "tours_empty", "h2")}
  <div class="section-head subhead-row"><h2 class="subhead">{e(ctx.t("dest_title"))}</h2>{more_link(ctx.href(page_path(lang, "destinations")), ctx.t("dest_all"))}</div>
  {dest_grid(ctx, G().destinations[:6], "row")}
</div></section>""")
    blocks.append(contact_band(ctx, "tours_band"))
    ld = [crumbs_ld(ctx, [(title, None)])]
    return ctx, page(ctx, ctx.t("meta_title_tours"), ctx.t("meta_desc_tours"), "\n".join(blocks), alts_for("tours"), ld=ld)


# ================================================================ TUR (batafsil)
def tour_page(lang, tr):
    g = G()
    ctx = Ctx(lang, tour_path(lang, tr["slug"]), "tours")
    d = g.dest_by_slug[tr["destination"]]
    hotel = g.hotels.get(tr.get("hotel") or "", {})
    title = ctx.L(tr["title"])
    alts = {lg: tour_path(lg, tr["slug"]) for lg in tr["_langs"]}
    crumb_items = [(ctx.t("nav_tours"), page_path(lang, "tours")), (title, None)]

    # galereya: asosiy rasm + qoʻshimcha + mehmonxona rasmlari
    pics = [tr["image"]] + list(tr.get("gallery", [])) + list(hotel.get("images", []))
    seen, uniq = set(), []
    for p in pics:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    pics = uniq
    # surat yoʻq joyda bitta illyustratsiya yetarli (bir xil rasm takrorlanmasin)
    pics = [p for p in pics if core.available(p)] or pics[:1]
    alt_base = f"{title} — {ctx.L(d['name'])}"
    tiles = []
    for i, p in enumerate(pics[:5]):
        big = i == 0
        w, h = (1200, 800) if big else (600, 400)
        hidden_more = ""
        if i == 4 and len(pics) > 5:
            hidden_more = f'<span class="mosaic__more">+{len(pics) - 5}</span>'
        tile_cls = "mosaic__tile" + (" mosaic__tile--main" if big else "")
        picture = img(ctx, p, "", "(max-width: 900px) 100vw, " + ("760px" if big else "380px"), alt=alt_base if big else "", eager=big, w=w, h=h)
        full = core.full_image(ctx, p)
        if full:
            tiles.append(f'<a class="{tile_cls}" href="{e(full)}" data-lightbox="tour" data-caption="{e(alt_base)}">{picture}'
                         f'<span class="sr-only">{e(ctx.t("lb_open", name=alt_base))}</span>{hidden_more}</a>')
        else:   # rasm mavjud emas (onlayn rejimda tashqi rasm) — bezakli oʻrinbosar, lightbox'siz
            tiles.append(f'<span class="{tile_cls}">{picture}{hidden_more}</span>')
    extra_links = "".join(f'<a href="{e(core.full_image(ctx, p))}" data-lightbox="tour" data-caption="{e(alt_base)}" hidden></a>'
                          for p in pics[5:] if core.available(p))
    n_cls = f"mosaic--{min(len(pics), 5)}"
    mosaic = f'<div class="mosaic {n_cls}" {lightbox_strings(ctx)}>{"".join(tiles)}{extra_links}</div>'

    facts = [f'<li>{icon("moon")}<span><b>{e(ctx.t("tour_duration"))}</b>{e(nights_text(lang, tr["nights"], tr.get("days")))}</span></li>']
    if ctx.L(tr.get("city")):
        facts.append(f'<li>{icon("pin")}<span><b>{e(ctx.t("tour_city"))}</b>{e(ctx.L(tr["city"]))}, {e(ctx.L(d["name"]))}</span></li>')
    if tr.get("meal"):
        facts.append(f'<li>{icon("utensils")}<span><b>{e(ctx.t("tour_meal"))}</b>{e(ctx.t("meal_" + tr["meal"]))}</span></li>')
    if hotel:
        facts.append(f'<li>{icon("bed")}<span><b>{e(ctx.t("tour_hotel"))}</b>{e(hotel["name"])} {stars(ctx, hotel.get("stars"))}</span></li>')

    sections = []
    overview = paragraphs(ctx.L(tr.get("summary")), "lead") + paragraphs(ctx.L(tr.get("description")))
    if overview:
        sections.append(f'<section class="tsec" aria-labelledby="s-over"><h2 id="s-over">{e(ctx.t("tour_overview"))}</h2>{overview}</section>')
    if hotel:
        hrows = []
        if ctx.L(tr.get("room")):
            hrows.append(f'<div><dt>{e(ctx.t("tour_room"))}</dt><dd>{e(ctx.L(tr["room"]))}</dd></div>')
        if tr.get("meal"):
            hrows.append(f'<div><dt>{e(ctx.t("tour_meal"))}</dt><dd>{e(ctx.t("meal_" + tr["meal"]))}</dd></div>')
        if ctx.L(hotel.get("city")):
            hrows.append(f'<div><dt>{e(ctx.t("tour_city"))}</dt><dd>{e(ctx.L(hotel["city"]))}</dd></div>')
        feats = ctx.L(hotel.get("features")) or []
        feats_html = ('<ul class="ticks">' + "".join(f"<li>{icon('check', 2.4)}{e(x)}</li>" for x in feats) + "</ul>") if feats else ""
        site_link = ""
        if hotel.get("website"):
            site_link = f'<p><a class="link-more" href="{e(hotel["website"])}" target="_blank" rel="noopener noreferrer">{icon("link")}{e(hotel["name"])}<span class="sr-only"> {e(ctx.t("new_tab"))}</span></a></p>'
        sections.append(f"""<section class="tsec" aria-labelledby="s-hotel"><h2 id="s-hotel">{e(ctx.t("tour_hotel"))}</h2>
  <div class="hotel"><p class="hotel__name">{e(hotel["name"])} {stars(ctx, hotel.get("stars"))}</p>
  {paragraphs(ctx.L(hotel.get("description")))}
  {f'<dl class="hotel__dl">{"".join(hrows)}</dl>' if hrows else ""}{feats_html}{site_link}</div></section>""")
    itin = [x for x in (tr.get("itinerary") or []) if ctx.L(x.get("title"))]
    if itin:
        lis = "".join(f'<li><h3>{e(ctx.L(x["title"]))}</h3>{paragraphs(ctx.L(x.get("text")))}</li>' for x in itin)
        sections.append(f'<section class="tsec" aria-labelledby="s-itin"><h2 id="s-itin">{e(ctx.t("tour_itinerary"))}</h2><ol class="itin">{lis}</ol></section>')
    inc = ctx.L(tr.get("includes")) or []
    exc = ctx.L(tr.get("excludes")) or []
    if inc or exc:
        cols = ""
        if inc:
            cols += f'<div class="incl incl--yes"><h3>{e(ctx.t("tour_includes"))}</h3><ul>' + "".join(f"<li>{icon('check', 2.4)}{e(x)}</li>" for x in inc) + "</ul></div>"
        if exc:
            cols += f'<div class="incl incl--no"><h3>{e(ctx.t("tour_excludes"))}</h3><ul>' + "".join(f"<li>{icon('x', 2.4)}{e(x)}</li>" for x in exc) + "</ul></div>"
        sections.append(f'<section class="tsec" aria-label="{e(ctx.t("tour_includes"))}"><div class="incls">{cols}</div></section>')
    exc_list = ctx.L(tr.get("excursions")) or []
    if exc_list:
        sections.append(f'<section class="tsec" aria-labelledby="s-exc"><h2 id="s-exc">{e(ctx.t("tour_excursions"))}</h2><ul class="conds">'
                        + "".join(f"<li>{icon('camera', 2)}{e(x)}</li>" for x in exc_list) + "</ul></section>")
    pay = ctx.L(tr.get("payment_terms")) or []
    if pay:
        sections.append(f'<section class="tsec" aria-labelledby="s-pay"><h2 id="s-pay">{e(ctx.t("tour_payment"))}</h2><ul class="conds">'
                        + "".join(f"<li>{icon('ticket', 2)}{e(x)}</li>" for x in pay) + "</ul></section>")
    cond = ctx.L(tr.get("conditions")) or []
    if cond:
        sections.append(f'<section class="tsec" aria-labelledby="s-cond"><h2 id="s-cond">{e(ctx.t("tour_conditions"))}</h2><ul class="conds">'
                        + "".join(f"<li>{icon('info', 2)}{e(x)}</li>" for x in cond) + "</ul></section>")
    deps = tr.get("_departures") or []
    dep_note = ctx.L(tr.get("departure_note"))
    if deps or dep_note:
        dl = "".join(f'<li>{icon("calendar")}<time datetime="{x}">{e(fmt_date(lang, x))}</time></li>' for x in deps)
        sections.append(f'<section class="tsec" aria-labelledby="s-dep"><h2 id="s-dep">{e(ctx.t("tour_departures"))}</h2>'
                        f'{f"<ul class=deps>{dl}</ul>" if dl else ""}{paragraphs(dep_note)}</section>')

    upd = fmt_date(lang, tr.get("price_updated")) if tr.get("price") is not None else ""
    note = ctx.L(tr.get("price_note"))
    demo = f'<p class="pricebox__demo">{icon("info")}{e(ctx.t("demo_badge"))}</p>' if tr.get("_demo") else ""
    wa_text = f"{title} — {page_path(lang, 'tours')}{tr['slug']}"
    aside = f"""<aside class="pricebox" aria-labelledby="price-title">
  {demo}<h2 id="price-title" class="pricebox__label">{e(ctx.t("tour_price_title"))}</h2>
  {price_html(ctx, tr, "bprice")}
  {f'<p class="pricebox__upd">{icon("refresh")}{e(ctx.t("price_updated", date=upd))}</p>' if upd else ""}
  {f'<p class="pricebox__note">{e(note)}</p>' if note else ""}
  <div class="pricebox__btns">{tg_btn(ctx, "tour_aside", "btn btn--primary btn--block")}{call_btn(ctx, "tour_aside", "btn btn--ghost btn--block")}{wa_btn(ctx, "tour_aside", "btn btn--ghost btn--block", wa_text) if wa_url() else ""}</div>
  <p class="pricebox__hint">{e(ctx.t("tour_price_hint") if tr.get("price") is not None else (ctx.L(g.company.get("price_factors")) or ctx.t("price_request_hint")))}</p>
</aside>"""

    similar = [x for x in tours_for_lang(lang) if x["slug"] != tr["slug"] and x["destination"] == tr["destination"]]
    if not similar:
        similar = [x for x in tours_for_lang(lang) if x["slug"] != tr["slug"]]
    similar_html = ""
    if similar:
        head_t = ctx.t("tour_similar") if similar[0]["destination"] == tr["destination"] else ctx.t("tours_all")
        similar_html = f"""<section class="section section--soft" aria-labelledby="sim-title"><div class="container">
  {section_head("sim-title", head_t, "", more_link(ctx.href(page_path(lang, "tours")), ctx.t("tours_all")))}
  {tours_list(ctx, similar[:3])}
</div></section>"""

    dest_link = f'<a class="tag" href="{ctx.href(dest_path(lang, d["slug"]))}">{icon("pin")}{e(ctx.L(d["name"]))}</a>'
    main = f"""<div class="container tour-top">
  {crumbs(ctx, crumb_items)}
  <div class="tour-head">{dest_link}<h1 class="tour-head__title">{e(title)}</h1></div>
  {mosaic}
  <ul class="tour-facts">{"".join(facts)}</ul>
</div>
<div class="container tour-layout">
  {aside}
  <div class="tour-main">{"".join(sections)}
    <section class="tsec tsec--ask" aria-labelledby="s-ask"><h2 id="s-ask">{e(ctx.t("tour_ask_title"))}</h2><p>{e(ctx.t("tour_ask_text"))}</p>
      <p><a class="link-more" href="{ctx.href(dest_path(lang, d["slug"]))}">{e(ctx.t("tour_about_dest", name=ctx.L(d["name"])))}{icon("arrow")}</a></p></section>
  </div>
</div>
{similar_html}"""
    ld = [crumbs_ld(ctx, crumb_items), seo.tour_ld(ctx, tr)]
    desc = (ctx.L(tr.get("summary")) or ctx.L(tr.get("description")) or title)[:160]
    html = page(ctx, ctx.t("meta_title_tour", title=title), desc, main, alts, ld=ld, og_img=og_image(tr["image"]),
                noindex=bool(tr.get("_demo")))
    return ctx, html


# ================================================================ YOʻNALISHLAR
def destinations_page(lang):
    ctx = Ctx(lang, page_path(lang, "destinations"), "destinations")
    title = ctx.t("nav_destinations")
    dests = G().destinations
    used = []
    for d in dests:
        for tg in d.get("tags", []):
            if tg not in used:
                used.append(tg)
    order = [x for x in ["sea", "city", "family", "adventure"] if x in used]
    chips = [f'<button type="button" class="chip" data-filter="all" aria-pressed="true">{e(ctx.t("filter_all"))}</button>']
    chips += [f'<button type="button" class="chip" data-filter="{x}" aria-pressed="false">{e(ctx.t("filter_" + x))}</button>' for x in order]
    blocks = [page_head(ctx, title, ctx.t("dest_page_lead"), [(title, None)])]
    blocks.append(f"""<section class="section section--tight" aria-label="{e(title)}"><div class="container" data-dest-filter>
  <div class="chips js-only" role="group" aria-label="{e(ctx.t("filter_label"))}">{"".join(chips)}</div>
  <p class="sr-only" data-filter-status aria-live="polite" data-tpl="{e(ctx.t("filter_status"))}"></p>
  <div class="reveal reveal--stagger">{dest_grid(ctx, dests, "grid")}</div>
  <div class="dest-missing"><span>{e(ctx.t("dest_missing"))}</span>{tg_btn(ctx, "dest_missing", "btn btn--ghost btn--sm", "dest_missing_btn")}</div>
</div></section>""")
    blocks.append(f"""<section class="section section--night" aria-labelledby="map-title"><div class="container mapsec">
  <div class="mapsec__text reveal"><h2 id="map-title" class="section-title">{split_words(ctx.t("map_title"))}</h2><p>{e(ctx.t("map_text"))}</p>{tg_btn(ctx, "map", "btn btn--primary", "map_btn")}</div>
  <div class="mapsec__map reveal" data-scroll="enter">{route_map(ctx, dests)}</div>
</div></section>""")
    blocks.append(contact_band(ctx, "dest_band"))
    ld = [crumbs_ld(ctx, [(title, None)])]
    return ctx, page(ctx, ctx.t("meta_title_destinations"), ctx.t("meta_desc_destinations"), "\n".join(blocks),
                     alts_for("destinations"), ld=ld)


def destination_page(lang, d, idx):
    g = G()
    ctx = Ctx(lang, dest_path(lang, d["slug"]), "destinations")
    name = ctx.L(d["name"])
    crumb_items = [(ctx.t("nav_destinations"), page_path(lang, "destinations")), (name, None)]
    places = "".join(f'<li>{icon("pin")}{e(p)}</li>' for p in (ctx.L(d.get("places")) or []))
    sections = [f'<section class="reveal"><p class="lead">{e(ctx.L(d.get("about")))}</p></section>']
    # Yoʻnalish boʻyicha qoʻllanma (ixtiyoriy): [{"title": {...}, "text": {...}}] — faqat shu tilda matn boʻlsa
    for gi, sec in enumerate(d.get("guide") or []):
        gt, gx = ctx.L(sec.get("title")), ctx.L(sec.get("text"))
        if gt and gx:
            sections.append(f'<section class="reveal" aria-labelledby="guide-{gi}"><h2 id="guide-{gi}">{e(gt)}</h2>{paragraphs(gx)}</section>')
    if places:
        sections.append(f'<section class="reveal" aria-labelledby="places-title"><h2 id="places-title">{e(ctx.t("dest_places"))}</h2><ul class="places">{places}</ul></section>')
    if ctx.L(d.get("season")):
        short = ctx.L(d.get("season_short"))
        sections.append(f'<section class="reveal" aria-labelledby="season-title"><h2 id="season-title">{e(ctx.t("dest_season"))}</h2>'
                        f'<div class="season">{icon("sun")}<div>{f"<b>{e(short)}</b>" if short else ""}<p>{e(ctx.L(d["season"]))}</p></div></div></section>')
    dtours = tours_for_lang(lang, [t for t in g.tours if t["destination"] == d["slug"]])
    if dtours:
        sections.append(f'<section aria-labelledby="dtours-title"><h2 id="dtours-title">{e(ctx.t("dest_tours"))}</h2>{tours_list(ctx, dtours)}</section>')
    else:
        sections.append(f'<section class="reveal" aria-labelledby="dtours-title"><h2 id="dtours-title">{e(ctx.t("dest_tours"))}</h2>'
                        f'<p class="note">{icon("ticket", 1.8)}<span>{e(ctx.t("dest_tours_empty"))}</span></p></section>')
    photos = [it for it in g.gallery if it.get("destination") == d["slug"]] + [{"image": p, "destination": d["slug"]} for p in d.get("gallery", [])]
    items = gallery_items(ctx, photos, "dest", pattern=False)
    if len(items) >= 2:
        sections.append(f'<section aria-labelledby="dphotos-title"><h2 id="dphotos-title">{e(ctx.t("dest_photos"))}</h2>'
                        f'<ul class="gal gal--compact" {lightbox_strings(ctx)}>{"".join(items)}</ul></section>')
    help_items = "".join(f'<li>{icon(s["icon"], 1.8)}<span><b>{e(ctx.L(s["title"]))}</b><span>{e(ctx.L(s["text"]))}</span></span></li>'
                         for s in g.services)
    sections.append(f'<section class="reveal" aria-labelledby="help-title"><h2 id="help-title">{e(ctx.t("dest_help"))}</h2><ul class="help-list">{help_items}</ul></section>')
    # Ichki havolalar: avval qoʻlda tanlangan mos yoʻnalishlar (destinations.json → related), keyin qolganlari
    related = [g.dest_by_slug[s] for s in (d.get("related") or []) if s in g.dest_by_slug and s != d["slug"]]
    others = (related + [x for x in g.destinations if x["slug"] != d["slug"] and x not in related])[:3]
    other_cards = "".join(f"<li>{dest_card(ctx, x, i + idx + 1, sizes='(max-width: 600px) 100vw, 400px', w=800, h=560)}</li>" for i, x in enumerate(others))
    to = ctx.L(d.get("to")) or name
    cta_title = ctx.t("dest_cta_title", to=to)
    cta_title = cta_title[0].upper() + cta_title[1:]
    hub = (g.site.get("hub") or {}).get("iata", "")
    main = f"""<div class="container dest-top">
  {crumbs(ctx, crumb_items)}
  <div class="dest-hero" data-scroll="exit" style="--fb:#2C4A72">
    {img(ctx, d["image"], "dest-hero__img", "(max-width: 1240px) 100vw, 1200px", alt=ctx.L(d["short"]), eager=True, w=1600, h=800, pos=d.get("image_position", ""))}
    <div class="dest-hero__body">
      {f'<p class="dest-hero__code" aria-hidden="true">{e(hub)} → {e(d["iata"])}</p>' if d.get("iata") else ""}
      <h1>{e(name)}</h1><p>{e(ctx.L(d["short"]))}</p>
    </div>
  </div>
  <div class="dest-layout">
    <div class="dest-main">{"".join(sections)}</div>
    <aside class="aside-cta" aria-labelledby="cta-title">
      <h2 id="cta-title">{e(cta_title)}</h2>
      <p>{e(ctx.t("dest_cta_text"))}</p>
      {tg_btn(ctx, "dest_aside", "btn btn--primary btn--block")}
      {call_btn(ctx, "dest_aside", "btn btn--light btn--block")}
    </aside>
  </div>
  <section class="other" aria-labelledby="other-title">
    {section_head("other-title", ctx.t("dest_other"), "", more_link(ctx.href(page_path(lang, "destinations")), ctx.t("dest_back")))}
    <ul class="dgrid dgrid--row" role="list">{other_cards}</ul>
  </section>
</div>"""
    seo_meta = d.get("seo") or {}
    title = ctx.L(seo_meta.get("title")) or ctx.t("meta_title_dest", to=to)
    title = title[0].upper() + title[1:]
    desc = ctx.L(seo_meta.get("description")) or ctx.L(d.get("about"))
    if len(desc) > 160:
        desc = desc[:157].rsplit(" ", 1)[0] + "…"
    ld = [crumbs_ld(ctx, crumb_items), seo.destination_ld(ctx, d)]
    alts = {lg: dest_path(lg, d["slug"]) for lg in g.langs}
    return ctx, page(ctx, title, desc, main, alts, ld=ld, og_img=og_image(d["image"]))


# ================================================================ XIZMATLAR
def services_page(lang):
    ctx = Ctx(lang, page_path(lang, "services"), "services")
    title = ctx.t("nav_services")
    cards = "".join(f"""<li class="scard reveal">
  <span class="scard__icon">{icon(s["icon"], 1.7)}</span>
  <h2 class="scard__title">{e(ctx.L(s["title"]))}</h2>
  <p>{e(ctx.L(s["text"]))}</p>
  {paragraphs(ctx.L(s.get("details")))}
  {tg_btn(ctx, "service", "btn btn--ghost btn--sm", "service_ask")}
</li>""" for s in G().services)
    blocks = [page_head(ctx, title, ctx.t("services_page_lead"), [(title, None)]),
              f'<section class="section section--tight" aria-label="{e(title)}"><div class="container"><ul class="scards" role="list">{cards}</ul></div></section>']
    process = G().company.get("process") or []
    if process:
        blocks.append(f"""<section class="section section--soft" aria-labelledby="how-title"><div class="container">
  {section_head("how-title", ctx.t("how_title"), ctx.t("how_text"))}{steps(ctx, process)}</div></section>""")
    blocks.append(contact_band(ctx, "services_band"))
    ld = [crumbs_ld(ctx, [(title, None)])]
    return ctx, page(ctx, ctx.t("meta_title_services"), ctx.t("meta_desc_services"), "\n".join(blocks), alts_for("services"), ld=ld)


# ================================================================ BIZ HAQIMIZDA
def about_page(lang):
    g = G()
    ctx = Ctx(lang, page_path(lang, "about"), "about")
    co = g.company
    title = ctx.t("about_title")
    intro = ctx.L(co.get("about")) or ctx.t("about_intro")
    blocks = [page_head(ctx, title, ctx.L(co.get("slogan")), [(title, None)])]

    facts = []
    if co.get("founded_year"):
        facts.append((ctx.t("about_founded"), str(co["founded_year"])))
    if co.get("legal_name"):
        facts.append((ctx.t("about_legal"), co["legal_name"]))
    lic = co.get("license") or {}
    if lic.get("number"):
        facts.append((ctx.t("about_license_label"), "№ " + lic["number"]))
        if ctx.L(lic.get("issued_by")):
            facts.append((ctx.t("about_license_by"), ctx.L(lic["issued_by"])))
        if lic.get("date"):
            facts.append((ctx.t("about_license_date"), fmt_date(lang, lic["date"]) or lic["date"]))
    if (co.get("registration") or {}).get("inn"):
        facts.append((ctx.t("about_inn"), co["registration"]["inn"]))
    facts_html = ""
    if facts:
        facts_html = (f'<div class="facts"><h2 class="facts__title">{e(ctx.t("about_facts"))}</h2><dl>'
                      + "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts) + "</dl></div>")
    else:
        facts_html = missing(ctx, f'{ctx.t("about_founded")}, {ctx.t("about_legal")}, {ctx.t("about_license_label")}',
                             "company.json → founded_year, legal_name, license")
    office = co.get("office_photos") or []
    office_img = ""
    if office:
        first = office[0] if isinstance(office[0], str) else office[0].get("image")
        office_img = img(ctx, first, "about-intro__img", "(max-width: 900px) 100vw, 560px", alt=ctx.t("about_office"), w=1200, h=900)
    blocks.append(f"""<section class="section section--tight"><div class="container about-intro">
  <div class="about-intro__text reveal">{paragraphs(intro, "lead")}{facts_html}</div>
  {f'<div class="about-intro__media reveal">{office_img}</div>' if office_img else ""}
</div></section>""")

    story = []
    for key, label in (("history", "about_history"), ("mission", "about_mission")):
        txt = ctx.L(co.get(key))
        if txt:
            story.append(f'<div class="story__item reveal"><h2>{e(ctx.t(label))}</h2>{paragraphs(txt)}</div>')
        else:
            story.append(missing(ctx, ctx.t(label), f"company.json → {key}"))
    if any(story):
        blocks.append(f'<section class="section section--tight"><div class="container story">{"".join(story)}</div></section>')

    stats = co.get("stats") or []
    if stats:
        items = "".join(f'<div class="stat"><b>{e(s["value"])}</b><span>{e(ctx.L(s["label"]))}</span></div>' for s in stats)
        blocks.append(f'<section class="section section--tight" aria-label="{e(ctx.t("about_stats"))}"><div class="container"><div class="stats reveal">{items}</div></div></section>')

    blocks.append(f"""<section class="section section--soft" aria-labelledby="what-title"><div class="container">
  {section_head("what-title", ctx.t("about_what"), ctx.t("services_text"), more_link(ctx.href(page_path(lang, "services")), ctx.t("services_all")))}
  {services_row(ctx, g.services)}
  {package_block(ctx, "about-pkg")}
</div></section>""")

    adv = co.get("advantages") or []
    if adv:
        items = "".join(f'<li class="adv"><span class="svc__icon">{icon(a.get("icon", "check"), 1.8)}</span><h3>{e(ctx.L(a["title"]))}</h3><p>{e(ctx.L(a.get("text")))}</p></li>' for a in adv)
        blocks.append(f'<section class="section" aria-labelledby="adv-title"><div class="container">{section_head("adv-title", ctx.t("about_advantages"))}<ul class="advs reveal" role="list">{items}</ul></div></section>')
    else:
        m = missing(ctx, ctx.t("about_advantages"), "company.json → advantages")
        if m:
            blocks.append(f'<section class="section section--tight"><div class="container">{m}</div></section>')

    process = co.get("process") or []
    if process:
        blocks.append(f'<section class="section" aria-labelledby="how-title"><div class="container">{section_head("how-title", ctx.t("how_title"), ctx.t("how_text"))}{steps(ctx, process)}</div></section>')

    team = co.get("team") or []
    if team:
        items = "".join(
            f'<li class="member">{img(ctx, m["photo"], "member__photo", "200px", alt=m["name"], w=400, h=480) if m.get("photo") else ""}'
            f'<b>{e(m["name"])}</b><span>{e(ctx.L(m.get("role")))}</span></li>' for m in team)
        blocks.append(f'<section class="section section--soft" aria-labelledby="team-title"><div class="container">{section_head("team-title", ctx.t("about_team"))}<ul class="team reveal" role="list">{items}</ul></div></section>')
    if len(office) > 1:
        items = gallery_items(ctx, [{"image": (p if isinstance(p, str) else p["image"]), "caption": (None if isinstance(p, str) else p.get("caption"))} for p in office], "office", pattern=False)
        blocks.append(f'<section class="section" aria-labelledby="office-title"><div class="container">{section_head("office-title", ctx.t("about_office"))}<ul class="gal gal--compact" {lightbox_strings(ctx)}>{"".join(items)}</ul></div></section>')
    partners = co.get("partners") or []
    if partners:
        items = []
        for p in partners:
            inner = img(ctx, p["logo"], "partner__logo", "160px", alt=p["name"], w=320, h=160, crop=False) if p.get("logo") else f"<span>{e(p['name'])}</span>"
            if p.get("url"):
                inner = f'<a href="{e(p["url"])}" target="_blank" rel="noopener noreferrer">{inner}<span class="sr-only"> {e(ctx.t("new_tab"))}</span></a>'
            items.append(f'<li class="partner">{inner}</li>')
        blocks.append(f'<section class="section section--tight" aria-labelledby="partners-title"><div class="container">{section_head("partners-title", ctx.t("about_partners"))}<ul class="partners reveal" role="list">{"".join(items)}</ul></div></section>')
    rest_missing = [missing(ctx, ctx.t(lbl), f"company.json → {key}") for key, lbl in
                    (("team", "about_team"), ("office_photos", "about_office"), ("partners", "about_partners")) if not co.get(key)]
    if any(rest_missing):
        blocks.append(f'<section class="section section--tight"><div class="container missing-list">{"".join(rest_missing)}</div></section>')

    blocks.append(contact_band(ctx, "about_band"))
    org = seo.org_ld(ctx)
    ld = [crumbs_ld(ctx, [(title, None)]), {"@context": "https://schema.org", "@type": "AboutPage", "name": title, "mainEntity": org}]
    return ctx, page(ctx, ctx.t("meta_title_about"), ctx.t("meta_desc_about"), "\n".join(blocks), alts_for("about"), ld=ld)


# ================================================================ GALEREYA
def gallery_page(lang):
    g = G()
    ctx = Ctx(lang, page_path(lang, "gallery"), "gallery")
    title = ctx.t("gallery_title")
    cats = []
    for it in [x for x in g.gallery if core.available(x["image"])]:
        c = it.get("category")
        if c and c not in cats:
            cats.append(c)
    chips = ""
    if len(cats) > 1:
        order = [c for c in g.gallery_categories if c in cats]
        btns = [f'<button type="button" class="chip" data-cat="all" aria-pressed="true">{e(ctx.t("gallery_all"))}</button>']
        btns += [f'<button type="button" class="chip" data-cat="{e(c)}" aria-pressed="false">{e(ctx.L(g.gallery_categories[c]))}</button>' for c in order]
        chips = f'<div class="chips js-only" role="group" aria-label="{e(ctx.t("gallery_filter_label"))}">{"".join(btns)}</div>'
    items = gallery_items(ctx, g.gallery, "gallery")
    blocks = [page_head(ctx, title, ctx.t("gallery_text"), [(title, None)]),
              f"""<section class="section section--tight" aria-label="{e(title)}"><div class="container" data-gallery-filter>
  {chips}
  <ul class="gal" {lightbox_strings(ctx)}>{"".join(items)}</ul>
</div></section>""",
              contact_band(ctx, "gallery_band")]
    ld = [crumbs_ld(ctx, [(title, None)])]
    return ctx, page(ctx, ctx.t("meta_title_gallery"), ctx.t("meta_desc_gallery"), "\n".join(blocks), alts_for("gallery"), ld=ld)


# ================================================================ ALOQA
def contacts_page(lang):
    g = G()
    ctx = Ctx(lang, page_path(lang, "contacts"), "contacts")
    c = contacts()
    title = ctx.t("contacts_title")
    blocks = [page_head(ctx, title, ctx.t("contacts_text"), [(title, None)])]
    blocks.append(f'<section class="section section--tight"><div class="container">{contact_cards(ctx)}</div></section>')
    map_html = ""
    if c.get("map_embed_url"):
        map_html = (f'<iframe class="map-embed" src="{e(c["map_embed_url"])}" title="{e(ctx.t("c_map"))}" '
                    f'loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>')
    elif c.get("map_link"):
        map_html = f'<p><a class="btn btn--ghost" href="{e(c["map_link"])}" target="_blank" rel="noopener noreferrer">{icon("map")}{e(ctx.t("c_map_open"))}<span class="sr-only"> {e(ctx.t("new_tab"))}</span></a></p>'
    else:
        map_html = missing(ctx, f'{ctx.t("c_address")}, {ctx.t("c_hours")}, {ctx.t("c_map")}', "site.json → contacts.address, hours, map_embed_url")
    if map_html:
        blocks.append(f'<section class="section section--tight" aria-label="{e(ctx.t("c_map"))}"><div class="container">{map_html}</div></section>')
    if g.site.get("lead_form", {}).get("enabled"):
        blocks.append(f'<section class="section section--tight"><div class="container">{lead_form(ctx)}</div></section>')
    ld = [crumbs_ld(ctx, [(title, None)]), {"@context": "https://schema.org", "@type": "ContactPage", "name": title, "mainEntity": seo.org_ld(ctx)}]
    return ctx, page(ctx, ctx.t("meta_title_contacts"), ctx.t("meta_desc_contacts"), "\n".join(blocks), alts_for("contacts"), ld=ld)


# ================================================================ 404
def not_found():
    g = G()
    lang = g.default_lang
    ctx = Ctx(lang, "404.html", None, abs_root=True)
    other = [lg for lg in g.langs if lg != lang]
    btns = [f'<a class="btn btn--primary" href="/">{e(ctx.t("nf_btn"))}</a>']
    texts = [f'<h1>{e(ctx.t("nf_title"))}</h1><p>{e(ctx.t("nf_text"))}</p>']
    for lg in other:
        texts.append(f'<p lang="{lg}" class="nf__alt"><b>{e(core.t(lg, "nf_title"))}.</b> {e(core.t(lg, "nf_text"))}</p>')
        btns.append(f'<a class="btn btn--ghost" href="/{lg}/" lang="{lg}">{e(core.t(lg, "nf_btn"))}</a>')
    main = f"""<div class="container nf"><p class="nf__code" aria-hidden="true">404</p>{"".join(texts)}
<div class="nf__btns">{"".join(btns)}</div></div>"""
    alts = {lang: ""}
    return ctx, page(ctx, f'404 — {g.site.get("name", "ConTur")}', ctx.t("nf_text"), main, alts, noindex=True)
