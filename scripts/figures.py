"""Draw each chapter's opener and figures, into chapters/<chapter>/figures/.

Every chapter gets an opener (the chapter number, title and a small pictogram, like the first
page of a chapter in a printed book) and numbered figures — Figure 1.1, 1.2, … — that show the
one or two mechanisms the chapter is really about. Light and dark versions of each, in the
palette and monospace of the cover and the plates.

Figures live beside the chapter they belong to, so a chapter folder is complete on its own:
README, sketch, and its pictures. Figures are drawn from the chapter's own numbers — read
from the sketch, the installed core or the build — never invented to look good.

    python scripts/figures.py          # every chapter that has figures
    python scripts/figures.py 2        # just chapter 2
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from theme import THEMES, MONO, esc  # noqa: E402
from cover import board  # noqa: E402
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
         "eighteen", "nineteen"]


# --- shared furniture -------------------------------------------------------------------------

def svg_open(w, h, t, label):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">',
            '<defs>'
            f'<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0 L10 5 L0 10 Z" fill="{t["accent"]}"/></marker>'
            f'<marker id="am" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0 L10 5 L0 10 Z" fill="{t["mute"]}"/></marker>'
            '</defs>',
            f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>',
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="none" '
            f'stroke="{t["rule"]}"/>']


def figure(w, h, t, num, caption):
    """A numbered figure: label top-left, caption along the bottom, like a printed book."""
    o = svg_open(w, h, t, f"Figure {num} — {caption}")
    o.append(text(32, 36, f"FIGURE {num}", t, "mute", 11, spacing=3))
    o.append(f'<path d="M32 {h - 40} L{w - 32} {h - 40}" stroke="{t["rule"]}"/>')
    o.append(text(32, h - 18, caption, t, "mute", 11))
    return o


def arrow(x1, y1, x2, y2, t, key="accent", dashed=False, width=1.4):
    d = ' stroke-dasharray="4 4"' if dashed else ""
    m = "ah" if key == "accent" else "am"
    return (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{t[key]}" stroke-width="{width}" '
            f'fill="none" marker-end="url(#{m})"{d}/>')


def box(x, y, w, h, t, stroke="rule", fill="panel", rx=4, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{t[fill]}" '
            f'stroke="{t[stroke]}" stroke-width="1.2"{d}/>')


def mini_board(cx, cy, t, s=1.0):
    """A small schematic board for pictograms: outline, module, antenna."""
    w, h = 74 * s, 34 * s
    x, y = cx - w / 2, cy - h / 2
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="none" '
         f'stroke="{t["mute"]}" stroke-width="1.2"/>',
         f'<rect x="{x + 16 * s}" y="{y + 7 * s}" width="{42 * s}" height="{20 * s}" rx="2" '
         f'fill="{t["panel"]}" stroke="{t["mute"]}" stroke-width="1"/>']
    seg = " ".join(f"M{x + (44 + i * 3) * s} {y + 10 * s} L{x + (44 + i * 3) * s} {y + 16 * s}"
                   for i in range(5))
    o.append(f'<path d="{seg}" stroke="{t["accent"]}" stroke-width="1.1"/>')
    for i in range(9):
        for yy in (y + 3 * s, y + h - 3 * s):
            o.append(f'<circle cx="{x + (5 + i * 8) * s}" cy="{yy}" r="{1 * s}" '
                     f'fill="{t["faint"]}"/>')
    return "".join(o)


def opener(n, title, tagline, picto, t):
    w, h = 900, 230
    o = svg_open(w, h, t, f"Chapter {n} — {title}")
    o.append(f'<rect x="0" y="0" width="5" height="{h}" fill="{t["accent"]}"/>')
    o.append(text(48, 70, f"CHAPTER {WORDS[n].upper()}", t, "mute", 12, spacing=4))
    o.append(text(48, 150, f"{n}", t, "accent", 96, "700", spacing=-4))
    tx = 48 + 62 * len(str(n)) + 24
    o.append(text(tx, 122, title, t, "ink", 30, "700", spacing=-0.5))
    o.append(f'<path d="M{tx} 140 L{tx + 120} 140" stroke="{t["accent"]}" stroke-width="2.5"/>')
    o.append(text(tx, 172, tagline, t, "mute", 13))
    o.append(picto(t))
    o.append("</svg>")
    return "\n".join(o)


def lifeline(x, y1, y2, label, sub, t, ghost=False):
    key = "faint" if ghost else "ink"
    o = [box(x - 70, y1, 140, 40, t, dash=ghost, fill="bg" if ghost else "panel"),
         text(x, y1 + 18, label, t, key, 12, "700", anchor="middle"),
         text(x, y1 + 32, sub, t, "faint", 10, anchor="middle"),
         f'<path d="M{x} {y1 + 40} L{x} {y2}" stroke="{t["rule"]}" stroke-width="1.2" '
         f'stroke-dasharray="{"2 6" if ghost else "1 0"}"/>']
    return "".join(o)


def message(x1, x2, y, label, t, key="accent", note=None, dashed=False):
    o = [arrow(x1, y, x2 - (8 if x2 > x1 else -8), y, t, key, dashed)]
    mx = (x1 + x2) / 2
    o.append(text(mx, y - 8, label, t, "ink" if key == "accent" else "mute", 11,
                  anchor="middle"))
    if note:
        o.append(text(mx, y + 16, note, t, "faint", 10, anchor="middle"))
    return "".join(o)


def step(x, y, n, t):
    return (f'<circle cx="{x}" cy="{y}" r="9" fill="{t["bg"]}" stroke="{t["accent"]}"/>'
            + text(x, y + 4, str(n), t, "accent", 10, "700", anchor="middle"))


# --- chapter 1 · A Room in Thin Air -----------------------------------------------------------

def ch1_picto(t):
    cx, cy = 760, 128
    o = []
    for px, py in ((640, 64), (650, 150), (842, 70), (836, 156)):
        o.append(f'<path d="M{px + 11} {py + 19} L{cx} {cy}" stroke="{t["accent"]}" '
                 f'stroke-width="1" stroke-dasharray="2 4" opacity="0.8"/>')
    o.append(f'<rect x="{cx - 38}" y="{cy - 18}" width="76" height="36" fill="{t["bg"]}"/>')
    o.append(mini_board(cx, cy, t))
    o.append(icon_own(cx, cy - 46, t["accent"], 1.5))
    for px, py in ((640, 64), (650, 150), (842, 70), (836, 156)):
        o.append(phone(px, py, t, 22, 38))
    return "".join(o)


def ch1_opener(t):
    return opener(1, "A Room in Thin Air",
                  "The board is the network. Pull the plug and the room is gone.",
                  ch1_picto, t)


def ch1_fig1(t):
    """The captive portal: how a phone is talked into opening the chat by itself."""
    w, h = 900, 450
    o = figure(w, h, t, "1.1",
               "Every name resolves to the board, so the phone's \"am I online?\" check "
               "lands on the chat.")
    xp, xb, xi = 150, 520, 790
    o.append(lifeline(xp, 56, h - 110, "Phone", "joins devkit-chat", t))
    o.append(lifeline(xb, 56, h - 110, "Board", "192.168.4.1", t))
    o.append(lifeline(xi, 56, h - 110, "The internet", "not in this room", t, ghost=True))

    y = 132
    o.append(step(40, y, 1, t))
    o.append(message(xp, xb, y, "join the WiFi · DHCP gives 192.168.4.x", t))
    y += 52
    o.append(step(40, y, 2, t))
    o.append(message(xp, xb, y, "DNS: where is captive.apple.com?", t,
                     note="any name at all — dns.start(53, \"*\", ip)"))
    o.append(f'<path d="M{xb + 20} {y - 10} L{xi - 20} {y + 10} M{xb + 20} {y + 10} '
             f'L{xi - 20} {y - 10}" stroke="{t["faint"]}" stroke-width="1" opacity="0.6"/>')
    o.append(text((xb + xi) / 2, y - 16, "never asked", t, "faint", 10, anchor="middle"))
    y += 52
    o.append(step(40, y, 3, t))
    o.append(message(xb, xp, y, "it is me: 192.168.4.1", t))
    y += 52
    o.append(step(40, y, 4, t))
    o.append(message(xp, xb, y, "GET /hotspot-detect.html", t,
                     note="expects the word \"Success\""))
    y += 52
    o.append(step(40, y, 5, t))
    o.append(message(xb, xp, y, "the chat page instead", t,
                     note="unknown path → the page, every time"))
    o.append(box(xp - 120, y + 30, 240, 26, t, stroke="accent"))
    o.append(text(xp, y + 47, "→ the OS opens it as a sign-in sheet", t, "ink", 10,
                  anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


def ch1_fig2(t):
    """Identity: the sender used to say who it was; now the board does."""
    w, h = 900, 330
    o = figure(w, h, t, "1.2",
               "A message carries a token, never a name. The name comes from the board's "
               "own table.")
    # left: the first version
    o.append(text(48, 74, "FIRST VERSION — the sender says who it is", t, "mute", 11, "700"))
    o.append(phone(48, 100, t))
    o.append(phone(48, 182, t))
    o.append(arrow(84, 123, 186, 140, t, "mute"))
    o.append(arrow(84, 205, 186, 172, t, "mute"))
    o.append(box(196, 122, 200, 30, t))
    o.append(text(206, 141, '{name:"Asha", x:"hi"}', t, "ink", 11))
    o.append(box(196, 160, 200, 30, t, stroke="accent"))
    o.append(text(206, 179, '{name:"Asha", x:"pay me"}', t, "accent", 11))
    o.append(text(196, 214, "the second phone is not Asha.", t, "faint", 10))
    o.append(text(196, 228, "nothing could tell.", t, "faint", 10))

    o.append(f'<path d="M450 70 L450 {h - 56}" stroke="{t["rule"]}"/>')

    # right: identity on the board
    x0 = 484
    o.append(text(x0, 74, "NOW — the board says who it is", t, "mute", 11, "700"))
    o.append(phone(x0, 120, t))
    o.append(arrow(x0 + 36, 143, x0 + 92, 143, t))
    o.append(box(x0 + 100, 128, 152, 30, t))
    o.append(text(x0 + 110, 147, '{t:9f3a…, x:"hi"}', t, "ink", 11))
    o.append(arrow(x0 + 252, 143, x0 + 280, 143, t))
    # the board's table
    tx, ty = x0 + 288, 96
    o.append(box(tx, ty, 116, 96, t, stroke="accent"))
    o.append(text(tx + 58, ty + 18, "board's table", t, "mute", 10, anchor="middle"))
    for i, (tok, name) in enumerate((("9f3a…", "Asha"), ("41c7…", "Ravi"),
                                     ("e20b…", "Meera"))):
        key = "accent" if i == 0 else "ink"
        o.append(text(tx + 12, ty + 40 + i * 18, tok, t, "faint", 10))
        o.append(text(tx + 62, ty + 40 + i * 18, name, t, key, 10, "700" if i == 0 else None))
    o.append(arrow(tx + 58, ty + 96, tx + 58, ty + 128, t))
    o.append(text(tx + 58, ty + 146, "Asha: hi", t, "ink", 12, "700", anchor="middle"))
    o.append(text(x0, 224, "/say has no name field at all.", t, "faint", 10))
    o.append(text(x0, 238, "the token comes from esp_random() at /join.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch1_fig3(t):
    """Capacity: eight radios, eight leases, and the ninth phone that never gets in."""
    w, h = 900, 320
    o = figure(w, h, t, "1.3",
               "Eight phones fill the room. A ninth associates and then waits for an address "
               "that never comes.")
    rx, ry, rw, rh = 48, 70, 560, 126
    o.append(box(rx, ry, rw, rh, t, stroke="accent", fill="bg", rx=8))
    o.append(text(rx + 14, ry + 20, "the room · softAP(…, max_connection = 8)", t, "mute", 10))
    for i in range(8):
        px = rx + 22 + i * 66
        o.append(phone(px, ry + 36, t))
        o.append(text(px + 13, ry + 100, f"lease {i + 1}", t, "accent", 10, anchor="middle"))
    o.append(text(rx + 14, ry + rh + 20, "DHCP pool: 8 leases  "
                  "(CONFIG_LWIP_DHCPS_MAX_STATION_NUM = 8)", t, "faint", 10))
    # the ninth
    nx = 700
    o.append(phone(nx, ry + 36, t))
    o.append(f'<rect x="{nx - 4}" y="{ry + 32}" width="34" height="54" rx="7" fill="none" '
             f'stroke="{t["faint"]}" stroke-dasharray="3 3"/>')
    o.append(arrow(nx - 8, ry + 59, rx + rw + 8, ry + 59, t, "mute", dashed=True))
    o.append(text(nx + 13, ry + 106, "the ninth", t, "ink", 11, "700", anchor="middle"))
    o.append(text(nx + 13, ry + 122, "WiFi icon: connected", t, "faint", 10, anchor="middle"))
    o.append(text(nx + 13, ry + 136, "address: never", t, "accent", 10, anchor="middle"))
    o.append(text(48, 248, "Leave out the fifth argument and softAP() quietly stops at four.",
                  t, "mute", 11))
    o.append(text(48, 264, "Names outlive radios: 24 held, each for 120 s after its phone "
                  "goes quiet.", t, "mute", 11))
    o.append("</svg>")
    return "\n".join(o)


# --- chapter 2 · The Whole Machine, One Tap ---------------------------------------------------

def ch2_picto(t):
    o = [phone(628, 92, t, 24, 42),
         arrow(658, 113, 714, 113, t),
         icon_own(686, 84, t["accent"], 1.0),
         mini_board(752, 113, t, 0.75),
         arrow(784, 113, 812, 113, t),
         icon_bt(798, 88, t["accent"], 1.0),
         f'<g transform="translate(816 90) scale(0.72)">{laptop(0, 0, t)}</g>']
    return "".join(o)


def ch2_opener(t):
    return opener(2, "The Whole Machine, One Tap",
                  "WiFi in, Bluetooth out. Tap the phone; the laptop presses a key.",
                  ch2_picto, t)


def ch2_fig1(t):
    """The bridge, and the one antenna both radios take turns on."""
    w, h = 900, 340
    o = figure(w, h, t, "2.1",
               "The phone never speaks to the laptop. The board translates WiFi requests "
               "into keyboard reports.")
    o.append(phone(80, 92, t, 34, 60))
    o.append(text(97, 176, "phone", t, "ink", 11, "700", anchor="middle"))
    o.append(text(97, 190, "the buttons", t, "faint", 10, anchor="middle"))
    o.append(board(352, 84, t))
    o.append(text(450, 198, "the board", t, "ink", 11, "700", anchor="middle"))
    o.append(text(450, 212, "WebServer → BLEHIDDevice", t, "faint", 10, anchor="middle"))
    o.append(f'<g transform="translate(724 96)">{laptop(0, 0, t)}</g>')
    o.append(text(768, 176, "laptop", t, "ink", 11, "700", anchor="middle"))
    o.append(text(768, 190, "sees a keyboard", t, "faint", 10, anchor="middle"))

    o.append(arrow(124, 122, 340, 122, t))
    o.append(icon_own(232, 84, t["accent"], 1.2))
    o.append(text(232, 112, "POST /key  k=next", t, "ink", 11, anchor="middle"))
    o.append(text(232, 140, "over its own WiFi", t, "faint", 10, anchor="middle"))

    o.append(arrow(556, 130, 714, 130, t))
    o.append(icon_bt(635, 86, t["accent"], 1.2))
    o.append(text(635, 120, "HID report: →", t, "ink", 11, anchor="middle"))
    o.append(text(635, 148, "over Bluetooth LE", t, "faint", 10, anchor="middle"))

    # coexistence: one antenna, taking turns
    bx, by, bw = 160, 244, 580
    o.append(text(bx, by - 10, "one antenna, time-sliced  (CONFIG_ESP_COEX_SW_COEXIST_ENABLE)",
                  t, "mute", 10))
    slices = [("WiFi", 70), ("BT", 40), ("WiFi", 90), ("BT", 34), ("WiFi", 60), ("BT", 46),
              ("WiFi", 84), ("BT", 38), ("WiFi", 66), ("BT", 52)]
    x = bx
    for name, sw in slices:
        sw = sw * bw / 580
        wifi = name == "WiFi"
        o.append(f'<rect x="{x}" y="{by}" width="{sw - 2}" height="22" rx="2" '
                 f'fill="{t["accent"] if wifi else t["panel"]}" '
                 f'opacity="{0.85 if wifi else 1}" stroke="{t["rule"]}"/>')
        o.append(text(x + sw / 2 - 1, by + 15, name, t, "bg" if wifi else "mute", 9,
                      anchor="middle"))
        x += sw
    o.append("</svg>")
    return "\n".join(o)


def cells(x, y, values, t, labels, hi=(), cw=70):
    o = []
    for i, (v, lab) in enumerate(zip(values, labels)):
        stroke = "accent" if i in hi else "rule"
        o.append(box(x + i * cw, y, cw - 4, 34, t, stroke=stroke))
        o.append(text(x + i * cw + (cw - 4) / 2, y + 22, v, t,
                      "accent" if i in hi else "ink", 12, "700", anchor="middle"))
        o.append(text(x + i * cw + (cw - 4) / 2, y + 50, lab, t, "faint", 9, anchor="middle"))
    return "".join(o)


def ch2_fig2(t):
    """The keyboard report with and without a report-ID byte in front."""
    w, h = 900, 350
    o = figure(w, h, t, "2.2",
               "The report ID belongs in the descriptor, not the payload. One extra byte "
               "turns → into Ctrl + →.")
    labels = ["modifier", "reserved", "key 1", "key 2", "key 3", "key 4", "key 5", "key 6"]
    x = 170
    o.append(text(48, 84, "SENT", t, "accent", 11, "700", spacing=2))
    o.append(text(48, 100, "data only", t, "faint", 10))
    o.append(cells(x, 70, ["00", "00", "4F", "00", "00", "00", "00", "00"], t, labels, hi=(2,)))
    o.append(text(x + 8 * 70 + 10, 92, "→  Right Arrow", t, "ink", 11, "700"))

    o.append(text(48, 190, "WITH AN", t, "mute", 11, "700", spacing=2))
    o.append(text(48, 206, "ID IN FRONT", t, "mute", 11, "700", spacing=2))
    o.append(cells(x, 176, ["01", "00", "00", "4F", "00", "00", "00", "00"], t, labels,
                   hi=(0, 3)))
    o.append(text(x + 37, 166, "the ID, read as Left Ctrl", t, "accent", 10, anchor="middle"))
    o.append(text(x + 8 * 70 + 10, 198, "→  Ctrl + Right", t, "accent", 11, "700"))
    o.append(text(x + 8 * 70 + 10, 214, "(and the last byte lost)", t, "faint", 10))

    o.append(text(48, 272, "The host learns the ID from each report's Report Reference "
                  "descriptor, set by inputReport(1) / inputReport(2).", t, "mute", 10))
    o.append(text(48, 288, "The core's Server_Gamepad example prepends it anyway — a gamepad "
                  "shrugs that off; a keyboard does not.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch2_fig3(t):
    """The 4 MB flash under two partition schemes, with the sketch laid on each."""
    w, h = 900, 360
    o = figure(w, h, t, "2.3",
               "Two stacks, 1.71 MB of code. The default table cannot hold it; Huge APP "
               "trades the OTA slot for room.")
    MB = 1024 * 1024
    FLASH = 4 * MB
    x0, bw = 170, 680

    def X(b):
        return x0 + b / FLASH * bw

    def scheme(y, name, sub, parts, sketch, verdict, fits):
        o.append(text(48, y + 18, name, t, "ink", 11, "700"))
        o.append(text(48, y + 32, sub, t, "faint", 10))
        for start, size, label, key in parts:
            o.append(f'<rect x="{X(start)}" y="{y}" width="{X(start + size) - X(start) - 1}" '
                     f'height="40" fill="{t["panel"]}" stroke="{t[key]}" stroke-width="1.2"/>')
            if size > 0.3 * MB:
                o.append(text((X(start) + X(start + size)) / 2, y + 24, label, t, "mute", 10,
                              anchor="middle"))
        s0, s1 = 0x10000, 0x10000 + sketch
        o.append(f'<rect x="{X(s0)}" y="{y + 48}" width="{X(s1) - X(s0)}" height="10" rx="2" '
                 f'fill="{t["accent"]}" opacity="0.85"/>')
        o.append(text(X(s1) + 8, y + 57, verdict, t, "accent" if not fits else "ink", 10,
                      "700"))

    default = [(0, 0x10000, "", "rule"), (0x10000, 0x140000, "app0 · 1.25 MB", "accent"),
               (0x150000, 0x140000, "app1 (OTA) · 1.25 MB", "rule"),
               (0x290000, 0x160000, "spiffs · 1.38 MB", "rule"),
               (0x3F0000, 0x10000, "", "rule")]
    huge = [(0, 0x10000, "", "rule"), (0x10000, 0x300000, "app0 · 3 MB", "accent"),
            (0x310000, 0xE0000, "spiffs · 0.88 MB", "rule"), (0x3F0000, 0x10000, "", "rule")]

    scheme(70, "Default", "4MB with spiffs", default, 1710515,
           "1.71 MB — 130% of app0. Sketch too big.", False)
    scheme(170, "Huge APP", "3MB No OTA", huge, 1695403, "1.70 MB — 53% of app0", True)

    for b, lab in ((0, "0"), (MB, "1 MB"), (2 * MB, "2 MB"), (3 * MB, "3 MB"), (FLASH, "4 MB")):
        o.append(f'<path d="M{X(b)} 252 L{X(b)} 258" stroke="{t["faint"]}"/>')
        o.append(text(X(b), 272, lab, t, "faint", 9, anchor="middle"))
    o.append(text(48, 298, "Bluedroid and the WiFi stack are both linked in. The sizes are "
                  "the compiler's, the tables are the core's (3.3.11).", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


# --- registry ---------------------------------------------------------------------------------

FIGURES = {
    1: {"opener": ch1_opener, "fig-1-1": ch1_fig1, "fig-1-2": ch1_fig2, "fig-1-3": ch1_fig3},
    2: {"opener": ch2_opener, "fig-2-1": ch2_fig1, "fig-2-2": ch2_fig2, "fig-2-3": ch2_fig3},
}


def chapter_dir(n):
    found = [p for p in (ROOT / "chapters").iterdir() if p.name.startswith(f"{n:02d}-")]
    if len(found) != 1:
        sys.exit(f"no single folder for chapter {n}")
    return found[0]


def main(argv):
    wanted = [int(a) for a in argv] or sorted(FIGURES)
    count = 0
    for n in wanted:
        out = chapter_dir(n) / "figures"
        out.mkdir(exist_ok=True)
        for name, draw in FIGURES[n].items():
            for theme in THEMES:
                (out / f"{name}-{theme}.svg").write_text(draw(THEMES[theme]), encoding="utf-8")
                count += 1
    print(f"drew {count} figures")


if __name__ == "__main__":
    main(sys.argv[1:])
