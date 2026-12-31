"""Chapter 4's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 4 · Hot and Cold Hide-and-Seek --------------------------------------------------------

# From the sketch (src/hide/hide.ino).
FAR_DBM, NEAR_DBM, CLAIM_DBM = -90, -35, -55
SMOOTH, TREND_DB = 0.3, 2.0
WORDS4 = ["freezing", "cold", "warm", "hot", "burning"]


def heat(dbm):
    h = (dbm - FAR_DBM) / (NEAR_DBM - FAR_DBM) * 100
    return max(0, min(100, h))


def band_colour(k):
    """The page's colour for band k: hue runs 200 (ice blue) → 0 (red), hue = 200 − 2·heat."""
    return f"hsl({round(200 - 2 * (k * 20 + 10))}, 70%, 52%)"


def ch4_picto(t):
    cx, cy = 770, 118
    o = []
    for r in (34, 62, 90):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["accent"]}" '
                 f'stroke-width="1" stroke-dasharray="2 5" opacity="{1.1 - r / 100:.2f}"/>')
    o.append(mini_board(cx, cy, t, 0.7))
    o.append(phone(cx + 40, cy - 40, t, 20, 34))
    o.append(text(cx + 50, cy - 46, "hot", t, "accent", 10, "700", anchor="middle"))
    o.append(phone(cx - 108, cy + 30, t, 20, 34))
    o.append(text(cx - 98, cy + 78, "freezing", t, "faint", 10, anchor="middle"))
    return "".join(o)


def ch4_opener(t):
    return opener(4, "Hot and Cold Hide-and-Seek",
                  "The board is the treasure, and its own radio is the only clue.",
                  ch4_picto, t)


def table(x, y, w, title, sub, rows, hi, t):
    """A small two-column lookup table with one row highlighted."""
    o = [box(x, y, w, 40 + 22 * len(rows), t, stroke="rule"),
         text(x + 12, y + 18, title, t, "ink", 11, "700"),
         text(x + 12, y + 32, sub, t, "faint", 9)]
    for i, (a, b) in enumerate(rows):
        ry = y + 44 + i * 22
        if i == hi:
            o.append(f'<rect x="{x + 4}" y="{ry - 4}" width="{w - 8}" height="20" rx="3" '
                     f'fill="none" stroke="{t["accent"]}" stroke-width="1.2"/>')
        key = "accent" if i == hi else "mute"
        o.append(text(x + 12, ry + 10, a, t, key, 10))
        o.append(text(x + w - 12, ry + 10, b, t, key, 10, "700" if i == hi else None,
                      anchor="end"))
    return "".join(o)


def ch4_fig1(t):
    """Putting a name to a signal: IP → MAC → dBm, on every request."""
    w, h = 900, 380
    o = figure(w, h, t, "4.1",
               "A request carries an IP, the radio knows a MAC. The DHCP lease table is the "
               "bridge between them.")
    o.append(phone(40, 96, t, 34, 60))
    o.append(text(57, 176, "a hunter", t, "ink", 11, "700", anchor="middle"))
    o.append(text(57, 190, "GET /me", t, "faint", 10, anchor="middle"))

    o.append(step(118, 112, 1, t))
    o.append(arrow(84, 126, 132, 126, t))
    o.append(box(140, 100, 160, 52, t, stroke="accent"))
    o.append(text(220, 120, "web.client()", t, "ink", 10, "700", anchor="middle"))
    o.append(text(220, 134, ".remoteIP()", t, "ink", 10, "700", anchor="middle"))
    o.append(text(220, 170, "192.168.4.3", t, "accent", 11, "700", anchor="middle"))

    o.append(step(318, 112, 2, t))
    o.append(arrow(300, 126, 336, 126, t))
    o.append(table(344, 86, 220, "lease table", "esp_wifi_ap_get_sta_list_with_ip()",
                   [("…:1a:07", "192.168.4.2"), ("…:3c:91", "192.168.4.3"),
                    ("…:e4:5d", "192.168.4.4")], 1, t))

    o.append(step(582, 112, 3, t))
    o.append(arrow(564, 126, 600, 126, t))
    o.append(table(608, 86, 252, "station list", "esp_wifi_ap_get_sta_list()",
                   [("…:1a:07", "−78 dBm"), ("…:3c:91", "−61 dBm"),
                    ("…:e4:5d", "−52 dBm")], 1, t))

    o.append(arrow(734, 220, 734, 252, t))
    o.append(box(604, 260, 260, 36, t, stroke="accent"))
    o.append(text(734, 283, "hear(player, −61) → that phone's meter", t, "ink", 10,
                  anchor="middle"))
    o.append(text(40, 272, "Every poll is also a measurement —", t, "mute", 11))
    o.append(text(40, 288, "twice a second, of exactly the phone that asked.", t, "mute", 11))
    o.append(text(40, 316, "addresses and readings shown are examples", t, "faint", 9))
    o.append("</svg>")
    return "\n".join(o)


def ch4_series():
    """Illustrative raw readings, two a second: standing still, then walking in.

    Deterministic, not measured — what the figure shows is what the sketch does with them.
    """
    noise = [0, 5, -4, 6, -6, 2, -3, 7, -5, 1, 4, -7, 3, -2, 6, -4, 0, 5, -6, 2,
             -3, 4, -5, 6, -2, 3, -4, 1, 5, -3]
    raw = []
    for i, n in enumerate(noise):
        s = i / 2
        base = -72 if s < 6 else -72 + (s - 6) * 2.4        # still for 6 s, then closing in
        raw.append(base + n)
    ema, out = None, []
    for r in raw:
        ema = r if ema is None else ema + SMOOTH * (r - ema)
        out.append(ema)
    return raw, out


def ch4_fig2(t):
    """Smoothing, then comparing against three seconds ago."""
    w, h = 900, 420
    o = figure(w, h, t, "4.2",
               "Each reading moves the meter 30%; \"warmer\" needs 2 dB over three seconds "
               "ago. Illustrative readings.")
    raw, ema = ch4_series()
    px0, px1, py0, py1 = 96, 600, 70, 290
    lo, hi = -82, -44
    n = len(raw)

    def X(i):
        return px0 + i / (n - 1) * (px1 - px0)

    def Y(d):
        return py1 - (d - lo) / (hi - lo) * (py1 - py0)

    for d in (-80, -70, -60, -50):
        o.append(f'<path d="M{px0} {Y(d)} L{px1} {Y(d)}" stroke="{t["rule"]}" stroke-width="1"/>')
        o.append(text(px0 - 8, Y(d) + 4, f"{d}", t, "faint", 9, anchor="end"))
    o.append(text(px0 - 8, py0 - 8, "dBm", t, "faint", 9, anchor="end"))
    for s in range(0, 16, 3):
        i = s * 2
        if i < n:
            o.append(text(X(i), py1 + 16, f"{s} s", t, "faint", 9, anchor="middle"))

    pts = " ".join(f"{X(i):.1f},{Y(r):.1f}" for i, r in enumerate(raw))
    o.append(f'<polyline points="{pts}" fill="none" stroke="{t["faint"]}" stroke-width="1"/>')
    for i, r in enumerate(raw):
        o.append(f'<circle cx="{X(i):.1f}" cy="{Y(r):.1f}" r="2" fill="{t["faint"]}"/>')
    pts = " ".join(f"{X(i):.1f},{Y(e):.1f}" for i, e in enumerate(ema))
    o.append(f'<polyline points="{pts}" fill="none" stroke="{t["accent"]}" stroke-width="2.4" '
             f'stroke-linejoin="round"/>')

    # the trend, as the sketch computes it: once a second, smoothed now vs smoothed 3 s before
    ty = py1 + 34
    o.append(text(px0 - 8, ty + 14, "trend", t, "mute", 9, anchor="end"))
    secs = [ema[min(n - 1, s * 2)] for s in range(n // 2)]
    for s in range(len(secs)):
        x = X(s * 2)
        cw = (X(2) - X(0)) - 2
        if s < 3:
            label, key = "", "rule"
        else:
            d = secs[s] - secs[s - 3]
            label, key = ("↑", "accent") if d > TREND_DB else ("↓", "mute") if d < -TREND_DB \
                else ("·", "faint")
        o.append(f'<rect x="{x:.1f}" y="{ty}" width="{cw:.1f}" height="20" rx="2" '
                 f'fill="{t["panel"]}" stroke="{t[key] if key != "rule" else t["rule"]}"/>')
        o.append(text(x + cw / 2, ty + 14, label, t, key if key != "rule" else "faint", 11,
                      "700", anchor="middle"))

    lx = 636
    o.append(f'<circle cx="{lx + 6}" cy="84" r="2.5" fill="{t["faint"]}"/>')
    o.append(text(lx + 18, 88, "raw reading, from the station list", t, "mute", 10))
    o.append(f'<path d="M{lx} 108 L{lx + 12} 108" stroke="{t["accent"]}" stroke-width="2.4"/>')
    o.append(text(lx + 18, 112, "the meter — hear()", t, "ink", 10, "700"))

    o.append(text(lx, 152, "1 · SMOOTH = 0.3", t, "ink", 10, "700"))
    o.append(text(lx, 167, "a wild reading moves it a little;", t, "faint", 10))
    o.append(text(lx, 181, "a real change keeps pulling it", t, "faint", 10))
    o.append(text(lx, 212, "2 · TREND_DB = 2 dB", t, "ink", 10, "700"))
    o.append(text(lx, 227, "compared with three seconds ago,", t, "faint", 10))
    o.append(text(lx, 241, "not with the last reading", t, "faint", 10))
    o.append(text(lx, 272, "standing still: steady ·", t, "mute", 10))
    o.append(text(lx, 287, "walking in: warmer ↑", t, "accent", 10, "700"))
    o.append("</svg>")
    return "\n".join(o)


def ch4_fig3(t):
    """The meter's scale, its five bands, and the claim line."""
    w, h = 900, 400
    o = figure(w, h, t, "4.3",
               "−90 to −35 dBm becomes 0–100°, then five words. To claim the board, you must "
               "be heard at −55 dBm.")
    x0, x1, y = 70, 830, 92

    def X(dbm):
        return x0 + heat(dbm) / 100 * (x1 - x0)

    for k, word in enumerate(WORDS4):
        a = x0 + k * (x1 - x0) / 5
        b = x0 + (k + 1) * (x1 - x0) / 5
        o.append(f'<rect x="{a:.1f}" y="{y}" width="{b - a - 2:.1f}" height="34" rx="3" '
                 f'fill="{band_colour(k)}" opacity="0.85"/>')
        # dark ink on every band, in both themes: the band colours are light enough for it
        o.append(text((a + b) / 2, y + 22, word, {"ink": "#14171d"}, "ink", 12, "700",
                      anchor="middle"))
        o.append(text(a, y + 52, f"{k * 20}°", t, "faint", 9, anchor="middle"))
        edge = FAR_DBM + (NEAR_DBM - FAR_DBM) * k / 5
        o.append(text(a, y + 66, f"{edge:.0f} dBm", t, "mute", 9, anchor="middle"))
    o.append(text(x1, y + 52, "100°", t, "faint", 9, anchor="middle"))
    o.append(text(x1, y + 66, f"{NEAR_DBM} dBm", t, "mute", 9, anchor="middle"))
    o.append(text(x0, y - 12, "FAR_DBM · edge of range", t, "faint", 9))
    o.append(text(x1, y - 12, "NEAR_DBM · phone against the board", t, "faint", 9, anchor="end"))

    cx = X(CLAIM_DBM)
    o.append(f'<path d="M{cx:.1f} {y - 4} L{cx:.1f} {y + 82}" stroke="{t["ink"]}" '
             f'stroke-width="1.6" stroke-dasharray="3 3"/>')
    o.append(text(cx, y + 98, f"CLAIM_DBM {CLAIM_DBM}", t, "ink", 10, "700", anchor="middle"))

    # the claim rules
    ry = 232
    o.append(text(x0, ry, "BOOT PRESSED DURING A HUNT — THE BOARD CREDITS:", t, "mute", 10,
                  "700", spacing=1))
    rules = [("the loudest hunter", "by smoothed signal"),
             (f"heard at {CLAIM_DBM} dBm or louder", "holding it, or standing over it"),
             ("polled in the last 3 s", "a phone left near the board can't win"),
             ("never the hider", "they know where it is")]
    for i, (a, b) in enumerate(rules):
        rx = x0 + (i % 2) * 390
        yy = ry + 26 + (i // 2) * 40
        o.append(text(rx, yy, "✓", t, "accent", 12, "700"))
        o.append(text(rx + 20, yy, a, t, "ink", 11, "700"))
        o.append(text(rx + 20, yy + 15, b, t, "faint", 10))
    o.append(text(x0, ry + 118, "Nobody qualifies → the LED blinks twice: not you.", t,
                  "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch4_opener, "fig-4-1": ch4_fig1, "fig-4-2": ch4_fig2,
           "fig-4-3": ch4_fig3}
