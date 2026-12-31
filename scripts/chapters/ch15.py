"""Chapter 15's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401


def gamepad_glyph(cx, cy, t, s=1.0):
    """A small gamepad outline: body, d-pad, four face buttons."""
    o = [f'<rect x="{cx - 34 * s}" y="{cy - 16 * s}" width="{68 * s}" height="{32 * s}" '
         f'rx="{14 * s}" fill="{t["panel"]}" stroke="{t["mute"]}" stroke-width="1.3"/>']
    dx, dy = cx - 18 * s, cy
    o.append(f'<path d="M{dx - 7 * s} {dy} L{dx + 7 * s} {dy} M{dx} {dy - 7 * s} '
             f'L{dx} {dy + 7 * s}" stroke="{t["mute"]}" stroke-width="{3 * s}" '
             f'stroke-linecap="round"/>')
    for bx, by in ((18, -6), (26, 0), (18, 6), (10, 0)):
        o.append(f'<circle cx="{cx + bx * s}" cy="{cy + by * s}" r="{2.6 * s}" '
                 f'fill="{t["accent"]}"/>')
    return "".join(o)


# --- opener -----------------------------------------------------------------------------------

def ch15_picto(t):
    o = [f'<g transform="translate(612 92) rotate(-90 24 21)">{phone(0, 0, t, 42, 72)}</g>',
         arrow(682, 113, 722, 113, t),
         icon_own(702, 84, t["accent"], 1.0),
         mini_board(760, 113, t, 0.7),
         arrow(790, 113, 812, 113, t),
         icon_bt(800, 88, t["accent"], 1.0),
         gamepad_glyph(852, 113, t, 0.62)]
    # a few widgets on the landscape phone
    o.append(f'<circle cx="628" cy="113" r="6" fill="none" stroke="{t["accent"]}" '
             f'stroke-width="1.2"/>')
    o.append(f'<circle cx="662" cy="106" r="3" fill="{t["accent"]}"/>')
    o.append(f'<circle cx="668" cy="118" r="3" fill="{t["accent"]}"/>')
    return f'<g transform="translate(16 -52)">{"".join(o)}</g>'


def ch15_opener(t):
    return opener(15, "The Controller You Invent",
                  "Draw the controller on your phone. The PC sees a real one.",
                  ch15_picto, t)


# --- figure 15.1: the pipe --------------------------------------------------------------------

def ch15_fig1(t):
    w, h = 900, 380
    o = figure(w, h, t, "15.1",
               "The phone sends intents; the board keeps the state and hands the PC three "
               "ordinary HID reports.")
    # the phone, landscape, with widgets
    px, py = 40, 92
    o.append(box(px, py, 150, 86, t, stroke="mute", rx=10))
    o.append(f'<circle cx="{px + 34}" cy="{py + 50}" r="16" fill="none" stroke="{t["accent"]}" '
             f'stroke-width="1.3"/>')
    o.append(f'<circle cx="{px + 38}" cy="{py + 46}" r="5" fill="{t["accent"]}"/>')
    for bx, by, lab in ((112, 34, "A"), (130, 52, "B")):
        o.append(f'<circle cx="{px + bx}" cy="{py + by}" r="9" fill="{t["bg"]}" '
                 f'stroke="{t["accent"]}" stroke-width="1.2"/>')
        o.append(text(px + bx, py + by + 4, lab, t, "accent", 9, "700", anchor="middle"))
    o.append(text(px + 75, py + 16, "your layout", t, "faint", 9, anchor="middle"))
    o.append(text(px + 75, py + 108, "phone", t, "ink", 11, "700", anchor="middle"))
    o.append(text(px + 75, py + 122, "decides what each widget means", t, "faint", 9,
                  anchor="middle"))

    # WebSocket leg
    o.append(arrow(200, 135, 322, 135, t))
    o.append(icon_own(261, 92, t["accent"], 1.1))
    o.append(text(261, 116, "WebSocket :81/ws", t, "ink", 10, anchor="middle"))
    o.append(text(261, 154, "k 44 1;a 2 114", t, "accent", 10, anchor="middle"))
    o.append(text(261, 168, "WiFi · ~10 ms", t, "faint", 9, anchor="middle"))

    # the board, with its state
    bx, by = 332, 84
    o.append(box(bx, by, 244, 110, t, stroke="accent", rx=6))
    o.append(text(bx + 122, by + 20, "pad.h · HidState", t, "ink", 11, "700", anchor="middle"))
    rows = [("keyboard", "modifier · 6 held keys"),
            ("mouse", "3 buttons · dx dy scroll"),
            ("gamepad", "16 buttons · 4 axes · hat")]
    for i, (name, what) in enumerate(rows):
        y = by + 42 + i * 22
        o.append(text(bx + 14, y, name, t, "accent", 10, "700"))
        o.append(text(bx + 80, y, what, t, "mute", 10))
    o.append(text(bx + 122, by + 128, "the board · air.local", t, "ink", 11, "700",
                  anchor="middle"))

    # three reports out over Bluetooth
    for i, (rid, name) in enumerate(((1, "keyboard"), (2, "mouse"), (3, "gamepad"))):
        y = by + 38 + i * 22
        o.append(arrow(bx + 248, y - 4, 694, y - 4 + (i - 1) * 6, t))
    o.append(icon_bt(636, 66, t["accent"], 1.1))
    o.append(text(636, 96, "Bluetooth HID", t, "ink", 10, anchor="middle"))
    o.append(text(636, 108, "1·2·3 · ~10 ms", t, "faint", 9, anchor="middle"))

    o.append(f'<g transform="translate(704 104)">{laptop(0, 0, t)}</g>')
    o.append(text(748, 184, "PC", t, "ink", 11, "700", anchor="middle"))
    o.append(text(748, 198, "keyboard + mouse + gamepad", t, "faint", 9, anchor="middle"))
    o.append(text(748, 212, "no driver, nothing installed", t, "faint", 9, anchor="middle"))

    o.append(text(48, 290, "Example intents — k 44 1: hold Space (HID usage 44) · a 2 114: "
                  "right stick X to +114", t, "mute", 10))
    o.append(text(48, 308, "Two radios on one chip: fine for platformers, racing, emulators "
                  "and strategy — not built for competitive shooters.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


# --- figure 15.2: the little language ---------------------------------------------------------

def ch15_fig2(t):
    w, h = 900, 420
    o = figure(w, h, t, "15.2",
               "Nine one-letter intents, a few bytes each, ';'-separated — cheap enough to send "
               "many times a second.")
    ops = [("k", "<usage> <1|0>", "keyboard key down / up", "keyboard"),
           ("m", "<bit> <1|0>", "modifier: 1 ctrl · 2 shift · 4 alt · 8 gui", "keyboard"),
           ("b", "<0..15> <1|0>", "gamepad button down / up", "gamepad"),
           ("a", "<0..3> <-127..127>", "gamepad axis: 0 LX · 1 LY · 2 RX · 3 RY", "gamepad"),
           ("h", "<0..8>", "hat / d-pad: 0 up … 7, 8 centre", "gamepad"),
           ("p", "<dx> <dy>", "move the mouse", "mouse"),
           ("c", "<0..2> <1|0>", "mouse button: 0 left · 1 right · 2 middle", "mouse"),
           ("s", "<dv>", "scroll", "mouse"),
           ("x", "", "release everything", "all three")]
    x0, y0, rh = 48, 66, 26
    o.append(text(x0, y0, "OP", t, "faint", 9, spacing=2))
    o.append(text(x0 + 40, y0, "ARGUMENTS", t, "faint", 9, spacing=2))
    o.append(text(x0 + 220, y0, "MEANS", t, "faint", 9, spacing=2))
    o.append(text(x0 + 560, y0, "REPORT", t, "faint", 9, spacing=2))
    for i, (op, args, means, rep) in enumerate(ops):
        y = y0 + 22 + i * rh
        if i % 2 == 0:
            o.append(f'<rect x="{x0 - 8}" y="{y - 16}" width="{w - 2 * x0 + 16}" height="{rh}" '
                     f'fill="{t["panel"]}"/>')
        o.append(text(x0 + 4, y, op, t, "accent", 13, "700"))
        o.append(text(x0 + 40, y, args, t, "ink", 11))
        o.append(text(x0 + 220, y, means, t, "mute", 11))
        o.append(text(x0 + 560, y, rep, t, "faint", 10))
    yb = y0 + 22 + len(ops) * rh + 8
    o.append(text(x0, yb, "a 0 -200 is clamped to -127 · p deltas pile up and drain into "
                  "each report, ±127 at a time; any rest goes in the next.", t, "mute", 10))
    o.append(text(x0, yb + 16, "100,000 random lines on a laptop never crash the parser.",
                  t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


# --- figure 15.3: nothing sticks --------------------------------------------------------------

def ch15_fig3(t):
    w, h = 900, 330
    o = figure(w, h, t, "15.3",
               "A held key is only safe if its release arrives. The board lets go of everything "
               "at every edge.")
    # timeline of a held key
    x0, x1, y = 70, 830, 110
    o.append(text(48, 70, "WITHOUT A SAFETY NET", t, "mute", 11, "700", spacing=1))
    o.append(f'<path d="M{x0} {y} L{x1} {y}" stroke="{t["rule"]}" stroke-width="1.2"/>')
    o.append(f'<rect x="{x0 + 40}" y="{y - 9}" width="{x1 - x0 - 40}" height="18" rx="3" '
             f'fill="{t["accent"]}" opacity="0.25"/>')
    o.append(text(x0 + 40, y - 16, "k 26 1 — W down", t, "ink", 10))
    o.append(text(x0 + 300, y + 30, "the touch is lost — the 'up' never comes", t, "faint", 10))
    o.append(f'<path d="M{x0 + 300} {y - 12} L{x0 + 300} {y + 12}" stroke="{t["faint"]}" '
             f'stroke-dasharray="2 3"/>')
    o.append(text(x1, y - 16, "W still held on the PC", t, "accent", 10, "700", anchor="end"))

    # the four release points
    o.append(text(48, 182, "WHERE THE BOARD RELEASES EVERYTHING", t, "mute", 11, "700",
                  spacing=1))
    pts = [("PC connects", "Bluetooth link comes up"),
           ("page loads", "each WebSocket handshake"),
           ("page hidden", "the page sends x"),
           ("socket closes", "the page calls GET /release")]
    cw = 196
    for i, (head, sub) in enumerate(pts):
        bx = 48 + i * (cw + 8)
        o.append(box(bx, 196, cw, 54, t, stroke="accent"))
        o.append(text(bx + 12, 218, head, t, "ink", 11, "700"))
        o.append(text(bx + 12, 236, sub, t, "faint", 9))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch15_opener, "fig-15-1": ch15_fig1, "fig-15-2": ch15_fig2,
           "fig-15-3": ch15_fig3}
