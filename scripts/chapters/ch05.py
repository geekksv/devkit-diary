"""Chapter 5's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 5 · Dots and Boxes ---------------------------------------------------------------


def dots(x0, y0, n, g, t, r=2.4, key="ink"):
    """(n+1)×(n+1) dots with spacing g."""
    return "".join(f'<circle cx="{x0 + c * g}" cy="{y0 + rr * g}" r="{r}" fill="{t[key]}"/>'
                   for rr in range(n + 1) for c in range(n + 1))


def hline(x0, y0, g, r, c, t, key="accent", w=2.6, dash=False):
    d = ' stroke-dasharray="2 4"' if dash else ""
    return (f'<path d="M{x0 + c * g} {y0 + r * g} L{x0 + (c + 1) * g} {y0 + r * g}" '
            f'stroke="{t[key]}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def vline(x0, y0, g, r, c, t, key="accent", w=2.6, dash=False):
    d = ' stroke-dasharray="2 4"' if dash else ""
    return (f'<path d="M{x0 + c * g} {y0 + r * g} L{x0 + c * g} {y0 + (r + 1) * g}" '
            f'stroke="{t[key]}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def fillbox(x0, y0, g, r, c, t, key="accent", op=0.28, label=None):
    o = (f'<rect x="{x0 + c * g + 3}" y="{y0 + r * g + 3}" width="{g - 6}" height="{g - 6}" '
         f'rx="2" fill="{t[key]}" opacity="{op}"/>')
    if label:
        o += text(x0 + c * g + g / 2, y0 + r * g + g / 2 + 4, label, t, "ink", 11, "700",
                  anchor="middle")
    return o


def ch5_picto(t):
    x0, y0, g = 676, 50, 44
    o = []
    # a few lines drawn, two boxes won
    for r, c in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 2), (3, 1)):
        o.append(hline(x0, y0, g, r, c, t, "mute", 2.2))
    for r, c in ((0, 0), (0, 1), (0, 2), (2, 2), (2, 3), (1, 3)):
        o.append(vline(x0, y0, g, r, c, t, "mute", 2.2))
    o.append(fillbox(x0, y0, g, 0, 0, t, label="A"))
    o.append(fillbox(x0, y0, g, 0, 1, t, label="A"))
    o.append(hline(x0, y0, g, 1, 1, t, "accent", 3))
    o.append(dots(x0, y0, 3, g, t, 2.6))
    return "".join(o)


def ch5_opener(t):
    return opener(5, "Dots and Boxes",
                  "Close a box, go again. One rule, and the whole game follows.",
                  ch5_picto, t)


def ch5_fig1(t):
    """How the board numbers every line of a 4×4 board, and the four sides of one box."""
    w, h = 900, 440
    o = figure(w, h, t, "5.1",
               "One list of lines: horizontals row by row, then verticals. A box is four "
               "numbers in it.")
    n, g, x0, y0 = 4, 70, 70, 80
    hc = n * (n + 1)
    br, bc = 1, 2                                   # the highlighted box
    sides = {"h": {(br, bc), (br + 1, bc)}, "v": {(br, bc), (br, bc + 1)}}
    o.append(fillbox(x0, y0, g, br, bc, t, op=0.18))
    for r in range(n + 1):
        for c in range(n):
            hot = (r, c) in sides["h"]
            o.append(hline(x0, y0, g, r, c, t, "accent" if hot else "rule", 3 if hot else 1.6))
            o.append(text(x0 + c * g + g / 2, y0 + r * g - 5, str(r * n + c), t,
                          "accent" if hot else "faint", 10, "700" if hot else None,
                          anchor="middle"))
    for r in range(n):
        for c in range(n + 1):
            hot = (r, c) in sides["v"]
            o.append(vline(x0, y0, g, r, c, t, "accent" if hot else "rule", 3 if hot else 1.6))
            o.append(text(x0 + c * g + 5, y0 + r * g + g / 2 + 4, str(hc + r * (n + 1) + c), t,
                          "accent" if hot else "faint", 10, "700" if hot else None))
    o.append(dots(x0, y0, n, g, t))

    # the formulas, worked for the highlighted box
    fx = 440
    o.append(text(fx, 96, f"box (r, c) = ({br}, {bc}) on a {n}×{n} board", t, "ink", 12, "700"))
    rows = [("top", "h(r, c)", "r·n + c", br * n + bc),
            ("bottom", "h(r+1, c)", "(r+1)·n + c", (br + 1) * n + bc),
            ("left", "v(r, c)", "(n+1)·n + r·(n+1) + c", hc + br * (n + 1) + bc),
            ("right", "v(r, c+1)", "(n+1)·n + r·(n+1) + c+1", hc + br * (n + 1) + bc + 1)]
    for i, (side, fn, expr, val) in enumerate(rows):
        y = 128 + i * 26
        o.append(text(fx, y, side, t, "mute", 11))
        o.append(text(fx + 60, y, fn, t, "ink", 11))
        o.append(text(fx + 150, y, expr, t, "faint", 10))
        o.append(text(fx + 400, y, f"= {val}", t, "accent", 12, "700", anchor="end"))

    o.append(f'<path d="M{fx} 240 L{fx + 400} 240" stroke="{t["rule"]}"/>')
    o.append(text(fx, 264, "lines = 2·n·(n+1)", t, "ink", 11, "700"))
    for i, (s, lines) in enumerate(((4, 40), (6, 84), (9, 180))):
        o.append(text(fx + 20 + i * 130, 290, f"{s}×{s}", t, "mute", 11))
        o.append(text(fx + 66 + i * 130, 290, f"{lines}", t, "accent", 12, "700"))
    o.append(text(fx, 324, "per room: who drew each line (≤ 180 bytes)", t, "faint", 10))
    o.append(text(fx, 340, "and who owns each box (≤ 81) — 384 bytes a room,", t, "faint", 10))
    o.append(text(fx, 356, "six rooms under 2.5 KB.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch5_fig2(t):
    """A move: what the board checks, which boxes it looks at, and who goes next."""
    w, h = 900, 400
    o = figure(w, h, t, "5.2",
               "Only the one or two boxes a line borders are checked. Close one and you go "
               "again.")
    # flow down the left
    fx, fw = 48, 300
    steps = [("/move  e = 17", "a phone names a line, nothing else", "ink"),
             ("your turn? line free?", "otherwise refused", "ink"),
             ("draw it", "then look at the boxes it borders", "ink"),
             ("any box now four-sided", "and not already someone's? → yours", "ink")]
    y = 64
    for i, (a, b, key) in enumerate(steps):
        o.append(box(fx, y, fw, 42, t, stroke="accent" if i == 0 else "rule"))
        o.append(text(fx + 14, y + 18, a, t, key, 11, "700"))
        o.append(text(fx + 14, y + 33, b, t, "faint", 10))
        if i < len(steps) - 1:
            o.append(arrow(fx + fw / 2, y + 42, fx + fw / 2, y + 58, t, "mute"))
        y += 58
    # the fork
    yb = y + 4
    o.append(arrow(fx + 70, y - 16, fx + 70, yb, t))
    o.append(arrow(fx + fw - 70, y - 16, fx + fw - 70, yb, t, "mute"))
    o.append(box(fx, yb + 2, 140, 40, t, stroke="accent"))
    o.append(text(fx + 70, yb + 19, "closed ≥ 1", t, "accent", 11, "700", anchor="middle"))
    o.append(text(fx + 70, yb + 34, "your turn again", t, "ink", 10, anchor="middle"))
    o.append(box(fx + fw - 140, yb + 2, 140, 40, t))
    o.append(text(fx + fw - 70, yb + 19, "closed nothing", t, "mute", 11, "700",
                  anchor="middle"))
    o.append(text(fx + fw - 70, yb + 34, "next seat at the table", t, "ink", 10,
                  anchor="middle"))

    # right: three small cases
    g = 46
    cx = 410

    def case(x0, y0, title, sub, draw):
        o.append(text(x0, y0 - 18, title, t, "ink", 11, "700"))
        o.append(draw(x0, y0))
        o.append(text(x0, y0 + 2 * g + 26, sub, t, "faint", 10))

    def edge_case(x0, y0):
        s = []
        s.append(fillbox(x0, y0, g, 0, 0, t, op=0.14))
        s.append(hline(x0, y0, g, 0, 0, t, "accent", 3.2))
        s.append(dots(x0, y0, 2, g, t))
        return "".join(s)

    def inner_case(x0, y0):
        s = [fillbox(x0, y0, g, 0, 0, t, op=0.14), fillbox(x0, y0, g, 1, 0, t, op=0.14),
             hline(x0, y0, g, 1, 0, t, "accent", 3.2), dots(x0, y0, 2, g, t)]
        return "".join(s)

    def double_case(x0, y0):
        s = []
        for r, c in ((0, 0), (2, 0)):
            s.append(hline(x0, y0, g, r, c, t, "mute", 2.2))
        for r, c in ((0, 0), (0, 1), (1, 0), (1, 1)):
            s.append(vline(x0, y0, g, r, c, t, "mute", 2.2))
        s.append(fillbox(x0, y0, g, 0, 0, t, label="A"))
        s.append(fillbox(x0, y0, g, 1, 0, t, label="A"))
        s.append(hline(x0, y0, g, 1, 0, t, "accent", 3.2))
        s.append(dots(x0, y0, 2, g, t))
        return "".join(s)

    case(cx, 96, "edge line", "borders one box", edge_case)
    case(cx + 150, 96, "any other line", "borders two", inner_case)
    case(cx + 300, 96, "one line, two boxes", "both close: scores two", double_case)
    o.append(text(cx, 286, "The last line ends the game. Most boxes wins;", t, "mute", 10))
    o.append(text(cx, 302, "a tie for the most is a draw, not a shared win.", t, "mute", 10))
    o.append(text(cx, 326, "Thirty seconds a move (TURN_MS): run out and the", t, "mute", 10))
    o.append(text(cx, 342, "board draws a random free line for you.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch5_fig3(t):
    """A chain, taken whole versus the double-dealing move."""
    w, h = 900, 380
    o = figure(w, h, t, "5.3",
               "Handed a chain, take all of it but two — and leave your opponent the next "
               "chain to open.")
    g = 58
    L = 5

    def corridor(x0, y0, owned, given, last):
        s = []
        for c in range(L):
            s.append(hline(x0, y0, g, 0, c, t, "mute", 2.2))
            s.append(hline(x0, y0, g, 1, c, t, "mute", 2.2))
        s.append(vline(x0, y0, g, 0, 0, t, "mute", 2.2))
        for c in range(L):
            if c < owned:
                s.append(fillbox(x0, y0, g, 0, c, t, label="A"))
            elif c < owned + given:
                s.append(f'<rect x="{x0 + c * g + 3}" y="{y0 + 3}" width="{g - 6}" '
                         f'height="{g - 6}" rx="2" fill="none" stroke="{t["accent"]}" '
                         f'stroke-dasharray="3 3"/>')
        for c in range(1, owned + 1):
            s.append(vline(x0, y0, g, 0, c, t, "accent", 2.6))
        if last is not None:
            s.append(last(x0, y0))
        for c in range(L + 1):
            for r in (0, 1):
                s.append(f'<circle cx="{x0 + c * g}" cy="{y0 + r * g}" r="2.4" '
                         f'fill="{t["ink"]}"/>')
        return "".join(s)

    x0 = 230
    # the obvious play
    o.append(text(48, 92, "THE OBVIOUS PLAY", t, "mute", 11, "700", spacing=1.5))
    o.append(text(48, 110, "take the whole chain", t, "faint", 10))
    o.append(corridor(x0, 76, L, 0, None))
    o.append(text(x0 + L * g + 20, 102, "5 boxes now —", t, "ink", 11, "700"))
    o.append(text(x0 + L * g + 20, 118, "then you must open", t, "faint", 10))
    o.append(text(x0 + L * g + 20, 132, "the next chain", t, "faint", 10))

    # double-dealing
    def giveaway(x0, y0):
        # end the turn on the far end of the last two: it closes nothing, and leaves a
        # domino whose middle line closes both for the opponent
        return vline(x0, y0, g, 0, L, t, "accent", 3.4)

    y2 = 196
    o.append(text(48, y2 + 16, "THE STRONG PLAY", t, "accent", 11, "700", spacing=1.5))
    o.append(text(48, y2 + 34, "all but the last two", t, "faint", 10))
    o.append(corridor(x0, y2, L - 2, 2, giveaway))
    o.append(text(x0 + L * g - 4, y2 + g + 20, "↑ the double-dealing move", t, "accent", 10))
    o.append(text(x0 + L * g + 20, y2 + 26, "3 boxes, 2 given away —", t, "ink", 11, "700"))
    o.append(text(x0 + L * g + 20, y2 + 42, "and they must open", t, "faint", 10))
    o.append(text(x0 + L * g + 20, y2 + 56, "the next chain for you", t, "faint", 10))

    o.append(text(48, h - 58, "The board knows none of this. It enforces only \"close a box, "
                  "go again\" — the long chain rule follows from that.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch5_opener, "fig-5-1": ch5_fig1, "fig-5-2": ch5_fig2, "fig-5-3": ch5_fig3}
