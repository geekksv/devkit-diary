"""Chapter 10's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, router, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 10 · WiFi Network Scanner -----------------------------------------------------------


def ch10_picto(t):
    cx, cy = 760, 120
    o = []
    # sonar rings around the board
    for r in (34, 58, 82):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["accent"]}" '
                 f'stroke-width="1" stroke-dasharray="2 5" opacity="0.7"/>')
    o.append(f'<rect x="{cx - 38}" y="{cy - 18}" width="76" height="36" fill="{t["bg"]}"/>')
    o.append(mini_board(cx, cy, t))
    for px, py in ((672, 52), (836, 60)):
        o.append(phone(px, py, t, 20, 34))
    o.append(f'<g transform="translate(818 158) scale(0.5)">{laptop(0, 0, t)}</g>')
    o.append(f'<g transform="translate(664 166) scale(0.5)">{router(0, 0, t)}</g>')
    return "".join(o)


def ch10_opener(t):
    return opener(10, "WiFi Network Scanner",
                  "Everything on your WiFi must answer. The board asks.",
                  ch10_picto, t)


def ch10_fig1(t):
    """ARP, eight at a time, because lwIP remembers only ten answers."""
    w, h = 900, 380
    o = figure(w, h, t, "10.1",
               "lwIP keeps ten ARP answers, so the board asks eight addresses, waits 350 ms, "
               "reads them back, moves on.")
    # the sweep of the /24 as 32 batches
    x0, y0, bw = 48, 76, 804
    o.append(text(x0, y0 - 10, "a /24: 254 addresses, asked eight at a time — 32 batches, "
                  "about 12 s", t, "mute", 10))
    n = 32
    cw = bw / n
    for i in range(n):
        key = "accent" if i < 11 else "rule"
        fill = t["accent"] if i < 10 else t["panel"]
        o.append(f'<rect x="{x0 + i * cw:.1f}" y="{y0}" width="{cw - 3:.1f}" height="18" '
                 f'rx="2" fill="{fill}" opacity="{0.85 if i < 10 else 1}" '
                 f'stroke="{t[key]}"/>')
    o.append(text(x0 + 10.5 * cw, y0 + 34, "this batch", t, "accent", 10, anchor="middle"))

    # one batch, step by step
    by = 150
    steps = [("1", "ask", "who has .81 … .88?", "etharp_request × 8"),
             ("2", "wait", "350 ms", "answers arrive"),
             ("3", "read back", "who answered", "etharp_get_entry"),
             ("4", "move on", "next eight", "before the table fills")]
    sx = 48
    for i, (num, head, body, sub) in enumerate(steps):
        x = sx + i * 206
        o.append(box(x, by, 180, 62, t))
        o.append(step(x + 18, by + 20, num, t))
        o.append(text(x + 34, by + 24, head, t, "ink", 11, "700"))
        o.append(text(x + 14, by + 42, body, t, "mute", 10))
        o.append(text(x + 14, by + 55, sub, t, "faint", 9))
        if i < 3:
            o.append(arrow(x + 182, by + 31, x + 204, by + 31, t))

    # the ARP table
    ty = 252
    o.append(text(48, ty + 14, "lwIP's ARP table", t, "ink", 11, "700"))
    o.append(text(48, ty + 28, "10 entries", t, "faint", 10))
    for i in range(10):
        used = i < 8
        x = 190 + i * 50
        o.append(box(x, ty, 44, 30, t, stroke="accent" if used else "rule",
                     fill="panel" if used else "bg"))
        o.append(text(x + 22, ty + 19, f".{81 + i}" if used else "free", t,
                      "ink" if used else "faint", 10, anchor="middle"))
    o.append(text(190, ty + 48, "a batch of eight always fits, with room to spare. "
                  "Addresses are examples.", t, "faint", 10))
    o.append(text(712, ty + 14, "both the asking and", t, "mute", 10))
    o.append(text(712, ty + 28, "the reading run on", t, "mute", 10))
    o.append(text(712, ty + 42, "lwIP's own thread", t, "mute", 10))
    o.append(text(712, ty + 56, "(tcpip_callback)", t, "accent", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch10_fig2(t):
    """Five ways to ask a name, because no one way works."""
    w, h = 900, 400
    o = figure(w, h, t, "10.2",
               "Every question goes out at once, each answer is matched to its question by ID, "
               "and the best name wins.")
    bx, by = 400, 168
    o.append(f'<rect x="{bx - 38}" y="{by - 18}" width="76" height="36" fill="{t["bg"]}"/>')
    o.append(mini_board(bx, by, t))
    o.append(text(bx, by + 36, "the board", t, "ink", 11, "700", anchor="middle"))
    o.append(text(bx, by + 50, "asks all five", t, "faint", 10, anchor="middle"))

    asks = [("Bonjour browse", "\"which printers are here?\"", "printers, TVs, speakers"),
            ("Bonjour, direct", "asked of one address", "Macs"),
            ("NetBIOS", "node status", "Windows PCs"),
            ("router's DNS", "reverse lookup", "names it knows from DHCP"),
            ("UPnP", "SSDP M-SEARCH, then XML", "TVs and routers")]
    rx = 560
    for i, (name, how, who) in enumerate(asks):
        y = 66 + i * 58
        o.append(arrow(bx + 40, by, rx - 8, y + 22, t, "mute" if i else "accent"))
        o.append(box(rx, y, 292, 46, t, stroke="accent" if i == 0 else "rule"))
        o.append(text(rx + 12, y + 18, name, t, "ink", 11, "700"))
        o.append(text(rx + 12, y + 34, how, t, "faint", 10))
        o.append(text(rx + 282, y + 18, who, t, "mute", 10, anchor="end"))

    # the result on a real home network
    o.append(text(48, 82, "ON A REAL HOME NETWORK", t, "mute", 10, "700", spacing=1.5))
    o.append(text(48, 98, "(from a Mac, with the board's packet code)", t, "faint", 10))
    rows = [("browse", "5 names", "accent"), ("direct Bonjour", "1 name", "ink"),
            ("router DNS", "no answer", "faint"), ("NetBIOS", "off", "faint")]
    for i, (k, v, key) in enumerate(rows):
        y = 128 + i * 22
        o.append(text(48, y, k, t, "mute", 10))
        o.append(text(220, y, v, t, key, 10, "700", anchor="end"))
    o.append(text(48, 236, "browse found: a printer, two", t, "faint", 10))
    o.append(text(48, 250, "MacBooks, a Raspberry Pi and", t, "faint", 10))
    o.append(text(48, 264, "the chapter 9 pet board.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch10_fig3(t):
    """Three tasks, so the web server never waits for the scan."""
    w, h = 900, 350
    o = figure(w, h, t, "10.3",
               "Scanning blocks, so it gets its own task. The page is answered by loop() and "
               "never waits for it.")
    lanes = [("scanner task", "FreeRTOS task", "ARP sweep · ping · names · services · UPnP"),
             ("loop()", "the web server", "/state · /name · /wake · /send · /export.csv …"),
             ("esp_ping", "ESP-IDF's pinger", "once a second → its own ring buffer")]
    for i, (name, sub, does) in enumerate(lanes):
        y = 70 + i * 74
        o.append(box(48, y, 170, 52, t, stroke="accent" if i == 1 else "rule"))
        o.append(text(62, y + 22, name, t, "ink", 12, "700"))
        o.append(text(62, y + 38, sub, t, "faint", 10))
        o.append(text(236, y + 30, does, t, "mute", 10))

    # the shared table behind a mutex
    tx, ty = 640, 82
    o.append(box(tx, ty, 212, 82, t, stroke="accent"))
    o.append(text(tx + 106, ty + 22, "the device table", t, "ink", 11, "700", anchor="middle"))
    o.append(text(tx + 106, ty + 40, "behind a mutex", t, "accent", 10, anchor="middle"))
    o.append(text(tx + 106, ty + 58, "lockTable() · unlockTable()", t, "faint", 10,
                  anchor="middle"))
    o.append(arrow(560, 96, tx - 6, 108, t))
    o.append(arrow(560, 170, tx - 6, 140, t))
    o.append(text(574, 84, "writes", t, "faint", 9))
    o.append(text(574, 186, "reads", t, "faint", 9))

    rx, ry = 640, 226
    o.append(box(rx, ry, 212, 46, t))
    o.append(text(rx + 106, ry + 20, "latency ring buffer", t, "ink", 11, "700",
                  anchor="middle"))
    o.append(text(rx + 106, ry + 36, "the last two minutes", t, "faint", 10, anchor="middle"))
    o.append(arrow(560, 244, rx - 6, 248, t, "mute"))
    o.append("</svg>")
    return "\n".join(o)


def ch10_fig4(t):
    """Full scans, quick scans, and three misses to leave."""
    w, h = 900, 340
    o = figure(w, h, t, "10.4",
               "A full scan every few minutes, a quick one every minute between. Three misses "
               "in a row and a device has left.")
    x0, x1, y = 120, 840, 112
    mins = 11
    step_w = (x1 - x0) / (mins - 1)
    o.append(f'<path d="M{x0} {y} L{x1} {y}" stroke="{t["rule"]}" stroke-width="1.2"/>')
    for m in range(mins):
        x = x0 + m * step_w
        full = m % 5 == 0
        o.append(f'<circle cx="{x:.1f}" cy="{y}" r="{8 if full else 4}" '
                 f'fill="{t["accent"] if full else t["bg"]}" stroke="{t["accent"]}"/>')
        o.append(text(x, y + 26, f"{m} min", t, "faint", 9, anchor="middle"))
    o.append(text(48, y + 4, "scans", t, "ink", 11, "700"))
    o.append(f'<circle cx="{x0 + 4}" cy="{y - 40}" r="5" fill="{t["accent"]}"/>')
    o.append(text(x0 + 16, y - 36, "full: who's there, ping, names, services, UPnP — every 5 min "
                  "by default (1–60)", t, "mute", 10))
    o.append(f'<circle cx="{x0 + 4}" cy="{y - 22}" r="3.5" fill="{t["bg"]}" stroke="{t["accent"]}"/>')
    o.append(text(x0 + 16, y - 18, "quick: who's there — every minute in between", t, "mute", 10))

    # a phone that sleeps through one scan, then leaves
    py = 190
    o.append(text(48, py + 4, "a phone", t, "ink", 11, "700"))
    marks = ["here", "here", "miss", "here", "here", "here", "miss", "miss", "miss", "gone",
             "gone"]
    for m, k in enumerate(marks):
        x = x0 + m * step_w
        if k == "here":
            o.append(f'<rect x="{x - 14:.1f}" y="{py - 10}" width="28" height="20" rx="3" '
                     f'fill="{t["panel"]}" stroke="{t["mute"]}"/>')
            o.append(text(x, py + 4, "✓", t, "ink", 10, anchor="middle"))
        elif k == "miss":
            o.append(f'<rect x="{x - 14:.1f}" y="{py - 10}" width="28" height="20" rx="3" '
                     f'fill="none" stroke="{t["accent"]}" stroke-dasharray="3 3"/>')
            o.append(text(x, py + 4, "–", t, "accent", 11, anchor="middle"))
        else:
            o.append(text(x, py + 4, "·", t, "faint", 12, anchor="middle"))
    o.append(text(x0 + 2 * step_w, py + 30, "asleep, one miss:", t, "faint", 9,
                  anchor="middle"))
    o.append(text(x0 + 2 * step_w, py + 42, "still here", t, "faint", 9, anchor="middle"))
    o.append(text(x0 + 8 * step_w, py + 30, "third miss in a row:", t, "accent", 9,
                  anchor="middle"))
    o.append(text(x0 + 8 * step_w, py + 42, "it has left", t, "accent", 9, anchor="middle"))
    o.append(text(48, 272, "The pattern of answers is an example; the rule (misses >= 3 → "
                  "offline) is net.h's.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch10_opener, "fig-10-1": ch10_fig1, "fig-10-2": ch10_fig2,
           "fig-10-3": ch10_fig3, "fig-10-4": ch10_fig4}
