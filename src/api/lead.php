<?php
/**
 * ConTuravia — "menga qoʻngʻiroq qiling" arizasi (sayt formasi -> Telegram bot).
 * Bu bronlash emas: faqat ism, telefon va ixtiyoriy izoh menejerga Telegram orqali yuboriladi.
 *
 * Sozlash: src/api/config.example.php dagi izohga qarang (config fayli public_html dan TASHQARIDA turadi).
 *
 * Himoya:
 *   - faqat POST, soʻrov hajmi cheklangan;
 *   - Origin/Referer tekshiruvi (boshqa saytdan yuborib boʻlmaydi — bu formada CSRF himoyasi vazifasini bajaradi:
 *     foydalanuvchi sessiyasi yoʻq, shuning uchun token oʻrniga manba tekshiriladi);
 *   - honeypot maydon va vaqt belgisi (botlar uchun);
 *   - IP boʻyicha cheklov: 10 daqiqada 5 ta soʻrov;
 *   - bir xil telefon raqamidan 10 daqiqa ichida takroriy ariza qayta yuborilmaydi;
 *   - maydonlar tozalanadi, uzunligi cheklanadi, Telegram'ga HTML-ekranlangan holda boradi.
 * Token faqat serverda saqlanadi va brauzerga hech qachon chiqmaydi.
 */
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');

function respond(int $code, array $body): void
{
    http_response_code($code);
    echo json_encode($body, JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    respond(405, ['ok' => false, 'error' => 'method_not_allowed']);
}
if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 20000) {
    respond(413, ['ok' => false, 'error' => 'too_large']);
}
if (!function_exists('mb_substr')) {
    respond(500, ['ok' => false, 'error' => 'mbstring_missing']);
}

// ------------------------------------------------------------------ sozlamalar
// Qidirish tartibi: muhit oʻzgaruvchisi -> public_html dan tashqarida -> api/config.php (zaxira)
$candidates = array_filter([
    getenv('CONTURAVIA_CONFIG') ?: null,
    dirname(__DIR__, 2) . '/conturavia-config.php',
    __DIR__ . '/config.php',
]);
$config = null;
foreach ($candidates as $file) {
    if (is_file($file) && is_readable($file)) {
        $config = require $file;
        break;
    }
}
if (!is_array($config)) {
    respond(500, ['ok' => false, 'error' => 'not_configured']);
}
$token = trim((string)($config['bot_token'] ?? ''));
$chatId = trim((string)($config['chat_id'] ?? ''));
if ($token === '' || $chatId === '') {
    respond(500, ['ok' => false, 'error' => 'not_configured']);
}

// ------------------------------------------------------------------ manba (Origin / Referer)
$allowed = $config['allowed_origins'] ?? ($config['allowed_origin'] ?? []);
$allowed = array_values(array_filter(array_map(
    static fn($o): string => strtolower(rtrim(trim((string)$o), '/')),
    is_array($allowed) ? $allowed : [$allowed]
)));
if ($allowed) {
    $origin = strtolower(rtrim((string)($_SERVER['HTTP_ORIGIN'] ?? ''), '/'));
    if ($origin === '' || $origin === 'null') {
        $ref = parse_url((string)($_SERVER['HTTP_REFERER'] ?? ''));
        $origin = isset($ref['scheme'], $ref['host'])
            ? strtolower($ref['scheme'] . '://' . $ref['host'] . (isset($ref['port']) ? ':' . $ref['port'] : ''))
            : '';
    }
    if ($origin === '' || !in_array($origin, $allowed, true)) {
        respond(403, ['ok' => false, 'error' => 'forbidden']);
    }
}

// ------------------------------------------------------------------ botlar
// Honeypot: odam koʻrmaydigan maydon toʻldirilgan boʻlsa — bot (botga "muvaffaqiyat" deb javob qaytadi)
if (!empty($_POST['website'])) {
    respond(200, ['ok' => true]);
}
// Forma ochilgan vaqt (JS qoʻyadi): 3 soniyadan tez yoki 24 soatdan eski boʻlsa — rad etiladi
$ts = (int)($_POST['ts'] ?? 0);
$age = time() * 1000 - $ts;
if ($ts <= 0 || $age < 3000 || $age > 86400000) {
    respond(429, ['ok' => false, 'error' => 'too_fast']);
}

// ------------------------------------------------------------------ cheklovlar uchun papka
// cPanel'da har bir hisobning /home/<login>/tmp papkasi bor (public_html dan tashqarida).
function storage_dir(): string
{
    foreach ([dirname(__DIR__, 2) . '/tmp', sys_get_temp_dir()] as $dir) {
        if ($dir !== '' && is_dir($dir) && is_writable($dir)) {
            return rtrim($dir, '/');
        }
    }
    return sys_get_temp_dir();
}

/** Oxirgi $window soniyadagi yozuvlar soni; $record=true boʻlsa hozirgi vaqtni ham qoʻshadi. */
function hits(string $key, int $window, bool $record): int
{
    $file = storage_dir() . '/conturavia_' . hash('sha256', $key);
    $now = time();
    $fh = @fopen($file, 'c+');
    if ($fh === false) {
        return 0;
    }
    flock($fh, LOCK_EX);
    $list = array_filter(
        array_map('intval', explode(',', (string)stream_get_contents($fh))),
        static fn(int $t): bool => $t > $now - $window
    );
    if ($record) {
        $list[] = $now;
        ftruncate($fh, 0);
        rewind($fh);
        fwrite($fh, implode(',', $list));
    }
    flock($fh, LOCK_UN);
    fclose($fh);
    return count($list);
}

$ip = (string)($_SERVER['REMOTE_ADDR'] ?? 'unknown');
if (hits('ip:' . $ip, 600, true) > 5) {
    respond(429, ['ok' => false, 'error' => 'rate_limited']);
}

// ------------------------------------------------------------------ maydonlar
function field(string $key, int $max): string
{
    $v = trim((string)($_POST[$key] ?? ''));
    if (!mb_check_encoding($v, 'UTF-8')) {
        return '';
    }
    $v = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $v) ?? '';
    return mb_substr($v, 0, $max);
}

$name = field('name', 80);
$phone = field('phone', 20);
$destination = field('destination', 80);
$dates = field('dates', 80);
$message = field('message', 1000);
$lang = field('lang', 2);
$lang = in_array($lang, ['uz', 'en', 'ru'], true) ? $lang : 'uz';

// Telefon: faqat raqamlar, + va oddiy ajratgichlar; 9–15 raqam (E.164).
// Oʻzbekiston raqami: 998 + 9 raqam (jami 12) yoki 9 raqamli mahalliy yozuv (998 qoʻshiladi).
$digits = preg_replace('/\D/', '', $phone) ?? '';
$phoneOk = preg_match('/^\+?[\d\s()\-]{9,20}$/', $phone) === 1;
if (strlen($digits) === 9) {
    $digits = '998' . $digits;
}
if (str_starts_with($digits, '998') && strlen($digits) !== 12) {
    $phoneOk = false;
}
if (strlen($digits) < 9 || strlen($digits) > 15) {
    $phoneOk = false;
}
if (mb_strlen($name) < 2 || !$phoneOk) {
    respond(422, ['ok' => false, 'error' => 'invalid']);
}

// Takroriy ariza (ikki marta bosish, sahifani yangilash): 10 daqiqa ichida shu raqamdan qayta yuborilmaydi
if (hits('phone:' . $digits, 600, false) > 0) {
    respond(200, ['ok' => true, 'duplicate' => true]);
}

// ------------------------------------------------------------------ Telegram
$h = static fn(string $s): string => htmlspecialchars($s, ENT_QUOTES | ENT_HTML5, 'UTF-8');
$lines = [
    '<b>🧳 Yangi ariza — ConTuravia sayti</b>',
    '',
    '<b>Ism:</b> ' . $h($name),
    '<b>Telefon:</b> +' . $h($digits),
];
if ($destination !== '') $lines[] = '<b>Yoʻnalish:</b> ' . $h($destination);
if ($dates !== '') $lines[] = '<b>Sanalar:</b> ' . $h($dates);
if ($message !== '') $lines[] = '<b>Izoh:</b> ' . $h($message);
$lines[] = '<b>Til:</b> ' . strtoupper($lang);

$payload = http_build_query([
    'chat_id' => $chatId,
    'text' => implode("\n", $lines),
    'parse_mode' => 'HTML',
    'disable_web_page_preview' => 'true',
]);
// telegram_api — faqat test uchun (soxta server); odatda boʻsh qoldiriladi
$api = rtrim((string)($config['telegram_api'] ?? 'https://api.telegram.org'), '/');
$url = $api . '/bot' . $token . '/sendMessage';

$res = false;
$code = 0;
if (function_exists('curl_init')) {
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => $payload,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CONNECTTIMEOUT => 5,
        CURLOPT_TIMEOUT => 10,
        CURLOPT_SSL_VERIFYPEER => true,
    ]);
    $res = curl_exec($ch);
    $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
} else {
    $ctx = stream_context_create(['http' => [
        'method' => 'POST',
        'header' => "Content-Type: application/x-www-form-urlencoded\r\n",
        'content' => $payload,
        'timeout' => 10,
        'ignore_errors' => true,
    ]]);
    $res = @file_get_contents($url, false, $ctx);
    $code = 200;
}
$json = is_string($res) ? json_decode($res, true) : null;
$sent = $code === 200 && is_array($json) && ($json['ok'] ?? false) === true;

if (!$sent) {
    // Tokenni logga yozmaymiz — faqat Telegram javobining tavsifi
    $desc = is_array($json) ? (string)($json['description'] ?? '') : 'no response';
    error_log('ConTuravia lead: Telegram API ga yuborib boʻlmadi (HTTP ' . $code . '): ' . mb_substr($desc, 0, 200));
    respond(502, ['ok' => false, 'error' => 'send_failed']);
}
hits('phone:' . $digits, 600, true);
respond(200, ['ok' => true]);
