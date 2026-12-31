"""Chapter 9's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 9 · A Pet Made of WiFi -----------------------------------------------------------


def pet(x, y, t, s=1.0, key="accent", flip=False):
    """A small four-legged pet in profile, facing right (or left), standing on y."""
    k = -1 if flip else 1
    c = t[key]

    def X(dx):
        return x + k * dx * s

    o = [f'<ellipse cx="{X(0)}" cy="{y - 11 * s}" rx="{12 * s}" ry="{7 * s}" fill="{c}"/>',
         f'<circle cx="{X(12)}" cy="{y - 19 * s}" r="{6.5 * s}" fill="{c}"/>',
         f'<path d="M{X(9)} {y - 24 * s} L{X(10)} {y - 31 * s} L{X(14)} {y - 25 * s} Z" fill="{c}"/>',
         f'<path d="M{X(13)} {y - 25 * s} L{X(16)} {y - 31 * s} L{X(18)} {y - 23 * s} Z" fill="{c}"/>',
         f'<path d="M{X(-11)} {y - 13 * s} Q{X(-19)} {y - 20 * s} {X(-17)} {y - 26 * s}" '
         f'stroke="{c}" stroke-width="{2.4 * s}" fill="none" stroke-linecap="round"/>',
         f'<circle cx="{X(14)}" cy="{y - 20 * s}" r="{1.1 * s}" fill="{t["bg"]}"/>']
    for dx in (-8, -4, 5, 9):
        o.append(f'<path d="M{X(dx)} {y - 6 * s} L{X(dx)} {y}" stroke="{c}" '
                 f'stroke-width="{2.2 * s}" stroke-linecap="round"/>')
    return "".join(o)


def screen(x, y, w, h, t, name, sub=None):
    """A computer screen seen face on: a frame, a desktop, a little stand."""
    o = [box(x, y, w, h, t, stroke="mute", rx=5),
         f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="2" '
         f'fill="{t["bg"]}" stroke="{t["rule"]}"/>',
         f'<path d="M{x + w / 2 - 18} {y + h + 12} L{x + w / 2 + 18} {y + h + 12} '
         f'M{x + w / 2} {y + h} L{x + w / 2} {y + h + 12}" stroke="{t["mute"]}" '
         f'stroke-width="1.4" stroke-linecap="round"/>',
         text(x + w / 2, y + h + 30, name, t, "ink", 11, "700", anchor="middle")]
    if sub:
        o.append(text(x + w / 2, y + h + 44, sub, t, "faint", 10, anchor="middle"))
    return "".join(o)


def ch9_picto(t):
    o = [screen(624, 60, 116, 74, t, ""), screen(770, 60, 116, 74, t, "")]
    o.append(pet(722, 126, t, 0.8))
    o.append(f'<path d="M744 112 L772 112" stroke="{t["accent"]}" stroke-width="1.2" '
             f'stroke-dasharray="2 4"/>')
    o.append(pet(792, 126, t, 0.8, key="faint"))
    o.append(mini_board(755, 186, t, 0.7))
    for sx in (682, 828):
        o.append(f'<path d="M{sx} 152 L755 176" stroke="{t["accent"]}" stroke-width="1" '
                 f'stroke-dasharray="2 4" opacity="0.8"/>')
    return "".join(o)


def ch9_opener(t):
    return opener(9, "A Pet Made of WiFi",
                  "It lives on the board, visits your screens, and is never in two places.",
                  ch9_picto, t)


def ch9_fig1(t):
    """Who does what: the board serves everything and keeps the only copy of the pet."""
    w, h = 900, 400
    o = figure(w, h, t, "9.1",
               "The board keeps the pet and serves everything. Phones look after it; each "
               "computer's helper only draws it.")
    # phone, left
    o.append(phone(64, 120, t, 36, 64))
    o.append(text(82, 204, "phone", t, "ink", 11, "700", anchor="middle"))
    o.append(text(82, 218, "pet.local", t, "faint", 10, anchor="middle"))
    # board, centre
    o.append(board(352, 112, t))
    o.append(text(450, 226, "the board — pet.h", t, "ink", 11, "700", anchor="middle"))
    o.append(text(450, 240, "life · which computer · arrival count", t, "faint", 10,
                  anchor="middle"))
    # phone <-> board
    o.append(arrow(112, 140, 340, 140, t))
    o.append(text(226, 130, "/adopt · /act · /call · /size", t, "ink", 10, anchor="middle"))
    o.append(arrow(340, 172, 112, 172, t, "mute"))
    o.append(text(226, 190, "/state", t, "mute", 10, anchor="middle"))
    # computers, right
    for i, (y, name) in enumerate(((78, "computer A"), (214, "computer B"))):
        o.append(f'<g transform="translate(748 {y})">{laptop(0, 0, t)}</g>')
        o.append(text(792, y + 72, name, t, "ink", 10, "700", anchor="middle"))
        if i == 0:
            o.append(pet(792, y + 40, t, 0.7))
    o.append(arrow(736, 110, 560, 140, t))
    o.append(arrow(736, 246, 560, 180, t))
    o.append(text(640, 84, "/beat ~1 s", t, "ink", 10, anchor="middle"))
    o.append(text(640, 98, "/leave · /poke", t, "ink", 10, anchor="middle"))
    o.append(text(640, 234, "/beat ~1 s", t, "ink", 10, anchor="middle"))
    # the installer, once
    o.append(f'<path d="M450 254 L450 300 L790 300 L790 290" stroke="{t["mute"]}" '
             f'stroke-width="1.2" fill="none" stroke-dasharray="4 4" marker-end="url(#am)"/>')
    o.append(text(462, 318, "once per computer: /i or /i.ps1, then /devkit_pet.py —", t, "mute", 10))
    o.append(text(462, 332, "the board serves its own installer and helper", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch9_fig2(t):
    """The handoff: off the right of one screen, in from the left of the next."""
    w, h = 900, 400
    o = figure(w, h, t, "9.2",
               "Off the right edge of one screen, in from the left of the next. The board "
               "decides, and bumps the arrival count.")
    o.append(screen(48, 66, 300, 150, t, "computer A", "had the pet"))
    o.append(screen(552, 66, 300, 150, t, "computer B", "next online after A"))
    # pet leaving A to the right, arriving at B from the left
    o.append(pet(300, 200, t, 1.0, key="faint"))
    o.append(pet(338, 200, t, 1.0))
    o.append(arrow(356, 190, 382, 190, t))
    o.append(pet(574, 200, t, 1.0))
    o.append(arrow(604, 190, 656, 190, t))
    o.append(f'<circle cx="760" cy="196" r="5" fill="none" stroke="{t["accent"]}" '
             f'stroke-dasharray="2 2"/>')
    o.append(text(760, 184, "its spot", t, "faint", 9, anchor="middle"))
    # the board between them
    o.append(mini_board(450, 122, t))
    o.append(text(450, 160, "the board", t, "ink", 11, "700", anchor="middle"))

    y0 = 288
    rows = [
        ("1", "A → board", "POST /leave  id=A  s=1", "it walked off my right edge"),
        ("2", "board", "petNextFrom(A) = B", "arrival 41 → 42, side 0 (left)"),
        ("3", "board → B", "next /beat: here · #42 · left", "B walks it in to its spot"),
        ("4", "board → A", "next /beat: not here", "nothing left to draw"),
    ]
    for i, (n, who, what, why) in enumerate(rows):
        y = y0 + i * 18
        o.append(text(56, y, n, t, "accent", 10, "700"))
        o.append(text(74, y, who, t, "mute", 10))
        o.append(text(184, y, what, t, "ink", 10))
        o.append(text(520, y, why, t, "faint", 10))
    o.append(text(w - 32, y0 + 3 * 18, "41 / 42: example values", t, "faint", 9, anchor="end"))
    o.append("</svg>")
    return "\n".join(o)


def ch9_fig3(t):
    """Presence by heartbeat: ten seconds of silence and a computer is gone."""
    w, h = 900, 350
    o = figure(w, h, t, "9.3",
               "Each helper beats about once a second. Ten seconds of silence (PET_GONE_MS) and "
               "the board hands the pet on.")
    x0, x1, s_max = 160, 860, 20
    def X(s):
        return x0 + s / s_max * (x1 - x0)
    rows = [("computer A", 86, 4), ("computer B", 136, None), ("computer C", 186, None)]
    for name, y, stop in rows:
        o.append(text(48, y + 4, name, t, "ink", 11, "700"))
        o.append(f'<path d="M{x0} {y} L{x1} {y}" stroke="{t["rule"]}"/>')
        for s in range(0, s_max + 1):
            if stop is not None and s > stop:
                continue
            o.append(f'<path d="M{X(s)} {y - 7} L{X(s)} {y + 7}" stroke="{t["mute"]}" '
                     f'stroke-width="1.4"/>')
    # A holds the pet until it is declared gone
    gone = 4 + 10
    o.append(f'<rect x="{X(0)}" y="{86 - 16}" width="{X(gone) - X(0)}" height="5" rx="2" '
             f'fill="{t["accent"]}"/>')
    o.append(f'<rect x="{X(gone)}" y="{136 - 16}" width="{X(s_max) - X(gone)}" height="5" '
             f'rx="2" fill="{t["accent"]}"/>')
    o.append(text(X(0), 62, "the pet is here", t, "accent", 10))
    # silence
    o.append(text(X(4) + 4, 110, "lid closed — last beat", t, "faint", 10))
    o.append(f'<path d="M{X(4)} 220 L{X(gone)} 220" stroke="{t["accent"]}" stroke-width="1.2" '
             f'marker-start="url(#ah)" marker-end="url(#ah)"/>')
    o.append(text((X(4) + X(gone)) / 2, 236, "10 s of silence = gone", t, "ink", 10,
                  anchor="middle"))
    o.append(f'<path d="M{X(gone)} 70 L{X(gone)} 206" stroke="{t["accent"]}" '
             f'stroke-dasharray="3 3"/>')
    o.append(arrow(X(gone) + 4, 92, X(gone) + 4, 124, t))
    o.append(text(X(gone) + 12, 156, "petSweep: first computer online", t, "ink", 10))
    o.append(text(X(gone) + 12, 170, "gets it · arrival + 1", t, "ink", 10))
    for s in (0, 5, 10, 15, 20):
        o.append(text(X(s), 266, f"{s} s", t, "faint", 9, anchor="middle"))
    o.append(text(48, 292, "Example timeline. A helper walks the pet in only when the arrival "
                  "number changes — so a late beat can never draw it twice.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch9_fig4(t):
    """Its life: the rates in pet.h, and how a mood is chosen."""
    w, h = 900, 360
    o = figure(w, h, t, "9.4",
               "Its life, straight from pet.h: how long each need takes to run out, and the "
               "first mood that is true.")
    x0, x1, hmax = 250, 570, 12
    def X(hr):
        return x0 + hr / hmax * (x1 - x0)
    o.append(text(48, 66, "100 → 0, in hours", t, "mute", 10, "700"))
    bars = [
        ("fullness", [("awake", 6, "accent"), ("asleep", 12, "mute")]),
        ("happiness", [("awake", 5, "accent"), ("hungry", 2.5, "accent"), ("asleep", None, "mute")]),
        ("energy", [("awake", 10, "accent"), ("asleep, refill", 1.5, "mute")]),
    ]
    y = 88
    for name, rows in bars:
        o.append(text(48, y + 9, name, t, "ink", 11, "700"))
        for label, hrs, key in rows:
            o.append(text(136, y + 9, label, t, "faint", 10))
            if hrs is None:
                o.append(text(x0, y + 9, "holds", t, "faint", 10))
            else:
                o.append(f'<rect x="{x0}" y="{y}" width="{X(hrs) - x0}" height="11" rx="2" '
                         f'fill="{t[key]}" opacity="{0.85 if key == "accent" else 0.6}"/>')
                o.append(text(X(hrs) + 6, y + 9, f"{hrs:g} h", t, "ink", 10))
            y += 17
        y += 8
    for hr in (0, 3, 6, 9, 12):
        o.append(text(X(hr), y + 6, f"{hr}", t, "faint", 9, anchor="middle"))
    o.append(text(48, y + 30, "dozes off: energy < 15, or at night (22:00–07:00) below 90", t,
                  "mute", 10))

    # the mood ladder
    mx = 636
    o.append(text(mx, 66, "mood: the first that is true", t, "mute", 10, "700"))
    moods = [("sleeping", "asleep"), ("hungry", "fullness < 25"), ("tired", "energy < 20"),
             ("lonely", "happiness < 30"), ("happy", "happiness > 70"), ("content", "otherwise")]
    for i, (m, cond) in enumerate(moods):
        yy = 84 + i * 30
        o.append(box(mx, yy, 228, 24, t, stroke="accent" if i == 0 else "rule"))
        o.append(text(mx + 10, yy + 16, f"{i + 1}  {m}", t, "ink", 10, "700"))
        o.append(text(mx + 218, yy + 16, cond, t, "faint", 10, anchor="end"))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch9_opener, "fig-9-1": ch9_fig1, "fig-9-2": ch9_fig2,
           "fig-9-3": ch9_fig3, "fig-9-4": ch9_fig4}
