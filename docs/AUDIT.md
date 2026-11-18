# ConTur — texnik audit

1-qism — qayta ishlashdan oldingi holat (2026-11-14). 2-qism — yakuniy tahlil (2026-11-18).

## 1-qism. Boshlangʻich holat

Sana: 2026-11-14. Tekshirilgan arxiv: `contur-sayt.zip` (50 fayl, 1,2 MB).

### 1. Arxitektura

| Qism | Holat |
|---|---|
| `src/data.json` | Barcha matn (UZ/RU), 7 yoʻnalish, 4 xizmat, 4 qadam, 6 FAQ (1 tasi javobsiz), UI tarjimalari. `offers`, `reviews`, `stats`, `about` — **boʻsh**. |
| `src/build.py` | 726 qator, faqat standart kutubxona. Bosh sahifa + 7 yoʻnalish sahifasi × 2 til + 404 = 17 sahifa. Boʻsh maydonlarni yashiradi, ogohlantirish chiqaradi. |
| `src/assets/css/style.css` | 594 qator, CSS oʻzgaruvchilar (`--navy #00408B`, `--orange #FE6A00`), Manrope shrifti. |
| `src/assets/js/main.js` | Kutubxonasiz: menyu, scroll reveal, yoʻnalish filtri, forma, analitika. |
| `src/api/lead.php` | Ariza formasi → Telegram bot. Token serverda (`config.php`), honeypot, IP-limit. Forma `lead_form.enabled=false` — oʻchiq. |
| `src/tools/fetch_images.py` | Unsplash rasmlarini lokal WebP qilib yuklash. |
| `dist/` | Tayyor sayt (17 sahifa). |

Tillar: UZ (`/`), RU (`/ru/`). Rasmlar: Unsplash CDN (vaqtinchalik, kompaniyaning oʻz rasmlari emas).

### 2. Ishlayotgan va saqlab qolinadigan funksiyalar

- UZ/RU sahifalari, `hreflang`, canonical (domen kiritilsa), sitemap, robots.
- Boʻsh maʼlumotni yashirish tamoyili (soxta maʼlumot chiqmaydi).
- schema.org: TravelAgency, FAQPage, BreadcrumbList.
- Telegram/telefon/Instagram tugmalari analitikasi (`data-track`).
- `file://` orqali ochganda havolalarni toʻgʻrilash.
- PHP forma himoyasi (oʻchiq holatda qoladi).
- `prefers-reduced-motion`, skip-link, `<details>` FAQ.

### 3. Kamchiliklar

**Tuzilma va kontent**
1. Alohida sahifalar yoʻq: Tur paketlari, Yoʻnalishlar, Xizmatlar, Biz haqimizda, Fotogalereya, Aloqa — hammasi bosh sahifadagi langarlar (`#services`).
2. Tur paketlari uchun maʼlumot modeli juda sodda (`offers`: sarlavha, narx matn sifatida). Mehmonxona, ovqatlanish, kiradigan/kirmaydigan xizmatlar, dastur, sana, valyuta yoʻq; narx raqam emas — saralab boʻlmaydi.
3. Tur batafsil sahifasi, katalog filtri va saralash yoʻq.
4. Fotogalereya va lightbox yoʻq.
5. Interaktiv xarita yoʻq.
6. "Biz haqimizda" uchun tuzilma yoʻq (tarix, missiya, jamoa, hamkorlar, litsenziya).
7. Bitta katta `data.json` (500 qator) — kontent va interfeys tarjimalari aralash.

**Generator**
8. JSON xatolarida tushunarsiz Python traceback chiqadi.
9. Maʼlumot validatsiyasi deyarli yoʻq (faqat slug takrori va offer → destination).
10. UI kaliti yetishmasa `KeyError` bilan yiqiladi; UZ/RU kalitlari mosligi tekshirilmaydi.
11. JSON-LD ichida `</script>` ketma-ketligi ekranlanmaydi (nazariy XSS).

**Dizayn / UX**
12. Header faqat bosh sahifa langarlariga olib boradi; aktiv sahifa koʻrsatkichi faqat scroll boʻyicha.
13. Mobil ekranda pastki aloqa paneli yoʻq (faqat suzuvchi Telegram tugmasi).
14. "Flight" bannerida cheksiz aylanuvchi samolyot animatsiyasi (`repeatCount="indefinite"`) va cheksiz shtrix animatsiyasi — topshiriq talabiga zid.
15. Hero kompaniya positsiyasini koʻrsatadi, lekin katta turistik rasm yoʻq (rasm oʻngda kichik kartada).

**SEO**
16. `site.url` boʻsh — canonical, hreflang, sitemap yaratilmaydi (domen kiritilishi kerak).
17. Twitter title/description, `og:image` sahifaga mos emas; TouristDestination schema yoʻq.

**Xavfsizlik**
18. Tashqi havolalarda `noreferrer` yoʻq.
19. `lead.php`: `ts` maydoni yuborilmasa "juda tez" tekshiruvi oʻtkazib yuboriladi.
20. Inline `<script>` (analitika) — CSP qoʻyib boʻlmaydi.

### 4. Qaror

Arxitektura (Python → statik HTML, kutubxonasiz) **saqlanadi** — u yetarli, tez va hostingga oddiy. Framework'ga koʻchirilmaydi. Generator modullarga boʻlinadi, maʼlumotlar mantiqiy JSON fayllarga ajratiladi, yangi sahifalar qoʻshiladi.

---

## 2-qism. Yakuniy tahlil (2026-11-18)

### 2.1. Nima tayyor

| Yoʻnalish | Holat |
|---|---|
| Sahifalar | Bosh sahifa, Tur paketlari (katalog: davlat filtri, saralash), tur sahifasi, Yoʻnalishlar, 10 ta davlat sahifasi, Xizmatlar, Biz haqimizda, Fotogalereya (turkum filtri, lightbox), Aloqa, 404 — **3 tilda** (UZ `/`, EN `/en/`, RU `/ru/`) |
| Yigʻish rejimlari | `dist/` (hosting, 52 sahifa), `preview/` (demo + yetishmayotgan maʼlumot belgilari), `taqdimot/` (ikki marta bosib ochiladi), `online/` (havola orqali, qatʼiy CSP) — 63–64 sahifa |
| Dizayn va harakat | Dizayn tizimi (tokenlar), 3D/scroll animatsiyalar, almashadigan fon (8 surat), "bort chiptasi" kirish oynasi (6 davlat, 2 soniyada), yangi samolyot, xarita, illyustratsiyalar toʻplami (surat yoʻq joyda) |
| Siyosat | Onlayn bron/toʻlov/kabinet yoʻq; narxlar koʻrsatilmaydi (`show_prices: false`); soxta maʼlumot yoʻq — boʻsh maydonlar yashiriladi va build ogohlantiradi |
| SEO | title/description, Open Graph, Twitter, hreflang + canonical + sitemap (domen kiritilganda), schema.org: TravelAgency, WebSite, TouristDestination, BreadcrumbList, FAQPage (faqat javobi bor savollar) |
| Xavfsizlik | Avtomatik CSP (`.htaccess`), inline skript yoʻq, tashqi havolalar `noopener`, bot tokeni faqat serverda (`api/config.php`, gitda yoʻq), forma: POST, honeypot, vaqt belgisi, IP-limit, Origin tekshiruvi |
| Qulaylik | Klaviatura (skip-link, fokus tuzogʻi menyu/oyna/lightboxda), `prefers-reduced-motion`, aria-nomlar, sarlavhalar tartibi, kontrast |

### 2.2. Sifat koʻrsatkichlari

| Koʻrsatkich | Qiymat |
|---|---|
| CSS / JS (gzip) | 17,8 KB / 12,4 KB (+ 0,3 KB boot) — kutubxonasiz |
| Bosh sahifa HTML (gzip) | 14 KB |
| Kadr tezligi (Chromium, Pixel 5, CPU 4× sekin) | kirish oynasi 56, fon slayderi 60, butun sahifa scrolli 60 kadr/s |
| Statik tekshiruv (`check_site.py`) | 4 rejim × 52–64 sahifa: buzilgan havola/rasm, takroriy id, SEO teglari, JSON-LD, nomsiz tugma/havola, sarlavha tartibi, yorliqsiz maydon, aria havolalari — **0 xato** |
| Brauzer testlari | browser 42, features 59, file:// 16, online 19, overflow 8 kenglik × 12 sahifa, PHP 7 — **hammasi oʻtadi** (`bash tests/run_all.sh`) |

### 2.3. Ushbu bosqichda yakunlangan ishlar

- **Qulaylik:** tur paketlari sahifasida sarlavha tartibi tuzatildi (h1 → h2); xarita nuqtalariga aniq nom (`aria-label`); `check_site.py` ga qulaylik tekshiruvlari qoʻshildi (nomsiz tugma/havola, sarlavha sakrashi, yorliqsiz maydon, mavjud boʻlmagan aria-id).
- **Fotogalereya:** kompaniya bergan 7 ta surat galereyaga qoʻshildi (uch tilda izoh, turkum, davlat) — davlat sahifalarida ham "Suratlar" boʻlimi toʻldi. Galereya 14 → 21 surat.
- **Forma backendi:** `lead.php` endi inglizcha (EN) arizani ham toʻgʻri belgilaydi.
- **Kod tozaligi:** ishlatilmaydigan CSS (`btn--ink`, `header__cta`) va funksiya (`artgen.karst`) olib tashlandi; HTML atributi qoʻshtirnoqqa olindi.
- **Testlar loyihaga koʻchirildi:** vaqtinchalik skriptlar `tests/` ga — bitta `run_all.sh` bilan; test rasmlari internet talab qilmaydi; galereya soni maʼlumotdan olinadi (surat qoʻshilsa test buzilmaydi); PHP himoya testi qoʻshildi.
- **Onlayn koʻrinish:** `check_site.py` endi `online/index.html` qism (fragment) ekanini biladi.

### 2.4. Faqat kompaniya egasi bera oladigan maʼlumotlar

Bular saytda **ataylab** yoʻq (oʻylab topilmaydi). Kiritilishi bilan avtomatik koʻrinadi:

| # | Maʼlumot | Qayerga | Natija |
|---|---|---|---|
| 1 | Domen (masalan `https://contur.uz`) | `site.json → url` | canonical, hreflang, sitemap.xml, og:image |
| 2 | Ofis manzili, ish vaqti, xarita havolasi | `site.json → contacts.address / hours / map_embed_url / map_link` | Aloqa sahifasi, footer, schema.org |
| 3 | Haqiqiy tur paketlari (davlat, mehmonxona, ovqatlanish, transfer, sanalar) | `tours.json`, `hotels.json` | Katalog va tur sahifalari (hozir hostingda "menejerdan soʻrang" bloki) |
| 4 | "Toʻlov qanday amalga oshiriladi?" javobi (3 tilda) | `faq.json` | Savol saytda chiqadi |
| 5 | Kompaniya tarixi, missiyasi, yuridik nomi, litsenziya raqami | `company.json` | "Biz haqimizda", footer, schema.org |
| 6 | Maldiv, Misr, Vyetnam, Malayziya suratlari; Jidda surati; Parij va Gruziyaning kattaroq (≥1600 px) varianti | `assets/img/own/` + `destinations.json` | Illyustratsiya oʻrniga haqiqiy surat |
| 7 | Suratlardan foydalanish huquqi (Ar-Riyod suratida manba belgisi bor) | — | Huquqiy xavfsizlik |
| 8 | Telegram bot tokeni va chat ID (ariza formasi uchun), PHP xosting | `src/api/config.php`, `site.json → lead_form.enabled: true` | Saytdagi ariza formasi |
| 9 | Facebook / YouTube / WhatsApp (boʻlsa) | `site.json → social`, `contacts.whatsapp` | Header va footer belgilari |
| 10 | Google Analytics / Yandex Metrica ID | `site.json → analytics` | Statistika |
| 11 | Mijozlar sharhlari (roziligi bilan), jamoa, hamkorlar | `reviews.json`, `company.json` | Tegishli boʻlimlar |

### 2.5. Ishga tushirish tartibi

1. Yuqoridagi 1–2 bandni kiriting → `python3 src/build.py` → `bash tests/run_all.sh`.
2. `dist/` ichidagi hamma faylni (`.htaccess` bilan) hostingga yuklang; SSL yoqilgach `.htaccess` dagi HTTPS yoʻnaltirishni oching.
3. Search Console va Yandex Webmaster'ga `sitemap.xml` ni yuboring.
4. Forma kerak boʻlsa — 8-band.

### 2.6. Maʼlum cheklovlar

- Havola orqali ochiladigan onlayn koʻrinish tashqi rasmlarni bloklaydi — u yerda Unsplash rasmlari oʻrniga illyustratsiya chiqadi (hosting va zip versiyada haqiqiy suratlar).
- Kadr tezligi noutbuk oʻlchovi videokartasiz test muhitida qilingan; haqiqiy qurilmada natija yaxshiroq boʻlishi kutiladi.
- Ariza formasining Telegram'ga yuborish qismi faqat haqiqiy token bilan tekshiriladi (testda tarmoq yoʻq).

