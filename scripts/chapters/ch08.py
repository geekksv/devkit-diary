"""Chapter 8's opener and figures. Drawn by scripts/figures.py — see that file."""

import math

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 8 · Four Phones, One Board -------------------------------------------------------

def ch8_picto(t):
    cx, cy = 760, 120
    o = []
    phones = ((640, 50), (842, 50), (640, 150), (842, 150))
    for px, py in phones:
        o.append(f'<path d="M{px + 11} {py + 19} L{cx} {cy}" stroke="{t["accent"]}" '
                 f'stroke-width="1" stroke-dasharray="2 4" opacity="0.8"/>')
    # a die in the middle: the board owns it
    o.append(f'<rect x="{cx - 26}" y="{cy - 26}" width="52" height="52" rx="9" '
             f'fill="{t["panel"]}" stroke="{t["accent"]}" stroke-width="1.6"/>')
    for dx, dy in ((-12, -12), (12, -12), (0, 0), (-12, 12), (12, 12)):
        o.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="3.6" fill="{t["accent"]}"/>')
    for px, py in phones:
        o.append(phone(px, py, t, 22, 38))
    return "".join(o)


def ch8_opener(t):
    return opener(8, "Four Phones, One Board",
                  "The board rolls the die and keeps the rules. A phone only asks.",
                  ch8_picto, t)


def ch8_fig1(t):
    """The authoritative referee: a phone sends intentions, the board decides."""
    w, h = 900, 450
    o = figure(w, h, t, "8.1",
               "A phone says only \"roll\" or \"move token 2\". The die and every rule live "
               "on the board.")
    xp, xb, xo = 150, 500, 790
    o.append(lifeline(xp, 56, h - 70, "Your phone", "seat, token", t))
    o.append(lifeline(xb, 56, h - 70, "Board", "ludo.h · the referee", t))
    o.append(lifeline(xo, 56, h - 70, "Other phones", "and watchers", t))

    y = 130
    o.append(step(40, y, 1, t))
    o.append(message(xp, xb, y, "POST /roll", t, note="no number in the request"))
    y += 56
    o.append(step(40, y, 2, t))
    o.append(box(xb - 130, y - 18, 260, 36, t, stroke="accent"))
    o.append(text(xb, y - 2, "die = 1 + esp_random() % 6", t, "ink", 11, anchor="middle"))
    o.append(text(xb, y + 12, "ludoLegal(): which tokens may move", t, "faint", 10,
                  anchor="middle"))
    y += 56
    o.append(step(40, y, 3, t))
    o.append(message(xb, xp, y, "GET /state: die 4, tokens 1 · 2 can move", t))
    o.append(message(xb, xo, y, "the same state", t))
    y += 56
    o.append(step(40, y, 4, t))
    o.append(message(xp, xb, y, "POST /move  k=2", t, note="checked against the legal list"))
    y += 56
    o.append(step(40, y, 5, t))
    o.append(message(xp, xb, y, "a forged \"move k=3\"", t, key="mute", dashed=True))
    o.append(f'<path d="M{xb - 16} {y - 9} L{xb + 2} {y + 9} M{xb - 16} {y + 9} '
             f'L{xb + 2} {y - 9}" stroke="{t["accent"]}" stroke-width="1.6"/>')
    o.append(text(xb + 14, y + 4, "refused — not a legal move", t, "accent", 10))
    o.append("</svg>")
    return "\n".join(o)


def star(cx, cy, r, t):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{t["accent"]}"/>'


def ch8_fig2(t):
    """One number per token: progress 0..57, and the ring it maps onto."""
    w, h = 900, 420
    o = figure(w, h, t, "8.2",
               "Each token is one number from 0 to 57. On the ring, square = "
               "(start + progress − 1) mod 52.")
    # the ring
    cx, cy, R = 190, 210, 128
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{t["rule"]}"/>')
    starts = {0: "seat 0", 13: "seat 1", 26: "seat 2", 39: "seat 3"}
    stars = (8, 21, 34, 47)
    for i in range(52):
        a = -math.pi / 2 + i * 2 * math.pi / 52
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        if i in starts:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{t["bg"]}" '
                     f'stroke="{t["accent"]}" stroke-width="1.8"/>')
            lx, ly = cx + (R + 26) * math.cos(a), cy + (R + 26) * math.sin(a)
            o.append(text(f"{lx:.1f}", f"{ly + 4:.1f}", f"{i}", t, "accent", 11, "700",
                          anchor="middle"))
        elif i in stars:
            o.append(star(x, y, 7, t))
            lx, ly = cx + (R - 20) * math.cos(a), cy + (R - 20) * math.sin(a)
            o.append(text(f"{lx:.1f}", f"{ly + 4:.1f}", f"{i}", t, "mute", 9,
                          anchor="middle"))
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{t["faint"]}"/>')
    o.append(text(cx, cy - 6, "52 squares", t, "ink", 12, "700", anchor="middle"))
    o.append(text(cx, cy + 10, "LUDO_START", t, "faint", 10, anchor="middle"))
    o.append(text(cx, cy + 24, "0 · 13 · 26 · 39", t, "accent", 10, anchor="middle"))

    # the progress strip — segments drawn to fit their labels, not to scale
    x0, y0 = 400, 110
    segs = [("0", "base", 64, "rule"), ("1 – 51", "the shared ring", 230, "accent"),
            ("52 – 56", "home column", 112, "mute"), ("57", "home", 54, "accent")]
    x = x0
    for rng, lab, sw, key in segs:
        o.append(f'<rect x="{x}" y="{y0}" width="{sw - 3}" height="28" rx="2" '
                 f'fill="{t["panel"]}" stroke="{t[key]}" stroke-width="1.2"/>')
        o.append(text(x + (sw - 3) / 2, y0 + 18, lab, t, "mute", 10, anchor="middle"))
        o.append(text(x + (sw - 3) / 2, y0 + 46, rng, t, "accent", 10, "700", anchor="middle"))
        x += sw
    o.append(text(x0, y0 - 14, "prog — the whole model, per token (not to scale)", t, "mute",
                  10, "700"))

    rows = [("0", "in its base — a 6 brings it out to progress 1"),
            ("1 .. 51", "on the ring; only here can tokens collide"),
            ("52 .. 56", "its own five-square home column — private"),
            ("57", "home — needs the exact number")]
    for i, (k, v) in enumerate(rows):
        yy = y0 + 92 + i * 22
        o.append(text(x0, yy, k, t, "accent", 11, "700"))
        o.append(text(x0 + 78, yy, v, t, "mute", 11))
    yy = y0 + 92 + 4 * 22 + 12
    o.append(f'<circle cx="{x0 + 6}" cy="{yy - 4}" r="6" fill="{t["bg"]}" '
             f'stroke="{t["accent"]}" stroke-width="1.8"/>')
    o.append(text(x0 + 20, yy, "start squares", t, "faint", 10))
    o.append(star(x0 + 140, yy - 4, 6, t))
    o.append(text(x0 + 152, yy, "stars — safe, as are starts", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch8_fig3(t):
    """The turn clock, and what the board does when it runs out."""
    w, h = 900, 380
    o = figure(w, h, t, "8.3",
               "Twenty-five seconds a turn, kept by the board. Run it out and the board plays "
               "for you.")
    x0, y0, bw = 60, 84, 780

    def X(s):
        return x0 + (25 - s) / 25 * bw

    o.append(text(x0, y0 - 10, "TURN_MS = 25000 — a fresh 25 s when the turn starts, and again "
                  "after rolling", t, "mute", 10))
    zones = [(25, 10, "white", "rule"), (10, 5, "amber under 10 s", "accent"),
             (5, 0, "red under 5 s", "accent")]
    for a, b, lab, key in zones:
        o.append(f'<rect x="{X(a):.1f}" y="{y0}" width="{X(b) - X(a) - 2:.1f}" height="24" '
                 f'rx="3" fill="{t["panel"]}" stroke="{t[key]}" stroke-width="1.3"/>')
        o.append(text(f"{(X(a) + X(b)) / 2:.1f}", y0 + 16, lab, t,
                      "accent" if key == "accent" else "mute", 10, anchor="middle"))
    for s in (25, 20, 15, 10, 5, 0):
        o.append(f'<path d="M{X(s):.1f} {y0 + 28} L{X(s):.1f} {y0 + 34}" '
                 f'stroke="{t["faint"]}"/>')
        o.append(text(f"{X(s):.1f}", y0 + 46, f"{s} s", t, "faint", 9, anchor="middle"))

    # what happens at zero
    o.append(arrow(X(0) - 2, y0 + 56, X(0) - 2, y0 + 84, t))
    bx = 330
    o.append(box(bx, y0 + 90, 510, 112, t, stroke="accent"))
    o.append(text(bx + 16, y0 + 112, "at zero, the board takes the turn", t, "ink", 11, "700"))
    o.append(text(bx + 16, y0 + 132, "it rolls, if you had not — then picks a sensible move:", t,
                  "mute", 10))
    for i, s in enumerate(("1  finish a token", "2  else make a capture",
                           "3  else move the furthest-along token")):
        o.append(text(bx + 28, y0 + 152 + i * 16, s, t, "accent" if i == 0 else "ink", 10))

    # the one-choice auto-play
    o.append(text(x0, y0 + 112, "ONE REAL CHOICE?", t, "mute", 11, "700", spacing=1.5))
    o.append(text(x0, y0 + 132, "tokens on one square are the", t, "mute", 10))
    o.append(text(x0, y0 + 146, "same move — when only one", t, "mute", 10))
    o.append(text(x0, y0 + 160, "move remains, the board plays", t, "mute", 10))
    o.append(text(x0, y0 + 174, "it about a second after the roll.", t, "mute", 10))
    o.append(text(x0, y0 + 196, "about a third of all rolls", t, "accent", 10, "700"))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch8_opener, "fig-8-1": ch8_fig1, "fig-8-2": ch8_fig2, "fig-8-3": ch8_fig3}
