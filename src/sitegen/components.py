"""Qayta ishlatiladigan bloklar: kartalar, xizmatlar, FAQ, aloqa, galereya va h.k."""
from . import core
from .core import (contacts, dest_path, e, fmt_date, fmt_price, full_image, icon, ig_url, img,
                   nights_text, page_path, split_words, tel_url, tg_url, tour_path, wa_url)
from .layout import call_btn, ext, phone_display, tg_btn, wa_btn

FALLBACK = ["#2F6CAD", "#17899A", "#9C6B34", "#3E6597", "#357552", "#2C4A72", "#1A7C7C"]


# ---------------------------------------------------------------- umumiy
def section_head(title_id, title, text="", link_html="", cls=""):
    p = f'<p class="section-head__text">{e(text)}</p>' if text else ""
    return (f'<div class="section-head {cls} reveal"><div><h2 id="{title_id}" class="section-title">{split_words(title)}</h2>{p}</div>'
            f'{link_html}</div>')


def more_link(href, label):
    return f'<a class="link-more" href="{href}">{e(label)}{icon("arrow")}</a>'


def stars(ctx, n):
    if not n:
        return ""
    s = "".join(icon("star") for _ in range(n))
    return f'<span class="stars" role="img" aria-label="{e(ctx.t("stars_label", n=n))}">{s}</span>'


def price_parts(ctx, tr):
    """(oldingi soʻz, narx, keyingi soʻz) — 'dan'/'от' joyini tilga qarab qoʻyish uchun."""
    if tr.get("price") is None:
        return None
    tpl = ctx.t("price_from", price="\x00")
    before, after = tpl.split("\x00")
    return before.strip(), fmt_price(ctx.lang, tr["price"], tr["currency"]), after.strip()


def price_html(ctx, tr, cls="price"):
    pp = price_parts(ctx, tr)
    if not pp:
        return f'<p class="{cls} {cls}--request">{e(ctx.t("price_on_request"))}</p>'
    before, value, after = pp
    b = f'<span class="{cls}__pre">{e(before)}</span> ' if before else ""
    a = f' <span class="{cls}__pre">{e(after)}</span>' if after else ""
    basis = f'<span class="{cls}__basis">{e(ctx.t("basis_" + tr["price_basis"]))}</span>'
    return f'<p class="{cls}">{b}<b class="{cls}__value">{e(value)}</b>{a}{basis}</p>'


# ---------------------------------------------------------------- yoʻnalish kartasi
def dest_card(ctx, d, i, cls="", sizes="(max-width: 600px) 100vw, 50vw", w=900, h=700):
    G = core.G
    hub = (G.site.get("hub") or {}).get("iata", "")
    season = ctx.L(d.get("season_short"))
    season_html = (f'<p class="dcard__season">{icon("sun", 2)}<span><span class="sr-only">{e(ctx.t("season_label"))}: </span>{e(season)}</span></p>'
                   if season else "")
    code = f'<span class="dcard__code" aria-hidden="true">{e(hub)} → {e(d.get("iata", ""))}</span>' if d.get("iata") else ""
    return (f'<a class="dcard {cls}" href="{ctx.href(dest_path(ctx.lang, d["slug"]))}" data-tags="{e(" ".join(d.get("tags", [])))}" '
            f'data-tilt style="--fb:{FALLBACK[i % len(FALLBACK)]}">'
            f'{img(ctx, d["image"], "dcard__img", sizes, alt="", w=w, h=h, pos=d.get("image_position", ""))}'
            f'<span class="dcard__shade" aria-hidden="true"></span><span class="glare" aria-hidden="true"></span>'
            f'<span class="dcard__body">{code}'
            f'<span class="dcard__title">{e(ctx.L(d["name"]))}</span>'
            f'<span class="dcard__text">{e(ctx.L(d["short"]))}</span>{season_html}</span>'
            f'<span class="dcard__go" aria-hidden="true">{icon("arrow_ne", 2.2)}</span></a>')


def dest_grid(ctx, dests, layout="bento"):
    cards = []
    pattern = ["s-7", "s-5", "s-4", "s-4", "s-4", "s-12"] if len(dests) == 6 else ["s-7", "s-5", "s-4", "s-4", "s-4", "s-6", "s-6"]
    for i, d in enumerate(dests):
        cls = pattern[i % len(pattern)] if layout == "bento" else ""
        big = cls in ("s-7", "s-6", "s-12")
        sizes = "(max-width: 600px) 100vw, (max-width: 1000px) 50vw, " + ("720px" if big else "480px")
        cards.append(f'<li class="{cls}" style="--k:{i}">{dest_card(ctx, d, i, sizes=sizes)}</li>')
    return f'<ul class="dgrid dgrid--{layout}" role="list">{"".join(cards)}</ul>'


# ---------------------------------------------------------------- tur kartasi (bilet koʻrinishida)
def tour_card(ctx, tr, i=0, heading="h3"):
    G = core.G
    d = G.dest_by_slug[tr["destination"]]
    hotel = G.hotels.get(tr.get("hotel") or "", {})
    href = ctx.href(tour_path(ctx.lang, tr["slug"]))
    hub = (G.site.get("hub") or {}).get("iata", "")
    city = ctx.L(tr.get("city"))
    place = ctx.L(d["name"]) + (f", {city}" if city else "")
    facts = [f'<li>{icon("moon")}<span>{e(nights_text(ctx.lang, tr["nights"], tr.get("days")))}</span></li>']
    if tr.get("meal"):
        facts.append(f'<li>{icon("utensils")}<span>{e(ctx.t("meal_" + tr["meal"]))}</span></li>')
    if hotel:
        facts.append(f'<li>{icon("bed")}<span>{e(hotel["name"])}</span>{stars(ctx, hotel.get("stars"))}</li>')
    upd = fmt_date(ctx.lang, tr.get("price_updated")) if tr.get("price") is not None else ""
    upd_html = f'<span class="tcard__upd">{e(ctx.t("price_updated", date=upd))}</span>' if upd else ""
    demo = f'<span class="tcard__demo">{e(ctx.t("demo_badge"))}</span>' if tr.get("_demo") else ""
    price = tr.get("price")
    data = f'data-country="{e(tr["destination"])}" data-nights="{tr["nights"]}" data-order="{i}" '
    if price is not None:
        data += f'data-price="{price}" data-currency="{e(tr.get("currency", ""))}" '
    data += f'style="--k:{i}"'
    if price is None:
        upd_html = f'<span class="tcard__upd">{e(ctx.t("price_request_hint"))}</span>'
    return f"""<article class="tcard" {data} data-tilt>
  <div class="tcard__media">{img(ctx, tr["image"], "tcard__img", "(max-width: 700px) 100vw, 400px", alt="", w=800, h=520)}{demo}</div>
  <div class="tcard__body">
    <p class="tcard__route"><span aria-hidden="true">{e(hub)}</span><span class="tcard__line" aria-hidden="true">{icon("plane", 1.8)}</span><span aria-hidden="true">{e(d.get("iata", ""))}</span><span class="tcard__place">{e(place)}</span></p>
    <{heading} class="tcard__title"><a class="tcard__link" href="{href}">{e(ctx.L(tr["title"]))}</a></{heading}>
    <ul class="tcard__facts">{"".join(facts)}</ul>
  </div>
  <div class="tcard__stub">
    {price_html(ctx, tr, "tprice")}
    {upd_html}
    <span class="tcard__more" aria-hidden="true">{e(ctx.t("tour_more"))}{icon("arrow")}</span>
  </div>
</article>"""


def tours_list(ctx, tours, heading="h3"):
    return '<div class="tgrid">' + "".join(tour_card(ctx, tr, i, heading) for i, tr in enumerate(tours)) + "</div>"


def tours_empty(ctx, place="tours_empty", title_tag="h2", dest=None):
    title = ctx.t("tours_empty_title")
    text = ctx.t("dest_tours_empty") if dest else ctx.t("tours_empty_text")
    return f"""<div class="empty reveal">
  <span class="empty__icon" aria-hidden="true">{icon("ticket", 1.8)}</span>
  <div class="empty__body"><{title_tag} class="empty__title">{e(title)}</{title_tag}><p>{e(text)}</p></div>
  <div class="empty__btns">{tg_btn(ctx, place)}{call_btn(ctx, place)}</div>
</div>"""


# ---------------------------------------------------------------- xizmatlar, qadamlar, FAQ
def services_row(ctx, services):
    items = "".join(
        f'<li class="svc" style="--k:{i}"><span class="svc__icon">{icon(s["icon"], 1.8)}</span>'
        f'<h3 class="svc__title">{e(ctx.L(s["title"]))}</h3><p>{e(ctx.L(s["text"]))}</p></li>'
        for i, s in enumerate(services))
    return f'<ul class="svcs reveal" role="list">{items}</ul>'


def package_block(ctx, place="pkg", level="h3"):
    """'Har bir turpaketda koʻrsatiladi' — company.json → package_includes, price_factors."""
    co = core.G.company
    items = co.get("package_includes") or []
    if not items:
        return ""
    lis = "".join(f'<li style="--k:{i}"><span class="pkg__icon">{icon(x.get("icon", "check"), 1.8)}</span><span>{e(ctx.L(x["text"]))}</span></li>'
                  for i, x in enumerate(items))
    note = ctx.L(co.get("price_factors"))
    note_html = f'<p class="pkg__note">{icon("info", 2)}<span>{e(note)}</span></p>' if note else ""
    return f"""<div class="pkg reveal" aria-labelledby="{place}-title">
  <{level} id="{place}-title" class="pkg__title">{e(ctx.t("pkg_title"))}</{level}>
  <ul class="pkg__list" role="list">{lis}</ul>{note_html}
</div>"""


def steps(ctx, items):
    lis = "".join(f'<li class="step"><h3 class="step__title">{e(ctx.L(s["title"]))}</h3><p>{e(ctx.L(s["text"]))}</p></li>'
                  for s in items)
    return f'<ol class="steps reveal">{lis}</ol>'


def faq_list(ctx, items):
    return '<div class="faq">' + "".join(
        f'<details class="faq__item"><summary>{e(ctx.L(f["q"]))}</summary><div class="faq__a"><p>{e(ctx.L(f["a"]))}</p></div></details>'
        for f in items) + "</div>"


def reviews_list(ctx, reviews):
    out = []
    for r in reviews:
        text = ctx.L(r["text"]) if isinstance(r["text"], dict) else r["text"]
        if not text:
            continue
        photo = img(ctx, r["photo"], "review__photo", "56px", alt="", w=112, h=112) if r.get("photo") else ""
        trip = ctx.L(r.get("trip"))
        date = fmt_date(ctx.lang, r.get("date")) if r.get("date") else ""
        meta = " ".join(x for x in [trip, date] if x)
        out.append(f'<figure class="review"><blockquote><p>{e(text)}</p></blockquote>'
                   f'<figcaption>{photo}<span><b>{e(r["name"])}</b>{e(meta)}</span></figcaption></figure>')
    return '<div class="reviews reveal">' + "".join(out) + "</div>"


def contact_band(ctx, place="band"):
    return f"""<section class="band" aria-labelledby="band-title-{place}">
  <div class="container band__inner reveal">
    <div><h2 id="band-title-{place}" class="band__title">{e(ctx.t("band_title"))}</h2><p>{e(ctx.t("band_text"))}</p></div>
    <div class="band__actions">
      <a class="band__phone" href="{e(tel_url())}" data-track="phone" data-place="{place}">{icon("phone")}{e(phone_display())}</a>
      <div class="band__btns">{tg_btn(ctx, place)}{wa_btn(ctx, place, "btn btn--light")}</div>
    </div>
  </div>
</section>"""


# ---------------------------------------------------------------- galereya
def gallery_items(ctx, items, group="gallery", pattern=True):
    G = core.G
    out = []
    items = [it for it in items if core.available(it["image"])]
    for i, it in enumerate(items):
        d = G.dest_by_slug.get(it.get("destination") or "")
        caption = ctx.L(it.get("caption")) or (ctx.L(d["name"]) if d else "")
        credit = ctx.t("photo_credit", name=it["credit"]) if it.get("credit") else ""
        tall = pattern and i % 5 in (0, 3)
        w, h = (800, 1000) if tall else (800, 600)
        cls = "gal__item gal__item--tall" if tall else "gal__item"
        cat = it.get("category", "")
        out.append(
            f'<li class="{cls}" data-cat="{e(cat)}"><a class="gal__link" href="{e(full_image(ctx, it["image"]))}" '
            f'data-lightbox="{group}" data-caption="{e(caption)}" data-credit="{e(credit)}">'
            f'{img(ctx, it["image"], "gal__img", "(max-width: 600px) 50vw, 33vw", alt=caption, w=w, h=h)}'
            f'<span class="gal__cap" aria-hidden="true">{e(caption)}</span>'
            f'<span class="sr-only">{e(ctx.t("lb_open", name=caption or ctx.t("tour_photos")))}</span></a></li>')
    return out


def lightbox_strings(ctx):
    return (f'data-lb-label="{e(ctx.t("lb_label"))}" data-lb-close="{e(ctx.t("lb_close"))}" '
            f'data-lb-prev="{e(ctx.t("lb_prev"))}" data-lb-next="{e(ctx.t("lb_next"))}"')


# ---------------------------------------------------------------- aloqa
def contact_cards(ctx, place="contacts"):
    G = core.G
    c = contacts()
    info = [f'<li>{icon("pin")}<span><b>{e(ctx.t("c_city"))}</b>{e(ctx.L(c.get("city")))}</span></li>'] if ctx.L(c.get("city")) and not ctx.L(c.get("address")) else []
    if ctx.L(c.get("address")):
        info.append(f'<li>{icon("pin")}<span><b>{e(ctx.t("c_address"))}</b>{e(ctx.L(c["address"]))}</span></li>')
    if ctx.L(c.get("hours")):
        info.append(f'<li>{icon("clock")}<span><b>{e(ctx.t("c_hours"))}</b>{e(ctx.L(c["hours"]))}</span></li>')
    if c.get("email"):
        info.append(f'<li>{icon("mail")}<span><b>{e(ctx.t("c_email"))}</b><a href="mailto:{e(c["email"])}" data-track="email" data-place="{place}">{e(c["email"])}</a></span></li>')
    info_html = f'<ul class="cmain__info">{"".join(info)}</ul>' if info else ""
    btns = [tg_btn(ctx, place)]
    if wa_url():
        btns.append(wa_btn(ctx, place, "btn btn--light"))
    cname = G.company.get("name") or G.site.get("name", "")
    main = f"""<div class="cmain">
    <p class="cmain__brand">{e(cname)}</p>
    <p class="cmain__label">{e(ctx.t("c_phone"))}</p>
    <a class="cmain__phone" href="{e(tel_url())}" data-track="phone" data-place="{place}">{e(phone_display())}</a>
    {info_html}
    <div class="cmain__btns">{"".join(btns)}</div>
  </div>"""
    channels = []
    if tg_url():
        channels.append(channel_card(ctx, "telegram", "Telegram", "@" + c["telegram"], tg_url(), "qr-telegram.webp", place))
    if ig_url():
        channels.append(channel_card(ctx, "instagram", "Instagram", "@" + c["instagram"], ig_url(), "qr-instagram.webp", place))
    if wa_url():
        channels.append(channel_card(ctx, "chat", "WhatsApp", c["whatsapp"], wa_url(), "", place, track="whatsapp"))
    return f'<div class="contacts">{main}{"".join(channels)}</div>'


def channel_card(ctx, ic, name, handle, href, qr, place, track=None):
    track = track or name.lower()
    qr_html = ""
    if qr and (core.G.src / "assets" / "img" / qr).exists():
        qr_html = (f'<img class="chan__qr" src="{ctx.href("assets/img/" + qr)}" alt="QR: {e(handle)}" width="150" height="150" loading="lazy">'
                   f'<span class="chan__hint">{e(ctx.t("c_scan"))}</span>')
    inner = (f'<span class="chan__icon">{icon(ic) if ic != "telegram" else icon("telegram")}</span>'
             f'<span class="chan__name">{e(name)}</span><span class="chan__handle">{e(handle)}</span>{qr_html}')
    return ext(ctx, href, inner, "chan", track, place)


def lead_form(ctx):
    G = core.G
    endpoint = ctx.href(G.site["lead_form"].get("endpoint", "api/lead.php"))
    opts = f'<option value="">{e(ctx.t("form_dest_any"))}</option>' + "".join(
        f'<option>{e(ctx.L(d["name"]))}</option>' for d in G.destinations)
    return f"""<div class="leadform reveal">
  <div><h2 class="leadform__title">{e(ctx.t("form_title"))}</h2><p class="leadform__text">{e(ctx.t("form_text"))}</p></div>
  <form class="form" id="lead-form" action="{endpoint}" method="post" novalidate
        data-ok="{e(ctx.t("form_ok"))}" data-err="{e(ctx.t("form_err"))}" data-invalid="{e(ctx.t("form_invalid"))}" data-sending="{e(ctx.t("form_sending"))}">
    <div class="field"><label for="f-name">{e(ctx.t("form_name"))} *</label><input id="f-name" name="name" autocomplete="name" required maxlength="80"></div>
    <div class="field"><label for="f-phone">{e(ctx.t("form_phone"))} *</label><input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+998" required maxlength="20"></div>
    <div class="field"><label for="f-dest">{e(ctx.t("form_dest"))}</label><select id="f-dest" name="destination">{opts}</select></div>
    <div class="field"><label for="f-dates">{e(ctx.t("form_dates"))}</label><input id="f-dates" name="dates" placeholder="{e(ctx.t("form_dates_ph"))}" maxlength="80"></div>
    <div class="field field--full"><label for="f-msg">{e(ctx.t("form_msg"))}</label><textarea id="f-msg" name="message" maxlength="1000"></textarea></div>
    <div class="form__hp" aria-hidden="true"><label for="f-web">Website</label><input id="f-web" name="website" tabindex="-1" autocomplete="off"></div>
    <input type="hidden" name="ts" value=""><input type="hidden" name="lang" value="{ctx.lang}">
    <div class="form__foot"><button class="btn btn--primary" type="submit">{e(ctx.t("form_submit"))}</button><p class="form__status" role="status" aria-live="polite"></p></div>
  </form>
</div>"""
