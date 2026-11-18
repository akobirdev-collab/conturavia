#!/usr/bin/env bash
# ConTur — barcha tekshiruvlar bitta buyruq bilan.
#   bash tests/run_all.sh          # build + statik tekshiruv + brauzer testlari
#   bash tests/run_all.sh --perf   # + kadr tezligi oʻlchovi (telefon/noutbuk, ~2 daqiqa)
# Talablar: Python 3, Node.js va Playwright (Chromium) — `npm i -D playwright && npx playwright install chromium`.
# PHP oʻrnatilgan boʻlsa — api/*.php sintaksisi ham tekshiriladi.
set -u
cd "$(dirname "$0")/.."
ROOT="$PWD"
FAILED=()
step() { echo; echo "━━ $1"; }
run() { local name="$1"; shift; if "$@"; then echo "   ✓ $name"; else echo "   ✗ $name"; FAILED+=("$name"); fi; }

step "1. Build (4 ta rejim) va statik tekshiruv"
run "build: production (dist/)"        python3 src/build.py
run "check: dist/"                     python3 src/tools/check_site.py dist
run "build: demo (preview/)"           python3 src/build.py --demo
run "check: preview/"                  python3 src/tools/check_site.py preview
run "build: taqdimot (taqdimot/)"      python3 src/build.py --presentation
run "check: taqdimot/"                 python3 src/tools/check_site.py taqdimot
run "build: onlayn (online/)"          python3 src/build.py --online
run "check: online/"                   python3 src/tools/check_site.py online
if command -v php >/dev/null 2>&1; then
  for f in src/api/*.php; do run "php -l $f" php -l "$f"; done
  run "api/lead.php himoyasi (405/403/429/422, honeypot)" bash tests/php_lead.test.sh
fi

if ! node -e "require('playwright')" >/dev/null 2>&1; then
  echo; echo "Playwright topilmadi — brauzer testlari oʻtkazib yuborildi."
else
  step "2. Brauzer testlari"
  python3 -m http.server 8811 --bind 127.0.0.1 --directory preview >/dev/null 2>&1 & P1=$!
  python3 -m http.server 8830 --bind 127.0.0.1 --directory taqdimot >/dev/null 2>&1 & P2=$!
  python3 tests/serve_online.py online 8820 >/dev/null 2>&1 & P3=$!
  trap 'kill $P1 $P2 $P3 2>/dev/null' EXIT
  sleep 1.2
  run "browser.test.js (demo: katalog, filtr, lightbox, menyu, tillar, oyna, slayder)" node tests/browser.test.js http://127.0.0.1:8811/ "$ROOT/preview"
  run "features.test.js (kirish oynasi, fon slayderi, narxlar, telefonlar, reduced motion)" node tests/features.test.js
  run "file.test.js (taqdimot: index.html ni ikki marta bosib ochish)" node tests/file.test.js "$ROOT/taqdimot"
  run "online.test.js (havola orqali ochiladigan versiya, qatʼiy CSP)" node tests/online.test.js
  run "overflow.test.js (8 kenglik: gorizontal scroll, JS xatolari)" node tests/overflow.test.js http://127.0.0.1:8820/ \
      index.html en/index.html ru/index.html turlar/index.html turlar/pxuket-10-kecha-namuna/index.html yonalishlar/index.html \
      baa/index.html yevropa/index.html xizmatlar/index.html biz-haqimizda/index.html galereya/index.html aloqa/index.html
  if [ "${1:-}" = "--perf" ]; then
    step "3. Kadr tezligi"
    node tests/perf.js
  fi
fi

echo
if [ ${#FAILED[@]} -eq 0 ]; then echo "NATIJA: hammasi oʻtdi ✓"; exit 0; fi
echo "NATIJA: ${#FAILED[@]} ta xato:"; printf '   - %s\n' "${FAILED[@]}"; exit 1
