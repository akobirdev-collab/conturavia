# ConTur — texnik audit (qayta ishlashdan oldingi holat)

Sana: 2026-11-14. Tekshirilgan arxiv: `contur-sayt.zip` (50 fayl, 1,2 MB).

## 1. Arxitektura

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

## 2. Ishlayotgan va saqlab qolinadigan funksiyalar

- UZ/RU sahifalari, `hreflang`, canonical (domen kiritilsa), sitemap, robots.
- Boʻsh maʼlumotni yashirish tamoyili (soxta maʼlumot chiqmaydi).
- schema.org: TravelAgency, FAQPage, BreadcrumbList.
- Telegram/telefon/Instagram tugmalari analitikasi (`data-track`).
- `file://` orqali ochganda havolalarni toʻgʻrilash.
- PHP forma himoyasi (oʻchiq holatda qoladi).
- `prefers-reduced-motion`, skip-link, `<details>` FAQ.

## 3. Kamchiliklar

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

## 4. Qaror

Arxitektura (Python → statik HTML, kutubxonasiz) **saqlanadi** — u yetarli, tez va hostingga oddiy. Framework'ga koʻchirilmaydi. Generator modullarga boʻlinadi, maʼlumotlar mantiqiy JSON fayllarga ajratiladi, yangi sahifalar qoʻshiladi.
