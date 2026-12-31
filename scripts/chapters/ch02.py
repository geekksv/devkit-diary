"""Chapter 2's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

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


FIGURES = {"opener": ch2_opener, "fig-2-1": ch2_fig1, "fig-2-2": ch2_fig2, "fig-2-3": ch2_fig3}
