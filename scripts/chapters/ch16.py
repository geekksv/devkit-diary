"""Chapter 16's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# Every constant below is game.h's / tapwar.ino's own.
WIN, PULL, TAP_MIN_MS = 1000, 20, 35
COUNTDOWN_MS, ROUND_MS, GOLDEN_MS = 3000, 30000, 2500
FLUSH_MS, POLL_MS, POLL_TV_MS = 120, 120, 250

# --- chapter 16 · Mash to Win -----------------------------------------------------------------


def rope(x1, x2, y, t, knot=None, width=2.2):
    """A rope drawn as a slightly twisted double line, with an optional knot (the marker)."""
    o = [f'<path d="M{x1} {y} L{x2} {y}" stroke="{t["mute"]}" stroke-width="{width}" '
         f'stroke-linecap="round"/>']
    seg = " ".join(f"M{x} {y - 2} L{x + 4} {y + 2}" for x in range(int(x1) + 4, int(x2) - 4, 8))
    o.append(f'<path d="{seg}" stroke="{t["bg"]}" stroke-width="1" opacity="0.7"/>')
    if knot is not None:
        o.append(f'<rect x="{knot - 4}" y="{y - 11}" width="8" height="22" rx="2" '
                 f'fill="{t["accent"]}"/>')
    return "".join(o)


def ch16_picto(t):
    o = [phone(618, 92, t, 24, 42), phone(852, 92, t, 24, 42)]
    o.append(rope(646, 848, 113, t, knot=726))
    for x in (690, 804):
        o.append(f'<path d="M{x} 92 L{x} 134" stroke="{t["faint"]}" stroke-dasharray="2 3"/>')
    for i, (dx, dy) in enumerate(((-12, -16), (10, -20), (-4, 18), (14, 14))):
        o.append(f'<circle cx="{606 + dx}" cy="{113 + dy}" r="1.8" fill="{t["accent"]}" '
                 f'opacity="{0.9 - i * 0.15}"/>')
    o.append(icon_own(737, 70, t["accent"], 1.1))
    return "".join(o)


def ch16_opener(t):
    return opener(16, "Mash to Win",
                  "Two teams, one rope, every thumb in the room. The board keeps score.",
                  ch16_picto, t)


def ch16_fig1(t):
    """Taps per player: why one against three is still a fair fight."""
    w, h = 900, 380
    o = figure(w, h, t, "16.1",
               "A tap pulls 20 units divided by your team's size, so one player and three "
               "tapping at the same rate pull alike.")
    # the rope as a number line
    x0, x1, y = 110, 790, 96
    X = lambda v: x0 + (v + WIN) / (2 * WIN) * (x1 - x0)  # noqa: E731
    o.append(rope(x0, x1, y, t))
    for v, lab in ((-WIN, "−1000"), (0, "0"), (WIN, "+1000")):
        o.append(f'<path d="M{X(v)} {y - 16} L{X(v)} {y + 16}" stroke="{t["accent"] if v else t["faint"]}" '
                 f'stroke-width="{2 if v else 1}"/>')
        o.append(text(X(v), y + 32, lab, t, "mute", 10, anchor="middle"))
    o.append(text(X(-WIN), y - 24, "RED's line", t, "ink", 10, "700", anchor="middle"))
    o.append(text(X(WIN), y - 24, "BLUE's line", t, "ink", 10, "700", anchor="middle"))
    o.append(text(X(0), y - 24, "the rope starts here", t, "faint", 10, anchor="middle"))

    # the two sides, worked through game.h's tap()
    ly = 168
    o.append(text(48, ly, "EXAMPLE — everyone taps 10 times in the same moment", t, "mute", 10,
                  "700", spacing=1))
    # red: one player
    o.append(box(48, ly + 16, 380, 118, t))
    o.append(text(64, ly + 40, "RED · 1 player", t, "ink", 11, "700"))
    o.append(phone(64, ly + 54, t, 22, 38))
    o.append(text(104, ly + 66, "pull = 20 × 10 ÷ 1", t, "ink", 11))
    o.append(text(104, ly + 84, "     = 200", t, "accent", 11, "700"))
    o.append(text(64, ly + 120, "rope −= 200", t, "mute", 10))
    # blue: three players
    bx = 472
    o.append(box(bx, ly + 16, 380, 118, t))
    o.append(text(bx + 16, ly + 40, "BLUE · 3 players", t, "ink", 11, "700"))
    for i in range(3):
        o.append(phone(bx + 16 + i * 28, ly + 54, t, 22, 38))
    o.append(text(bx + 108, ly + 66, "pull = 20 × 10 ÷ 3 = 66, each", t, "ink", 11))
    o.append(text(bx + 108, ly + 84, "     × 3 players = 198", t, "accent", 11, "700"))
    o.append(text(bx + 16, ly + 120, "rope += 198   (integer division keeps a remainder)", t,
                  "mute", 10))
    o.append(text(48, h - 58, "Counting raw taps, three would beat one 300 to 100 every time. "
                  "The laptop tests check a 1-against-3 stays fair.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch16_fig2(t):
    """The referee loop: phones report taps, the board caps them and owns the rope."""
    w, h = 900, 460
    o = figure(w, h, t, "16.2",
               "Phones send only how many taps; the board caps them to a human rate and is "
               "the one place the rope lives.")
    xp, xb = 170, 600
    o.append(lifeline(xp, 56, h - 76, "Phone", "counts its own taps", t))
    o.append(lifeline(xb, 56, h - 76, "Board", "game.h · the referee", t))

    y = 130
    o.append(step(40, y, 1, t))
    o.append(message(xp, xb, y, "POST /tap  id, n = taps since last time", t,
                     note=f"sent every {FLUSH_MS} ms, only if there are new taps"))
    y += 64
    o.append(step(40, y, 2, t))
    o.append(box(xb - 150, y - 26, 300, 64, t, stroke="accent"))
    o.append(text(xb, y - 8, "allowed = (now − last counted) ÷ 35 ms + 1", t, "ink", 10,
                  anchor="middle"))
    o.append(text(xb, y + 8, "n = min(n, allowed)   — about 28 a second", t, "ink", 10,
                  anchor="middle"))
    o.append(text(xb, y + 26, "rope ± 20 × n ÷ team size   (× 3 if golden)", t, "accent", 10,
                  anchor="middle"))
    o.append(text(xp + 10, y - 2, "example: a script claims", t, "faint", 10))
    o.append(text(xp + 10, y + 12, "n = 1000 right at GO …", t, "faint", 10))
    y += 74
    o.append(step(40, y, 3, t))
    o.append(message(xb, xp, y, "{ok, rope}", t, note="… and is counted as 1"))
    y += 58
    o.append(step(40, y, 4, t))
    o.append(message(xp, xb, y, "GET /state?v=N", t, key="mute",
                     note=f"every {POLL_MS} ms ({POLL_TV_MS} ms on the #tv screen)"))
    y += 46
    o.append(message(xb, xp, y, "the whole game, or {same:true}", t))
    o.append("</svg>")
    return "\n".join(o)


def ch16_fig3(t):
    """One round: lobby, a 3 s countdown, 30 s of pulling, and the golden windows."""
    w, h = 900, 372
    o = figure(w, h, t, "16.3",
               "3 s of countdown, up to 30 s of pulling. Reach ±1000 and it ends at once; "
               "else the furthest pull wins.")
    x0, x1, y = 170, 836, 92
    total = COUNTDOWN_MS + ROUND_MS
    X = lambda ms: x0 + ms / total * (x1 - x0)  # noqa: E731

    o.append(box(48, y, 110, 36, t, dash=True, fill="bg"))
    o.append(text(103, y + 16, "lobby", t, "ink", 11, "700", anchor="middle"))
    o.append(text(103, y + 30, "POST /start", t, "faint", 9, anchor="middle"))
    o.append(f'<rect x="{X(0)}" y="{y}" width="{X(COUNTDOWN_MS) - X(0) - 2}" height="36" rx="3" '
             f'fill="{t["panel"]}" stroke="{t["rule"]}"/>')
    o.append(text((X(0) + X(COUNTDOWN_MS)) / 2, y + 22, "3 s", t, "mute", 10,
                  anchor="middle"))
    o.append(f'<rect x="{X(COUNTDOWN_MS)}" y="{y}" width="{X(total) - X(COUNTDOWN_MS)}" '
             f'height="36" rx="3" fill="{t["panel"]}" stroke="{t["accent"]}"/>')
    o.append(text((X(COUNTDOWN_MS) + X(total)) / 2, y + 22, "PLAYING — mash", t, "ink", 11,
                  "700", anchor="middle"))

    # example golden windows: 2.5 s each, at least 6 s apart
    gy = y + 52
    o.append(text(48, gy + 12, "golden", t, "accent", 10, "700"))
    o.append(text(48, gy + 26, "taps × 3", t, "faint", 9))
    for start in (9000, 21500):
        gx = X(COUNTDOWN_MS + start)
        o.append(f'<rect x="{gx}" y="{gy}" width="{X(COUNTDOWN_MS + start + GOLDEN_MS) - gx}" '
                 f'height="22" rx="3" fill="{t["accent"]}" opacity="0.85"/>')
        o.append(text(gx + (X(GOLDEN_MS) - X(0)) / 2, gy + 15, "2.5 s", t, "bg", 9, "700",
                      anchor="middle"))
    o.append(text(X(COUNTDOWN_MS) + 4, gy + 40, "example windows: one starts at random — a 2% "
                  "chance per check, never within 6 s of the last", t, "faint", 9))

    # ticks
    for ms, lab in ((0, "GO −3 s"), (COUNTDOWN_MS, "GO"), (COUNTDOWN_MS + 10000, "+10 s"),
                    (COUNTDOWN_MS + 20000, "+20 s"), (total, "+30 s")):
        o.append(f'<path d="M{X(ms)} {gy + 50} L{X(ms)} {gy + 56}" stroke="{t["faint"]}"/>')
        o.append(text(X(ms), gy + 70, lab, t, "faint", 9, anchor="middle"))

    # the two endings
    ey = gy + 96
    o.append(box(48, ey, 390, 56, t))
    o.append(text(64, ey + 22, "Rope reaches ±1000", t, "ink", 11, "700"))
    o.append(text(64, ey + 40, "that team wins on the spot", t, "mute", 10))
    o.append(box(462, ey, 390, 56, t))
    o.append(text(478, ey + 22, "The 30 s run out", t, "ink", 11, "700"))
    o.append(text(478, ey + 40, "the side the rope leans to wins; dead centre is a draw", t,
                  "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch16_opener, "fig-16-1": ch16_fig1, "fig-16-2": ch16_fig2,
           "fig-16-3": ch16_fig3}
