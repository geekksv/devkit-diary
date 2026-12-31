"""Chapter 14's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, router, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 14 · The Ads Stop Here -----------------------------------------------------------


def ch14_picto(t):
    o = [phone(628, 92, t, 24, 42),
         arrow(658, 113, 708, 113, t),
         icon_own(683, 84, t["accent"], 1.0),
         mini_board(744, 113, t, 0.7),
         arrow(774, 113, 806, 113, t),
         icon_home(790, 90, t["accent"], 0.9),
         f'<g transform="translate(812 92) scale(0.62)">{router(0, 0, t)}</g>']
    # a refused lookup, falling away below the board
    o.append(arrow(744, 132, 744, 168, t, "mute", dashed=True))
    o.append(text(744, 184, "0.0.0.0", t, "accent", 11, "700", anchor="middle"))
    return "".join(o)


def ch14_opener(t):
    return opener(14, "The Ads Stop Here",
                  "Ask the board where the ads are. It says nowhere.",
                  ch14_picto, t)


def ch14_fig1(t):
    """Two networks, one board, and the order they have to be made in."""
    w, h = 900, 400
    o = figure(w, h, t, "14.1",
               "Devices on NoAds reach the internet through the board. Make the hotspot "
               "first, then join home WiFi.")
    # the chain
    o.append(phone(60, 86, t, 30, 52))
    o.append(phone(100, 104, t, 30, 52))
    o.append(text(92, 180, "phones, laptops", t, "ink", 11, "700", anchor="middle"))
    o.append(text(92, 194, "up to 8 on NoAds", t, "faint", 10, anchor="middle"))

    o.append(arrow(140, 128, 300, 128, t))
    o.append(icon_own(220, 92, t["accent"], 1.2))
    o.append(text(220, 118, "\"NoAds\"", t, "ink", 11, anchor="middle"))
    o.append(text(220, 146, "192.168.4.1", t, "faint", 10, anchor="middle"))

    o.append(board(310, 82, t))
    o.append(text(408, 196, "the board", t, "ink", 11, "700", anchor="middle"))
    o.append(text(408, 210, "DNS on UDP 53 · NAPT routing", t, "faint", 10, anchor="middle"))

    o.append(arrow(514, 128, 640, 128, t))
    o.append(icon_home(577, 92, t["accent"], 1.2))
    o.append(text(577, 118, "home WiFi", t, "ink", 11, anchor="middle"))
    o.append(text(577, 146, "noads.local", t, "faint", 10, anchor="middle"))

    o.append(router(652, 108, t))
    o.append(arrow(738, 136, 786, 136, t, "mute"))
    o.append(text(800, 140, "internet", t, "mute", 11))

    # the order
    y = 252
    o.append(text(48, y, "THE ORDER THAT WORKS", t, "mute", 10, "700", spacing=2))
    steps = [("make the hotspot", "softAP \"NoAds\""),
             ("then join home WiFi", "WiFi.begin(…)"),
             ("when it gets an address", "ARDUINO_EVENT_WIFI_STA_GOT_IP"),
             ("switch routing on", "WiFi.AP.enableNAPT(true)")]
    x = 48
    for i, (what, code) in enumerate(steps):
        o.append(step(x + 10, y + 30, i + 1, t))
        o.append(text(x + 26, y + 34, what, t, "ink", 11))
        o.append(text(x + 26, y + 50, code, t, "faint", 10))
        x += 208
    o.append(text(48, y + 84, "Joined first, hotspot second: phones could reach the board, but "
                  "nothing passed through it — not even to the router.", t, "accent", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch14_fig2(t):
    """How one lookup is decided — decide() in filter.h, in its real order."""
    w, h = 900, 470
    o = figure(w, h, t, "14.2",
               "Your lists come first, then the pause, then the name and every name above it. "
               "Never a bare \"com\".")
    o.append(phone(48, 60, t, 26, 46))
    o.append(box(90, 66, 230, 34, t, stroke="accent"))
    o.append(text(102, 88, "where is x.ads.example.com?", t, "ink", 11))

    rows = [("use-application-dns.net?", "no such name", "Firefox keeps using the board"),
            ("on your Always allow list?", "real answer", "ALLOW_YOURS"),
            ("on your Always block list?", "0.0.0.0", "BLOCK_YOURS"),
            ("blocking paused?", "real answer", "ALLOW")]
    cx, y0, bw = 90, 128, 230
    y = y0
    for q, ans, why in rows:
        o.append(box(cx, y, bw, 30, t))
        o.append(text(cx + 12, y + 20, q, t, "ink", 11))
        o.append(arrow(cx + bw, y + 15, cx + bw + 70, y + 15, t, "mute"))
        o.append(text(cx + bw + 12, y + 10, "yes", t, "faint", 9))
        o.append(text(cx + bw + 80, y + 19, ans, t, "accent" if ans != "real answer" else "ink",
                      11, "700"))
        o.append(text(cx + bw + 190, y + 19, why, t, "faint", 10))
        o.append(arrow(cx + 24, y + 30, cx + 24, y + 46, t, "mute"))
        o.append(text(cx + 32, y + 42, "no", t, "faint", 9))
        y += 48

    # the walk up the name
    o.append(text(cx, y + 16, "then each name, longest first — its 6-byte fingerprint "
                  "looked up in the list:", t, "mute", 10))
    y += 28
    names = ["x.ads.example.com", "ads.example.com", "example.com"]
    nx = cx
    for i, nm in enumerate(names):
        hit = i == 1
        o.append(box(nx, y, 176, 30, t, stroke="accent" if hit else "rule"))
        o.append(text(nx + 88, y + 20, nm, t, "accent" if hit else "ink", 11,
                      "700" if hit else None, anchor="middle"))
        if i < 2:
            o.append(arrow(nx + 176, y + 15, nx + 196, y + 15, t, "mute"))
        nx += 200
    o.append(box(nx, y, 64, 30, t, dash=True, fill="bg"))
    o.append(text(nx + 32, y + 20, "com", t, "faint", 11, anchor="middle"))
    o.append(text(nx + 32, y + 46, "never", t, "faint", 9, anchor="middle"))
    o.append(text(cx + 200 + 88, y + 50, "on the list (example) → 0.0.0.0", t, "accent", 10,
                  anchor="middle"))
    y += 76
    o.append(text(cx, y, "none on the list → passed to 1.1.1.1 or 8.8.8.8, the answer handed "
                  "back and cached for the next device.", t, "ink", 11))
    o.append("</svg>")
    return "\n".join(o)


def ch14_fig3(t):
    """One check, one flash read: fingerprints, the index in memory, the 3 KB block."""
    w, h = 900, 380
    o = figure(w, h, t, "14.3",
               "184,283 names as 6-byte fingerprints in flash. A 3 KB index in memory finds the "
               "one block to read.")
    # name -> fingerprint
    o.append(box(48, 70, 170, 34, t))
    o.append(text(133, 92, "ads.example.com", t, "ink", 11, anchor="middle"))
    o.append(arrow(218, 87, 268, 87, t))
    o.append(text(243, 78, "hash", t, "faint", 9, anchor="middle"))
    o.append(cells(276, 70, ["9c", "41", "e2", "07", "b8", "5d"], t,
                   ["", "", "", "", "", ""], hi=(), cw=44))
    o.append(text(276 + 132, 124, "6-byte fingerprint (example)", t, "faint", 10,
                  anchor="middle"))

    # memory: the index
    o.append(text(48, 168, "IN MEMORY", t, "mute", 10, "700", spacing=2))
    o.append(text(48, 182, "the first fingerprint", t, "faint", 10))
    o.append(text(48, 194, "of every 512 · ~3 KB", t, "faint", 10))
    ix = 220
    for i in range(13):
        hit = i == 6
        o.append(f'<rect x="{ix + i * 44}" y="160" width="40" height="26" rx="2" '
                 f'fill="{t["panel"]}" stroke="{t["accent"] if hit else t["rule"]}"/>')
        o.append(text(ix + i * 44 + 20, 177, f"{i}" if i < 12 else "…", t,
                      "accent" if hit else "faint", 9, anchor="middle"))
    o.append(text(ix + 13 * 44 + 6, 177, "360 entries", t, "faint", 10))

    # flash: the block
    o.append(arrow(ix + 6 * 44 + 20, 188, ix + 6 * 44 + 20, 228, t))
    o.append(text(ix + 6 * 44 + 30, 214, "binary search → block 6", t, "ink", 10))
    o.append(text(48, 252, "IN FLASH", t, "mute", 10, "700", spacing=2))
    o.append(text(48, 266, "sorted, 6 bytes each", t, "faint", 10))
    o.append(text(48, 278, "≈ 1.1 MB in all", t, "faint", 10))
    fx, fw = 220, 616
    o.append(f'<rect x="{fx}" y="240" width="{fw}" height="30" fill="{t["panel"]}" '
             f'stroke="{t["rule"]}"/>')
    bx = fx + 6 * 44
    o.append(f'<rect x="{bx}" y="240" width="44" height="30" fill="{t["accent"]}" '
             f'opacity="0.85"/>')
    o.append(text(bx + 22, 290, "one read: 512 × 6 = 3,072 bytes", t, "accent", 10, "700",
                  anchor="middle"))
    o.append(text(fx + fw - 4, 290, "16-byte header at the end", t, "faint", 9, anchor="end"))
    o.append(text(48, 320, "As text the names would take 3.7 MB. Two names sharing a "
                  "fingerprint: about one in a billion per lookup.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch14_fig4(t):
    """Sorting 180,000 numbers with room for about 1,500 at a time."""
    w, h = 900, 400
    o = figure(w, h, t, "14.4",
               "8 files by the first 3 bits, each read 16 times by the next 4: 128 pieces "
               "that come out in order.")
    # download
    o.append(box(48, 70, 150, 40, t))
    o.append(text(123, 88, "the list downloads", t, "ink", 11, anchor="middle"))
    o.append(text(123, 102, "3.7 MB of text", t, "faint", 10, anchor="middle"))
    o.append(text(123, 132, "each name → fingerprint", t, "faint", 10, anchor="middle"))

    # 8 files
    fx, fy = 270, 62
    o.append(text(fx, fy - 6, "8 files, by the first 3 bits", t, "mute", 10))
    for i in range(8):
        y = fy + i * 22
        o.append(arrow(198, 90, fx - 6, y + 9, t, "mute", width=0.8))
        o.append(f'<rect x="{fx}" y="{y}" width="120" height="18" rx="2" fill="{t["panel"]}" '
                 f'stroke="{t["accent"] if i == 2 else t["rule"]}"/>')
        o.append(text(fx + 8, y + 13, f"{i:03b}…", t, "accent" if i == 2 else "faint", 9))

    # one file read 16 times
    sx, sy = 470, 62
    o.append(text(sx, sy - 6, "file 010, read 16 times — one pass per next 4 bits", t,
                  "mute", 10))
    o.append(arrow(390, 62 + 2 * 22 + 9, sx - 6, sy + 40, t))
    for k in range(16):
        x = sx + (k % 8) * 48
        y = sy + (k // 8) * 30
        hit = k == 0
        o.append(f'<rect x="{x}" y="{y}" width="44" height="24" rx="2" fill="{t["panel"]}" '
                 f'stroke="{t["accent"] if hit else t["rule"]}"/>')
        o.append(text(x + 22, y + 16, f"{k:04b}", t, "accent" if hit else "faint", 9,
                      anchor="middle"))
    o.append(text(sx, sy + 78, "each pass keeps ~1,500 numbers · 12 KB — sorted in memory,",
                  t, "ink", 10))
    o.append(text(sx, sy + 92, "appended to the list file", t, "ink", 10))

    # the result
    ry = 262
    o.append(text(48, ry - 8, "THE LIST FILE", t, "mute", 10, "700", spacing=2))
    for k in range(32):
        o.append(f'<rect x="{48 + k * 24}" y="{ry}" width="22" height="22" '
                 f'fill="{t["panel"]}" stroke="{t["rule"]}"/>')
    o.append(text(48 + 32 * 24 + 6, ry + 15, "… 128", t, "faint", 10))
    o.append(f'<rect x="{48 + 32 * 24 + 52}" y="{ry}" width="26" height="22" '
             f'fill="{t["accent"]}" opacity="0.85"/>')
    o.append(text(48 + 32 * 24 + 65, ry + 36, "header", t, "accent", 9, anchor="middle"))
    o.append(text(48, ry + 42, "Pieces 0, 1, 2 … 127 come out in order, so the whole file is "
                  "sorted.", t, "ink", 10))
    o.append(text(48, ry + 58, "The header (\"NOAD\") is written last, at the end: a list cut "
                  "short by a power cut is never valid.", t, "accent", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch14_opener, "fig-14-1": ch14_fig1, "fig-14-2": ch14_fig2,
           "fig-14-3": ch14_fig3, "fig-14-4": ch14_fig4}
