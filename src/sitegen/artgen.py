"""Yoʻnalishlar uchun bir xil uslubdagi illyustratsiyalar (SVG, 1200×800).

Qachon ishlatiladi: haqiqiy surat mavjud boʻlmaganda (masalan, onlayn koʻrinishda tashqi rasmlar
bloklanadi). Uslub Istanbul suratiga moslab tanlangan: toʻq koʻk osmon → toʻq sariq ufq, toʻq koʻk
siluetlar, iliq chiroqlar, suvda quyosh aksi va har birida ConTur samolyoti izi bilan.
Bu suratlar emas — illyustratsiya; kompaniya suratlari kelganda avtomatik ularning oʻrnini egallaydi.
"""
import math
import random

W, H = 1200, 800
HY = 545          # ufq chizigʻi

FAR, MID, NEAR, DEEP = "#2b4180", "#16306a", "#0b1a40", "#071230"
LIGHT = "#ffb75e"


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def poly(pts, fill, extra=""):
    return f'<path d="M{" L".join(f"{_f(x)} {_f(y)}" for x, y in pts)}Z" fill="{fill}"{extra}/>'


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="{fill}"{extra}/>'


# ------------------------------------------------------------------ umumiy qatlamlar
def defs(sun_x, sun_y):
    return f"""<defs>
<linearGradient id="s" x1="0" y1="0" x2="0" y2="{HY}" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#081d4b"/><stop offset=".48" stop-color="#1a4590"/><stop offset=".72" stop-color="#3f68ad"/>
<stop offset=".85" stop-color="#d9825f"/><stop offset=".94" stop-color="#ff7a2a"/><stop offset="1" stop-color="#ffb25a"/></linearGradient>
<radialGradient id="g" cx="{sun_x}" cy="{sun_y}" r="330" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#ffe7b5" stop-opacity=".95"/><stop offset=".18" stop-color="#ffb35c" stop-opacity=".6"/>
<stop offset=".5" stop-color="#ff7a2a" stop-opacity=".18"/><stop offset="1" stop-color="#ff7a2a" stop-opacity="0"/></radialGradient>
<linearGradient id="w" x1="0" y1="{HY}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#27447f"/><stop offset=".35" stop-color="#132c60"/><stop offset="1" stop-color="#06112d"/></linearGradient>
<linearGradient id="d" x1="0" y1="{HY}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#3a3466"/><stop offset=".4" stop-color="#1b2552"/><stop offset="1" stop-color="#08122e"/></linearGradient>
<linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".75"/></linearGradient>
<pattern id="p" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.3" fill="#fff" opacity=".07"/></pattern>
</defs>"""


def sky(sun_x, sun_y, rnd):
    stars = "".join(f'<circle cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(12, 230)}" r="{rnd.choice((1, 1.3, 1.7))}" fill="#fff" opacity="{rnd.choice((.35, .5, .7))}"/>'
                    for _ in range(26))
    return (f'<rect width="{W}" height="{HY}" fill="url(#s)"/><rect width="{W}" height="{HY - 120}" fill="url(#p)"/>{stars}'
            f'<circle cx="{sun_x}" cy="{sun_y}" r="330" fill="url(#g)"/>'
            f'<circle cx="{sun_x}" cy="{sun_y}" r="46" fill="#ffe2a6"/>')


def jet(x, y, s=1.0):
    """Osmondagi kichik ConTur samolyoti va uning izi (hamma rasmda bir xil yoʻnalishda)."""
    return (f'<g transform="translate({_f(x)} {_f(y)}) rotate(-16) scale({s})">'
            f'<rect x="-260" y="-1.6" width="250" height="3.2" rx="1.6" fill="url(#t)"/>'
            f'<path d="M22 0C22-2.4 18-3.2 12-3.2L-14-3L-20-12H-25L-21-3L-28-2.6L-31-7H-34L-32 0L-34 7H-31L-28 2.6L-21 3L-25 12H-20L-14 3L12 3.2C18 3.2 22 2.4 22 0Z" fill="#fff"/>'
            f'<path d="M4-3L-6-22H-11L-4-3ZM4 3L-6 22H-11L-4 3Z" fill="#fff"/></g>')


def water(sun_x, rnd, ground=False):
    if ground:
        return f'<rect y="{HY}" width="{W}" height="{H - HY}" fill="url(#d)"/>'
    out = [f'<rect y="{HY}" width="{W}" height="{H - HY}" fill="url(#w)"/>']
    y, i = HY + 6, 0
    while y < H - 10:   # quyosh aksi
        wdt = max(18, 230 - i * 15 + rnd.randint(-30, 30))
        out.append(rect(sun_x - wdt / 2 + rnd.randint(-14, 14), y, wdt, 3 + i * .25, LIGHT, f' opacity="{max(.08, .75 - i * .05):.2f}"'))
        y += 9 + i * 2.6
        i += 1
    for _ in range(18):   # mayda toʻlqinlar
        x0, y0 = rnd.randint(0, W), rnd.randint(HY + 20, H - 20)
        out.append(rect(x0, y0, rnd.randint(30, 90), 2, "#fff", ' opacity=".06"'))
    return "".join(out)


def lights(rnd, boxes, n=1.0):
    """Binolarda iliq chiroqlar: boxes = [(x, y, w, h)]."""
    out = []
    for x, y, w, h in boxes:
        k = int(w * h / 900 * n)
        for _ in range(k):
            lx, ly = rnd.uniform(x + 3, x + w - 6), rnd.uniform(y + 4, y + h - 8)
            out.append(rect(lx, ly, 3, 4, LIGHT, f' opacity="{rnd.choice((.45, .7, .9))}"'))
    return "".join(out)


def skyline(rnd, x0, x1, hmin, hmax, fill, base=HY, wmin=24, wmax=60, gap=(0, 6)):
    out, boxes, x = [], [], x0
    while x < x1:
        w = rnd.randint(wmin, wmax)
        h = rnd.randint(hmin, hmax)
        out.append(rect(x, base - h, w, h + 2, fill))
        boxes.append((x, base - h, w, h))
        x += w + rnd.randint(*gap)
    return "".join(out), boxes


def palm(x, base, h, lean, fill, s=1.0):
    tx, ty = x + lean, base - h
    trunk = f'<path d="M{_f(x - 6 * s)} {base} Q{_f(x + lean * .4)} {_f(base - h * .55)} {_f(tx - 2 * s)} {_f(ty)} L{_f(tx + 3 * s)} {_f(ty)} Q{_f(x + lean * .45 + 5 * s)} {_f(base - h * .5)} {_f(x + 6 * s)} {base}Z" fill="{fill}"/>'
    leaves = []
    for ang, ln, droop in ((-168, 92, 34), (-140, 86, 22), (-110, 70, 6), (-75, 72, 4), (-40, 88, 22), (-10, 94, 36), (20, 80, 44), (190, 76, 46)):
        a = math.radians(ang)
        ex, ey = tx + math.cos(a) * ln * s, ty + math.sin(a) * ln * s + droop * s
        mx, my = tx + math.cos(a) * ln * .55 * s, ty + math.sin(a) * ln * .55 * s - 16 * s
        nx, ny = -math.sin(a) * 9 * s, math.cos(a) * 9 * s
        leaves.append(f'<path d="M{_f(tx)} {_f(ty)} Q{_f(mx + nx)} {_f(my + ny)} {_f(ex)} {_f(ey)} Q{_f(mx - nx)} {_f(my - ny + 6 * s)} {_f(tx)} {_f(ty)}Z" fill="{fill}"/>')
    return trunk + "".join(leaves)


def dome(cx, r, base, fill, finial=True):
    d = f'<path d="M{_f(cx - r)} {base} A{r} {r} 0 0 1 {_f(cx + r)} {base}Z" fill="{fill}"/>'
    if finial:
        d += rect(cx - 1.5, base - r - 22, 3, 24, fill) + f'<circle cx="{cx}" cy="{_f(base - r - 4)}" r="4" fill="{fill}"/>'
    return d


def minaret(x, top, base, w, fill):
    return (rect(x - w / 2, top, w, base - top, fill) + rect(x - w / 2 - 3, top + 30, w + 6, 5, fill)
            + rect(x - w / 2 - 2, top + 70, w + 4, 4, fill) + poly([(x - w / 2, top), (x, top - 42), (x + w / 2, top)], fill))


def karst(x, w, h, fill, base=HY + 6, lean=0.0):
    return (f'<path d="M{_f(x)} {base} C{_f(x - w * .06)} {_f(base - h * .55)} {_f(x + w * (.05 + lean))} {_f(base - h)} {_f(x + w * (.42 + lean))} {_f(base - h)} '
            f'C{_f(x + w * (.8 + lean))} {_f(base - h)} {_f(x + w * 1.04)} {_f(base - h * .62)} {_f(x + w * .97)} {_f(base - h * .3)} '
            f'C{_f(x + w * .93)} {_f(base - h * .12)} {_f(x + w)} {_f(base - 4)} {_f(x + w * 1.02)} {base}Z" fill="{fill}"/>')


def smooth(pts, fill, extra=""):
    """Nuqtalar orqali silliq yopiq shakl (oʻrta nuqtalar orqali kvadratik egri chiziqlar)."""
    n = len(pts)
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    d = f"M{_f(mids[-1][0])} {_f(mids[-1][1])}"
    for i in range(n):
        d += f" Q{_f(pts[i][0])} {_f(pts[i][1])} {_f(mids[i][0])} {_f(mids[i][1])}"
    return f'<path d="{d}Z" fill="{fill}"{extra}/>'


def rock(rnd, x, w, h, fill, base=HY + 8):
    """Ohaktosh qoya (Pxuket, Xalong): tik yonlar, yumaloq notekis tepa, suv yemirgan etak."""
    a, b = rnd.uniform(.84, 1.0), rnd.uniform(.86, 1.0)
    pts = [(x + w * .12, base + 30), (x + w * .14, base - h * .08), (x + w * .01, base - h * .42), (x + w * .03, base - h * .78),
           (x + w * .26, base - h * a), (x + w * .5, base - h * (a - .06)), (x + w * .74, base - h * b),
           (x + w * .99, base - h * .72), (x + w * 1.03, base - h * .38), (x + w * .9, base - h * .08), (x + w * .9, base + 30)]
    return smooth(pts, fill)


def ridge(pts, fill, base=HY + 2):
    return poly([(pts[0][0], base)] + pts + [(pts[-1][0], base)], fill)


# ------------------------------------------------------------------ manzaralar
def s_turkiya(r):
    sx, sy = 560, 500
    o = [sky(sx, sy, r), jet(930, 150, .9)]
    sk, _ = skyline(r, 0, W, 14, 46, FAR, wmin=20, wmax=44)
    o.append(sk)
    # Sulaymoniya uslubidagi masjid
    o += [rect(170, 470, 300, 76, MID), dome(320, 74, 470, MID), dome(232, 44, 482, MID, False), dome(408, 44, 482, MID, False),
          minaret(165, 330, 546, 11, MID), minaret(475, 330, 546, 11, MID), minaret(205, 372, 546, 9, MID), minaret(435, 372, 546, 9, MID)]
    o.append(water(sx, r))
    # Galata minorasi tepalikda
    o.append(f'<path d="M640 800 L640 610 Q760 560 880 575 Q1010 585 1200 560 L1200 800Z" fill="{NEAR}"/>')
    o += [rect(788, 330, 64, 260, NEAR), rect(780, 322, 80, 10, NEAR), rect(784, 336, 72, 6, NEAR),
          poly([(782, 322), (820, 205), (858, 322)], NEAR), rect(818.5, 182, 3, 26, NEAR), f'<circle cx="820" cy="198" r="4" fill="{NEAR}"/>']
    o.append(lights(r, [(796, 360, 48, 200)], .55))
    houses, boxes = [], []
    for x, w, h in ((650, 60, 70), (712, 70, 52), (880, 66, 64), (950, 80, 84), (1034, 70, 60), (1108, 92, 78)):
        y = 600 - h + (0 if x < 760 else 14)
        houses.append(rect(x, y, w, h + 200, NEAR) + poly([(x - 4, y), (x + w / 2, y - 18), (x + w + 4, y)], NEAR))
        boxes.append((x, y + 6, w, h))
    o += houses
    o.append(lights(r, boxes, 1.3))
    o.append(f'<path d="M80 650 h150 l-12 16 h-126Z M110 636 h80 v14 h-80Z" fill="{NEAR}"/>' + lights(r, [(112, 640, 76, 8)], 2))
    return o


def s_baa(r):
    sx, sy = 330, 480
    o = [sky(sx, sy, r), jet(930, 140)]
    sk, _ = skyline(r, 470, W, 40, 120, FAR, wmin=18, wmax=40, gap=(2, 10))
    o.append(sk)
    # Burj Xalifa
    cx, steps = 800, [(46, HY), (46, 440), (37, 440), (37, 352), (29, 352), (29, 272), (21, 272), (21, 205), (14, 205), (14, 146), (8, 146), (8, 104), (3.5, 104), (1.5, 44), (0, 26)]
    left = [(cx - hw, y) for hw, y in steps]
    right = [(cx + hw, y) for hw, y in reversed(steps)]
    o.append(poly(left + right, MID))
    o.append(lights(r, [(cx - 40, 445, 80, 95), (cx - 32, 357, 64, 80), (cx - 24, 277, 48, 70)], .9))
    sk2, b2 = skyline(r, 560, 760, 90, 230, MID, wmin=26, wmax=48, gap=(4, 14))
    sk3, b3 = skyline(r, 845, 1150, 80, 250, MID, wmin=24, wmax=50, gap=(4, 14))
    o += [sk2, sk3, lights(r, b2 + b3, .8)]
    # Emirates Towers (uchburchak tepali)
    o += [poly([(985, HY), (985, 250), (1016, 214), (1016, HY)], MID), poly([(1040, HY), (1040, 300), (1066, 270), (1066, HY)], MID)]
    o.append(water(sx, r))
    # Burj al-Arab — yelkan
    o += [f'<path d="M150 600 h170 v10 h-170Z" fill="{NEAR}"/>', rect(176, 330, 8, 272, NEAR),
          f'<path d="M184 336 Q330 420 300 600 L184 600Z" fill="{NEAR}"/>', f'<path d="M150 600 L176 330 L184 330 L162 600Z" fill="{NEAR}"/>',
          f'<ellipse cx="172" cy="420" rx="30" ry="6" fill="{NEAR}"/>']
    o.append(lights(r, [(196, 420, 70, 170)], .7))
    return o


def s_gruziya(r):
    sx, sy = 880, 455
    o = [sky(sx, sy, r), jet(300, 150)]
    # Kavkaz togʻlari (qorli choʻqqilar)
    peaks = [(0, 430), (90, 360), (160, 400), (250, 300), (330, 380), (430, 330), (520, 410), (640, 320), (720, 390), (820, 350), (950, 420), (1060, 340), (1200, 400)]
    o.append(ridge(peaks, FAR))
    snow = []
    for i in range(1, len(peaks) - 1):
        x, y = peaks[i]
        if y < peaks[i - 1][1] and y < peaks[i + 1][1]:
            snow.append(poly([(x - 26, y + 34), (x, y), (x + 28, y + 36), (x + 10, y + 28), (x - 4, y + 38)], "#c9d4ee", ' opacity=".55"'))
    o += snow
    o.append(ridge([(0, 480), (180, 450), (320, 470), (480, 430), (640, 470), (800, 440), (980, 470), (1200, 445)], "#20387a"))
    o.append(water(sx, r))
    # chap tepalik va Narikala qalʼasi
    o.append(f'<path d="M0 640 L0 455 Q120 420 230 400 Q330 392 420 450 Q470 500 520 640Z" fill="{MID}"/>')
    wall = [(70, 432), (140, 412), (230, 396), (320, 398), (390, 430)]
    merl = []
    for (x1, y1), (x2, y2) in zip(wall, wall[1:]):
        n = int((x2 - x1) / 14)
        for k in range(n):
            x = x1 + (x2 - x1) * k / n
            y = y1 + (y2 - y1) * k / n
            merl.append(rect(x, y - 22, 9, 24, MID))
    o.append(f'<path d="M{" L".join(f"{x} {y - 14}" for x, y in wall)} L390 440 L70 440Z" fill="{MID}"/>')
    o += merl + [rect(120, 368, 34, 60, MID), rect(116, 360, 42, 10, MID), rect(250, 352, 30, 56, MID), rect(246, 344, 38, 10, MID)]
    # oʻng tepalik va Sameba sobori
    o.append(f'<path d="M700 640 Q760 470 900 450 Q1040 440 1200 470 L1200 640Z" fill="{MID}"/>')
    cx = 930
    o += [rect(cx - 70, 400, 140, 60, MID), rect(cx - 48, 360, 96, 44, MID), rect(cx - 22, 318, 44, 46, MID),
          f'<path d="M{cx - 26} 320 Q{cx - 26} 278 {cx} 258 Q{cx + 26} 278 {cx + 26} 320Z" fill="{MID}"/>',
          rect(cx - 2, 220, 4, 40, MID), rect(cx - 10, 232, 20, 4, MID)]
    o.append(lights(r, [(cx - 64, 404, 128, 50)], 1.2))
    # daryo boʻyidagi eski uylar va Tinchlik koʻprigi
    o.append(f'<path d="M0 800 L0 640 L520 640 L560 660 L560 800Z" fill="{NEAR}"/>')
    boxes = []
    for x, w, h in ((20, 70, 70), (96, 60, 92), (162, 80, 64), (248, 64, 86), (318, 84, 72), (408, 70, 60), (484, 58, 78)):
        y = 640 - h
        o.append(rect(x, y, w, h + 2, NEAR) + poly([(x - 4, y), (x + w / 2, y - 20), (x + w + 4, y)], NEAR))
        boxes.append((x, y + 8, w, h - 10))
    o.append(lights(r, boxes, 1.6))
    o.append(f'<path d="M560 652 Q660 612 760 640 Q840 662 940 628" fill="none" stroke="{NEAR}" stroke-width="7" stroke-linecap="round"/>'
             f'<path d="M560 664 H940" stroke="{NEAR}" stroke-width="5"/>')
    o.append(f'<path d="M560 664 Q660 626 760 652 Q840 672 940 640" fill="none" stroke="{LIGHT}" stroke-width="2" opacity=".55"/>')
    return o


def s_saudiya(r):
    sx, sy = 740, 485
    o = [sky(sx, sy, r), jet(330, 130)]
    sk, b = skyline(r, 820, W, 30, 110, FAR, wmin=22, wmax=50, gap=(2, 12))
    o += [sk, lights(r, b, .5)]
    o.append(water(sx, r))
    # Qirol Fahd favvorasi
    o.append('<linearGradient id="f" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffecd2" stop-opacity=".8"/><stop offset="1" stop-color="#ffecd2" stop-opacity="0"/></linearGradient>')
    o.append(f'<path d="M421 548 L429 548 L433 240 Q434 200 430 176 Q425 200 425 240Z" fill="#ffe9cc" opacity=".9"/>')
    o.append('<path d="M430 178 Q470 158 512 190 Q552 224 560 320 Q536 262 496 238 Q456 220 433 206Z" fill="url(#f)"/>')
    o.append(f'<ellipse cx="428" cy="548" rx="36" ry="5" fill="#ffe9cc" opacity=".5"/>')
    # sohildagi masjid
    o.append(f'<path d="M830 800 L830 600 Q900 585 1200 590 L1200 800Z" fill="{NEAR}"/>')
    o += [rect(900, 520, 220, 82, NEAR), dome(1010, 66, 522, NEAR), dome(935, 26, 522, NEAR, False), dome(1085, 26, 522, NEAR, False),
          minaret(886, 330, 600, 14, NEAR), minaret(1134, 330, 600, 14, NEAR)]
    o.append(lights(r, [(910, 540, 200, 50)], 1.1))
    for k in range(5):   # arklar
        o.append(f'<path d="M{924 + k * 40} 600 V572 Q{938 + k * 40} 556 {952 + k * 40} 572 V600Z" fill="{LIGHT}" opacity=".55"/>')
    # oldingi plan: palmalar va sohil
    o.append(f'<path d="M0 800 L0 640 Q140 620 300 650 L300 800Z" fill="{NEAR}"/>')
    o += [palm(90, 650, 210, 26, NEAR), palm(190, 646, 160, -18, NEAR, .85), palm(1180, 600, 190, -30, NEAR)]
    return o


def s_tailand(r):
    sx, sy = 820, 470
    o = [sky(sx, sy, r), jet(260, 150)]
    for x, w, h in ((420, 70, 110), (520, 56, 80), (990, 64, 120), (1080, 96, 150), (1170, 60, 90)):
        o.append(rock(r, x, w, h, FAR))
    o.append(water(sx, r))
    o += [rock(r, 640, 170, 300, MID), rock(r, 820, 96, 190, MID), rock(r, 900, 60, 120, MID)]
    # Tailand ibodatxonasi (chap sohilda, qavatli tom)
    o.append(f'<path d="M0 800 L0 610 Q200 596 400 615 L430 800Z" fill="{NEAR}"/>')
    cx = 190
    o += [rect(cx - 110, 540, 220, 72, NEAR)]
    for k, (hw, y0, y1) in enumerate(((128, 545, 500), (100, 505, 462), (74, 467, 428))):
        o.append(poly([(cx - hw, y0), (cx - hw * .55, y1), (cx + hw * .55, y1), (cx + hw, y0)], NEAR))
        o.append(f'<path d="M{_f(cx + hw)} {y0} q12 -6 10 -20" fill="none" stroke="{NEAR}" stroke-width="5" stroke-linecap="round"/>'
                 f'<path d="M{_f(cx - hw)} {y0} q-12 -6 -10 -20" fill="none" stroke="{NEAR}" stroke-width="5" stroke-linecap="round"/>')
    o += [poly([(cx - 26, 430), (cx, 330), (cx + 26, 430)], NEAR), rect(cx - 1.5, 300, 3, 34, NEAR)]
    o.append(lights(r, [(cx - 100, 556, 200, 46)], 1.4))
    # longtail qayigʻi
    bx, by = 520, 640
    o.append(f'<path d="M{bx} {by} Q{bx + 120} {by + 26} {bx + 250} {by} Q{bx + 272} {by - 10} {bx + 282} {by - 56} L{bx + 274} {by - 56} Q{bx + 262} {by - 18} {bx + 240} {by - 10} L{bx + 10} {by - 10}Z" fill="{NEAR}"/>')
    o += [rect(bx + 60, by - 52, 130, 7, NEAR), rect(bx + 66, by - 48, 4, 40, NEAR), rect(bx + 180, by - 48, 4, 40, NEAR),
          f'<path d="M{bx + 10} {by - 6} L{bx - 60} {by + 26}" stroke="{NEAR}" stroke-width="4"/>',
          f'<path d="M{bx + 282} {by - 56} q8 6 14 2 q-4 8 -12 6Z" fill="{LIGHT}" opacity=".8"/>']
    return o


def s_yevropa(r):
    sx, sy = 980, 470
    o = [sky(sx, sy, r), jet(560, 120)]
    sk, b = skyline(r, 0, W, 30, 80, FAR, wmin=26, wmax=56)
    o += [sk, lights(r, b, .4)]
    o += [dome(640, 40, 480, FAR), rect(600, 480, 80, 70, FAR)]
    # Eyfel minorasi
    x = 300
    o.append(f'<path d="M{x - 108} {HY} L{x - 60} 404 L{x - 40} 312 L{x - 16} 172 L{x - 6} 92 L{x - 2} 40 L{x + 2} 40 L{x + 6} 92 L{x + 16} 172 L{x + 40} 312 L{x + 60} 404 L{x + 108} {HY} L{x + 72} {HY} Q{x} 452 {x - 72} {HY}Z" fill="{MID}"/>')
    o += [rect(x - 70, 398, 140, 9, MID), rect(x - 46, 306, 92, 8, MID), rect(x - 20, 166, 40, 7, MID)]
    o.append(lights(r, [(x - 50, 410, 100, 30), (x - 34, 316, 68, 60)], .9))
    # Praga: Tin cherkovi (ikki oʻtkir minora) va gumbaz
    for tx in (780, 840):
        o += [rect(tx - 16, 330, 32, 220, MID), poly([(tx - 20, 332), (tx, 210), (tx + 20, 332)], MID)]
        o += [poly([(tx - 22, 336), (tx - 16, 300), (tx - 10, 336)], MID), poly([(tx + 10, 336), (tx + 16, 300), (tx + 22, 336)], MID)]
    o += [rect(760, 420, 100, 130, MID), poly([(756, 422), (810, 370), (864, 422)], MID)]
    o += [rect(930, 450, 90, 100, MID), dome(975, 44, 452, MID), rect(1050, 470, 130, 80, MID), poly([(1046, 472), (1115, 420), (1184, 472)], MID)]
    o.append(lights(r, [(764, 430, 92, 100), (934, 460, 82, 80), (1056, 480, 118, 60)], 1.2))
    o.append(water(sx, r))
    # Karl koʻprigi
    spans = [(-20, 130), (156, 330), (356, 530), (556, 730), (756, 930), (956, 1130), (1156, 1300)]
    o.append(rect(0, 606, W, 16, NEAR))
    for a, b2 in spans:
        o.append(f'<path d="M{a} 620 H{b2} V672 Q{(a + b2) / 2} 616 {a} 672Z" fill="{NEAR}"/>')
    for a, _ in spans[1:]:
        o.append(rect(a - 26, 620, 26, 90, NEAR))
    for k in range(13):
        px = 40 + k * 95
        o += [rect(px, 572, 3, 36, NEAR), f'<circle cx="{px + 1.5}" cy="570" r="5" fill="{LIGHT}" opacity=".9"/>']
    return o


def s_maldiv(r):
    sx, sy = 640, 490
    o = [sky(sx, sy, r), jet(250, 140)]
    o.append(f'<path d="M930 {HY + 2} Q1000 {HY - 14} 1080 {HY + 2}Z" fill="{FAR}"/>')
    o += [palm(990, HY - 4, 70, 8, FAR, .45), palm(1030, HY - 2, 60, -6, FAR, .4)]
    o.append(water(sx, r))
    # suv ustidagi villalar
    o.append(rect(0, 590, 800, 7, NEAR))
    boxes = []
    for x, w in ((40, 110), (210, 100), (370, 92), (520, 84), (660, 76)):
        top = 590 - w * .62
        o += [rect(x + 8, top + w * .22, w - 16, w * .42, NEAR),
              poly([(x - 10, top + w * .24), (x + w * .22, top - w * .08), (x + w * .78, top - w * .08), (x + w + 10, top + w * .24)], NEAR)]
        o.append("".join(rect(x + 10 + k * (w - 24) / 3, 596, 3, 34, NEAR) for k in range(4)))
        boxes.append((x + 14, top + w * .28, w - 28, w * .3))
    o.append(lights(r, boxes, 2.2))
    # qum oroli va palma
    o.append(f'<path d="M860 690 Q1000 650 1200 668 L1200 720 Q1020 714 860 700Z" fill="{NEAR}"/>')
    o += [palm(1060, 676, 220, -40, NEAR), palm(1130, 672, 170, 20, NEAR, .85)]
    return o


def s_misr(r):
    sx, sy = 880, 460
    o = [sky(sx, sy, r), jet(330, 140)]
    o.append(f'<path d="M0 {HY} Q200 500 420 520 Q700 540 900 505 Q1060 480 1200 510 L1200 {HY + 2} L0 {HY + 2}Z" fill="{FAR}"/>')
    lit = "#2f3e7d"
    for cx, hw, h in ((520, 190, 250), (790, 160, 220), (980, 92, 128)):
        o += [poly([(cx - hw, HY + 4), (cx, HY + 4 - h), (cx, HY + 4)], MID), poly([(cx, HY + 4 - h), (cx + hw, HY + 4), (cx, HY + 4)], lit)]
    o.append(water(sx, r, ground=True))
    # Abu-l-Hol (sfinks)
    o.append(f'<path d="M0 800 L0 640 Q300 620 600 652 Q900 680 1200 640 L1200 800Z" fill="{NEAR}"/>')
    o += [palm(1040, 652, 200, -22, NEAR), palm(1120, 646, 150, 18, NEAR, .8)]
    return o


def s_vyetnam(r):
    sx, sy = 330, 470
    o = [sky(sx, sy, r), jet(860, 140)]
    for x, w, h in ((470, 90, 150), (590, 70, 110), (720, 110, 190), (870, 80, 140), (980, 70, 170), (1080, 110, 200), (20, 70, 100)):
        o.append(rock(r, x, w, h, FAR))
    o.append(water(sx, r))
    o += [rock(r, 600, 150, 320, MID), rock(r, 770, 90, 220, MID), rock(r, 1010, 170, 290, MID)]
    # anʼanaviy junka qayigʻi
    bx, by = 140, 660
    o.append(f'<path d="M{bx} {by - 30} L{bx + 340} {by - 30} Q{bx + 330} {by} {bx + 290} {by + 6} L{bx + 40} {by + 6} Q{bx + 10} {by - 4} {bx} {by - 30}Z" fill="{NEAR}"/>')
    o.append(rect(bx + 60, by - 64, 210, 36, NEAR) + lights(r, [(bx + 70, by - 58, 190, 22)], 3))
    for mx, top, w in ((bx + 104, 352, 96), (bx + 206, 392, 84), (bx + 290, 452, 58)):
        bot = by - 70
        o.append(rect(mx - 2, top - 16, 4, bot - top + 16, NEAR))
        # yelpigʻichsimon yelkan (qizgʻish-jigarrang): orqa qirrasi qavariq, reykalar bilan
        lx = lambda t: mx + w * (.78 + .3 * math.sin(math.pi * (.15 + .85 * t)))
        o.append(f'<path d="M{mx} {top + 22} L{_f(mx + w * .8)} {top} Q{_f(mx + w * 1.22)} {_f((top + bot) / 2)} {_f(mx + w * .86)} {bot} L{mx} {bot}Z" fill="#5c2c3c"/>')
        for k in range(1, 6):
            t = k / 6
            yy = top + 22 * (1 - t) + (bot - top) * t
            o.append(f'<path d="M{mx} {_f(yy)} L{_f(lx(t) - 6)} {_f(yy - 8 * (1 - t))}" stroke="{NEAR}" stroke-width="3"/>')
    return o


def s_malayziya(r):
    sx, sy = 300, 470
    o = [sky(sx, sy, r), jet(880, 120)]
    sk, b = skyline(r, 380, W, 50, 150, FAR, wmin=22, wmax=48, gap=(2, 12))
    o += [sk, lights(r, b, .4)]
    def petronas(cx):
        tiers = [(36, HY), (36, 300), (30, 300), (30, 252), (24, 252), (24, 214), (18, 214), (18, 186), (12, 186), (12, 166), (7, 166), (7, 150)]
        left = [(cx - hw, y) for hw, y in tiers]
        right = [(cx + hw, y) for hw, y in reversed(tiers)]
        return poly(left + right, MID) + rect(cx - 2, 70, 4, 82, MID) + f'<circle cx="{cx}" cy="128" r="5" fill="{MID}"/>'
    o += [petronas(640), petronas(760), rect(640, 330, 120, 10, MID),
          f'<path d="M660 340 L700 372 L740 340" fill="none" stroke="{MID}" stroke-width="5"/>']
    o.append(lights(r, [(608, 310, 64, 230), (728, 310, 64, 230), (614, 220, 52, 80), (734, 220, 52, 80)], .8))
    # KL minorasi
    kx = 1000
    o += [poly([(kx - 13, HY), (kx - 7, 250), (kx + 7, 250), (kx + 13, HY)], MID),
          f'<path d="M{kx - 34} 250 Q{kx} 268 {kx + 34} 250 L{kx + 26} 214 Q{kx} 206 {kx - 26} 214Z" fill="{MID}"/>', rect(kx - 2, 130, 4, 86, MID)]
    o.append(lights(r, [(kx - 26, 222, 52, 26)], 2))
    o.append(water(sx, r))
    o.append(f'<path d="M0 800 L0 640 Q260 618 520 646 L560 800Z" fill="{NEAR}"/>')
    o += [palm(110, 650, 230, 34, NEAR), palm(250, 640, 170, -22, NEAR, .85), palm(420, 648, 120, 14, NEAR, .65)]
    return o


SCENES = {
    "turkiya": s_turkiya, "baa": s_baa, "gruziya": s_gruziya, "saudiya": s_saudiya, "tailand": s_tailand,
    "yevropa": s_yevropa, "maldiv": s_maldiv, "misr": s_misr, "vyetnam": s_vyetnam, "malayziya": s_malayziya,
}
SUN = {"turkiya": (560, 500), "baa": (330, 480), "gruziya": (880, 455), "saudiya": (740, 485), "tailand": (820, 470),
       "yevropa": (980, 470), "maldiv": (640, 490), "misr": (880, 460), "vyetnam": (330, 470), "malayziya": (300, 470)}


# Tor (tik) kadrlarda asosiy bino koʻrinib qolishi uchun kadrlash nuqtasi (object-position)
FOCUS = {"turkiya": "62% 55%", "baa": "64% 55%", "gruziya": "50% 55%", "saudiya": "50% 55%", "tailand": "42% 55%",
         "yevropa": "40% 55%", "maldiv": "45% 55%", "misr": "62% 55%", "vyetnam": "38% 55%", "malayziya": "58% 55%"}


def scene_svg(slug, title="", plane=True):
    fn = SCENES.get(slug)
    if not fn:
        return ""
    r = random.Random(slug)
    sx, sy = SUN[slug]
    body = "".join(x for x in fn(r) if plane or not x.startswith('<g transform="translate('))
    t = f"<title>{title}</title>" if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice">'
            f'{t}{defs(sx, sy)}{body}</svg>')
