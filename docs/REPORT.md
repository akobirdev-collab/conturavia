# ConTur — qayta ishlash hisoboti

Sana: 2026-11-14. Arxitektura saqlandi: **Python generator → statik HTML/CSS/JS**, kutubxonalarsiz, framework'siz.
Oldingi holat tahlili: [`AUDIT.md`](AUDIT.md). Maʼlumotlar maʼlumotnomasi: [`DATA.md`](DATA.md).

## 1. Sahifalar

| Sahifa | Holat | Izoh |
|---|---|---|
| Bosh sahifa `/`, `/ru/` | qayta yaratildi | Hero + "uchish tablosi", yoʻnalishlar, tur paketlari, xarita, xizmatlar, qadamlar, FAQ, aloqa bandi |
| Tur paketlari `/turlar/` | **yangi** | Davlat filtri, narx/davomiylik boʻyicha saralash, URL parametrlari (`?country=turkiya&sort=price-asc`) |
| Tur sahifasi `/turlar/<slug>/` | **yangi** | Galereya, mehmonxona, dastur, kiradi/kirmaydi, shartlar, sanalar, narx bloki, aloqa tugmalari |
| Yoʻnalishlar `/yonalishlar/` | **yangi** | Dam olish turi filtri, interaktiv xarita |
| Davlat sahifasi `/turkiya/` … (7 ta) | yangilandi | Mavsum, joylar, shu davlat turlari, fotosuratlar, oʻxshash yoʻnalishlar |
| Xizmatlar `/xizmatlar/` | **yangi** | Faqat mavjud 4 xizmat (tasdiqlanmagan xizmat qoʻshilmadi) |
| Biz haqimizda `/biz-haqimizda/` | **yangi** | Tarix, missiya, litsenziya, jamoa, ofis, hamkorlar — maʼlumot kelganda avtomatik chiqadi |
| Fotogalereya `/galereya/` | **yangi** | Turkum filtri, lightbox |
| Aloqa `/aloqa/` | **yangi** | Telefon, Telegram/Instagram (QR desktopda), WhatsApp/email/manzil/xarita — kiritilsa |
| 404 | yangilandi | Header/footer bilan, UZ+RU |

Production: **29 sahifa** (tur paketlari kiritilgach koʻpayadi). Demo (`--demo`): 37 sahifa.

## 2. Qoʻshilgan funksiyalar

- Tur paketlari katalogi: davlat boʻyicha filtr (son bilan), narx va davomiylik boʻyicha saralash, natijalar soni (ekran oʻqigichlar uchun `aria-live`), "hech narsa topilmadi" holati, holat URL da saqlanadi.
- Tur batafsil sahifasi: rasm mozaikasi + lightbox, mehmonxona (yulduzlar, xona, ovqatlanish), kunlik dastur, kiradi/kirmaydi, muhim shartlar, joʻnash sanalari (oʻtganlari avtomatik yashiriladi), narx bloki (narx asosi, yangilangan sana), oʻxshash turlar.
- Lightbox: oldingi/keyingi, klaviatura (← → Esc, Tab fokus ichida), mobil swipe, qoʻshni rasmlarni oldindan yuklash, yopilganda fokus qaytadi, filtrlangan rasmlar oʻtkazib yuboriladi.
- Interaktiv xarita: Toshkentdan 7 yoʻnalishga marshrut, pin → davlat sahifasi, hover/fokusda marshrut ajraladi; mobilda havolalar roʻyxati.
- Mobil pastki aloqa paneli (Qoʻngʻiroq + Telegram), kontentni yopmaydi (body pastida joy qoldiriladi).
- Header: barcha sahifalarda bir xil, aktiv sahifa belgisi, UZ/RU almashtirgich (aynan shu sahifaning boshqa tildagi versiyasiga olib boradi), bosh sahifada shaffof → scroll'da oq, mobil menyu (Esc, fokus tuzogʻi).
- Demo rejim (`--demo` → `preview/`): toʻqib chiqarilgan namunaviy turlar bilan dizaynni koʻrish; yetishmayotgan kompaniya maʼlumotlari sariq belgi bilan koʻrsatiladi; `noindex`, robots `Disallow: /`.
- Generator: maʼlumotlar 9 ta mantiqiy JSON faylga + 2 ta tarjima fayliga ajratildi; toʻliq validatsiya (tushunarli xabarlar, JSON sintaksis xatosida qator/ustun va maslahat); UZ/RU kalitlari mosligini tekshirish; `--check`, `--strict`, `--url`, `--out`.
- `tools/check_site.py` — ichki havolalar, rasmlar, takroriy ID, title/description/h1, alt, `rel=noopener`, JSON-LD tekshiruvi.
- `tools/optimize_images.py` — oʻz rasmlaridan WebP variantlar (480–1600 px); build ularni avtomatik `srcset` ga qoʻshadi.

## 3. UI/UX oʻzgarishlari

Dizayn tizimi (`src/assets/css/01-tokens.css`): brend ranglari logodan saqlandi — navy `#00408B`, orange `#FE6A00`; Manrope bitta shrift; 4px asosidagi oraliqlar; radius ierarxiyasi (media 28 → karta 20 → element 14); breakpointlar 600 / 960 / 1100.

- Asosiy motiv — aviabilet va aeroport tilida: hero'dagi "Toshkentdan" uchish tablosi (IATA kodlar + mavsum), tur kartalari bilet koʻrinishida (perforatsiya, narx "stub" qismida), "TAS → IST" yoʻnalish kodlari, Toshkentdan marshrut xaritasi.
- Katta, toʻliq ekranli hero rasm, premium overlay, ikkita CTA.
- Sahifa sarlavhalarida xarita nuqtalari (brend uchun yagona fon).
- Kontrast tekshirildi (WCAG AA): asosiy juftliklar 5.3:1 dan yuqori; mobil Telegram tugmasi rangi 4.5:1 ga moslandi.
- Semantik HTML, skip-link, `aria-current`, `aria-pressed`, `aria-live`, klaviatura bilan toʻliq boshqaruv, koʻrinadigan fokus.
- Barcha rasmlarda `width`/`height` (CLS yoʻq), `alt`, `loading="lazy"` (hero — `eager` + `preload`).

## 4. Animatsiyalar

Faqat `transform` va `opacity`; kutubxona yoʻq; cheksiz aylanuvchi element yoʻq; `prefers-reduced-motion` da oʻchadi; mobilda yengillashtirilgan.

1. Hero: tag, sarlavha qatorlari, matn, tugmalar, tablo ketma-ket chiqadi; fon rasmi bir marta yengil "joylashadi" (2,6 s).
2. Scroll reveal (`IntersectionObserver`) — boʻlim sarlavhalari va bloklar.
3. Xarita: marshrut chiziqlari bir marta chiziladi, pinlar ketma-ket paydo boʻladi.
4. Hover: yoʻnalish kartalari (rasm zoom, strelka), tur kartalari (koʻtarilish + soya), tugmalar, galereya (zoom + izoh).
5. Lightbox: ochilish (fade), rasm almashishi (fade + scale).
6. Filtr: koʻrsatilgan kartalar yumshoq kirib keladi.
7. Header shaffof → oq, mobil menyu, FAQ strelkasi, suzuvchi tugma.

**Olib tashlandi:** cheksiz uchuvchi samolyot (`repeatCount="indefinite"`) va cheksiz shtrix animatsiyasi.

## 5. SEO

- Har sahifada: oʻz `title`, `description`, Open Graph, Twitter, `og:locale` + alternate, favicon, manifest.
- `site.url` kiritilganda: canonical, `hreflang` (uz, ru, x-default), `og:url`, `sitemap.xml` (xhtml:link alternate bilan). `--url https://contur.uz` bilan tekshirildi: 28 URL, XML toʻgʻri.
- Faqat ikkala tilda mavjud sahifalar uchun hreflang; bitta tildagi tur — faqat oʻz tilida.
- schema.org: TravelAgency (Organization), WebSite, BreadcrumbList (ichki sahifalar), TouristDestination (davlatlar), FAQPage (faqat bosh sahifada, haqiqiy FAQ bilan), TouristTrip + Offer (faqat narx, valyuta va sana toʻgʻri boʻlsa), AboutPage, ContactPage. Litsenziya/yuridik nom/STIR faqat kiritilganda.
- `robots.txt` (`/api/` yopiq, sitemap havolasi). Demo turlar sitemap'ga kirmaydi va `noindex`.
- Tushunarli lotincha URL'lar.

## 6. Tezlik va xavfsizlik

- Bitta CSS (58 KB, ~12 KB gzip) va bitta JS (20 KB) — versiya hash bilan uzoq keshlanadi.
- Rasmlar `srcset`/`sizes` bilan; Unsplash CDN avtomatik WebP/AVIF beradi; lokal rasmlar uchun WebP variantlar.
- `.htaccess`: Content-Security-Policy (analitika va xarita sozlamalariga qarab **avtomatik** hosil qilinadi), nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy, kesh, gzip.
- Inline skriptlar olib tashlandi (analitika `main.js` ichiga koʻchdi) — CSP `script-src 'self'` bilan ishlaydi.
- Tashqi havolalar `rel="noopener noreferrer"`. Barcha matnlar HTML-ekranlangan; JSON-LD ichida `</script>` ekranlanadi.
- Bot tokeni hech qachon frontendga chiqmaydi. `lead.php` kuchaytirildi: `ts` maydoni majburiy (avval yuborilmasa tekshiruv oʻtkazib yuborilardi), 24 soatlik muddat, `mbstring` tekshiruvi.
- Forma bronlash emas va **oʻchiq** qoldi.

## 7. Test natijalari

| Test | Natija |
|---|---|
| `python3 src/build.py` (production) | ✓ 29 sahifa, 0 xato |
| `python3 src/build.py --demo` | ✓ 37 sahifa, 0 xato |
| `check_site.py` (dist + preview) | ✓ barcha ichki havolalar, rasmlar, ID, title/h1, alt, JSON-LD |
| Validatsiya: buzilgan JSON, notoʻgʻri tur (11 xil xato), yetishmagan tarjima kaliti | ✓ aniq xabar, build toʻxtaydi |
| Gorizontal scroll: 320 px (12 sahifa), 375 (9), 1440 (11), 390 / 430 / 768 / 1024 / 1920 (4 tadan asosiy sahifa) | ✓ hech birida yoʻq |
| Brauzer interaktiv testlari (Chromium/Playwright) — filtr, saralash, URL holati, lightbox (klaviatura, fokus, turkum), mobil menyu, header, reduced-motion, `file://` | ✓ 32/32 |
| JavaScript konsol xatolari | ✓ yoʻq (test muhitida Google Fonts ataylab bloklangan) |
| CSP sarlavhasi bilan sahifalar | ✓ buzilish yoʻq |
| `node --check main.js`, `php -l` | ✓ |
| `lead.php` (PHP built-in server): GET→405, configsiz→500, ts yoʻq/tez→429, honeypot, notoʻgʻri maydon→422, limit→429 | ✓ |
| Kontrast (WCAG AA) | ✓ (bitta juftlik tuzatildi) |

**Tekshirilmagan (bu muhitda imkon boʻlmadi):**
- Haqiqiy Unsplash rasmlari — sandboxda internet yoʻq; maket rasmlar oʻrniga gradient zaglushkalar bilan tekshirildi. Rasm IDlari oldingi loyihadan oʻzgarmagan.
- Google Fonts yuklanishi (tizim shrifti bilan tekshirildi).
- Safari, Firefox va haqiqiy telefonlar (faqat Chromium emulyatsiyasi).
- Apache'da `.htaccess` ning amalda ishlashi, haqiqiy Telegram botga yuborish, Lighthouse balli.

## 8. Ishga tushirish va hosting

README → "Tez boshlash" va "Hostingga joylashtirish". Qisqasi: `python3 src/build.py` → `dist/` ichidagi hamma narsani (`.htaccess` bilan) hostingga yuklash.

## 9. Loyiha egasidan olinishi kerak boʻlgan maʼlumotlar

| # | Maʼlumot | Qayerga |
|---|---|---|
| 1 | Domen | `site.json → url` |
| 2 | Ofis manzili (UZ/RU), ish vaqti, xarita havolasi | `site.json → contacts` |
| 3 | WhatsApp, email (agar bor boʻlsa), boshqa ijtimoiy tarmoqlar | `site.json → contacts, social` |
| 4 | Kompaniya haqida matn, tarix, maqsad | `company.json` |
| 5 | Tashkil topgan yil, yuridik nom, litsenziya (raqam, kim bergan, sana), STIR | `company.json` |
| 6 | Afzalliklar (faqat tasdiqlangan), haqiqiy raqamlar (mijozlar soni va h.k.) | `company.json → advantages, stats` |
| 7 | Jamoa (ism, lavozim, rasm — ruxsat bilan), ofis rasmlari | `company.json → team, office_photos` |
| 8 | Hamkorlar (logolardan foydalanish ruxsati bilan) | `company.json → partners` |
| 9 | Haqiqiy tur paketlari: narx, valyuta, narx asosi, sana, mehmonxona, ovqatlanish, kiradi/kirmaydi, shartlar | `tours.json`, `hotels.json` |
| 10 | Kompaniyaning oʻz suratlari (sayohatlar, mehmonxonalar) — Unsplash namunalarini almashtirish uchun | `gallery.json`, `assets/img/` |
| 11 | Mijozlar sharhlari — yozma ruxsat bilan | `reviews.json` |
| 12 | "Toʻlov qanday amalga oshiriladi?" savoliga javob | `faq.json` |
| 13 | Qoʻshimcha xizmatlar tasdigʻi: viza yordami, transfer, ekskursiyalar, ichki turizm | `services.json` |
| 14 | Google Analytics / Yandex Metrika ID | `site.json → analytics` |
| 15 | Logoning asl vektor fayli (dizaynerdan) | `assets/img/logo*.svg` |
| 16 | Har bir davlat uchun koʻrsatilgan aeroport kodi (IST, MLE, HRG, DXB, CXR, KUL, BKK) maʼqulmi | `destinations.json → iata` |
| 17 | Ariza formasi kerakmi (PHP hosting + bot tokeni) | `site.json → lead_form` |

## 10. Tugallanmagan / cheklovlar

- **Tur paketlari boʻsh** — haqiqiy takliflar kelmaguncha soxta paket chop etilmaydi; katalogda "menejerdan soʻrang" bloki chiqadi. Barcha funksiyalar demo maʼlumotlarda sinovdan oʻtgan.
- **Xarita sxematik**: quruqlik konturlari qoʻlda soddalashtirilgan (~1° aniqlik), chunki muhitda geografik maʼlumotlar yoʻq edi. Pinlar haqiqiy koordinatalarda; xarita ostida "Sxematik xarita" deb yozilgan.
- **Rasmlar** hozircha Unsplash CDN dan (vaqtinchalik, galereyada "Foto: Unsplash"). Internetli kompyuterda `fetch_images.py` bilan lokal qilish yoki oʻz suratlari bilan almashtirish kerak.
- Shrift Google Fonts'dan yuklanadi; xohlansa lokal (self-host) qilish mumkin (CSP ham moslashtiriladi).
- Bosh sahifa va ichki sahifalarning `og:image` i umumiy (`og-image.jpg`); davlat va tur sahifalarida oʻz rasmi.

---

## 11. Yangilanish: 3D animatsiyalar va yangi maʼlumotlar (2026-11-16)

**Qoʻshilgan maʼlumotlar (loyiha egasidan):** slogan "Sayohatingiz — bizning masʼuliyatimiz!", kompaniya haqida matn (ConTuravia), email `conturaviauz@gmail.com`, Telegram `@ConTuravia_uz`; 8 ta xizmat (oldingi "Sayohat sugʻurtasi" saqlandi — jami 9); yangi yoʻnalishlar: Gruziya, Saudiya Arabistoni, Yevropa (oldingi Maldiv, Misr, Vyetnam, Malayziya saqlandi — jami 10); "Har bir turpaketda koʻrsatiladi" bloki va narx qanday belgilanishi; ikki rasm (Istanbul — Galata minorasi, mehmonxona) — Turkiya kartasi, 3D hikoya boʻlimi va galereyada.

**Yangi rasmlar:** Tbilisi (Vadym Lebedych), Jidda (Yasser Mutwakil), Praga (Emir Kutluay) — Unsplash bepul litsenziyasi, muallif galereyada koʻrsatilgan.

**Xarita** gʻarbga — Yevropagacha kengaytirildi (Italiya, Fransiya, Ispaniya, Boltiq qirgʻoqlari), 10 ta pin.

**Animatsiyalar** — README → "Animatsiyalar" boʻlimi.

**Testlar:** build (35 / 43 sahifa) xatosiz; `check_site.py` — hammasi joyida; brauzer testlari 32/32; 8 ta ekran kengligi × 13 sahifa (scroll bilan) — gorizontal scroll va JS xatosi yoʻq; taqdimot versiyasi `file://` orqali 16/16.

---

## 12. Yangilanish: kirish oynasi, almashadigan fon, narxlarsiz paketlar, 3 til (2026-11-16)

- **Uch til:** oʻzbek, ingliz, rus. Headerda til menyusi (UZ ▾ → Oʻzbekcha / English / Русский) va Instagram, Telegram doira belgilari; telefonda 320 px gacha sigʻadi.
- **Kirish oynasi:** bosh sahifaga kirganda xiralashgan fon ustida karta chiqadi (Istanbul va Antaliya — Turkiya sahifasiga "Batafsil", Telegram tugmasi). Seansda bir marta; Esc / ✕ / fon / "Keyinroq koʻraman" bilan yopiladi; fokus ichida qoladi; ochiq paytda sahifa scrolli va fon slayderi toʻxtaydi.
- **Fon rasmlari almashadi:** 8 ta rasm (Istanbul, Dubay, Tbilisi, dam olish maskani, Jidda, Praga, Tailand va boshqalar), sekin yaqinlashish + yumshoq almashish, nuqtalar, joy nomi, pauza tugmasi. Rasmlar navbati kelganda yuklanadi; ochilmagani tashlab ketiladi.
- **Narxlar yashirildi** (`show_prices: false`): kartalar va tur sahifalarida "Narxi soʻrov boʻyicha · Aniq narxni menejer aytadi", narx boʻyicha saralash va schema.org Offer olib tashlandi.
- **Tezlik:** scroll harakatlaridan CSS transition olib tashlandi, sichqoncha parallaksi JS da yumshatiladi; telefonlarda `backdrop-filter` oʻchirildi; oyna foni jonli blur oʻrniga statik xira rasm (oldin noutbukda oyna ochilishi ~16 kadr/s edi → endi ~50–60). Samolyot soyasi (filter) harakatlanadigan qatlam ichiga koʻchirildi.
- **Taqdimot/onlayn versiya:** bosh sahifada header banner ortda qolgach tepaga qotadi.

**Testlar:** brauzer testlari 40/40 (yangi: kirish oynasi, slayder, til menyusi, narxsiz katalog); yangi funksiyalar testi 47/47 (1440 px, iPhone 12, Galaxy S9+ 320 px, "kamroq harakat", rasm yuklanmagan holat); `file://` 16/16; onlayn koʻrinish 19/19; 8 ta kenglik × 13 sahifa — gorizontal scroll va JS xatosi yoʻq. Kadr tezligi (Chromium, Pixel 5, CPU 4× sekin): kirish animatsiyasi 58, slayder 60, scroll 60 kadr/s.

**Cheklov:** havola orqali ochiladigan onlayn versiyada tashqi (Unsplash) rasmlar bloklanadi — u yerda fon 2 ta oʻz rasmi (Istanbul, mehmonxona) bilan almashadi; hostingdagi va zip versiyada — 8 ta. Facebook belgisi qoʻyilmadi: sahifa manzili berilmagan (`site.json → social` ga qoʻshilsa, avtomatik chiqadi).

---

## 13. Yangilanish: yangi samolyot, almashadigan kirish oynasi (2026-11-16)

- **Bosh sahifadagi samolyot qayta chizildi:** yuqoridan koʻrinishdagi yoʻlovchi layneri — hajmli fyuzelyaj, strelasimon qanotlar, toʻq koʻk dvigatellar, ConTur toʻq sariq dumi va qanot uchlari, navigatsiya chiroqlari, dvigatellar ortidan kondensat izlari (uchib kelganda izlar choʻziladi), osmondagi soya. Telefonda sarlavha yonida koʻrinadi (oldin pastki panel ortida qolardi).
- **Kirish oynasi — "bort chiptasi":** endi faqat Turkiya emas — Turkiya, BAA, Gruziya, Saudiya Arabistoni, Tailand va Yevropa **har 2 soniyada** almashadi. Chapda (telefonda tepada) davlat rasmi, oʻngda chipta: TAS → IST/DXB/TBS/JED/BKK (harflar tablo kabi almashadi), "…ga sayohat", qisqa tavsif, shaharlar, mavsum; "Batafsil" tugmasi oʻsha davlat sahifasiga olib boradi. Yuqorida "stories" uslubidagi vaqt chiziqlari (bosib tanlash mumkin), chiptada samolyot har safar TAS dan manzilga uchadi. Chipta qirrasida teshik-chiziq va yarim doira kesiklar.
- Almashinuv sichqoncha tugmalar ustida, pauza tugmasi, telefonda rasmni bosib turish va klaviatura fokusida toʻxtaydi; "kamroq harakat" sozlamasida avtomatik almashmaydi. Rasmlar oldindan yuklanadi, tayyor boʻlmagan rasmga oʻtilmaydi; rasm ochilmasa — oʻrnida nuqtali xaritada Toshkentdan yoʻnalish chiziladi.

**Testlar:** brauzer testlari 42/42; yangi funksiyalar testi 59/59 (6 yoʻnalish ~2 soniyada almashadi, "Batafsil" havolasi ham almashadi, tugma ustida toʻxtaydi, chiziq bosib tanlash, pauza, iPhone 12 va 320 px telefonda sigʻadi, internetsiz xarita koʻrinishi); `file://` 16/16; onlayn 19/19; 8 kenglik × 10 sahifa — gorizontal scroll va JS xatosi yoʻq. Kadr tezligi (Pixel 5, CPU 4× sekin): oyna ochilishi 52, fon slayderi 60, scroll 60 kadr/s.

**Cheklov:** havola orqali ochiladigan onlayn versiyada tashqi rasmlar bloklanadi — u yerda Turkiyadan boshqa davlatlar rasm oʻrnida xaritadagi yoʻnalish bilan koʻrinadi. Zip (taqdimot) va hostingdagi versiyada 6 ta davlatning hammasi rasm bilan.

---

## 14. Yangilanish: davlatlar illyustratsiyalari (2026-11-16)

- Ish muhitida internet yoʻq, shuning uchun davlatlar suratlarini yuklab boʻlmadi; havola orqali ochiladigan onlayn koʻrinish esa tashqi (Unsplash) rasmlarni bloklaydi. Shu sabab u yerda yoʻnalish kartalari boʻsh rangli fon bilan chiqayotgan edi.
- Endi har bir davlat uchun **bir xil uslubdagi illyustratsiya** chiziladi (10 ta: Turkiya, BAA, Gruziya, Saudiya, Tailand, Yevropa, Maldiv, Misr, Vyetnam, Malayziya). Palitra Istanbul suratidan olingan (toʻq koʻk → toʻq sariq ufq), hammasida bir xil quyosh, chiroqlar, suvdagi aks va ConTur samolyoti — kartalar, davlat sahifalari, tur kartalari, bosh sahifa foni va kirish oynasi bir-biriga mos koʻrinadi.
- Illyustratsiya faqat surat ochilmaganda chiqadi: hostingdagi va zip versiyada — haqiqiy suratlar (illyustratsiya — internet uzilganda zaxira). Galereyada ishlatilmaydi.
- Kirish oynasidagi "Batafsil" tugmasi soddalashtirildi (davlat nomi chiptada katta yozilgan); tur sahifasida bir xil rasm takrorlanmaydi; zaxira fon ranglari bitta toʻq koʻk oilaga keltirildi.

**Testlar:** brauzer 42/42, yangi funksiyalar 59/59, `file://` 16/16, onlayn 19/19, gorizontal toshish yoʻq. Kadr tezligi (Pixel 5, CPU 4× sekin): oyna 58, slayder 60, scroll 60 kadr/s.

---

## 15. Yangilanish: kompaniya bergan suratlar (2026-11-17)

Egasi yuborgan 7 ta surat `src/assets/img/own/` ga joylandi (asl JPEG + WebP 480/800/1200/1600) va kartalarga qoʻyildi:

| Surat | Qayerda |
|---|---|
| `dubai-skyline.jpg` — Dubay, Burj Xalifa | BAA kartasi va sahifasi, "Dubay" tur kartasi, fon slayderi, kirish oynasi |
| `gruziya-gergeti.jpg` — Gergeti cherkovi, Kazbegi | Gruziya kartasi, fon slayderi, kirish oynasi |
| `saudiya-riyod.jpg` — Ar-Riyod | Saudiya Arabistoni kartasi, fon slayderi, kirish oynasi |
| `tailand-phi-phi.jpg` — Pxi-Pxi orollari | Tailand kartasi, "Pxuket" tur galereyasi, fon slayderi, kirish oynasi |
| `parij-eyfel.jpg` — Eyfel minorasi | Yevropa kartasi, kirish oynasi |
| `antaliya-plyaj.jpg` — Antaliya sohili | "Antaliya: dengiz boʻyida" tur kartasi, fon slayderi |
| `tailand-maya-bay.jpg` — Mayya koʻrfazi | "Pxuket: orolda" tur kartasi, fon slayderi |

- Fon slayderi endi 8 ta haqiqiy surat: Istanbul, Dubay, Antaliya sohili, Kazbegi, Pxi-Pxi, Ar-Riyod, Mayya koʻrfazi, dam olish maskani (izohlari uch tilda; Saudiya surati Ar-Riyod boʻlgani uchun izoh shunga moslandi).
- Har bir surat uchun kadrlash nuqtasi (`image_position`) tanlandi — tor kartada ham asosiy bino koʻrinadi.
- Illyustratsiya endi faqat surati yoʻq yoʻnalishlarda qoladi: Maldiv, Misr (va "Xurgada" turi), Vyetnam, Malayziya (onlayn koʻrinishda).

**Eʼtibor:** suratlar internetdan olinganga oʻxshaydi — saytga qoʻyishdan oldin foydalanish huquqini tekshiring. Ar-Riyod suratining pastki oʻng burchagida manba belgisi bor (kartalarda kesilib qoladi, lekin toza surat afzal). Parij (800 px) va Gruziya (900 px) suratlari kichik — katta ekranda biroz yumshoq koʻrinadi; 1600 px va kattaroq suratlar yaxshiroq.

**Testlar:** brauzer 42/42, yangi funksiyalar 59/59, `file://` 16/16, onlayn 19/19, gorizontal toshish yoʻq. Kadr tezligi (Pixel 5, CPU 4× sekin): oyna 56, slayder 60, scroll 60 kadr/s.

---

## 16. Yakuniy tahlil va tugatish (2026-11-18)

Toʻliq tahlil, sifat koʻrsatkichlari va egasidan kerakli maʼlumotlar roʻyxati — `docs/AUDIT.md`, 2-qism. Qisqacha: qulaylik tuzatishlari (sarlavha tartibi, xarita nuqtalari nomi), galereyaga 7 ta surat, `lead.php` da EN, ishlatilmaydigan kod tozalandi, `check_site.py` ga qulaylik tekshiruvlari, barcha testlar `tests/` da va `tests/run_all.sh` bilan ishga tushadi (hammasi oʻtadi).


## 2026-11-22 — Ishlab chiqarishga tayyorlash (conturavia.uz, aHOST cPanel)

- Domen `https://conturavia.uz` kiritildi: canonical, hreflang (uz/en/ru + x-default), og:url, `sitemap.xml` (51 URL), `robots.txt`.
- Brend matnlarda **ConTuravia** (logotip oʻzgarmagan, schema.org `alternateName`: ConTur, CONTURAVIA). Sarlavha va tavsiflar kalit soʻzlarga moslab qayta yozildi (3 tilda).
- Yoʻnalish sahifalari: alohida SEO sarlavha/tavsif (10 ta × 3 til), 5 ta asosiy yoʻnalishda "qanday dam olish" va "rejalashtirish" boʻlimlari, mos yoʻnalishlarga ichki havolalar (`related`).
- `.htaccess`: HTTPS + www→apex (bitta 301), `/index.html`→`/`, HSTS, COOP, maxfiy/yashirin fayllar yopiq, ACME yoʻli ochiq. Domen build vaqtida qoʻyiladi.
- Forma (`api/lead.php`): config public_html dan tashqarida, Origin/Referer majburiy, takroriy arizani bloklash, telefon tekshiruvi, hajm cheklovi, Telegram javobini tekshirish; `api/` da faqat `lead.php` ochiq. Test 18 ✓.
- Shrift Manrope oʻz serverimizda (Google Fonts olib tashlandi, CSP qatʼiylashdi).
- Analitika: til tanlash hodisasi (`language_select`) qoʻshildi.
- Tekshiruv: Apache 2.4 + PHP 8.3 + TLS mahalliy nusxada 44 ta HTTP testi, 52 sahifa × (desktop + Android) brauzer testi, `tests/run_all.sh` — hammasi oʻtdi.
