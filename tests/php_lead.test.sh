#!/usr/bin/env bash
# api/lead.php himoyasini tekshirish (Telegram'ga haqiqiy xabar yuborilmaydi).
#   bash tests/php_lead.test.sh
set -u
cd "$(dirname "$0")/.."
command -v php >/dev/null || { echo "PHP yoʻq — oʻtkazib yuborildi"; exit 0; }
T=$(mktemp -d); trap 'kill $SRV 2>/dev/null; rm -rf "$T"' EXIT
cp src/api/lead.php "$T/"
TMPDIR="$T" php -S 127.0.0.1:8899 -t "$T" >/dev/null 2>&1 & SRV=$!   # IP-limit fayli ham vaqtinchalik papkada
sleep 0.8
pass=0; fail=0
check() {  # nom, kutilgan kod, curl argumentlari...
  local name="$1" want="$2"; shift 2
  local got; got=$(curl -s -o /dev/null -w "%{http_code}" "$@")
  if [ "$got" = "$want" ]; then echo "  ✓ $name ($got)"; pass=$((pass+1)); else echo "  ✗ $name: kutildi $want, keldi $got"; fail=$((fail+1)); fi
}
U=http://127.0.0.1:8899/lead.php
check "GET rad etiladi" 405 "$U"
check "sozlanmagan (config.php yoʻq)" 500 -X POST "$U"
cat > "$T/config.php" <<'PHP'
<?php return ['bot_token' => 'TEST', 'chat_id' => '1', 'allowed_origin' => 'https://contur.example'];
PHP
check "boshqa saytdan (Origin) — 403" 403 -X POST -H "Origin: https://evil.example" "$U"
check "honeypot toʻldirilgan — jim 200" 200 -X POST -d "website=spam" "$U"
check "vaqt belgisi yoʻq — 429" 429 -X POST -d "name=Ali&phone=998901234567" "$U"
TS=$(( ($(date +%s) - 10) * 1000 ))
check "telefon notoʻgʻri — 422" 422 -X POST -d "name=Ali&phone=12&ts=$TS" "$U"
check "ism juda qisqa — 422" 422 -X POST -d "name=A&phone=998901234567&ts=$TS" "$U"
echo "Natija: $pass ✓, $fail ✗"
[ $fail -eq 0 ]
