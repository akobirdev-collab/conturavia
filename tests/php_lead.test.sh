#!/usr/bin/env bash
# api/lead.php himoyasini tekshirish (Telegram'ga haqiqiy xabar yuborilmaydi — soxta token).
#   bash tests/php_lead.test.sh
set -u
cd "$(dirname "$0")/.."
command -v php >/dev/null || { echo "PHP yoʻq — oʻtkazib yuborildi"; exit 0; }
T=$(mktemp -d); trap 'kill $SRV 2>/dev/null; rm -rf "$T"' EXIT
mkdir -p "$T/home/public_html/api" "$T/home/tmp"
cp src/api/lead.php "$T/home/public_html/api/"
php -S 127.0.0.1:8899 -t "$T/home/public_html" >/dev/null 2>&1 & SRV=$!
sleep 0.8
pass=0; fail=0
check() {  # nom, kutilgan kod, curl argumentlari...
  local name="$1" want="$2"; shift 2
  local got; got=$(curl -s -o /dev/null -w "%{http_code}" "$@")
  if [ "$got" = "$want" ]; then echo "  ✓ $name ($got)"; pass=$((pass+1)); else echo "  ✗ $name: kutildi $want, keldi $got"; fail=$((fail+1)); fi
}
U=http://127.0.0.1:8899/api/lead.php
O="Origin: https://conturavia.example"
check "GET rad etiladi" 405 "$U"
check "sozlanmagan (config yoʻq)" 500 -X POST -H "$O" "$U"
# Config public_html dan TASHQARIDA (tavsiya etilgan joy)
cat > "$T/home/conturavia-config.php" <<'PHP'
<?php return ['bot_token' => 'TEST', 'chat_id' => '1', 'allowed_origins' => ['https://conturavia.example']];
PHP
check "boshqa saytdan (Origin) — 403" 403 -X POST -H "Origin: https://evil.example" "$U"
check "Origin va Referer yoʻq — 403" 403 -X POST -d "name=Ali" "$U"
check "Referer orqali oʻz sayti — oʻtadi (keyingi tekshiruvgacha)" 429 -X POST -H "Referer: https://conturavia.example/aloqa/" -d "name=Ali" "$U"
check "honeypot toʻldirilgan — jim 200" 200 -X POST -H "$O" -d "website=spam" "$U"
check "vaqt belgisi yoʻq — 429" 429 -X POST -H "$O" -d "name=Ali&phone=998901234567" "$U"
TS=$(( ($(date +%s) - 10) * 1000 ))
check "telefon juda qisqa — 422" 422 -X POST -H "$O" -d "name=Ali&phone=12&ts=$TS" "$U"
check "+998 raqam 12 raqam emas — 422" 422 -X POST -H "$O" -d "name=Ali&phone=%2B99890123456&ts=$TS" "$U"
check "harfli telefon — 422" 422 -X POST -H "$O" -d "name=Ali&phone=abc901234567&ts=$TS" "$U"
check "ism juda qisqa — 422" 422 -X POST -H "$O" -d "name=A&phone=998901234567&ts=$TS" "$U"
head -c 30000 /dev/zero | tr '\0' a > "$T/big.txt"
check "katta soʻrov — 413" 413 -X POST -H "$O" --data-binary "@$T/big.txt" -H "Content-Type: application/x-www-form-urlencoded" "$U"
# Toʻgʻri ariza: soxta token bilan Telegram rad etadi (yoki tarmoq yoʻq) — 502, sir chiqmaydi
body=$(curl -s -X POST -H "$O" -d "name=Ali&phone=%2B998%2090%20123%2045%2067&ts=$TS" "$U")
if echo "$body" | grep -q '"send_failed"' && ! echo "$body" | grep -q TEST; then echo "  ✓ toʻgʻri ariza Telegram'ga uzatildi, xato javobida token yoʻq"; pass=$((pass+1)); else echo "  ✗ toʻgʻri ariza: $body"; fail=$((fail+1)); fi
# IP-limit: 10 daqiqada 5 tadan koʻp emas (yuqorida allaqachon bir nechta soʻrov hisoblandi)
for i in 1 2 3 4 5 6; do curl -s -o /dev/null -X POST -H "$O" -d "name=Ali&phone=12&ts=$TS" "$U"; done
check "IP-limit — 429" 429 -X POST -H "$O" -d "name=Ali&phone=998901234567&ts=$TS" "$U"
ls "$T/home/tmp" | grep -q conturavia_ && { echo "  ✓ cheklov fayllari public_html dan tashqarida (~/tmp)"; pass=$((pass+1)); } || { echo "  ✗ cheklov fayllari ~/tmp da emas"; fail=$((fail+1)); }
# Muvaffaqiyatli yoʻl va takroriy ariza: soxta Telegram server ({"ok":true} qaytaradi, kelgan matnni yozib qoʻyadi)
mkdir -p "$T/tg"; cat > "$T/tg/index.php" <<'PHP'
<?php file_put_contents(__DIR__ . '/got.txt', ($_POST['text'] ?? '') . "\n---\n", FILE_APPEND); header('Content-Type: application/json'); echo '{"ok":true}';
PHP
php -S 127.0.0.1:8898 "$T/tg/index.php" >/dev/null 2>&1 & TG=$!
sleep 0.6
cat > "$T/home/conturavia-config.php" <<'PHP'
<?php return ['bot_token' => 'TEST', 'chat_id' => '1', 'allowed_origins' => ['https://conturavia.example'], 'telegram_api' => 'http://127.0.0.1:8898'];
PHP
rm -f "$T"/home/tmp/conturavia_*        # IP-limitni tozalash
body=$(curl -s -X POST -H "$O" --data-urlencode "name=Ali <b>x</b>" --data-urlencode "phone=+998 90 123 45 67" -d "destination=Turkiya&ts=$TS" "$U")
[ "$body" = '{"ok":true}' ] && { echo "  ✓ toʻgʻri ariza — 200 ok"; pass=$((pass+1)); } || { echo "  ✗ toʻgʻri ariza: $body"; fail=$((fail+1)); }
grep -q "+998901234567" "$T/tg/got.txt" && grep -q "&lt;b&gt;x&lt;/b&gt;" "$T/tg/got.txt" && { echo "  ✓ Telegram matni: raqam normallashgan, HTML ekranlangan"; pass=$((pass+1)); } || { echo "  ✗ Telegram matni: $(cat "$T/tg/got.txt")"; fail=$((fail+1)); }
body=$(curl -s -X POST -H "$O" -d "name=Ali&phone=901234567&ts=$TS" "$U")
n=$(grep -c -- "---" "$T/tg/got.txt")
echo "$body" | grep -q duplicate && [ "$n" = 1 ] && { echo "  ✓ takroriy ariza (shu raqam, 10 daqiqa) qayta yuborilmadi"; pass=$((pass+1)); } || { echo "  ✗ takroriy: $body, yuborilgan: $n"; fail=$((fail+1)); }
kill $TG 2>/dev/null
echo "Natija: $pass ✓, $fail ✗"
[ $fail -eq 0 ]
