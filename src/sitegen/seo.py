"""schema.org (JSON-LD), sitemap.xml, robots.txt, manifest."""
import json

from . import core
from .core import abs_url, contacts, e, ig_url, og_image, page_path, tg_url, wa_url


def org_id():
    return abs_url("#organization") if core.G.url else None


def org_ld(ctx):
    """TravelAgency (Organization turi) — faqat mavjud maʼlumotlar bilan."""
    G = core.G
    c = contacts()
    co = G.company
    ld = {
        "@context": "https://schema.org",
        "@type": "TravelAgency",
        "name": G.site.get("name", "ConTur"),
        "description": ctx.t("meta_desc_home"),
        "telephone": c.get("phone"),
        "areaServed": {"@type": "Country", "name": "Uzbekistan"},
        "knowsLanguage": G.langs,
    }
    alt_names = [n for n in (G.site.get("alternate_names") or []) if n and n != ld["name"]]
    if alt_names:
        ld["alternateName"] = alt_names
    if ctx.L(co.get("slogan")):
        ld["slogan"] = ctx.L(co.get("slogan"))
    if c.get("phone"):
        ld["contactPoint"] = {"@type": "ContactPoint", "telephone": c["phone"], "contactType": "customer service",
                              "areaServed": "UZ", "availableLanguage": ["uz", "ru", "en"]}
    same = [u for u in [tg_url(), ig_url()] if u] + [s["url"] for s in G.site.get("social", [])]
    if same:
        ld["sameAs"] = same
    if G.url:
        ld["@id"] = org_id()
        ld["url"] = abs_url(page_path(ctx.lang, "home"))
        brand = G.site.get("brand", {})
        if brand.get("logo_png"):
            ld["logo"] = abs_url(brand["logo_png"])
        if brand.get("og_image"):
            ld["image"] = abs_url(brand["og_image"])
    addr = ctx.L(c.get("address"))
    if addr:
        ld["address"] = {"@type": "PostalAddress", "streetAddress": addr,
                         "addressLocality": ctx.L(c.get("city")) or "Tashkent", "addressCountry": "UZ"}
    if c.get("email"):
        ld["email"] = c["email"]
    if co.get("founded_year"):
        ld["foundingDate"] = str(co["founded_year"])
    if co.get("legal_name"):
        ld["legalName"] = co["legal_name"]
    if (co.get("registration") or {}).get("inn"):
        ld["taxID"] = co["registration"]["inn"]
    return ld


def website_ld(ctx):
    G = core.G
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": G.site.get("name", "ConTur"),
          "inLanguage": ctx.lang}
    if G.url:
        ld["url"] = abs_url(page_path(ctx.lang, "home"))
        ld["publisher"] = {"@id": org_id()}
    return ld


def faq_ld(ctx, items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": ctx.L(f["q"]), "acceptedAnswer": {"@type": "Answer", "text": ctx.L(f["a"])}}
        for f in items]}


def destination_ld(ctx, d):
    ld = {"@context": "https://schema.org", "@type": "TouristDestination",
          "name": ctx.L(d["name"]), "description": ctx.L(d.get("about"))}
    img = og_image(d.get("image"))
    if img:
        ld["image"] = img
    if core.G.url:
        ld["url"] = abs_url(ctx.path)
    places = ctx.L(d.get("places")) or []
    if places:
        ld["includesAttraction"] = [{"@type": "Place", "name": p} for p in places]
    return ld


def tour_ld(ctx, tr):
    """TouristTrip — narx faqat raqam, valyuta va yangilangan sana toʻgʻri boʻlsa qoʻshiladi."""
    G = core.G
    d = G.dest_by_slug[tr["destination"]]
    ld = {"@context": "https://schema.org", "@type": "TouristTrip", "name": ctx.L(tr["title"]),
          "description": ctx.L(tr.get("summary")) or ctx.L(tr.get("description")),
          "touristType": ctx.L(d["name"]),
          "itinerary": {"@type": "Place", "name": ", ".join(x for x in [ctx.L(tr.get("city")), ctx.L(d["name"])] if x)}}
    img = og_image(tr.get("image"))
    if img:
        ld["image"] = img
    if G.url:
        ld["url"] = abs_url(ctx.path)
        ld["provider"] = {"@id": org_id()}
    else:
        ld["provider"] = {"@type": "TravelAgency", "name": G.site.get("name", "ConTur")}
    if tr.get("price") is not None and tr.get("currency") and tr.get("price_updated"):
        offer = {"@type": "Offer", "price": tr["price"], "priceCurrency": tr["currency"],
                 "availability": "https://schema.org/InStock" if tr.get("_departures") else "https://schema.org/PreOrder"}
        if G.url:
            offer["url"] = abs_url(ctx.path)
        ld["offers"] = offer
    return ld


def sitemap(entries):
    """entries: [{"alts": {lang: path}, "lastmod": "YYYY-MM-DD"}]"""
    G = core.G
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for en in entries:
        alts = en["alts"]
        for lang, path in alts.items():
            out.append("  <url>")
            out.append(f"    <loc>{e(abs_url(path))}</loc>")
            if len(alts) > 1:
                for lg, p in alts.items():
                    out.append(f'    <xhtml:link rel="alternate" hreflang="{lg}" href="{e(abs_url(p))}"/>')
                if G.default_lang in alts:
                    out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{e(abs_url(alts[G.default_lang]))}"/>')
            out.append(f"    <lastmod>{en['lastmod']}</lastmod>")
            out.append("  </url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def robots():
    G = core.G
    if G.demo:
        return "User-agent: *\nDisallow: /\n"
    s = "User-agent: *\nAllow: /\nDisallow: /api/\n"
    if G.url:
        s += f"\nSitemap: {G.url.rstrip('/')}/sitemap.xml\n"
    return s


def manifest():
    G = core.G
    brand = G.site.get("brand", {})
    return json.dumps({
        "name": G.site.get("name", "ConTur"),
        "short_name": G.site.get("name", "ConTur"),
        "start_url": "./",
        "display": "browser",
        "theme_color": brand.get("theme_color", "#00408B"),
        "background_color": "#FFFFFF",
        "icons": [
            {"src": "assets/img/favicon.png", "sizes": "64x64", "type": "image/png"},
            {"src": "assets/img/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"},
        ],
    }, ensure_ascii=False, indent=2)
