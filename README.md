# ConTur — sayt (Air tickets & travel agency)

Ikki tilli (oʻzbekcha va ruscha) maʼlumot sayti: bosh sahifa va har bir yoʻnalish uchun alohida sahifa.

## Tez boshlash

```bash
python3 src/build.py                        # dist/ papkasini yasaydi
cd dist && python3 -m http.server 8000      # brauzerda: http://localhost:8000
```

Hostingga **faqat `dist/` papkasining ichidagi fayllar** yuklanadi.
`dist/index.html` ni ikki marta bosib ochish ham mumkin, lekin `http.server` orqali tekshirish ishonchliroq.

Talablar:
- Python 3.8+ (Kali Linux'da bor);
- ariza formasi uchun PHP 8+ hosting.

## Tuzilishi

```
src/data.json             ← BARCHA matn va maʼlumotlar shu yerda (UZ + RU)
src/build.py              ← sahifalarni yasaydi
src/assets/css/style.css  ← dizayn
src/assets/js/main.js     ← menyu, filtr, forma, analitika
src/assets/img/           ← logo (SVG), favicon, QR-kodlar, og-image
src/api/                  ← ariza formasi backendi (PHP → Telegram bot)
src/tools/fetch_images.py ← rasmlarni lokal yuklab olish
src/htaccess.txt          ← Apache sozlamalari (dist/.htaccess boʻlib chiqadi)
dist/                     ← tayyor sayt (build.py yasaydi; qoʻlda tahrirlamang)
```

## Maʼlumot qoʻshish (`src/data.json`)

Boʻsh maydonlar saytda **koʻrinmaydi**. `[kiriting]` kabi yozuvlar hech qachon chiqmaydi.
Har oʻzgarishdan keyin `python3 src/build.py` ni qayta ishga tushiring.

| Maydon | Nima qiladi |
|---|---|
| `site.url` | Domen, masalan `https://contur.uz`. Kiritilsa: canonical, hreflang, og:image, `sitemap.xml` yaratiladi. **Domen tayyor boʻlishi bilan kiriting.** |
| `site.address`, `site.hours` | Manzil va ish vaqti (uz/ru). Aloqa boʻlimi va footerda chiqadi. |
| `site.map_embed_url` | Google yoki Yandex xaritadan "embed" havola. Kiritilsa, xarita chiqadi. |
| `site.license`, `site.legal_name` | Litsenziya raqami va yuridik nom. Footer va "Haqida" boʻlimida chiqadi. |
| `site.founded_year` | Masalan `2019`. "2019-yildan beri" belgisi chiqadi. |
| `site.whatsapp`, `site.email` | Kiritilsa, tugma va havola paydo boʻladi. |
| `about.text`, `about.photo` | "ConTur haqida" boʻlimi. Rasm yoʻli: `assets/img/office.jpg` (faylni `src/assets/img/` ga qoʻying). |
| `stats` | Faqat **haqiqiy** raqamlar. Misol: `{"value": "3000+", "label": {"uz": "mamnun mijoz", "ru": "довольных клиентов"}}` |
| `offers` | Takliflar boʻlimi (quyidagi misolga qarang). |
| `reviews` | Haqiqiy sharhlar: `{"name": "Dilnoza", "trip": {"uz": "Turkiya, 2026", "ru": "Турция, 2026"}, "text": "..."}` |
| `faq` | Javobi boʻsh savol koʻrinmaydi. "Toʻlov qanday amalga oshiriladi?" javobini siz yozasiz. |
| `analytics` | Google Analytics (`G-XXXX`) yoki Yandex Metrika ID. Telegram, telefon va Instagram tugmalarini bosish avtomatik hisoblanadi. |

Taklif (offer) misoli:

```json
"offers": [
  {
    "destination": "turkiya",
    "title": { "uz": "Antaliya, 7 kecha, hammasi kiritilgan", "ru": "Анталья, 7 ночей, всё включено" },
    "price": "450 $",
    "dates": { "uz": "Iyun–avgust", "ru": "Июнь–август" },
    "includes": { "uz": "Parvoz, mehmonxona, transfer", "ru": "Перелёт, отель, трансфер" }
  }
]
```

Taklif bosh sahifada va tegishli yoʻnalish sahifasida chiqadi.

## Rasmlar

Hozircha rasmlar Unsplash CDN'dan olinadi (bepul litsenziya). Brauzer ekranga mos oʻlcham va formatni (WebP/AVIF) avtomatik tanlaydi.

**Tavsiya 1 — rasmlarni oʻz serveringizga koʻchirish.** Shunda sayt Unsplash'ga bogʻliq boʻlmaydi:

```bash
python3 src/tools/fetch_images.py   # 4 oʻlchamda WebP yuklab oladi
python3 src/build.py                # endi lokal rasmlar ishlatiladi
```

**Tavsiya 2 — oʻz rasmlaringizdan foydalanish.** Ishonch uchun eng muhimi shu. Faylni `src/assets/img/` ga qoʻying va `data.json` da `"image": "assets/img/turkiya.jpg"` deb yozing.

## Ariza formasi (ixtiyoriy)

Forma maʼlumotni serverdagi PHP skript orqali Telegram botga yuboradi. Bot tokeni brauzerga chiqmaydi.

1. @BotFather'da bot yarating va tokenni oling.
2. `src/api/config.example.php` → `src/api/config.php` qilib nusxalang va `bot_token`, `chat_id` ni kiriting.
3. `data.json` da `"lead_form": { "enabled": true }` qiling va `build.py` ni qayta ishga tushiring.

Himoya choralari:
- honeypot maydon;
- formani 3 soniyadan tez yuborishni bloklash;
- bitta IP'dan 10 daqiqada 5 tadan ortiq ariza qabul qilinmaydi;
- maydonlar tekshiriladi;
- `config.php` brauzerdan yopiq.

## Hostingga joylash

- **cPanel / Apache:** `dist/` ichidagi hamma narsani `public_html` ga yuklang (`.htaccess` ham). Unda 404 sahifa, keshlash va siqish sozlangan.
- **Netlify / Vercel / GitHub Pages:** `dist/` papkasini joylang. Bu hostinglarda PHP ishlamaydi, shuning uchun forma oʻchiq qolsin.

## Oldingi versiyaga nisbatan nima oʻzgardi

**Ishonch:**
- `[kiriting]` yozuvlari saytda endi koʻrinmaydi.
- Soxta statistika olib tashlandi.
- Yoʻnalish kartalari Telegram'ga emas, yoʻnalish haqidagi sahifaga olib boradi.

**Imlo:** oʻ, gʻ va tutuq belgisi toʻgʻri yoziladi (ʻ va ʼ).

**Dizayn:**
- vayo.uz'dan koʻchirilgan "kayfiyat" kartalari oʻrniga yoʻnalishlar filtri qoʻyildi.
- Bir xil qolipdagi boʻlimlar oʻrniga har xil tuzilish.
- Kontaktlar takrori kamaytirildi.
- Telefonda QR-kod oʻrniga tugmalar chiqadi.

**Tezlik:**
- Preloader, slayder, marquee, parallax va ortiqcha effektlar olib tashlandi.
- Bitta shrift qoldi.
- Rasmlar `srcset` bilan yuklanadi.
- CSS/JS versiyalash (`?v=`) qoʻshildi.

**SEO:**
- Alohida `/ru/` sahifalar va har yoʻnalish uchun sahifa.
- schema.org (TravelAgency, FAQPage, BreadcrumbList).
- `sitemap.xml` va og-image.

**Accessibility:**
- Avtomatik aylanuvchi kontent yoʻq.
- "Asosiy qismga oʻtish" havolasi.
- FAQ native `<details>` elementida.
- Yangi oynada ochiladigan havolalar belgilangan.
- Animatsiyani kamaytirish sozlamasi hisobga olinadi.

**Brend:** logo endi vektor (SVG). Iloji boʻlsa, dizayneringizdan asl SVG/AI faylni olib almashtiring.
