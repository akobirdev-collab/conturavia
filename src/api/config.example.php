<?php
/**
 * ConTuravia — ariza formasi sozlamalari (NAMUNA).
 *
 * XAVFSIZ JOYLASHTIRISH (tavsiya etiladi):
 *   Shu faylni nusxalab, nomini  conturavia-config.php  qiling va uni public_html DAN TASHQARIGA,
 *   hisobingizning bosh papkasiga qoʻying:
 *       /home/<cpanel_login>/conturavia-config.php      ← shu yerda
 *       /home/<cpanel_login>/public_html/api/lead.php    ← forma shu faylni oʻzi topadi
 *   Shunda PHP biror sabab bilan ishlamay qolsa ham token brauzerdan ochilmaydi.
 *
 *   Muqobil (zaxira) joy: public_html/api/config.php — .htaccess u yerga kirishni yopadi,
 *   lekin public_html dan tashqarisi xavfsizroq.
 *
 * Fayl huquqi: 600 (faqat egasi oʻqiy oladi). cPanel → File Manager → faylni tanlang → Permissions.
 * Bu faylni hech kimga bermang, GitHub'ga yuklamang, ZIP arxivga qoʻshmang.
 *
 * bot_token:       @BotFather bergan token (masalan 1234567890:AA...).
 * chat_id:         arizalar keladigan chat/guruh ID raqami. Olish: botga yoki guruhga xabar yozing, keyin
 *                  brauzerda https://api.telegram.org/bot<TOKEN>/getUpdates ni oching va "chat":{"id": ...} ni oling.
 *                  Guruh ID odatda minus bilan boshlanadi (masalan -1001234567890).
 * allowed_origins: forma qaysi saytdan yuborilishi mumkin. Boʻsh qoldirmang.
 */
return [
    'bot_token' => '',
    'chat_id' => '',
    'allowed_origins' => [
        'https://conturavia.uz',
    ],
];
