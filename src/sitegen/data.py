"""JSON maʼlumotlarni yuklash va tekshirish (validatsiya).

Xatolar (errors) — build toʻxtaydi. Ogohlantirishlar (warnings) — sayt yaratiladi,
lekin muammoli element yashiriladi yoki xabar beriladi.
"""
import json
import re
from datetime import date
from pathlib import Path

from .core import (BASES, CURRENCIES, MEALS, RESERVED_SLUGS, SERVICE_ICONS, BuildError,
                   L, parse_date)

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TAGS = ["sea", "city", "family", "adventure"]
FILES = ["site", "company", "destinations", "tours", "hotels", "services", "gallery", "reviews", "faq"]


def read_json(path: Path):
    """JSON faylni oʻqiydi; xato boʻlsa qator va ustunni koʻrsatadi."""
    rel = path.as_posix().split("/src/", 1)[-1]
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise BuildError(f"Fayl topilmadi: src/{rel}")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        lines = text.splitlines()
        line = lines[exc.lineno - 1] if 0 < exc.lineno <= len(lines) else ""
        pointer = " " * (exc.colno - 1) + "^"
        hint = ""
        if "Expecting ',' delimiter" in exc.msg:
            hint = "\n  Maslahat: oldingi qator oxirida vergul (,) tushib qolgan boʻlishi mumkin."
        elif "Expecting property name" in exc.msg or "Expecting value" in exc.msg:
            hint = "\n  Maslahat: ortiqcha vergul (,) yoki qoʻshtirnoq (\") xatosi boʻlishi mumkin."
        raise BuildError(
            f"JSON xatosi: src/{rel}, {exc.lineno}-qator, {exc.colno}-ustun: {exc.msg}\n"
            f"  {line}\n  {pointer}{hint}")


class Site:
    def __init__(self, src: Path, demo=False, url_override=None, presentation=False, artifact=False):
        self.src = src
        self.demo = demo or presentation or artifact
        self.presentation = presentation or artifact
        self.artifact = artifact      # onlayn koʻrinish (tashqi rasmlar bloklanadigan hosting)
        presentation = self.presentation
        demo = self.demo
        self.errors = []
        self.warnings = []
        self.today = date.today()
        d = src / "data"
        raw = {name: read_json(d / f"{name}.json") for name in FILES}
        if demo:
            for name in ("tours", "hotels"):
                f = d / "demo" / f"{name}.json"
                if f.exists():
                    extra = read_json(f)
                    if name == "tours":
                        for x in extra.get("tours", []):
                            x["_demo"] = True
                        raw["tours"].setdefault("tours", []).extend(extra.get("tours", []))
                    else:
                        for v in extra.get("hotels", {}).values():
                            v["_demo"] = True
                        raw["hotels"].setdefault("hotels", {}).update(extra.get("hotels", {}))
        self.raw = raw
        self.site = raw["site"]
        self.company = raw["company"]
        self.url = (url_override if url_override is not None else self.site.get("url", "")).strip()
        self.langs = [x["code"] for x in self.site.get("languages", [])] or ["uz", "ru"]
        self.lang_meta = {x["code"]: x for x in self.site.get("languages", [])}
        self.default_lang = self.site.get("default_lang", self.langs[0])
        self.ui = {lang: read_json(d / "i18n" / f"{lang}.json") for lang in self.langs}
        self.validate()

    # ------------------------------------------------------------ yordamchi
    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")

    def need_langs(self, obj, where, required=True):
        """Ikki tilli maydonni tekshiradi. True — barcha tillarda bor."""
        if not isinstance(obj, dict):
            if required:
                self.err(where, "{\"uz\": \"...\", \"ru\": \"...\"} koʻrinishida boʻlishi kerak")
            return False
        missing = [lg for lg in self.langs if not obj.get(lg)]
        if missing and required:
            self.err(where, f"{', '.join(missing)} tilidagi matn yoʻq")
        return not missing

    def check_image(self, src, where, required=True):
        if not src:
            if required:
                self.err(where, "rasm koʻrsatilmagan")
            return False
        if not isinstance(src, str):
            self.err(where, "rasm yoʻli matn boʻlishi kerak")
            return False
        if src.startswith("unsplash:"):
            if not re.fullmatch(r"unsplash:[0-9]+-[0-9a-f]+", src):
                self.err(where, f"Unsplash ID notoʻgʻri: {src}")
                return False
            return True
        if src.startswith(("http://", "https://")):
            self.err(where, "tashqi rasm havolasi qoʻllab-quvvatlanmaydi — faylni src/assets/img/ ga qoʻying")
            return False
        if not (self.src / src).is_file():
            self.err(where, f"rasm fayli topilmadi: src/{src}")
            return False
        return True

    # ------------------------------------------------------------ validatsiya
    def validate(self):
        self._validate_ui()
        self._validate_site()
        self._validate_destinations()
        self._validate_hotels()
        self._validate_tours()
        self._validate_services()
        self._validate_gallery()
        self._validate_reviews()
        self._validate_faq()
        self._validate_company()

    def _validate_ui(self):
        base = self.langs[0]
        keys = {k for k in self.ui[base] if not k.startswith("_")}
        for lang in self.langs[1:]:
            other = {k for k in self.ui[lang] if not k.startswith("_")}
            for k in sorted(keys - other):
                self.err(f"i18n/{lang}.json", f"'{k}' kaliti yoʻq ({base}.json da bor)")
            for k in sorted(other - keys):
                self.err(f"i18n/{base}.json", f"'{k}' kaliti yoʻq ({lang}.json da bor)")

    def _validate_site(self):
        c = self.site.get("contacts", {})
        if not c.get("phone"):
            self.err("site.json → contacts.phone", "telefon raqami kiritilmagan")
        if not c.get("telegram"):
            self.warn("site.json → contacts.telegram", "Telegram koʻrsatilmagan — Telegram tugmalari chiqmaydi")
        for key, label in [("address", "manzil"), ("hours", "ish vaqti")]:
            if not L(c.get(key), self.default_lang):
                self.warn(f"site.json → contacts.{key}", f"boʻsh — {label} saytda koʻrsatilmaydi")
        if self.url and not re.match(r"^https?://[^/\s]+", self.url):
            self.err("site.json → url", f"notoʻgʻri domen: {self.url} (masalan: https://contur.uz)")
        if not self.url:
            self.warn("site.json → url", "boʻsh — canonical, hreflang, og:url va sitemap.xml yaratilmadi. Domen tayyor boʻlsa kiriting")
        for k, v in (self.site.get("images") or {}).items():
            self.check_image(v, f"site.json → images.{k}")
        nav = self.site.get("navigation", [])
        from .core import PAGE_SLUGS
        for n in nav:
            if n not in PAGE_SLUGS:
                self.err("site.json → navigation", f"nomaʼlum sahifa: '{n}' (mumkin: {', '.join(PAGE_SLUGS)})")
        for i, s in enumerate(self.site.get("social", [])):
            if not str(s.get("url", "")).startswith("https://"):
                self.err(f"site.json → social[{i}]", "url https:// bilan boshlanishi kerak")

    def _validate_destinations(self):
        self.destinations = []
        seen = set()
        for i, d in enumerate(self.raw["destinations"].get("destinations", [])):
            w = f"destinations.json → [{i}] ({d.get('slug', '?')})"
            if not d.get("published", True):
                continue
            slug = d.get("slug", "")
            if not SLUG_RE.match(slug):
                self.err(w, "slug faqat kichik lotin harflari, raqam va '-' dan iborat boʻlishi kerak")
                continue
            if slug in RESERVED_SLUGS:
                self.err(w, f"'{slug}' slugi band (sayt sahifasi nomi bilan toʻqnashadi)")
            if slug in seen:
                self.err(w, "bunday slug avval ham bor")
            seen.add(slug)
            ok = all([
                self.need_langs(d.get("name"), w + " → name"),
                self.need_langs(d.get("short"), w + " → short"),
                self.need_langs(d.get("about"), w + " → about"),
                self.check_image(d.get("image"), w + " → image"),
            ])
            for tg in d.get("tags", []):
                if tg not in TAGS:
                    self.warn(w + " → tags", f"'{tg}' nomaʼlum teg (mumkin: {', '.join(TAGS)})")
            m = d.get("map") or {}
            if not (isinstance(m.get("lat"), (int, float)) and isinstance(m.get("lon"), (int, float))):
                self.warn(w + " → map", "lat/lon kiritilmagan — xaritada koʻrsatilmaydi")
                d["map"] = None
            if ok:
                self.destinations.append(d)
        self.dest_by_slug = {d["slug"]: d for d in self.destinations}
        wp = self.site.get("welcome_popup") or {}
        for slug in wp.get("destinations") or []:
            if slug not in self.dest_by_slug:
                self.warn("site.json → welcome_popup.destinations", f"'{slug}' yoʻnalishi topilmadi — kirish oynasida koʻrsatilmaydi")
        for slug, src in (wp.get("images") or {}).items():
            self.check_image(src, f"site.json → welcome_popup.images.{slug}")

    def _validate_hotels(self):
        self.hotels = {}
        for key, h in (self.raw["hotels"].get("hotels") or {}).items():
            w = f"hotels.json → {key}"
            if not h.get("name"):
                self.err(w, "name (mehmonxona nomi) yoʻq")
                continue
            st = h.get("stars")
            if st is not None and not (isinstance(st, int) and 1 <= st <= 5):
                self.err(w + " → stars", "1 dan 5 gacha butun son boʻlishi kerak")
            for j, im in enumerate(h.get("images", [])):
                self.check_image(im, f"{w} → images[{j}]")
            self.hotels[key] = h

    def _validate_tours(self):
        self.tours = []
        seen = set()
        currencies = set()
        for i, tr in enumerate(self.raw["tours"].get("tours", [])):
            w = f"tours.json → [{i}] ({tr.get('slug', '?')})" + (" [demo]" if tr.get("_demo") else "")
            if not tr.get("published", True):
                continue
            n_err = len(self.errors)
            slug = tr.get("slug", "")
            if not SLUG_RE.match(slug):
                self.err(w, "slug faqat kichik lotin harflari, raqam va '-' dan iborat boʻlishi kerak")
            elif slug in seen:
                self.err(w, "bunday slug avval ham bor")
            seen.add(slug)
            if tr.get("destination") not in self.dest_by_slug:
                self.err(w + " → destination", f"'{tr.get('destination')}' yoʻnalishi destinations.json da yoʻq")
            title = tr.get("title")
            if not isinstance(title, dict) or not any(title.get(lg) for lg in self.langs):
                self.err(w + " → title", "sarlavha yoʻq")
            nights = tr.get("nights")
            if not (isinstance(nights, int) and nights > 0):
                self.err(w + " → nights", "kechalar soni musbat butun son boʻlishi kerak")
            days = tr.get("days")
            if days is not None and not (isinstance(days, int) and days > 0):
                self.err(w + " → days", "kunlar soni musbat butun son boʻlishi kerak")
            price = tr.get("price")
            if price is not None:
                if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
                    self.err(w + " → price", "narx raqam boʻlishi kerak (masalan 650), qoʻshtirnoqsiz")
                if tr.get("currency") not in CURRENCIES:
                    self.err(w + " → currency", f"valyuta: {', '.join(CURRENCIES)}")
                else:
                    currencies.add(tr["currency"])
                if tr.get("price_basis") not in BASES:
                    self.err(w + " → price_basis", f"mumkin boʻlgan qiymatlar: {', '.join(BASES)}")
                upd = parse_date(tr.get("price_updated"))
                if not upd:
                    self.err(w + " → price_updated", "narx yangilangan sana YYYY-MM-DD formatida boʻlishi shart")
                elif (self.today - upd).days > 45 and self.site.get("show_prices") is not False:
                    self.warn(w + " → price_updated", f"narx {(self.today - upd).days} kun oldin yangilangan — tekshiring")
            if tr.get("meal") and tr["meal"] not in MEALS:
                self.err(w + " → meal", f"ovqatlanish kodi: {', '.join(MEALS)}")
            if tr.get("hotel") and tr["hotel"] not in self.hotels:
                self.err(w + " → hotel", f"'{tr['hotel']}' mehmonxonasi hotels.json da yoʻq")
            deps = []
            for ds in tr.get("departures", []):
                dd = parse_date(ds)
                if not dd:
                    self.err(w + " → departures", f"'{ds}' sana YYYY-MM-DD formatida emas")
                elif dd >= self.today:
                    deps.append(ds)
            if tr.get("departures") and not deps:
                self.warn(w + " → departures", "barcha joʻnash sanalari oʻtib ketgan — sanalar koʻrsatilmaydi")
            tr["_departures"] = deps
            self.check_image(tr.get("image"), w + " → image")
            for j, im in enumerate(tr.get("gallery", [])):
                self.check_image(im, f"{w} → gallery[{j}]")
            for key in ("includes", "excludes", "conditions"):
                v = tr.get(key)
                if v is not None and not (isinstance(v, dict) and all(isinstance(v.get(lg, []), list) for lg in self.langs)):
                    self.err(w + f" → {key}", "{\"uz\": [..], \"ru\": [..]} roʻyxat koʻrinishida boʻlishi kerak")
            tr["_langs"] = [lg for lg in self.langs if isinstance(title, dict) and title.get(lg)]
            missing = [lg for lg in self.langs if lg not in tr["_langs"]]
            if missing and len(self.errors) == n_err:
                self.warn(w, f"{', '.join(missing)} tilida sarlavha yoʻq — bu tilda sahifa yaratilmaydi")
            if len(self.errors) == n_err:
                if self.site.get("show_prices") is False:
                    # site.json → "show_prices": false — narxlar saytda umuman koʻrsatilmaydi
                    # ("Narxi soʻrov boʻyicha"), narx boʻyicha saralash va schema Offer ham boʻlmaydi
                    for key in ("price", "currency", "price_basis", "price_updated"):
                        tr.pop(key, None)
                self.tours.append(tr)
        if len(currencies) > 1 and self.site.get("show_prices") is not False:
            self.warn("tours.json", "turli valyutalar ishlatilgan — narx boʻyicha saralash avval valyuta, keyin narx boʻyicha ishlaydi")

    def _validate_services(self):
        self.services = []
        for i, s in enumerate(self.raw["services"].get("services", [])):
            w = f"services.json → [{i}]"
            if s.get("icon") not in SERVICE_ICONS:
                self.warn(w + " → icon", f"'{s.get('icon')}' ikonasi yoʻq (docs/DATA.md da roʻyxat)")
            if self.need_langs(s.get("title"), w + " → title") and self.need_langs(s.get("text"), w + " → text"):
                self.services.append(s)

    def _validate_gallery(self):
        g = self.raw["gallery"]
        self.gallery_categories = g.get("categories", {})
        self.gallery = []
        for i, it in enumerate(g.get("items", [])):
            w = f"gallery.json → items[{i}]"
            if not self.check_image(it.get("image"), w + " → image"):
                continue
            if it.get("category") and it["category"] not in self.gallery_categories:
                self.err(w + " → category", f"'{it['category']}' turkumi categories ichida yoʻq")
            if it.get("destination") and it["destination"] not in self.dest_by_slug:
                self.err(w + " → destination", f"'{it['destination']}' yoʻnalishi topilmadi")
                continue
            self.gallery.append(it)

    def _validate_reviews(self):
        self.reviews = []
        for i, r in enumerate(self.raw["reviews"].get("reviews", [])):
            w = f"reviews.json → [{i}]"
            if r.get("consent") is not True:
                self.warn(w, "consent: true yoʻq — mijoz ruxsatisiz sharh koʻrsatilmaydi")
                continue
            if not r.get("name") or not r.get("text"):
                self.err(w, "name va text majburiy")
                continue
            if r.get("photo"):
                self.check_image(r["photo"], w + " → photo")
            self.reviews.append(r)

    def _validate_faq(self):
        self.faq = []
        for i, f in enumerate(self.raw["faq"].get("faq", [])):
            if all(L(f.get("q"), lg) and L(f.get("a"), lg) for lg in self.langs):
                self.faq.append(f)
            else:
                q = L(f.get("q"), self.default_lang) or f"[{i}]"
                self.warn(f"faq.json → «{q}»", "javob (yoki tarjima) yoʻq — savol koʻrsatilmaydi")

    def _validate_company(self):
        c = self.company
        for i, p in enumerate(c.get("office_photos", [])):
            self.check_image(p if isinstance(p, str) else p.get("image"), f"company.json → office_photos[{i}]")
        for i, m in enumerate(c.get("team", [])):
            if not m.get("name"):
                self.err(f"company.json → team[{i}]", "name majburiy")
            if m.get("photo"):
                self.check_image(m["photo"], f"company.json → team[{i}] → photo")
        for i, p in enumerate(c.get("partners", [])):
            if not p.get("name"):
                self.err(f"company.json → partners[{i}]", "name majburiy")
            if p.get("logo"):
                self.check_image(p["logo"], f"company.json → partners[{i}] → logo")
        for i, s in enumerate(c.get("stats", [])):
            if not s.get("value") or not self.need_langs(s.get("label"), f"company.json → stats[{i}] → label"):
                self.err(f"company.json → stats[{i}]", "value va label majburiy")
        fy = c.get("founded_year")
        if fy is not None and not (isinstance(fy, int) and 1950 <= fy <= self.today.year):
            self.err("company.json → founded_year", "yil butun son boʻlishi kerak (masalan 2019)")
        missing = [k for k in ("about", "history", "mission") if not L(c.get(k), self.default_lang)]
        if not c.get("legal_name"):
            missing.append("legal_name")
        if not (c.get("license") or {}).get("number"):
            missing.append("license.number")
        if missing:
            self.warn("company.json", f"boʻsh maydonlar (saytda yashirilgan): {', '.join(missing)}")
        if not self.tours:
            self.warn("tours.json", "tur paketlari yoʻq — katalogda 'menejerdan soʻrang' bloki koʻrsatiladi")
