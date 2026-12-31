"""Chapter 12's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401


def bubble(x, y, w, label, t, key="accent"):
    """A small speech bubble with a tail, holding a short label."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="20" rx="6" fill="{t["panel"]}" '
            f'stroke="{t[key]}" stroke-width="1.1"/>'
            f'<path d="M{x + 10} {y + 20} L{x + 8} {y + 27} L{x + 17} {y + 20}" '
            f'fill="{t["panel"]}" stroke="{t[key]}" stroke-width="1.1" stroke-linejoin="round"/>'
            f'<path d="M{x + 10.5} {y + 19.5} L{x + 16.5} {y + 19.5}" stroke="{t["panel"]}" '
            f'stroke-width="1.6"/>'
            + text(x + w / 2, y + 14, label, t, key, 10, "700", anchor="middle"))


# --- the opener -------------------------------------------------------------------------------

def ch12_picto(t):
    cx, cy = 792, 132
    spots = ((712, 84, "hi"), (716, 160, "en"), (856, 80, "ta"), (852, 160, "fr"))
    o = []
    for px, py, _ in spots:
        o.append(f'<path d="M{px + 11} {py + 19} L{cx} {cy}" stroke="{t["accent"]}" '
                 f'stroke-width="1" stroke-dasharray="2 4" opacity="0.8"/>')
    o.append(f'<rect x="{cx - 31}" y="{cy - 15}" width="62" height="30" fill="{t["bg"]}"/>')
    o.append(mini_board(cx, cy, t, 0.8))
    o.append(icon_home(cx, cy - 40, t["accent"], 1.3))
    for px, py, lang in spots:
        o.append(phone(px, py, t, 22, 38))
        o.append(bubble(px - 4, py - 30, 30, lang, t))
    return "".join(o)


def ch12_opener(t):
    return opener(12, "Nothing Lost in Translation",
                  "Every phone speaks its own language. The board keeps the room.",
                  ch12_picto, t)


# --- 12.1 · who does the work -----------------------------------------------------------------

def ch12_fig1(t):
    """A message's life: spoken on one phone, translated once per language by a phone, shared."""
    w, h = 900, 470
    o = figure(w, h, t, "12.1",
               "Phones listen, translate and speak. The board keeps the room — and the first "
               "translation per language.")
    xa, xb, xn, xc = 120, 340, 590, 800
    o.append(lifeline(xa, 56, h - 70, "Asha · hi", "speaks Hindi", t))
    o.append(lifeline(xb, 56, h - 70, "Board", "talk.h · the room", t))
    o.append(lifeline(xn, 56, h - 70, "Ben · en", "first to read English", t))
    o.append(lifeline(xc, 56, h - 70, "Cara · en", "also reads English", t))

    y = 134
    o.append(step(36, y, 1, t))
    o.append(message(xa, xb, y, "/say  x, l=hi, k=0", t, note="the phone's own speech recognition"))
    y += 56
    o.append(step(36, y, 2, t))
    o.append(message(xn, xb, y, "/state  v, tl=en", t, note="new message, no English yet"))
    y += 56
    o.append(step(36, y, 3, t))
    o.append(box(xn - 112, y - 18, 224, 36, t, stroke="accent"))
    o.append(text(xn, y - 3, "translates it, on the phone", t, "ink", 10, "700", anchor="middle"))
    o.append(text(xn, y + 11, "Google, then MyMemory as fallback", t, "faint", 9, anchor="middle"))
    y += 56
    o.append(step(36, y, 4, t))
    o.append(message(xn, xb, y, "/tr  id, tl=en, x", t, note="the first per language is kept"))
    y += 56
    o.append(step(36, y, 5, t))
    o.append(message(xc, xb, y, "/state  v, tl=en", t, key="mute"))
    y += 30
    o.append(message(xb, xc, y, "the message, with Ben's English", t))
    o.append(text(xc, y + 26, "no second translation", t, "accent", 10, anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


# --- 12.2 · its own certificate, and two doors ------------------------------------------------

def ch12_fig2(t):
    """The board's self-made certificate, and the https and http doors into one route()."""
    w, h = 900, 380
    o = figure(w, h, t, "12.2",
               "The mic needs https, so the board makes its own certificate. Screens that only "
               "read use the http door.")
    # the certificate card
    cx, cy = 40, 66
    o.append(box(cx, cy, 236, 214, t, stroke="accent", rx=6))
    o.append(text(cx + 16, cy + 24, "MADE ON FIRST BOOT · cert.h", t, "mute", 10, "700",
                  spacing=1))
    rows = [("key", "ECDSA P-256, kept in flash"),
            ("", "different on every board"),
            ("names", "talk.local + the board's IP"),
            ("use", "serverAuth"),
            ("valid", "under 825 days"),
            ("", "(iPhones refuse longer)")]
    for i, (k, v) in enumerate(rows):
        yy = cy + 52 + i * 22
        if k:
            o.append(text(cx + 16, yy, k, t, "faint", 10))
        o.append(text(cx + 70, yy, v, t, "ink" if k else "faint", 10))
    o.append(text(cx + 16, cy + 196, "new IP → new certificate", t, "accent", 10))

    # the two doors
    px, tvx = 330, 330
    o.append(phone(px, 78, t, 30, 52))
    o.append(text(px + 15, 146, "phones that speak", t, "ink", 10, "700", anchor="middle"))
    o.append(f'<g transform="translate({tvx - 22} 196) scale(0.85)">{laptop(0, 0, t)}</g>')
    o.append(text(px + 15, 262, "screens that only read", t, "ink", 10, "700", anchor="middle"))

    dx = 430
    o.append(box(dx, 84, 196, 42, t, stroke="accent"))
    o.append(text(dx + 98, 102, "https://talk.local :443", t, "ink", 11, "700", anchor="middle"))
    o.append(text(dx + 98, 117, "esp_https_server · mic allowed", t, "faint", 9, anchor="middle"))
    o.append(box(dx, 200, 196, 42, t))
    o.append(text(dx + 98, 218, "http://talk.local :80", t, "ink", 11, "700", anchor="middle"))
    o.append(text(dx + 98, 233, "WebServer · no warning", t, "faint", 9, anchor="middle"))
    o.append(arrow(px + 36, 104, dx - 6, 104, t))
    o.append(arrow(px + 56, 220, dx - 6, 220, t, "mute"))

    rx = 700
    o.append(box(rx, 136, 160, 56, t, stroke="accent"))
    o.append(text(rx + 80, 158, "route()", t, "ink", 12, "700", anchor="middle"))
    o.append(text(rx + 80, 176, "one lock, one reply", t, "faint", 9, anchor="middle"))
    o.append(arrow(dx + 196, 105, rx - 4, 152, t))
    o.append(arrow(dx + 196, 221, rx - 4, 178, t, "mute"))
    o.append(text(rx + 80, 214, "serve.h", t, "faint", 9, anchor="middle"))

    o.append(text(330, 306, "The phone warns once (\"not private\"): nobody vouches for the "
                  "certificate.", t, "mute", 10))
    o.append(text(330, 322, "After that, the page is a secure page and the microphone works.",
                  t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


# --- 12.3 · why the board does not translate -------------------------------------------------

def ch12_fig3(t):
    """Free memory in step 1, measured on the board: the cost of translating there."""
    w, h = 900, 340
    o = figure(w, h, t, "12.3",
               "Measured in step 1. A secure fetch to Google cost the board ~55 KB, so the phones "
               "translate instead.")
    x0, bw, scale = 300, 520, 520 / 160      # 0–160 KB across the bar area
    bars = [("one phone connected", 139, "ink", ""),
            ("two phones connected", 102, "ink", "−37 KB: one more https phone"),
            ("two phones + the board translating", 48, "accent", "−55 KB: one TLS fetch out")]
    for i, (label, kb, key, note) in enumerate(bars):
        y = 82 + i * 62
        o.append(text(48, y + 17, label, t, "ink", 11, "700" if key == "accent" else None))
        o.append(f'<rect x="{x0}" y="{y}" width="{bw}" height="26" rx="3" fill="{t["panel"]}" '
                 f'stroke="{t["rule"]}"/>')
        o.append(f'<rect x="{x0}" y="{y}" width="{kb * scale:.0f}" height="26" rx="3" '
                 f'fill="{t[key]}" opacity="{0.85 if key == "accent" else 0.55}"/>')
        o.append(text(x0 + kb * scale + 8, y + 17, f"{kb} KB free", t, key, 11, "700"))
        if note:
            o.append(text(x0, y + 42, note, t, "faint", 10))
    for kb in (0, 40, 80, 120, 160):
        xx = x0 + kb * scale
        o.append(f'<path d="M{xx} 266 L{xx} 272" stroke="{t["faint"]}"/>')
        o.append(text(xx, 286, f"{kb} KB", t, "faint", 9, anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


# --- 12.4 · one connection per phone ----------------------------------------------------------

def ch12_fig4(t):
    """The first version's parallel requests against the queue every request now waits in."""
    w, h = 900, 380
    o = figure(w, h, t, "12.4",
               "Each secure connection holds tens of KB. One phone in parallel shut the room; "
               "now each phone waits its turn.")
    reqs = ["/state", "/say", "/tr", "/live", "favicon"]

    # before
    o.append(text(48, 72, "FIRST VERSION — in parallel", t, "mute", 11, "700"))
    o.append(phone(56, 112, t))
    for i, r in enumerate(reqs):
        y = 92 + i * 26
        o.append(arrow(90, 135, 236, y + 9, t, "mute"))
        o.append(box(244, y, 92, 18, t))
        o.append(text(290, y + 13, r, t, "ink", 10, anchor="middle"))
    o.append(box(48, 232, 300, 46, t, stroke="accent"))
    o.append(text(60, 250, "mbedtls_ssl_setup returned -0x7F00", t, "accent", 10, "700"))
    o.append(text(60, 266, "out of memory: the next phone can't connect", t, "faint", 10))

    o.append(f'<path d="M420 66 L420 {h - 56}" stroke="{t["rule"]}"/>')

    # now
    x0 = 452
    o.append(text(x0, 72, "NOW — one queue on the phone", t, "mute", 11, "700"))
    o.append(phone(x0 + 8, 112, t))
    for i, r in enumerate(reqs[:4]):
        bx = x0 + 52 + i * 84
        o.append(box(bx, 124, 76, 22, t, stroke="accent" if i == 0 else "rule"))
        o.append(text(bx + 38, 139, r, t, "accent" if i == 0 else "mute", 10, anchor="middle"))
    o.append(arrow(x0 + 42, 135, x0 + 50, 135, t))
    o.append(text(x0 + 52, 168, "one request open at a time · favicon gone", t, "faint", 10))

    rows = [("talking or listening", "every 0.8 s"),
            ("room quiet", "every 2 s"),
            ("screen off", "every 15 s"),
            ("nothing new", '{"ok":true,"same":true,"v":42}')]
    o.append(text(x0, 204, "POLLING FOLLOWS THE ROOM", t, "mute", 10, "700", spacing=1))
    for i, (k, v) in enumerate(rows):
        yy = 226 + i * 18
        o.append(text(x0, yy, k, t, "faint", 10))
        o.append(text(x0 + 160, yy, v, t, "accent" if i == 3 else "ink", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch12_opener, "fig-12-1": ch12_fig1, "fig-12-2": ch12_fig2,
           "fig-12-3": ch12_fig3, "fig-12-4": ch12_fig4}
