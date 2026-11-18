<?php
/**
 * ConTur — ariza qabul qilish (sayt formasi -> Telegram bot).
 *
 * Sozlash:
 *   1) config.example.php faylidan nusxa olib, config.php deb nomlang.
 *   2) bot_token va chat_id ni kiriting.
 *   3) src/data.json ichida "lead_form": { "enabled": true } qiling va build.py ni qayta ishga tushiring.
 *
 * Himoya: faqat POST, honeypot maydon, juda tez yuborishni bloklash,
 * IP bo'yicha cheklov (10 daqiqada 5 ta), maydonlarni tekshirish.
 * Token faqat serverda saqlanadi va brauzerga hech qachon chiqmaydi.
 */
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

function respond(int $code, array $body): void
{
    http_response_code($code);
    echo json_encode($body, JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    respond(405, ['ok' => false, 'error' => 'method_not_allowed']);
}

$configFile = __DIR__ . '/config.php';
if (!is_file($configFile)) {
    respond(500, ['ok' => false, 'error' => 'not_configured']);
}
$config = require $configFile;
$token = trim((string)($config['bot_token'] ?? ''));
$chatId = trim((string)($config['chat_id'] ?? ''));
if ($token === '' || $chatId === '') {
    respond(500, ['ok' => false, 'error' => 'not_configured']);
}

// Faqat o'z saytingizdan kelgan so'rovlar (ixtiyoriy)
$allowed = trim((string)($config['allowed_origin'] ?? ''));
if ($allowed !== '' && isset($_SERVER['HTTP_ORIGIN']) && rtrim($_SERVER['HTTP_ORIGIN'], '/') !== rtrim($allowed, '/')) {
    respond(403, ['ok' => false, 'error' => 'forbidden']);
}

// Honeypot: odam ko'rmaydigan maydon to'ldirilgan bo'lsa — bot
if (!empty($_POST['website'])) {
    respond(200, ['ok' => true]);
}

// Forma ochilgan vaqt (JS qoʻyadi). Yoʻq boʻlsa yoki 3 soniyadan tez yuborilsa — bot ehtimoli yuqori.
// 24 soatdan eski sahifadan kelgan soʻrov ham rad etiladi.
$ts = (int)($_POST['ts'] ?? 0);
$age = time() * 1000 - $ts;
if ($ts <= 0 || $age < 3000 || $age > 86400000) {
    respond(429, ['ok' => false, 'error' => 'too_fast']);
}

// IP bo'yicha cheklov: 10 daqiqada 5 tadan ko'p emas
$ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
$bucket = sys_get_temp_dir() . '/contur_lead_' . hash('sha256', $ip);
$now = time();
$hits = [];
if (is_file($bucket)) {
    $hits = array_filter(
        array_map('intval', explode(',', (string)file_get_contents($bucket))),
        static fn(int $t): bool => $t > $now - 600
    );
}
if (count($hits) >= 5) {
    respond(429, ['ok' => false, 'error' => 'rate_limited']);
}
$hits[] = $now;
@file_put_contents($bucket, implode(',', $hits), LOCK_EX);

// Maydonlarni tozalash va tekshirish
function field(string $key, int $max): string
{
    $v = trim((string)($_POST[$key] ?? ''));
    $v = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $v) ?? '';
    return mb_substr($v, 0, $max);
}

if (!function_exists('mb_substr')) {
    respond(500, ['ok' => false, 'error' => 'mbstring_missing']);
}

$name = field('name', 80);
$phone = field('phone', 20);
$destination = field('destination', 80);
$dates = field('dates', 80);
$message = field('message', 1000);
$lang = field('lang', 2);
$lang = in_array($lang, ['uz', 'en', 'ru'], true) ? $lang : 'uz';

$phoneDigits = preg_replace('/\D/', '', $phone) ?? '';
if (mb_strlen($name) < 2 || strlen($phoneDigits) < 9 || strlen($phoneDigits) > 15) {
    respond(422, ['ok' => false, 'error' => 'invalid']);
}

$h = static fn(string $s): string => htmlspecialchars($s, ENT_QUOTES | ENT_HTML5, 'UTF-8');
$lines = [
    '<b>🧳 Yangi ariza — ConTur sayti</b>',
    '',
    '<b>Ism:</b> ' . $h($name),
    '<b>Telefon:</b> ' . $h($phone),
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
$url = 'https://api.telegram.org/bot' . $token . '/sendMessage';

$sent = false;
if (function_exists('curl_init')) {
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => $payload,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 10,
    ]);
    $res = curl_exec($ch);
    $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    $sent = $res !== false && $code === 200;
} else {
    $ctx = stream_context_create(['http' => [
        'method' => 'POST',
        'header' => "Content-Type: application/x-www-form-urlencoded\r\n",
        'content' => $payload,
        'timeout' => 10,
    ]]);
    $res = @file_get_contents($url, false, $ctx);
    $sent = $res !== false && str_contains((string)$res, '"ok":true');
}

if (!$sent) {
    error_log('ConTur lead: Telegram API ga yuborib boʻlmadi');
    respond(502, ['ok' => false, 'error' => 'send_failed']);
}
respond(200, ['ok' => true]);
