"""Chapter 3's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 3 · The Board That Forgets -------------------------------------------------------


def grid(x, y, t, cells, c=40, at=None, ghost=(), nxt=(), hi=()):
    """A tic-tac-toe board. cells: 9 of 'X', 'O' or ''. at: move numbers to print small."""
    o = []
    for i in range(9):
        cx, cy = x + (i % 3) * c, y + (i // 3) * c
        stroke = "accent" if i in hi else "rule"
        o.append(f'<rect x="{cx}" y="{cy}" width="{c - 3}" height="{c - 3}" rx="3" '
                 f'fill="{t["panel"]}" stroke="{t[stroke]}" stroke-width="1.2"/>')
        if i in nxt:
            o.append(f'<rect x="{cx + 2}" y="{cy + 2}" width="{c - 7}" height="{c - 7}" rx="3" '
                     f'fill="none" stroke="{t["accent"]}" stroke-width="1.4" '
                     f'stroke-dasharray="3 3"/>')
        m = cells[i]
        if m:
            key = "faint" if i in ghost else ("accent" if m == "X" else "ink")
            o.append(text(cx + (c - 3) / 2, cy + (c - 3) / 2 + 7, m, t, key, 19, "700",
                          anchor="middle"))
            if at and at[i]:
                o.append(text(cx + c - 7, cy + c - 7, str(at[i]), t, "faint", 8,
                              anchor="end"))
    return "".join(o)


def ch3_picto(t):
    cells = ["X", "O", "", "", "X", "O", "", "", ""]
    o = [grid(700, 52, t, cells, c=42, nxt=(0,))]
    o.append(text(763, 196, "the oldest X goes next", t, "faint", 10, anchor="middle"))
    return "".join(o)


def ch3_opener(t):
    return opener(3, "The Board That Forgets",
                  "Tic-tac-toe, refereed by a chip. Three marks each; the oldest vanishes.",
                  ch3_picto, t)


def ch3_fig1(t):
    """The referee: every check a move passes before the board changes."""
    w, h = 900, 340
    o = figure(w, h, t, "3.1",
               "The phone only says which cell was tapped. Every rule is checked on the "
               "board, in this order.")
    o.append(phone(40, 92, t, 30, 52))
    o.append(text(55, 164, "phone", t, "ink", 11, "700", anchor="middle"))
    o.append(box(90, 98, 140, 40, t))
    o.append(text(100, 114, "POST /move", t, "ink", 11, "700"))
    o.append(text(100, 129, "c=KQTX t=9f3a… i=4", t, "mute", 9))
    o.append(arrow(230, 118, 250, 118, t))

    checks = [("token → seat", "seatOf()", None),
              ("two seated?", "", "alone"),
              ("still playing?", "", "over"),
              ("your turn?", "(starter+ply) % 2", "turn"),
              ("cell 0–8?", "", "cell"),
              ("cell empty?", "", "taken")]
    x, bw, gap = 256, 86, 5
    for i, (q, sub, err) in enumerate(checks):
        bx = x + i * (bw + gap)
        o.append(box(bx, 98, bw, 40, t, stroke="accent" if i == 3 else "rule"))
        o.append(text(bx + bw / 2, 116, q, t, "ink", 10, "700", anchor="middle"))
        if sub:
            o.append(text(bx + bw / 2, 130, sub, t, "faint", 8, anchor="middle"))
        if err:
            o.append(arrow(bx + bw / 2, 140, bx + bw / 2, 172, t, "mute"))
            o.append(f'<rect x="{bx + 10}" y="{178}" width="{bw - 20}" height="22" rx="11" '
                     f'fill="none" stroke="{t["faint"]}"/>')
            o.append(text(bx + bw / 2, 193, err, t, "mute", 10, anchor="middle"))
    o.append(text(x + bw + gap, 222, "refused → {ok:false, err} · the page disables its "
                  "buttons first", t, "faint", 10))
    ex = x + 6 * (bw + gap)
    o.append(arrow(ex - gap, 118, ex + 14, 118, t))
    o.append(text(ex + 20, 114, "play", t, "accent", 11, "700"))
    o.append(text(ex + 20, 129, "→ state", t, "accent", 10))

    o.append(text(40, 262, "The turn is never stored: it is computed from moves the board "
                  "itself accepted. Edit the page, forge the", t, "mute", 10))
    o.append(text(40, 277, "request, borrow a phone — you still cannot move for your "
                  "opponent, move twice, or overwrite a mark.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch3_fig2(t):
    """Vanishing: the order inside one move."""
    w, h = 900, 330
    o = figure(w, h, t, "3.2",
               "Remove the oldest, place the new, then check the lines. A row that needed "
               "the vanished mark does not win.")
    # X: cell 0 (move 1), 1 (3), 4 (5) — O: cell 3 (2), 8 (4), 7 (6). X to play move 7.
    before = ["X", "X", "", "O", "X", "", "", "O", "O"]
    at = [1, 3, 0, 2, 5, 0, 0, 6, 4]
    gone = ["", "X", "", "O", "X", "", "", "O", "O"]
    after = ["", "X", "X", "O", "X", "", "", "O", "O"]
    at2 = [0, 3, 7, 2, 5, 0, 0, 6, 4]
    y = 84
    panels = [(48, "BEFORE MOVE 7", "X has three marks; 1 is oldest", before, at, (), (0,), ()),
              (268, "1 · THE OLDEST GOES", "doomed(): the smallest at[]", gone, at, (), (0,), ()),
              (488, "2 · THE NEW MARK LANDS", "X taps the top-right: at = 7", after, at2, (), (),
               (2,))]
    for x, title, sub, cells, nums, ghost, nxt, hi in panels:
        o.append(text(x, y - 14, title, t, "mute", 10, "700", spacing=1))
        if title.startswith("1"):
            o.append(grid(x, y, t, cells, c=44, at=nums, nxt=nxt))
            o.append(text(x + 20, y + 29, "×", t, "accent", 16, anchor="middle"))
        else:
            o.append(grid(x, y, t, cells, c=44, at=nums, nxt=nxt, hi=hi))
        o.append(text(x, y + 150, sub, t, "faint", 10))
        if x < 488:
            o.append(arrow(x + 142, y + 66, x + 204, y + 66, t))

    x = 700
    o.append(text(x, y - 14, "3 · CHECK THE LINES", t, "mute", 10, "700", spacing=1))
    o.append(box(x, y, 168, 128, t, stroke="accent"))
    for i, line in enumerate(["top row: 0 · 1 · 2", "needs cell 0 —", "which just vanished.",
                              "", "no win. O to move."]):
        o.append(text(x + 12, y + 24 + i * 18, line, t,
                      "accent" if i == 4 else "ink", 11, "700" if i == 4 else None))
    o.append(text(48, 262, "Three marks each, so at most six on nine cells: the board never "
                  "fills, and vanishing has no draw.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch3_fig3(t):
    """Eight rooms in an array, and the timings that keep them honest."""
    w, h = 900, 350
    o = figure(w, h, t, "3.3",
               "Eight rooms in a plain array, under a kilobyte in all. Polls are heartbeats; "
               "silence releases a seat.")
    o.append(text(40, 66, "rooms[8]  ·  about 100 bytes each", t, "mute", 10))
    rooms = [("KQTX", "playing", "vanishing", True), ("MWRB", "waiting", "in the lobby", False),
             ("HZPD", "playing", "classic", True), ("CVNA", "waiting", "in the lobby", False),
             ("", "free", "", False), ("", "free", "", False), ("", "free", "", False),
             ("", "free", "", False)]
    rw, gap = 98, 5
    for i, (code, state, sub, busy) in enumerate(rooms):
        x = 40 + i * (rw + gap)
        free = state == "free"
        o.append(box(x, 76, rw, 62, t, stroke="accent" if busy else "rule",
                     fill="bg" if free else "panel", dash=free))
        if code:
            o.append(text(x + 10, 98, code, t, "ink", 14, "700", spacing=1))
            o.append(text(x + 10, 114, state, t, "accent" if busy else "mute", 10))
            o.append(text(x + 10, 128, sub, t, "faint", 9))
        else:
            o.append(text(x + rw / 2, 112, "free", t, "faint", 10, anchor="middle"))
    o.append(text(40, 158, "codes: four letters from A–Z without I and O, drawn by esp_random() "
                  "until no room holds them", t, "faint", 10))

    # timeline of one seat
    x0, x1, ty = 60, 840, 236
    span = 45.0

    def X(s):
        return x0 + s / span * (x1 - x0)

    o.append(text(40, 196, "ONE SEAT, IN SECONDS", t, "mute", 10, "700", spacing=1))
    o.append(f'<path d="M{x0} {ty} L{x1} {ty}" stroke="{t["rule"]}" stroke-width="1.2"/>')
    s = 0.0
    while s <= 7.0 + 1e-9:
        o.append(f'<path d="M{X(s):.1f} {ty - 7} L{X(s):.1f} {ty}" stroke="{t["accent"]}" '
                 f'stroke-width="1"/>')
        s += 0.7
    o.append(text(X(0), ty - 14, "a poll every 0.7 s — each one keeps the seat", t, "ink", 10))
    o.append(f'<path d="M{X(7.3):.1f} {ty} L{X(15):.1f} {ty}" stroke="{t["faint"]}" '
             f'stroke-dasharray="2 4"/>')
    o.append(text(X(15) - 8, ty + 18, "phone goes quiet", t, "faint", 10, anchor="end"))
    for sec, top, bottom, key in ((15, "15 s · TURN_MS", "vanishing: the board moves for you",
                                   "accent"),
                                  (45, "45 s · SEAT_MS", "the seat is released", "ink")):
        o.append(f'<path d="M{X(sec)} {ty - 16} L{X(sec)} {ty + 10}" stroke="{t[key]}" '
                 f'stroke-width="2"/>')
        anchor = "end" if sec == 45 else None
        lx = X(sec) if sec == 45 else X(sec) + 8
        o.append(text(lx, ty + 30, top, t, key, 10, "700", anchor=anchor))
        o.append(text(lx, ty + 44, bottom, t, "faint", 10, anchor=anchor))
    o.append("</svg>")
    return "\n".join(o)


def pill(x, y, w, label, sub, t, key="rule", dash=False):
    o = [box(x, y, w, 40, t, stroke=key, dash=dash)]
    o.append(text(x + w / 2, y + 17, label, t, "ink", 10, "700", anchor="middle"))
    o.append(text(x + w / 2, y + 31, sub, t, "faint", 9, anchor="middle"))
    return "".join(o)


def ch3_fig4(t):
    """The first-flash bug: the page that believed it lived at Google's address."""
    w, h = 900, 360
    o = figure(w, h, t, "3.4",
               "Served as the probe's answer, the page lived at Google's name. Redirected, it "
               "lives at a bare IP.")
    pw, gap = 152, 26

    def row(y, title, steps, last_key):
        o.append(text(40, y - 12, title, t, "mute", 10, "700", spacing=1))
        for i, (label, sub) in enumerate(steps):
            x = 40 + i * (pw + gap)
            key = last_key if i == len(steps) - 1 else ("accent" if i == 1 else "rule")
            o.append(pill(x, y, pw, label, sub, t, key, dash=(i == len(steps) - 1
                                                               and last_key == "faint")))
            if i < len(steps) - 1:
                o.append(arrow(x + pw + 2, y + 20, x + pw + gap - 4, y + 20, t))

    row(84, "FIRST FLASH — THE BUTTON DID NOTHING",
        [("GET /generate_204", "Android's probe"),
         ("the game, as answer", "served in place"),
         ("page's origin:", "connectivitycheck…"),
         ("POST /create", "→ Private DNS"),
         ("Google's address", "no internet: lost")],
        "faint")
    row(196, "THE FIX — REDIRECT EVERYTHING ELSE",
        [("GET /generate_204", "Android's probe"),
         ("302 Location:", "http://192.168.4.1/"),
         ("page's origin:", "192.168.4.1"),
         ("POST /create", "no name to look up"),
         ("the board", "→ {code, token, seat}")],
        "accent")
    o.append(text(40, 280, "handleElse(): anything but 192.168.4.1/ gets a 302 to it. No DNS "
                  "lookup is involved anywhere,", t, "mute", 10))
    o.append(text(40, 295, "so a phone's own secure DNS cannot send the page's requests "
                  "somewhere else.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch3_opener, "fig-3-1": ch3_fig1, "fig-3-2": ch3_fig2, "fig-3-3": ch3_fig3,
           "fig-3-4": ch3_fig4}
