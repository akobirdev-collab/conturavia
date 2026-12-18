<div align="center">

<img src="src/assets/img/logo.svg" alt="ConTur logo" height="64">

# ConTuravia — Travel Agency Website

**Production website for a travel agency in Tashkent, Uzbekistan**

[![Live](https://img.shields.io/badge/Live-conturavia.uz-FE6A00?style=for-the-badge&logo=googlechrome&logoColor=white)](https://conturavia.uz)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![PHP](https://img.shields.io/badge/PHP-777BB4?style=for-the-badge&logo=php&logoColor=white)

🌐 **[conturavia.uz](https://conturavia.uz)** &nbsp;·&nbsp; 🇺🇿 O'zbekcha · 🇬🇧 English · 🇷🇺 Русский

</div>

![ConTuravia home page](docs/screenshots/home.jpg)

## ✨ Overview

ConTuravia is a real, live website built for a travel agency: destinations, tour packages, services, company info, photo gallery and contacts — in **three languages**. Visitors contact the agency via phone, Telegram or WhatsApp.

Instead of a heavy CMS, the site is produced by a **custom Python static site generator**: all content lives in JSON files and one command builds **51 fast, SEO-ready HTML pages**.

| Desktop | Mobile | Welcome "boarding pass" |
|---|---|---|
| ![Destinations](docs/screenshots/destinations.jpg) | <img src="docs/screenshots/home-mobile.jpg" width="190" alt="Mobile"> | ![Welcome dialog](docs/screenshots/welcome.jpg) |

## 🚀 Key features

- 🌍 **Multilingual** — Uzbek, English and Russian with `hreflang` and a language switcher
- 🐍 **Custom static site generator** — Python 3 (standard library only), JSON data with validation, `--check`, `--strict`, `--demo` build modes
- ⚡ **Fast & dependency-free frontend** — semantic HTML5, modular CSS design system, vanilla JavaScript, self-hosted fonts, responsive WebP images
- 🔎 **SEO** — schema.org (TravelAgency, BreadcrumbList, TouristDestination, FAQPage), sitemap, robots, canonical URLs, Open Graph
- ♿ **Accessibility** — keyboard navigation, ARIA, reduced-motion support, automated a11y checks
- 🎬 **Motion** — 3D/scroll animations, rotating hero, animated route map from Tashkent, "boarding pass" welcome dialog
- 🔐 **Security** — Content-Security-Policy via `.htaccess`, no inline scripts; optional PHP lead form → Telegram bot with origin check, honeypot and rate limiting (token stored **only on the server**, never in git)
- 🧪 **Tested** — link/SEO/a11y checker, PHP tests, browser tests across 8 screen widths

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| Content | JSON (`src/data/`) |
| Generator | Python 3.8+ (`src/sitegen/`) |
| Frontend | HTML5, CSS3 (custom properties, design tokens), vanilla JS |
| Backend (optional) | PHP 8 → Telegram Bot API |
| Hosting | Apache / cPanel, HTTPS, `.htaccess` |
| Testing | Python checker, Bash + PHP tests, Playwright (Node.js) |

## ⚡ Quick start

```bash
python3 src/build.py                     # builds the site into dist/
cd dist && python3 -m http.server 8000   # open http://localhost:8000
```

## 👨‍💻 Author

Designed and developed by **[Akobir Temirov](https://github.com/akobirdev-collab)** — Full Stack Engineer.

---

<details>
<summary>🇺🇿 <b>To'liq texnik hujjat (o'zbekcha)</b></summary>

<br>

## ConTur — turagentlik sayti (UZ / EN / RU)

Turagentlikni tanishtiruvchi statik sayt: yoʻnalishlar, tur paketlari, xizmatlar, kompaniya haqida, fotogalereya va aloqa.
Bronlash, onlayn toʻlov va foydalanuvchi kabineti **yoʻq** — mijoz telefon, Telegram yoki WhatsApp orqali bogʻlanadi.

## Texnologiyalar

| Qism | Nima |
|---|---|
| Maʼlumotlar | JSON (`src/data/`) |
| Generator | Python 3.8+ (faqat standart kutubxona, oʻrnatish shart emas) |
| Sahifalar | Statik HTML5, CSS3 (oʻzgaruvchilar), JavaScript (kutubxonasiz) |
| Ariza formasi (ixtiyoriy, oʻchiq) | PHP 8+ → Telegram bot |
| Shrift | Manrope (Google Fonts, lotin + kirill) |

## Tez boshlash

```bash
python3 src/build.py                     # dist/ — tayyor sayt
cd dist && python3 -m http.server 8000   # brauzerda: http://localhost:8000
```

`dist/index.html` ni ikki marta bosib ochish ham mumkin (havolalar avtomatik moslashadi), lekin `http.server` orqali tekshirish ishonchliroq.

### Buyruqlar

| Buyruq | Vazifasi |
|---|---|
| `python3 src/build.py` | Saytni `dist/` ga yigʻadi (hostingga shu papka) |
| `python3 src/build.py --check` | Faqat maʼlumotlarni tekshiradi, fayl yozmaydi |
| `python3 src/build.py --demo` | Namunaviy tur paketlari bilan `preview/` ga yigʻadi. Yetishmayotgan maʼlumotlar sariq belgi bilan koʻrinadi. **Hostingga yuklamang** |
| `python3 src/build.py --presentation` | Taqdimot uchun toza demo: namunaviy turlar bilan, ichki belgilarsiz → `taqdimot/`. `index.html` ni ikki marta bosib ochiladi. **Hostingga yuklamang** |
| `python3 src/build.py --online` | Onlayn demo (Claude artifact hostingi) uchun: havolalar aniq `index.html` ga, faqat loyiha ichidagi rasmlar (tashqi CDN u yerda bloklanadi) → `online/` |
| `python3 src/build.py --url https://conturavia.uz` | Domenni vaqtincha berib, canonical/hreflang/sitemap ni tekshirish |
| `python3 src/build.py --strict` | Ogohlantirishlarni ham xato deb hisoblaydi |
| `python3 src/tools/check_site.py` | `dist/` dagi ichki havolalar, rasmlar, SEO teglari, qulaylik (nomsiz tugma, sarlavha tartibi, yorliqsiz maydon, aria havolalari) |
| `bash tests/run_all.sh` | **Hamma tekshiruv**: 4 rejimda build, statik tekshiruv (havolalar, SEO, qulaylik), PHP, brauzer testlari (Playwright kerak). `--perf` — kadr tezligi ham |
| `node tests/browser.test.js <url> <papka>` | Faqat asosiy brauzer testlari: filtr, saralash, lightbox, menyu va h.k. |
| `python3 src/tools/fetch_images.py` | Unsplash rasmlarini lokal WebP ga yuklab oladi (internet kerak) |
| `python3 src/tools/optimize_images.py <papka>` | Oʻz rasmlaringizdan WebP variantlar yasaydi (Pillow kerak) |

Har oʻzgarishdan keyin `python3 src/build.py` ni qayta ishga tushiring. `dist/` ni qoʻlda tahrirlamang — u har safar qaytadan yaratiladi.

## Tuzilma

```
src/
  build.py                ← yigʻuvchi (CLI)
  sitegen/                ← generator modullari
    core.py               ← manzillar, tarjima, formatlash, rasmlar, ikonlar
    data.py               ← JSON yuklash va validatsiya
    layout.py             ← <head>, header, footer, breadcrumbs, mobil panel
    components.py         ← kartalar, FAQ, galereya, aloqa bloklari
    pages.py              ← barcha sahifalar
    seo.py                ← schema.org, sitemap, robots, manifest
    mapgen.py             ← "Toshkentdan yoʻnalishlar" xaritasi
    artgen.py             ← surat yoʻq joy uchun bir xil uslubdagi illyustratsiyalar (SVG)
  data/
    site.json             ← sayt sozlamalari, aloqa, menyu, analitika
    company.json          ← kompaniya haqida (tarix, litsenziya, jamoa, hamkorlar…)
    destinations.json     ← davlatlar (yoʻnalishlar)
    tours.json            ← tur paketlari
    hotels.json           ← mehmonxonalar
    services.json         ← xizmatlar
    gallery.json          ← fotogalereya
    reviews.json          ← mijozlar sharhlari
    faq.json              ← savol-javoblar
    i18n/uz.json, en.json, ru.json ← interfeys matnlari (kalitlar bir xil)
    demo/                 ← faqat --demo uchun namunaviy turlar (toʻqib chiqarilgan)
  assets/
    css/01-…13-*.css      ← dizayn tizimi (build bitta style.css ga birlashtiradi)
    js/01-…09-*.js        ← skript modullari (build bitta main.js ga birlashtiradi); js/boot/ — <head> dagi kichik skript
    img/own/              ← kompaniya bergan suratlar (+ WebP variantlar)
    img/                  ← logo, favicon, QR-kodlar, og-image
  api/                    ← ariza formasi backendi (PHP, oʻchiq)
  tools/                  ← yordamchi skriptlar
  htaccess.txt            ← Apache sozlamalari (dist/.htaccess boʻlib chiqadi)
docs/
  DATA.md                 ← BARCHA JSON maydonlari va namunalar
  AUDIT.md                ← boshlangʻich holat va yakuniy tahlil (sifat koʻrsatkichlari, egasidan kerakli maʼlumotlar)
  REPORT.md               ← oʻzgarishlar tarixi
tests/
  run_all.sh              ← hamma tekshiruvlar bitta buyruq bilan
  browser.test.js, features.test.js, file.test.js, online.test.js, overflow.test.js, perf.js
  php_lead.test.sh        ← api/lead.php himoyasi
  serve_online.py         ← onlayn koʻrinishni (qatʼiy CSP) taqlid qiluvchi server
dist/                     ← tayyor sayt (hostingga)
taqdimot/, online/, preview/ ← demo yigʻmalar (hostingga yuklanmaydi)
```

## Sahifalar (har biri UZ, EN va RU)

| Sahifa | UZ | EN | RU |
|---|---|---|---|
| Bosh sahifa | `/` | `/en/` | `/ru/` |
| Tur paketlari | `/turlar/` | `/en/turlar/` | `/ru/turlar/` |
| Tur (batafsil) | `/turlar/<slug>/` | `/en/turlar/<slug>/` | `/ru/turlar/<slug>/` |
| Yoʻnalishlar | `/yonalishlar/` | `/en/yonalishlar/` | `/ru/yonalishlar/` |
| Davlat sahifasi | `/turkiya/` … | `/en/turkiya/` … | `/ru/turkiya/` … |
| Xizmatlar | `/xizmatlar/` | `/en/xizmatlar/` | `/ru/xizmatlar/` |
| Biz haqimizda | `/biz-haqimizda/` | `/en/biz-haqimizda/` | `/ru/biz-haqimizda/` |
| Fotogalereya | `/galereya/` | `/en/galereya/` | `/ru/galereya/` |
| Aloqa | `/aloqa/` | `/en/aloqa/` | `/ru/aloqa/` |
| 404 | `/404.html` | — | — |

Til headerdagi **UZ ▾** menyusidan tanlanadi (telefonda menyu ichida ham bor). Yonida Instagram va Telegram belgilari.

## Maʼlumotlarni oʻzgartirish

Asosiy qoida: **boʻsh maydon saytda koʻrinmaydi.** Soxta raqam, sharh yoki litsenziya kiritmang — maydonni boʻsh qoldiring.
Barcha maydonlar va namunalar: [`docs/DATA.md`](docs/DATA.md).

### Yangi tur paketi qoʻshish

1. Mehmonxona boʻlsa — `src/data/hotels.json` ga qoʻshing (kalit: lotincha, masalan `"rixos-belek"`).
2. `src/data/tours.json` → `"tours": [...]` ichiga yangi obyekt qoʻshing. Eng oddiy variant:

```json
{
  "slug": "antaliya-7-kecha-iyun",
  "destination": "turkiya",
  "city": { "uz": "Antaliya", "ru": "Анталья" },
  "title": { "uz": "Antaliya: 7 kecha, hammasi kiritilgan", "ru": "Анталья: 7 ночей, всё включено" },
  "nights": 7,
  "days": 8,
  "price": 650,
  "currency": "USD",
  "price_basis": "per_person_dbl",
  "price_updated": "2026-11-20",
  "meal": "AI",
  "hotel": "rixos-belek",
  "image": "assets/img/tours/antaliya.jpg"
}
```

3. `python3 src/build.py --check` → xato boʻlmasa `python3 src/build.py`.

Toʻliq namuna (dastur, kiradigan/kirmaydigan xizmatlar, shartlar, sanalar, galereya): `src/data/demo/tours.json`.
`python3 src/build.py --demo` bilan qanday koʻrinishini oldindan koʻrish mumkin.

- `price` — faqat raqam (`650`, qoʻshtirnoqsiz). Narx nomaʼlum boʻlsa `price` ni yozmang → "Narxi soʻrov boʻyicha".
- `price_updated` majburiy (narx boʻlsa). 45 kundan eski boʻlsa build ogohlantiradi.
- Oʻtib ketgan `departures` sanalari avtomatik yashiriladi.
- `"published": false` — turni oʻchirmasdan yashirish.
- Tur faqat bitta tilda boʻlsa (masalan `title.ru` yoʻq) — sahifa faqat shu tilda yaratiladi, notoʻgʻri havola chiqmaydi.

### Yangi davlat (yoʻnalish) qoʻshish

`src/data/destinations.json` ga obyekt qoʻshing (namuna — mavjud "turkiya"). Majburiy: `slug`, `name`, `short`, `about`, `image` (UZ va RU).
Ixtiyoriy: `iata` (aeroport kodi), `season`, `season_short`, `places`, `tags`, `map` (`lat`, `lon` — xaritadagi nuqta).
Sahifa avtomatik yaratiladi: `/<slug>/` va `/ru/<slug>/`; menyu, footer, xarita va forma roʻyxatiga ham qoʻshiladi.

### Rasm qoʻshish

1. Faylni `src/assets/img/own/` ichiga qoʻying (masalan `src/assets/img/own/maldiv.jpg`; kengligi kamida 1600 px boʻlsa yaxshi).
2. `python3 src/tools/optimize_images.py src/assets/img/own/maldiv.jpg` — WebP variantlar (480–1600 px) yasaladi, sayt tezlashadi.
3. JSON da yoʻlni yozing: `"image": "assets/img/own/maldiv.jpg"` va kerak boʻlsa kadrlash nuqtasi `"image_position": "50% 40%"` (asosiy obyekt tor kartada ham koʻrinsin).
4. Fotogalereyaga ham qoʻshish: `gallery.json → items` (`category`, `destination`, uch tilda `caption`).

Surat boʻlmagan yoʻnalishda (yoki onlayn koʻrinishda tashqi rasm bloklanganda) oʻrniga shu davlatning illyustratsiyasi chiqadi — surat qoʻyilgach u avtomatik almashadi.

Katta asl fayllarni `src/assets/img/originals/` da saqlang — ular `dist/` ga koʻchirilmaydi.

> **Muhim:** `own/` dagi suratlarni kompaniya egasi bergan (Istanbul, mehmonxona, Dubay, Gruziya, Ar-Riyod, Tailand ×2, Parij, Antaliya). Ular internetdan olinganga oʻxshaydi — saytni ishga tushirishdan oldin **foydalanish huquqini tekshiring**. Qolgan suratlar — Unsplash'dan **vaqtinchalik namunaviy** rasmlar (galereyada "Foto: Unsplash" deb belgilangan).

### Tilni yangilash

- Interfeys matnlari (tugmalar, sarlavhalar, meta): `src/data/i18n/uz.json`, `en.json` va `ru.json`. Kalitlar uchala faylda bir xil boʻlishi shart — build tekshiradi.
- Kontent matnlari (davlat, tur, FAQ…) — har bir maydon ichida `{"uz": "...", "en": "...", "ru": "..."}`.
- Oʻzbekcha yozuvda `ʻ` (oʻ, gʻ) va `ʼ` (tutuq belgisi) ishlatiladi.

## Hostingga joylashtirish

Hostingga **faqat `dist/` papkasining ichidagi fayllar** yuklanadi (`.htaccess` ham — u yashirin fayl).
Batafsil qoʻllanma (aHOST cPanel, DNS, SSL, Search Console, Yandex): "CONTURAVIA — ishga tushirish qoʻllanmasi".

1. Domen: `src/data/site.json` → `"url": "https://conturavia.uz"` (kiritilgan) → `python3 src/build.py`. Canonical, hreflang, og:url, `sitemap.xml` va `.htaccess` dagi asosiy domen shundan olinadi.
2. **cPanel / Apache:** `dist/` ichidagi hamma narsani `public_html` ga yuklang. `.htaccess`: HTTPS ga va `www` siz domenga bitta 301 yoʻnaltirish, `/index.html` → `/`, 404 sahifa, kesh, siqish, xavfsizlik sarlavhalari (CSP, HSTS), `.git`/`.env`/zaxira fayllarni yopish. **SSL sertifikat chiqmasdan oldin** yuklasangiz, `.htaccess` dagi 6 ta HTTPS qatorini vaqtincha `#` bilan oʻchiring.
3. **Netlify / Vercel / GitHub Pages / Cloudflare Pages:** `dist/` ni joylang. `.htaccess` u yerda ishlamaydi (404 avtomatik `404.html`); PHP ham ishlamaydi — forma oʻchiq qolsin.
4. Google Search Console va Yandex Webmaster'ga `https://conturavia.uz/sitemap.xml` ni yuboring.

Shrift (Manrope) `assets/fonts/` dan yuklanadi — Google Fonts'ga soʻrov yoʻq (litsenziya: `assets/fonts/OFL.txt`).

## Ariza formasi (ixtiyoriy)

Hozir **oʻchiq**. Bu bronlash emas — faqat "menga qoʻngʻiroq qiling" soʻrovi Telegram'ga keladi. Yoqish uchun:

1. @BotFather'da bot yarating, tokenni oling; arizalar keladigan chat ID ni oling.
2. `src/api/config.example.php` ni **`conturavia-config.php`** nomi bilan **public_html dan tashqariga** (`/home/<login>/conturavia-config.php`) yuklang va `bot_token`, `chat_id` ni kiriting. Fayl huquqi — 600. Token hech qachon `dist/`, ZIP yoki gitga tushmaydi.
3. `site.json` → `"lead_form": { "enabled": true }` → build → `dist/` ni qayta yuklang (`api/lead.php` qoʻshiladi).

Himoya: Origin/Referer tekshiruvi (boshqa saytdan yuborib boʻlmaydi), honeypot, vaqt belgisi, IP-limit (10 daqiqada 5 ta), bir raqamdan 10 daqiqada takroriy ariza yuborilmaydi, telefon (+998 — 12 raqam) va maydon tekshiruvi, soʻrov hajmi cheklovi, `api/` da `lead.php` dan boshqa hamma narsa yopiq. Test: `bash tests/php_lead.test.sh`.

## Bosh sahifa: fon rasmlari, kirish oynasi, narxlar

- **Fon rasmlari almashib turadi** — `site.json` → `hero_slides` (rasm, joy nomi, kadrlash nuqtasi) va `hero_slide_seconds` (standart 6 soniya). Rasm sekin yaqinlashadi (Ken Burns), keyingisi yumshoq almashadi; pastda nuqtalar (faol nuqta vaqtni koʻrsatadi), joy nomi va pauza tugmasi. Birinchi rasm darhol, qolganlari navbati kelganda yuklanadi; ochilmagan rasm tashlab ketiladi. Sahifa yashirilganda, hero ekrandan chiqqanda yoki oyna ochiq paytda toʻxtaydi.
- **Kirish oynasi ("bort chiptasi")** — `site.json` → `welcome_popup`: `destinations` (qaysi yoʻnalishlar, tartib bilan), `slide_seconds` (standart 2), `delay_ms`, `images` (ixtiyoriy: yoʻnalish rasmini almashtirish, masalan `{"baa": "assets/img/own/dubai.jpg"}`). Bosh sahifaga kirgandan ~2 soniya keyin xiralashgan fon ustida chiqadi, brauzer seansida **bir marta**. Ichida yoʻnalishlar har 2 soniyada almashadi: rasm, TAS → aeroport kodi (tablo harflaridek almashadi), "Turkiyaga sayohat" sarlavhasi, shaharlar, mavsum va shu davlat sahifasiga "Batafsil" havolasi — hammasi `destinations.json` dan olinadi. Yuqoridagi chiziqlar vaqtni koʻrsatadi (bosib tanlash mumkin), chiptadagi samolyot TAS dan manzilga uchadi. Toʻxtaydi: sichqoncha tugmalar ustida, pauza tugmasi, telefonda rasmni bosib turish, klaviatura fokusi. Rasm ochilmasa (internet yoʻq) — oʻrnida xaritada Toshkentdan yoʻnalish koʻrinadi. Esc, ✕, "Keyinroq koʻraman" yoki fonni bosish bilan yopiladi. Oʻchirish: `"enabled": false`.
- **Narxlar koʻrsatilmaydi** — `site.json` → `"show_prices": false`. Tur kartalari va sahifalarida "Narxi soʻrov boʻyicha", narx boʻyicha saralash va schema.org `Offer` yoʻq. Narxlarni qaytarish: `true` (tours.json dagi narxlar ishlatiladi).

## Animatsiyalar (3D va scroll)

Kutubxonasiz, faqat CSS `transform`/`opacity` + kichik JS (`src/assets/js/07-motion.js`, `boot/boot.js`):

- **Hero:** sarlavha harflari 3D aylanib chiqadi, fon va tablo sichqonchaga qarab siljiydi (parallaks), samolyot (yuqoridan koʻrinish, ConTur rangli dum, dvigatellar ortidan kondensat izlari) uchib keladi; pastga aylantirganda sarlavha qatorlari ikki tomonga ajraladi, samolyot kattalashib uchib ketadi.
- **Katta matn lentasi:** slogan va yoʻnalishlar scroll bilan qarama-qarshi tomonga siljiydi.
- **3D hikoya boʻlimi** (Apple saytlaridagi kabi "yopishqoq"): rasmlar 3D burilib joyiga keladi, bilet aylanadi, matn soʻzma-soʻz yonadi.
- **Kartalar:** sichqoncha bilan 3D egiladi va yaltiraydi; scroll'da navbatma-navbat pastdan burilib chiqadi.
- **Xarita:** qoʻnayotgan samolyotdan koʻrinishdek egilib ochiladi, marshrutlar chiziladi.
- Sarlavhalar soʻzma-soʻz chiqadi; davlat sahifasida rasm parallaksi.

Telefonlarda yengillashtirilgan (sichqoncha effektlari va "yopishqoq" boʻlim oʻchadi). Tizimda "kamroq harakat" yoqilgan boʻlsa — hammasi oʻchadi, sayt oddiy holatda koʻrinadi.

**Illyustratsiyalar (surat boʻlmagan joyda):** har bir yoʻnalish uchun bir xil uslubdagi SVG manzara (`src/sitegen/artgen.py` → `assets/img/art/<slug>.svg`): toʻq koʻk osmon va toʻq sariq ufq (Istanbul suratiga mos), toʻq koʻk siluetlar — Burj Xalifa, Sameba sobori va Kavkaz, Jidda favvorasi, Tailand ibodatxonasi va qoyalar, Eyfel minorasi va Praga, Maldiv villalari, piramidalar, Xalong qoyalari va junka, Petronas minoralari — iliq chiroqlar, suvda quyosh aksi. Ular **faqat haqiqiy surat ochilmaganda** chiqadi (onlayn koʻrinishda tashqi rasmlar bloklanadi; internet yoʻq boʻlsa ham). Kompaniyaning oʻz suratlari `destinations.json → image` ga qoʻyilsa, avtomatik ularning oʻrnini egallaydi. Galereyada illyustratsiya ishlatilmaydi — u yerda faqat haqiqiy suratlar.

**Tezlik (qotmasligi uchun):** scroll bilan bogʻliq harakatlarda CSS `transition` yoʻq (kechikish va "sudralish" boʻlmaydi), sichqoncha parallaksi JS da yumshatiladi; telefon va sensorli ekranlarda harakatlanayotgan fon ustidagi `backdrop-filter` (xira oyna) oʻchiriladi; kirish oynasining xira foni jonli blur emas — hero rasmining bir marta xiralashtirilgan nusxasi. Oʻlchov (Chromium, Pixel 5, CPU 4× sekinlashtirilgan): kirish animatsiyasi, slayder va butun sahifa scrolli — ~60 kadr/s.

## Analitika

`site.json` → `analytics.google_tag_id` (`G-XXXX`) yoki `yandex_metrica_id`. Kiritilmasa hech narsa yuklanmaydi.
Telefon, Telegram, Instagram, WhatsApp tugmalarini bosish `contact_click` hodisasi sifatida avtomatik hisoblanadi.

</details>
