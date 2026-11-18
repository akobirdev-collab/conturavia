# Maʼlumotlar maʼlumotnomasi (`src/data/*.json`)

Har bir fayl — JSON obyekt. `_izoh` maydoni faqat izoh, saytga taʼsir qilmaydi.
Uch tilli maydonlar: `{ "uz": "...", "en": "...", "ru": "..." }`. Roʻyxatlar: `{ "uz": ["...", "..."], "en": ["...", "..."], "ru": ["...", "..."] }`. Tarjimasi yoʻq tilda bu matn koʻrsatilmaydi; majburiy maydonlarda (nom, sarlavha) build xato yoki ogohlantirish beradi.
Rasm yoʻli: `"assets/img/..."` (fayl `src/assets/img/...` da boʻlishi kerak) yoki vaqtinchalik `"unsplash:<ID>"`.

Tekshirish: `python3 src/build.py --check`. Xato boʻlsa — fayl, element va maydon nomi bilan aniq xabar chiqadi.

---

## site.json — sayt sozlamalari

| Maydon | Tavsif |
|---|---|
| `name` | Brend nomi (`ConTur`) |
| `tagline` | Qisqa shior (hero va footer) |
| `url` | Domen: `https://contur.uz`. Boʻsh boʻlsa sitemap/canonical yaratilmaydi |
| `default_lang`, `languages` | Tillar (uz, en, ru). Asosiy til `/` da, qolganlari `/en/`, `/ru/` prefiksi bilan |
| `show_prices` | `false` — narxlar saytda umuman koʻrsatilmaydi ("Narxi soʻrov boʻyicha"). `true` — tours.json dagi narxlar chiqadi |
| `brand` | `theme_color`, logo fayllari, `og_image` (ijtimoiy tarmoqlar uchun 1200×630) |
| `hub` | Joʻnash shahri: `iata` (TAS), `name`, `lat`, `lon` — xarita markazi |
| `navigation` | Menyu tartibi: `home, tours, destinations, services, about, gallery, contacts` |
| `contacts.phone` | `+998507810550` (havola uchun) — **majburiy** |
| `contacts.phone_display` | `+998 50 781 05 50` (koʻrinadigan) |
| `contacts.telegram`, `instagram` | Foydalanuvchi nomi, `@` siz |
| `contacts.whatsapp` | Raqam (`+998...`). Kiritilsa, WhatsApp tugmalari paydo boʻladi |
| `contacts.email` | Kiritilsa, footer va aloqa sahifasida chiqadi |
| `contacts.city`, `address`, `hours` | Uch tilli. Manzil kiritilsa, schema.org ga ham qoʻshiladi |
| `contacts.map_embed_url` | Google/Yandex xarita "embed" havolasi (iframe). CSP avtomatik moslashadi |
| `contacts.map_link` | Embed oʻrniga oddiy "Xaritada ochish" havolasi |
| `social` | Qoʻshimcha tarmoqlar: `[{"type": "facebook", "label": "Facebook", "url": "https://..."}]` |
| `analytics` | `google_tag_id`, `yandex_metrica_id` |
| `lead_form.enabled` | Ariza formasi (PHP kerak). Standart: `false` |
| `images.hero`, `images.flight` | Bosh sahifa rasmlari |
| `images.story_a`, `images.story_b` | Bosh sahifadagi 3D hikoya boʻlimi rasmlari (tik va yotiq) |
| `hero_slides` | Bosh sahifa fonida almashib turadigan rasmlar: `[{"image": "...", "caption": {"uz": "Istanbul, Turkiya", ...}, "position": "50% 38%"}]`. `caption` va `position` ixtiyoriy |
| `hero_slide_seconds` | Har bir rasm necha soniya turadi (standart 6) |
| `welcome_popup` | Kirish oynasi ("bort chiptasi"): `enabled`, `delay_ms` (kechikish, ms), `slide_seconds` (yoʻnalishlar necha soniyada almashadi, standart 2), `destinations` (slug'lar roʻyxati, masalan `["turkiya", "baa", ...]`), `images` (ixtiyoriy: `{"slug": "rasm"}` — yoʻnalish rasmini almashtirish). Matnlar `destinations.json` dan: `to`, `short`, `places`, `season_short`, `iata`. Seansda bir marta chiqadi |

## company.json — kompaniya haqida

**Faqat tasdiqlangan maʼlumot.** Boʻsh maydon — saytda yashirin; `--demo` rejimida sariq "kutilmoqda" belgisi bilan koʻrinadi.

```json
{
  "name": "ConTuravia",
  "slogan":  { "uz": "Sayohatingiz — bizning masʼuliyatimiz!", "en": "...", "ru": "..." },
  "about":   { "uz": "Kompaniya haqida 2–4 gap...", "en": "...", "ru": "..." },
  "history": { "uz": "...", "en": "...", "ru": "..." },
  "mission": { "uz": "...", "en": "...", "ru": "..." },
  "founded_year": 2019,
  "legal_name": "\"CONTUR AVIA\" MChJ",
  "license": { "number": "T-0123", "issued_by": { "uz": "Turizm qoʻmitasi", "en": "...", "ru": "Комитет по туризму" }, "date": "2021-05-14" },
  "registration": { "inn": "123456789" },
  "stats": [ { "value": "3000+", "label": { "uz": "mijoz", "en": "...", "ru": "клиентов" } } ],
  "advantages": [ { "icon": "award", "title": { "uz": "...", "en": "...", "ru": "..." }, "text": { "uz": "...", "ru": "..." } } ],
  "team": [ { "name": "Dilnoza Karimova", "role": { "uz": "Menejer", "en": "...", "ru": "Менеджер" }, "photo": "assets/img/team/dilnoza.jpg" } ],
  "office_photos": [ "assets/img/office/1.jpg", { "image": "assets/img/office/2.jpg", "caption": { "uz": "Qabulxona", "en": "...", "ru": "Приёмная" } } ],
  "partners": [ { "name": "Turkish Airlines", "logo": "assets/img/partners/tk.svg", "url": "https://..." } ],
  "process": [ ...qadamlar ("Qanday ishlaymiz")... ],
  "package_includes": [ { "icon": "plane", "text": { "uz": "Aviabilet", "en": "...", "ru": "Авиабилет" } } ],
  "price_factors": { "uz": "Narxlar sana, aviakompaniya ... qarab belgilanadi.", "en": "...", "ru": "..." }
}
```

`slogan` — hero va "Biz haqimizda" sahifasida; `about` — bosh sahifadagi 3D hikoya boʻlimida (soʻzlar scroll bilan yonadi).
`package_includes` va `price_factors` — "Har bir turpaketda koʻrsatiladi" bloki (bosh sahifa, Tur paketlari, Biz haqimizda).

Litsenziya va yuridik nom kiritilsa: "Biz haqimizda" sahifasida "Rasmiy maʼlumotlar" bloki, footerda "Litsenziat" qatori va schema.org `legalName` paydo boʻladi.

## destinations.json — yoʻnalishlar

Birinchi 6 ta yoʻnalish (fayldagi tartibda) bosh sahifada va hero tablosida chiqadi.

| Maydon | Majburiy | Tavsif |
|---|---|---|
| `slug` | ✓ | URL: `turkiya` → `/turkiya/`. Kichik lotin harflari, raqam, `-`. Band nomlar: `turlar, yonalishlar, xizmatlar, biz-haqimizda, galereya, aloqa, ru, assets, api` |
| `name`, `short`, `about` | ✓ | Nomi, qisqa tavsif (kartada), batafsil matn |
| `image` | ✓ | Asosiy rasm |
| `to` | | "Turkiyaga" / "в Турцию" — sarlavhalarda |
| `iata` | | Asosiy aeroport kodi (IST) — dizayn elementi |
| `tags` | | Filtr: `sea`, `city`, `family`, `adventure` |
| `places` | | Mashhur joylar roʻyxati |
| `season`, `season_short` | | Mavsum matni va qisqa koʻrinishi ("May–oktabr") |
| `map` | | `{"lat": 41.0, "lon": 28.98, "label": "top"}` — xaritadagi nuqta; `label`: top/bottom/left/right |
| `gallery` | | Qoʻshimcha rasmlar (2+ boʻlsa sahifada galereya chiqadi) |
| `image_position` | | Mahalliy rasm kadri, masalan `"50% 32%"` (tik rasmda minora tepasi koʻrinsin) |
| `published` | | `false` — yashirish |

## tours.json — tur paketlari

| Maydon | Majburiy | Tavsif |
|---|---|---|
| `slug` | ✓ | URL: `/turlar/<slug>/` |
| `destination` | ✓ | `destinations.json` dagi slug |
| `title` | ✓ | Kamida bitta tilda. Qaysi tilda boʻlsa, oʻsha tilda sahifa yaratiladi |
| `nights` | ✓ | Kechalar (butun son) |
| `days` | | Kunlar |
| `image` | ✓ | Asosiy rasm |
| `city` | | Shahar |
| `summary`, `description` | | Qisqa va toʻliq tavsif (paragraflar orasida boʻsh qator: `\n\n`) |
| `price` | | Raqam. Yoʻq boʻlsa yoki `site.json → show_prices: false` boʻlsa — "Narxi soʻrov boʻyicha" |
| `currency` | narx bilan ✓ | `USD`, `EUR`, `UZS` |
| `price_basis` | narx bilan ✓ | `per_person` (1 kishi), `per_person_dbl` (2 kishilik xonada 1 kishi), `per_room`, `per_group`, `total` |
| `price_updated` | narx bilan ✓ | `YYYY-MM-DD` |
| `price_note` | | Narx haqida izoh |
| `departures` | | `["2026-12-06", ...]` — oʻtganlari avtomatik yashiriladi |
| `departure_note` | | Masalan "Har shanba" |
| `hotel` | | `hotels.json` dagi kalit |
| `room` | | Xona turi |
| `meal` | | `RO` ovqatsiz, `BB` nonushta, `HB` nonushta+kechki, `FB` toʻliq pansion, `AI` hammasi kiritilgan, `UAI` ultra |
| `includes`, `excludes`, `conditions` | | Roʻyxatlar (uch tilli) |
| `excursions` | | Qoʻshimcha ekskursiyalar roʻyxati |
| `payment_terms` | | Toʻlov va bron qilish shartlari roʻyxati |
| `itinerary` | | `[{"title": {...}, "text": {...}}]` — kunlik dastur |
| `gallery` | | Qoʻshimcha rasmlar |
| `featured` | | `true` — bosh sahifada koʻrsatiladi (eng koʻpi 3 ta) |
| `published` | | `false` — yashirish |

## hotels.json — mehmonxonalar

```json
"hotels": {
  "rixos-belek": {
    "name": "Rixos Premium Belek",
    "stars": 5,
    "city": { "uz": "Belek", "en": "...", "ru": "Белек" },
    "description": { "uz": "...", "en": "...", "ru": "..." },
    "features": { "uz": ["Xususiy plyaj", "Akvapark"], "en": ["..."], "ru": ["Собственный пляж", "Аквапарк"] },
    "images": ["assets/img/hotels/rixos-1.jpg"],
    "website": "https://..."
  }
}
```

## services.json — xizmatlar

`[{"icon": "plane", "title": {...}, "text": {...}, "details": {...}}]`. **Faqat haqiqatda koʻrsatiladigan xizmatlar.**
Masalan, viza yordami, transfer yoki ekskursiyalar kompaniya tomonidan tasdiqlansa qoʻshiladi.

Mavjud ikonlar: `plane, suitcase, bed, shield, passport` (viza), `bus` (transfer), `camera` (ekskursiya), `graduation` (oʻquvchilar), `globe, ticket, users, building, award, calendar, map, pin, phone, mail, check, info, sun, moon, utensils, star, telegram`.

## gallery.json — fotogalereya

```json
{
  "categories": { "beaches": { "uz": "Plyajlar", "en": "...", "ru": "Пляжи" }, ... },
  "items": [
    { "image": "assets/img/gallery/maldiv-1.jpg", "category": "beaches", "destination": "maldiv",
      "caption": { "uz": "Maldiv, 2026", "en": "...", "ru": "Мальдивы, 2026" }, "credit": "" }
  ]
}
```

`credit` — muallif ("Unsplash" yoki fotograf nomi). Oʻz suratlaringiz uchun boʻsh qoldiring.
Turkumlar: `travel` (sayohatlar), `hotels`, `beaches`, `cities`, `landmarks`. Rasm qaysi turkumda boʻlsa, oʻsha tugma chiqadi.

## reviews.json — sharhlar

```json
{ "name": "Dilnoza", "trip": { "uz": "Turkiya, 2026", "en": "...", "ru": "Турция, 2026" },
  "text": { "uz": "...", "en": "...", "ru": "..." }, "date": "2026-07-10", "photo": "", "consent": true }
```

`consent: true` — mijoz yozma ruxsat bergan. Busiz sharh **koʻrsatilmaydi**. Soxta sharh, ism yoki reyting kiritmang.
Sharh bitta tilda boʻlsa, `text` ni oddiy matn qilib yozish mumkin.

## faq.json — savol-javoblar

`[{"q": {...}, "a": {...}}]`. Javobi yoki tarjimasi boʻsh savol koʻrsatilmaydi.
Bosh sahifada chiqadi va FAQPage schema.org sifatida belgilanadi.
