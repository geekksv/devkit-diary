"""Chapter 11's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 11 · Tambola for a Full House ----------------------------------------------------

# Column ranges from tambola.h: column 1 holds 1–9, column 9 holds 80–90.
COLS = ["1–9", "10–19", "20–29", "30–39", "40–49", "50–59", "60–69", "70–79", "80–90"]
COL_SIZE = [9, 10, 10, 10, 10, 10, 10, 10, 11]

# An example strip's column counts (tickets × columns). Not from a real game, but it obeys the
# rules the board enforces, and the asserts below check that it does.
STRIP = [
    [2, 2, 2, 1, 2, 1, 1, 1, 3],
    [1, 2, 1, 2, 1, 2, 2, 2, 2],
    [2, 1, 2, 2, 2, 1, 1, 2, 2],
    [1, 2, 2, 1, 2, 2, 2, 1, 2],
    [2, 1, 1, 2, 1, 2, 2, 3, 1],
    [1, 2, 2, 2, 2, 2, 2, 1, 1],
]
assert all(sum(row) == 15 for row in STRIP)
assert [sum(r[c] for r in STRIP) for c in range(9)] == COL_SIZE
assert all(1 <= v <= 3 for row in STRIP for v in row)

# An example ticket, valid by the same rules: 5 a row, every column used, ascending downwards.
TICKET = [
    [4, 0, 23, 0, 41, 0, 62, 0, 85],
    [0, 12, 0, 37, 48, 56, 0, 71, 0],
    [9, 0, 28, 39, 0, 0, 67, 0, 90],
]
assert all(sum(1 for v in row if v) == 5 for row in TICKET)
assert all(any(TICKET[r][c] for r in range(3)) for c in range(9))


def ch11_picto(t):
    cx, cy = 830, 92
    o = [f'<circle cx="{cx}" cy="{cy}" r="40" fill="{t["panel"]}" stroke="{t["accent"]}" '
         f'stroke-width="2"/>',
         f'<circle cx="{cx}" cy="{cy}" r="27" fill="none" stroke="{t["rule"]}"/>',
         text(cx, cy + 11, "88", t, "accent", 30, "700", anchor="middle"),
         text(cx, cy + 58, "two fat ladies", t, "faint", 10, anchor="middle")]
    return "".join(o)


def ch11_opener(t):
    return opener(11, "Tambola for a Full House",
                  "The board deals the tickets, calls the numbers, and checks every claim.",
                  ch11_picto, t)


def ch11_fig1(t):
    """Making a strip: how many numbers each ticket takes from each column."""
    w, h = 900, 440
    o = figure(w, h, t, "11.1",
               "A strip of six: every ticket 15 numbers, every column 1 to 3, and 1–90 used "
               "exactly once. An example strip.")
    x0, y0, cw, chh = 170, 92, 66, 34
    for c, lab in enumerate(COLS):
        o.append(text(x0 + c * cw + cw / 2 - 2, y0 - 12, lab, t, "mute", 10, anchor="middle"))
    for k, row in enumerate(STRIP):
        y = y0 + k * (chh + 6)
        o.append(text(48, y + 22, f"ticket {k + 1}", t, "ink", 11, "700"))
        for c, v in enumerate(row):
            op = {1: 0.18, 2: 0.45, 3: 0.85}[v]
            o.append(f'<rect x="{x0 + c * cw}" y="{y}" width="{cw - 4}" height="{chh}" rx="3" '
                     f'fill="{t["accent"]}" fill-opacity="{op}" stroke="{t["rule"]}"/>')
            o.append(text(x0 + c * cw + cw / 2 - 2, y + 22, str(v), t, "ink", 12, "700",
                          anchor="middle"))
        o.append(text(x0 + 9 * cw + 8, y + 22, "= 15", t, "faint", 11))
    yt = y0 + 6 * (chh + 6) + 4
    o.append(f'<path d="M{x0} {yt} L{x0 + 9 * cw - 4} {yt}" stroke="{t["rule"]}"/>')
    for c, n in enumerate(COL_SIZE):
        o.append(text(x0 + c * cw + cw / 2 - 2, yt + 18, str(n), t, "accent", 12, "700",
                      anchor="middle"))
    o.append(text(48, yt + 18, "column holds", t, "mute", 10))
    o.append(text(x0 + 9 * cw + 8, yt + 18, "= 90", t, "faint", 11))
    o.append(text(48, yt + 44, "Pass 1: one from every column for every ticket (54), then the "
                  "other 36 to random tickets with room.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch11_fig2(t):
    """One ticket, and which of its numbers each prize needs."""
    w, h = 900, 420
    o = figure(w, h, t, "11.2",
               "3 rows × 9 columns, 5 numbers a row. Each prize is a set of numbers on the "
               "ticket. An example ticket.")
    x0, y0, cw, chh = 48, 80, 56, 40
    corners = {(0, 0), (0, 8), (2, 0), (2, 8)}
    for c, lab in enumerate(COLS):
        o.append(text(x0 + c * cw + cw / 2 - 2, y0 - 10, lab, t, "faint", 9, anchor="middle"))
    for r in range(3):
        for c in range(9):
            v = TICKET[r][c]
            x, y = x0 + c * cw, y0 + r * (chh + 4)
            hi = (r, c) in corners
            o.append(f'<rect x="{x}" y="{y}" width="{cw - 4}" height="{chh}" rx="3" '
                     f'fill="{t["panel"] if v else t["bg"]}" '
                     f'stroke="{t["accent"] if hi else t["rule"]}" '
                     f'stroke-width="{1.8 if hi else 1}"/>')
            if v:
                o.append(text(x + cw / 2 - 2, y + 26, str(v), t, "accent" if hi else "ink", 15,
                              "700", anchor="middle"))
    # top line bracket
    o.append(f'<path d="M{x0 + 9 * cw + 6} {y0 + 4} L{x0 + 9 * cw + 6} {y0 + chh - 4}" '
             f'stroke="{t["accent"]}" stroke-width="2"/>')
    o.append(text(x0 + 9 * cw + 14, y0 + 24, "top line: 5", t, "ink", 10))
    o.append(text(x0 + 9 * cw + 14, y0 + chh + 28, "middle line: 5", t, "mute", 10))
    o.append(text(x0 + 9 * cw + 14, y0 + 2 * chh + 32, "bottom line: 5", t, "mute", 10))

    rows = [
        ("Early Five", "any 5 numbers on the ticket", "10"),
        ("Top / Middle / Bottom", "all 5 in that row", "15 each"),
        ("Four corners", "first and last of the top and bottom rows — here 4, 85, 9, 90", "15"),
        ("Full House", "all 15 — always on", "40"),
        ("Second Full House", "all 15, only after the first is won — off by default", "25"),
    ]
    y = 254
    o.append(text(48, y - 8, "PRIZE", t, "mute", 10, "700", spacing=1))
    o.append(text(260, y - 8, "NEEDS", t, "mute", 10, "700", spacing=1))
    o.append(text(800, y - 8, "POINTS", t, "mute", 10, "700", spacing=1))
    for i, (p, need, pts) in enumerate(rows):
        yy = y + 10 + i * 18
        o.append(text(48, yy, p, t, "ink", 11, "700"))
        o.append(text(260, yy, need, t, "mute", 10))
        o.append(text(800, yy, pts, t, "accent", 10, "700"))
    o.append("</svg>")
    return "\n".join(o)


def ch11_fig3(t):
    """The claim window: won, shared, taken; and the Bogey."""
    w, h = 900, 400
    o = figure(w, h, t, "11.3",
               "A prize won on a number can be shared until the next number is called. "
               "After a win, that call waits at least 5 s.")
    y = 150
    x0, x1 = 60, 840
    o.append(f'<path d="M{x0} {y} L{x1} {y}" stroke="{t["rule"]}" stroke-width="2"/>')

    def ball(x, n, key="mute"):
        o.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{t["panel"]}" stroke="{t[key]}" '
                 f'stroke-width="1.6"/>')
        o.append(text(x, y + 5, str(n), t, "ink", 12, "700", anchor="middle"))

    # example numbers, not from a real game
    ball(110, 23)
    ball(300, 41, "accent")
    ball(700, 7)
    o.append(text(110, y + 40, "called", t, "faint", 10, anchor="middle"))
    o.append(text(300, y + 40, "the number that", t, "faint", 10, anchor="middle"))
    o.append(text(300, y + 54, "completes the line", t, "faint", 10, anchor="middle"))
    o.append(text(700, y + 40, "next call", t, "faint", 10, anchor="middle"))

    # grace window
    gx0, gx1 = 360, 640
    o.append(f'<rect x="{gx0}" y="{y - 8}" width="{gx1 - gx0}" height="16" rx="3" '
             f'fill="{t["accent"]}" fill-opacity="0.25" stroke="{t["accent"]}"/>')
    o.append(text((gx0 + gx1) / 2, y + 4, "GRACE_MS = 5000 — no new number", t, "ink", 10,
                  anchor="middle"))

    def claim(x, who, result, key, up=True):
        yy = y - 30 if up else y + 74
        o.append(f'<path d="M{x} {y - 10 if up else y + 10} L{x} {yy + (8 if up else -12)}" '
                 f'stroke="{t[key]}" stroke-width="1.2"/>')
        o.append(box(x - 62, yy - 30 if up else yy - 10, 124, 34, t,
                     stroke="accent" if key == "accent" else "rule"))
        by = yy - 30 if up else yy - 10
        o.append(text(x, by + 14, who, t, "mute", 10, anchor="middle"))
        o.append(text(x, by + 28, result, t, key, 11, "700", anchor="middle"))

    claim(380, "Asha claims top", "won", "accent")
    claim(560, "Ravi claims top", "shared", "accent")
    claim(780, "Meera claims top", "taken", "mute")

    o.append(text(48, 290, "Only numbers already called count, and the share is judged on the "
                  "same number: z.at == calls so far.", t, "mute", 10))
    o.append(text(48, 306, "Points are split between everyone who shares the prize.", t, "mute",
                  10))
    o.append(box(48, 320, 804, 28, t, stroke="rule", fill="bg"))
    o.append(text(60, 338, "STRICT", t, "accent", 10, "700", spacing=1))
    o.append(text(122, 338, "a claim without the prize is a Bogey: everyone sees it, and that "
                  "player is out of that prize for the round.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch11_opener, "fig-11-1": ch11_fig1, "fig-11-2": ch11_fig2,
           "fig-11-3": ch11_fig3}
