"""Chapter 17's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 17 · Draw It, They Guess ---------------------------------------------------------
#
# Every constant here is read from src/draw/game.h and draw_page.h:
#   MAX_OPS 1400, INK_CHUNK 260, PICK_MS 15000, ROUND_MS 75000, REVEAL_MS 4500,
#   points = max(30, 100 - 18 * already_correct), drawer +25 per correct guess,
#   ink op t: 0 move, 1 line, 2 colour (a=rgb565, b=width), 3 pen-up, 4 clear; x,y on 0..1000,
#   the drawer flushes every 95 ms (at most 220 ops a batch), every phone polls every 130 ms.


def squiggle(x, y, w, h, t, key="accent", width=2.2):
    """A hand-drawn-looking stroke inside a box: a little house outline."""
    pts = [(0.18, 0.86), (0.18, 0.46), (0.5, 0.16), (0.82, 0.46), (0.82, 0.86), (0.18, 0.86)]
    d = " ".join(("M" if i == 0 else "L") + f"{x + px * w:.1f} {y + py * h:.1f}"
                 for i, (px, py) in enumerate(pts))
    return (f'<path d="{d}" fill="none" stroke="{t[key]}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round"/>')


def ch17_picto(t):
    o = []
    # the drawer's phone, drawing
    o.append(phone(628, 70, t, 40, 70))
    o.append(squiggle(632, 80, 32, 44, t, width=1.6))
    # ink flowing through the board to the guessers
    o.append(arrow(674, 106, 714, 106, t))
    o.append(mini_board(752, 106, t, 0.7))
    for py in (62, 106, 150):
        o.append(f'<path d="M780 106 L812 {py + 16}" stroke="{t["accent"]}" stroke-width="1" '
                 f'stroke-dasharray="2 4" opacity="0.8"/>')
        o.append(phone(816, py, t, 20, 34))
        o.append(squiggle(818, py + 4, 16, 22, t, width=1))
    return "".join(o)


def ch17_opener(t):
    return opener(17, "Draw It, They Guess",
                  "One phone draws; every other phone watches the ink arrive.",
                  ch17_picto, t)


def ch17_fig1(t):
    """A pen stroke becomes a handful of ink ops."""
    w, h = 900, 370
    o = figure(w, h, t, "17.1",
               "A stroke is sent as ink ops, three small numbers each, on a 0–1000 grid. "
               "An example stroke.")
    # the canvas, 0..1000
    cx, cy, cs = 48, 70, 200
    o.append(box(cx, cy, cs, cs, t, fill="panel"))
    for i in range(1, 4):
        g = cs * i / 4
        o.append(f'<path d="M{cx + g} {cy} L{cx + g} {cy + cs} M{cx} {cy + g} L{cx + cs} {cy + g}" '
                 f'stroke="{t["rule"]}" stroke-width="0.8"/>')
    o.append(squiggle(cx, cy, cs, cs, t))
    o.append(text(cx, cy + cs + 18, "0", t, "faint", 9))
    o.append(text(cx + cs, cy + cs + 18, "1000", t, "faint", 9, anchor="end"))
    o.append(text(cx + cs / 2, cy + cs + 34, "the drawer's canvas, quantised", t, "mute", 10,
                  anchor="middle"))
    # points labelled
    for (px, py), lab in (((0.18, 0.86), "A"), ((0.18, 0.46), "B"), ((0.5, 0.16), "C")):
        o.append(f'<circle cx="{cx + px * cs}" cy="{cy + py * cs}" r="3" fill="{t["ink"]}"/>')
        o.append(text(cx + px * cs - 12, cy + py * cs + 4, lab, t, "ink", 10, "700",
                      anchor="middle"))

    # the ops, as cells
    ops = [("2", "rgb565", "width", "colour"), ("0", "180", "860", "move · A"),
           ("1", "180", "460", "line · B"), ("1", "500", "160", "line · C"),
           ("1", "…", "…", "line …"), ("3", "0", "0", "pen up")]
    ox, oy = 300, 70
    o.append(text(ox, oy - 6, "t", t, "faint", 10, anchor="middle"))
    o.append(text(ox + 70, oy - 6, "a", t, "faint", 10, anchor="middle"))
    o.append(text(ox + 140, oy - 6, "b", t, "faint", 10, anchor="middle"))
    for i, (tt, a, b, lab) in enumerate(ops):
        y = oy + i * 34
        for j, v in enumerate((tt, a, b)):
            o.append(box(ox - 30 + j * 70, y, 60, 26, t, stroke="accent" if j == 0 else "rule"))
            o.append(text(ox + j * 70, y + 17, v, t, "accent" if j == 0 else "ink", 11,
                          "700" if j == 0 else None, anchor="middle"))
        o.append(text(ox + 190, y + 17, lab, t, "mute", 10))

    # the key
    kx = 620
    o.append(text(kx, 80, "t — what the op is", t, "ink", 11, "700"))
    for i, s in enumerate(("0  move to (a, b)", "1  line to (a, b)",
                           "2  colour: a = rgb565, b = width", "3  pen up", "4  clear")):
        o.append(text(kx, 102 + i * 18, s, t, "mute", 10))
    o.append(text(kx, 212, "sent as  t,a,b;t,a,b;…", t, "ink", 10))
    o.append(text(kx, 228, "GET /draw, every 95 ms,", t, "faint", 10))
    o.append(text(kx, 242, "at most 220 ops a batch", t, "faint", 10))
    o.append(text(kx, 266, "kept on the board:", t, "ink", 10))
    o.append(text(kx, 282, "up to 1400 ops (MAX_OPS)", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch17_fig2(t):
    """The relay: the board's op log, and each guesser catching up from where it is."""
    w, h = 900, 380
    o = figure(w, h, t, "17.2",
               "Each phone asks only for the ops after the ones it has drawn. "
               "A clear drops the total, and phones start again from zero.")
    # the log bar
    lx, ly, lw = 120, 92, 660
    MAX = 1400

    def X(n):
        return lx + n / MAX * lw

    o.append(text(lx, ly - 14, "the board's ink log — ops[0 … 1400)", t, "mute", 10))
    o.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="22" rx="3" fill="{t["panel"]}" '
             f'stroke="{t["rule"]}"/>')
    total = 640
    o.append(f'<rect x="{lx}" y="{ly}" width="{X(total) - lx}" height="22" rx="3" '
             f'fill="{t["accent"]}" opacity="0.8"/>')
    o.append(text(X(total), ly + 40, "total = 640", t, "accent", 10, "700", anchor="middle"))
    o.append(text(lx, ly + 40, "0", t, "faint", 9, anchor="middle"))
    o.append(text(lx + lw, ly + 40, "1400", t, "faint", 9, anchor="middle"))
    o.append(text(lx + lw, ly + 54, "full: new ops dropped", t, "faint", 9, anchor="end"))

    # the drawer appends
    o.append(text(48, ly + 16, "drawer", t, "ink", 10, "700"))
    o.append(arrow(X(total) + 6, ly - 26, X(total) + 6, ly - 4, t))
    o.append(text(X(total) + 12, ly - 22, "GET /draw appends", t, "ink", 10))

    # guessers
    rows = [("Ravi", 640, "has all 640", "nothing to fetch"),
            ("Meera", 380, "has 380", "GET /ink?since=380 → ops 380 … 639"),
            ("Sam", 0, "just joined", "since=0 → 260, then since=260 → 260, then 120")]
    for i, (name, have, has, ask) in enumerate(rows):
        y = 176 + i * 44
        o.append(phone(48, y - 14, t, 18, 30))
        o.append(text(76, y + 4, name, t, "ink", 10, "700"))
        o.append(f'<path d="M{lx} {y} L{X(have)} {y}" stroke="{t["mute"]}" stroke-width="3" '
                 f'stroke-linecap="round"/>' if have else "")
        if have < total:
            o.append(f'<path d="M{X(have)} {y} L{X(total)} {y}" stroke="{t["accent"]}" '
                     f'stroke-width="3" stroke-dasharray="4 4"/>')
        o.append(text(X(total) + 14, y - 3, has, t, "mute", 10))
        o.append(text(X(total) + 14, y + 11, ask, t, "faint", 9))
    o.append(text(48, 312, "Every phone polls /state every 130 ms and reads the total from it; "
                  "/ink sends at most 260 ops (INK_CHUNK) a reply.", t, "mute", 10))
    o.append(text(48, 328, "Names and counts are an example. The drawer paints locally and "
                  "never replays its own ink.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch17_fig3(t):
    """What each phone is told, the round's clock, and the falling points."""
    w, h = 900, 400
    o = figure(w, h, t, "17.3",
               "The word reaches only the drawer. Guessers get blanks; points fall with "
               "every person who already has it.")
    # what each phone sees
    o.append(text(48, 74, "WHAT /state TELLS EACH PHONE", t, "mute", 11, "700"))
    o.append(phone(48, 88, t, 30, 52))
    o.append(text(90, 108, "the drawer", t, "ink", 11, "700"))
    o.append(box(90, 116, 150, 26, t, stroke="accent"))
    o.append(text(100, 133, "word: \"rocket\"", t, "accent", 11))
    o.append(phone(48, 164, t, 30, 52))
    o.append(text(90, 184, "every guesser", t, "ink", 11, "700"))
    o.append(box(90, 192, 150, 26, t))
    o.append(text(100, 209, "word: \"______\", 6", t, "ink", 11))
    o.append(text(48, 244, "the word itself is never", t, "faint", 10))
    o.append(text(48, 258, "sent to a guesser's phone", t, "faint", 10))

    # the round clock
    px = 300
    o.append(text(px, 74, "ONE ROUND", t, "mute", 11, "700"))
    phases = [("pick", 15, "15 s"), ("draw", 75, "75 s"), ("reveal", 4.5, "4.5 s")]
    scale = 360 / 94.5
    x = px
    for name, sec, lab in phases:
        wpx = sec * scale
        o.append(f'<rect x="{x}" y="90" width="{wpx - 3}" height="26" rx="3" '
                 f'fill="{t["accent"] if name == "draw" else t["panel"]}" '
                 f'opacity="{0.85 if name == "draw" else 1}" stroke="{t["rule"]}"/>')
        if wpx > 40:
            o.append(text(x + wpx / 2, 107, name, t, "bg" if name == "draw" else "mute", 10,
                          anchor="middle"))
        o.append(text(x + wpx / 2 if wpx > 40 else x + wpx + 2, 132, lab, t, "faint", 9,
                      anchor="middle" if wpx > 40 else None))
        x += wpx
    o.append(text(px, 152, "the drawer picks 1 of 3 words; the round ends when the time is up",
                  t, "mute", 10))
    o.append(text(px, 166, "or everyone else has guessed. Then the next player draws.",
                  t, "mute", 10))

    # the points
    o.append(text(px, 200, "POINTS FOR A RIGHT GUESS", t, "mute", 11, "700"))
    o.append(text(px, 216, "max(30, 100 − 18 × already guessed)   ·   the drawer +25 each",
                  t, "ink", 10))
    pts = [max(30, 100 - 18 * k) for k in range(6)]
    for k, p in enumerate(pts):
        bx = px + k * 62
        bh = p * 0.9
        o.append(f'<rect x="{bx}" y="{340 - bh}" width="44" height="{bh}" rx="3" '
                 f'fill="{t["accent"]}" opacity="{0.9 - k * 0.1:.2f}"/>')
        o.append(text(bx + 22, 334 - bh, str(p), t, "ink", 10, "700", anchor="middle"))
        o.append(text(bx + 22, 354, ["1st", "2nd", "3rd", "4th", "5th", "6th"][k], t, "faint", 9,
                      anchor="middle"))
    o.append(text(px + 6 * 62 + 4, 330, "30 is", t, "faint", 9))
    o.append(text(px + 6 * 62 + 4, 342, "the floor", t, "faint", 9))
    o.append(text(48, 300, "\"rocket\" is one of the", t, "faint", 10))
    o.append(text(48, 314, "75 words in game.h", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch17_opener, "fig-17-1": ch17_fig1, "fig-17-2": ch17_fig2,
           "fig-17-3": ch17_fig3}
