"""Chapter 6's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, router, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 6 · The Mirror Knows the Day -----------------------------------------------------


def tablet(x, y, t, w=96, h=66, label=None):
    """A screen standing in for the mirror: a landscape tablet with a clock on it."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{t["panel"]}" '
         f'stroke="{t["mute"]}" stroke-width="1.3"/>',
         f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="2" '
         f'fill="{t["bg"]}" stroke="{t["rule"]}"/>']
    if label:
        o.append(text(x + w / 2, y + h / 2 + 5, label, t, "ink", 14, "700", anchor="middle"))
    return "".join(o)


def ch6_picto(t):
    o = [f'<path d="M686 168 L720 140" stroke="{t["accent"]}" stroke-width="1" '
         f'stroke-dasharray="2 4"/>',
         tablet(720, 56, t, 128, 96, "07:42"),
         text(784, 132, "the mirror", t, "mute", 10, anchor="middle"),
         icon_home(676, 76, t["accent"], 1.3),
         mini_board(660, 176, t, 0.7)]
    return "".join(o)


def ch6_opener(t):
    return opener(6, "The Mirror Knows the Day",
                  "It reaches out — and the world floats in the glass.",
                  ch6_picto, t)


def ch6_fig1(t):
    """Out, never in: the board fetches on a schedule; nothing outside can knock."""
    w, h = 900, 420
    o = figure(w, h, t, "6.1",
               "The board opens every connection itself. An unasked-for knock from outside "
               "has nowhere to go.")
    # the home
    hx, hy, hw, hh = 32, 60, 430, 300
    o.append(box(hx, hy, hw, hh, t, stroke="accent", fill="bg", rx=10))
    o.append(icon_home(hx + 20, hy + 20, t["accent"], 1.1))
    o.append(text(hx + 36, hy + 24, "your home WiFi", t, "mute", 10))

    o.append(router(352, 176, t))
    o.append(text(391, 236, "router", t, "ink", 11, "700", anchor="middle"))
    o.append(text(391, 250, "lets answers back in", t, "faint", 10, anchor="middle"))

    o.append(mini_board(218, 196, t))
    o.append(text(218, 232, "board · mirror.local", t, "ink", 11, "700", anchor="middle"))
    o.append(arrow(258, 196, 346, 200, t))

    o.append(tablet(72, 92, t, 96, 64, "07:42"))
    o.append(text(120, 172, "the mirror screen", t, "ink", 10, "700", anchor="middle"))
    o.append(arrow(150, 162, 186, 186, t))
    o.append(text(110, 198, "GET /api/data", t, "mute", 10, anchor="middle"))
    o.append(text(110, 212, "every 5 s", t, "faint", 10, anchor="middle"))

    o.append(phone(96, 262, t, 24, 42))
    o.append(arrow(126, 282, 186, 214, t))
    o.append(text(196, 300, "/settings from a phone", t, "faint", 10))

    # the services, outside
    sx = 560
    o.append(text(sx, 76, "THE INTERNET — asked, never asking", t, "mute", 10, "700"))
    services = [("Open-Meteo forecast", "every 15 min"),
                ("Open-Meteo air quality", "hourly"),
                ("an RSS feed", "every 15 min"),
                ("Wikipedia, on this day", "at local midnight"),
                ("Nager.Date holidays", "twice a day"),
                ("pool.ntp.org", "keeps the clock")]
    for i, (name, when) in enumerate(services):
        y = 100 + i * 38
        o.append(box(sx, y, 180, 28, t))
        o.append(text(sx + 10, y + 18, name, t, "ink", 10))
        o.append(text(w - 32, y + 18, when, t, "accent", 10, anchor="end"))
        o.append(f'<path d="M432 192 L{sx - 6} {y + 14}" stroke="{t["accent"]}" '
                 f'stroke-width="1" stroke-dasharray="3 4" opacity="0.6"/>')

    # the knock that is dropped
    ky = 330
    o.append(arrow(sx + 40, ky, hx + hw + 12, ky, t, "mute", dashed=True))
    o.append(text(sx + 48, ky + 4, "an unasked-for knock", t, "faint", 10))
    o.append(f'<path d="M{hx + hw - 8} {ky - 8} L{hx + hw + 8} {ky + 8} M{hx + hw - 8} '
             f'{ky + 8} L{hx + hw + 8} {ky - 8}" stroke="{t["accent"]}" stroke-width="2"/>')
    o.append(text(hx + hw - 16, ky + 4, "dropped", t, "accent", 10, "700", anchor="end"))
    o.append("</svg>")
    return "\n".join(o)


def ch6_fig2(t):
    """Two ways onto the WiFi, and the Improv packet that carries it down the cable."""
    w, h = 900, 430
    o = figure(w, h, t, "6.2",
               "The password goes down the cable or over the board's own setup network — "
               "never into the code.")
    # route 1: the cable
    o.append(text(32, 72, "OVER THE USB CABLE", t, "ink", 11, "700", spacing=1.5))
    o.append(text(32, 88, "the flasher's Connect card", t, "faint", 10))
    o.append(f'<g transform="translate(250 54) scale(0.8)">{laptop(0, 0, t)}</g>')
    o.append(text(285, 112, "flasher tab", t, "mute", 10, anchor="middle"))
    o.append(arrow(330, 78, 470, 78, t))
    o.append(text(400, 70, "Improv Serial", t, "ink", 10, anchor="middle"))
    o.append(text(400, 94, "USB, never the internet", t, "faint", 10, anchor="middle"))
    o.append(mini_board(520, 78, t))
    o.append(arrow(562, 78, 640, 78, t))
    o.append(text(650, 74, "saved in NVS", t, "ink", 10, "700"))
    o.append(text(650, 88, "survives re-flashing", t, "faint", 10))

    # route 2: the phone
    o.append(text(32, 158, "FROM A PHONE", t, "ink", 11, "700", spacing=1.5))
    o.append(text(32, 174, "no saved network, or none in reach", t, "faint", 10))
    o.append(phone(272, 134, t, 24, 42))
    o.append(arrow(306, 156, 470, 156, t))
    o.append(icon_own(388, 126, t["accent"], 1.0))
    o.append(text(388, 148, "devkit-mirror-setup", t, "ink", 10, anchor="middle"))
    o.append(text(388, 190, "pick a network, type the password", t, "faint", 10,
                  anchor="middle"))
    o.append(mini_board(520, 156, t))
    o.append(arrow(562, 156, 640, 156, t))
    o.append(text(650, 152, "save, restart, then try", t, "ink", 10, "700"))
    o.append(text(650, 166, "testing first would drop the phone", t, "faint", 10))

    # the packet
    o.append(f'<path d="M32 214 L{w - 32} 214" stroke="{t["rule"]}"/>')
    o.append(text(32, 242, "ONE IMPROV PACKET — improv.h", t, "mute", 10, "700"))
    x, y = 32, 258
    fields = [("IMPROV", "6 bytes", 150), ("01", "version", 90), ("03", "type: RPC", 110),
              ("len", "length", 90), ("data …", "len bytes", 220), ("sum", "checksum", 110)]
    for i, (v, lab, cw) in enumerate(fields):
        hi = i in (0, 5)
        o.append(box(x, y, cw - 6, 36, t, stroke="accent" if hi else "rule"))
        o.append(text(x + (cw - 6) / 2, y + 23, v, t, "accent" if hi else "ink", 12, "700",
                      anchor="middle"))
        o.append(text(x + (cw - 6) / 2, y + 52, lab, t, "faint", 9, anchor="middle"))
        x += cw
    o.append(text(32, 342, "The checksum is the sum of every byte before it. Anything that is "
                  "not a well-formed packet is just the board's log,", t, "mute", 10))
    o.append(text(32, 356, "so packets and log lines share one serial line.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch6_fig3(t):
    """Reading answers far bigger than the board: stream, keep what is needed, hang up."""
    w, h = 900, 370
    o = figure(w, h, t, "6.3",
               "parse.h reads as the bytes arrive, keeps what the mirror shows, and hangs "
               "up — it never holds the whole answer.")
    rows = [("Wikipedia, on this day", 132733, 49203, "five events"),
            ("The Guardian, world", 151917, 24472, "eight headlines"),
            ("BBC World", 16628, 6455, ""),
            ("The Hindu", 50114, 6468, "")]
    x0, bw, top = 230, 560, 82
    biggest = 151917
    for i, (name, size, read, kept) in enumerate(rows):
        y = top + i * 50
        full = size / biggest * bw
        part = read / biggest * bw
        o.append(text(32, y + 14, name, t, "ink", 11, "700"))
        o.append(text(32, y + 28, f"{size:,} bytes", t, "faint", 10))
        o.append(f'<rect x="{x0}" y="{y}" width="{full:.1f}" height="20" rx="3" fill="none" '
                 f'stroke="{t["rule"]}" stroke-dasharray="3 3"/>')
        o.append(f'<rect x="{x0}" y="{y}" width="{part:.1f}" height="20" rx="3" '
                 f'fill="{t["accent"]}" opacity="0.85"/>')
        o.append(f'<path d="M{x0 + part:.1f} {y - 4} L{x0 + part:.1f} {y + 24}" '
                 f'stroke="{t["ink"]}" stroke-width="1.5"/>')
        label = f"{read:,} read" + (f" — {kept}" if kept else "")
        o.append(text(x0 + max(part, full) + 8 if full - part < 150 else x0 + part + 8,
                      y + 14, label, t, "ink", 10))
    ky = top + 4 * 50 + 6
    o.append(f'<rect x="32" y="{ky}" width="22" height="10" rx="2" fill="{t["accent"]}" '
             f'opacity="0.85"/>')
    o.append(text(62, ky + 9, "read, then hang up", t, "faint", 10))
    o.append(f'<rect x="220" y="{ky}" width="22" height="10" rx="2" fill="none" '
             f'stroke="{t["rule"]}" stroke-dasharray="3 3"/>')
    o.append(text(250, ky + 9, "never downloaded", t, "faint", 10))
    o.append(text(420, ky + 9, "small answers, like the weather at about 1 KB, are read whole",
                  t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch6_fig4(t):
    """Two cores: the fetcher beside the WiFi stack, the web server on its own."""
    w, h = 900, 330
    o = figure(w, h, t, "6.4",
               "A slow HTTPS fetch on core 0 never freezes the page on core 1.")
    for i, (core, items) in enumerate((
            ("CORE 0", [("the WiFi stack", "the core's own"),
                        ("fetcher task", "xTaskCreatePinnedToCore(…, 0)")]),
            ("CORE 1", [("loop()", "the Arduino task"),
                        ("WebServer", "/, /api/data, /settings")]))):
        x = 32 + i * 560
        o.append(box(x, 66, 276, 170, t, stroke="accent" if i == 0 else "rule", fill="bg",
                     rx=8))
        o.append(text(x + 14, 88, core, t, "mute", 11, "700", spacing=2))
        for j, (name, sub) in enumerate(items):
            y = 104 + j * 62
            o.append(box(x + 14, y, 248, 48, t))
            o.append(text(x + 26, y + 21, name, t, "ink", 11, "700"))
            o.append(text(x + 26, y + 37, sub, t, "faint", 10))

    # the shared data and the locks, in the middle
    mx = 340
    o.append(box(mx, 92, 220, 60, t, stroke="accent"))
    o.append(text(mx + 110, 116, "the fetched data", t, "ink", 11, "700", anchor="middle"))
    o.append(text(mx + 110, 134, "behind lock", t, "accent", 10, anchor="middle"))
    o.append(arrow(308, 196, mx - 4, 130, t))
    o.append(text(318, 170, "writes", t, "faint", 10, anchor="end"))
    o.append(arrow(mx + 224, 130, 592, 196, t))
    o.append(text(584, 170, "reads", t, "faint", 10))

    o.append(box(mx, 176, 220, 46, t))
    o.append(text(mx + 110, 196, "netLock", t, "ink", 11, "700", anchor="middle"))
    o.append(text(mx + 110, 212, "one TLS session, ~40 KB", t, "faint", 10, anchor="middle"))

    o.append(text(32, 262, "One lock guards the data. netLock makes the fetcher and the "
                  "settings page's city search take turns at HTTPS.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch6_opener, "fig-6-1": ch6_fig1, "fig-6-2": ch6_fig2,
           "fig-6-3": ch6_fig3, "fig-6-4": ch6_fig4}
