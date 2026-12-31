"""Chapter 7's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 7 · Drop It, Catch It ------------------------------------------------------------


def doc(x, y, t, s=1.0, key="accent"):
    """A file: a page with a folded corner."""
    w, h, f = 18 * s, 24 * s, 6 * s
    return (f'<path d="M{x} {y} L{x + w - f} {y} L{x + w} {y + f} L{x + w} {y + h} L{x} {y + h} Z" '
            f'fill="{t["panel"]}" stroke="{t[key]}" stroke-width="1.2" stroke-linejoin="round"/>'
            f'<path d="M{x + w - f} {y} L{x + w - f} {y + f} L{x + w} {y + f}" fill="none" '
            f'stroke="{t[key]}" stroke-width="1"/>')


def ch7_picto(t):
    o = [phone(628, 92, t, 24, 42),
         arrow(658, 113, 714, 113, t),
         doc(677, 80, t, 0.8),
         mini_board(752, 113, t, 0.75),
         arrow(784, 113, 812, 113, t),
         f'<g transform="translate(816 90) scale(0.72)">{laptop(0, 0, t)}</g>',
         text(752, 150, "keeps nothing", t, "faint", 10, anchor="middle")]
    return "".join(o)


def ch7_opener(t):
    return opener(7, "Drop It, Catch It",
                  "The board is a pipe, not a shelf. Nothing stays behind.",
                  ch7_picto, t)


def ch7_fig1(t):
    """The handshake: offer, accept-as-download, upload, and the board joining the two."""
    w, h = 900, 500
    o = figure(w, h, t, "7.1",
               "Nothing of the file moves until the receiver's tap has opened the download.")
    xs, xb, xr = 140, 450, 760
    o.append(lifeline(xs, 56, h - 70, "Sender", "phone · picks a file", t))
    o.append(lifeline(xb, 56, h - 70, "Board", ":80 page · :8080 pipe", t))
    o.append(lifeline(xr, 56, h - 70, "Receiver", "laptop · same page", t))

    y = 134
    o.append(step(40, y, 1, t))
    o.append(message(xs, xb, y, "POST /api/offer", t,
                     note="name, type, exact size — no bytes yet"))
    y += 56
    o.append(step(40, y, 2, t))
    o.append(message(xb, xr, y, "the next poll: an offer for you", t,
                     note="/api/state, once a second"))
    y += 56
    o.append(step(40, y, 3, t))
    o.append(message(xr, xb, y, "tap accept → GET :8080/get", t,
                     note="the tap opens the download; held open"))
    y += 56
    o.append(step(40, y, 4, t))
    o.append(message(xb, xs, y, "the next poll: accepted", t))
    y += 56
    o.append(step(40, y, 5, t))
    o.append(message(xs, xb, y, "OPTIONS, then POST :8080/put", t,
                     note="another port, another origin: preflight first"))
    y += 56
    o.append(step(40, y, 6, t))
    o.append(message(xb, xr, y, "headers, then 4 KB at a time", t,
                     note="name, type, size → a normal download bar"))
    o.append("</svg>")
    return "\n".join(o)


def tcp_buffer(x, y, t, filled, label):
    """A column of slots standing for the TCP buffers between two machines."""
    o = [box(x, y, 64, 112, t, fill="bg", rx=4)]
    for i in range(6):
        sy = y + 92 - i * 16
        full = i < filled
        o.append(f'<rect x="{x + 8}" y="{sy}" width="48" height="12" rx="2" '
                 f'fill="{t["accent"] if full else t["panel"]}" '
                 f'opacity="{0.8 if full else 1}" stroke="{t["rule"]}"/>')
    o.append(text(x + 32, y + 130, label, t, "faint", 10, anchor="middle"))
    return "".join(o)


def ch7_fig2(t):
    """The pipe, and the flow control that keeps it small."""
    w, h = 900, 400
    o = figure(w, h, t, "7.2",
               "A slow receiver slows the sender by itself. The board only ever holds one "
               "4 KB buffer.")
    # the chain, left to right
    o.append(f'<g transform="translate(40 92)">{laptop(0, 0, t)}</g>')
    o.append(text(84, 168, "sender", t, "ink", 11, "700", anchor="middle"))
    o.append(arrow(134, 120, 176, 120, t))
    o.append(tcp_buffer(184, 66, t, 6, "TCP buffers · full"))
    o.append(arrow(254, 120, 336, 120, t))
    o.append(mini_board(394, 120, t, 0.9))
    o.append(box(354, 150, 80, 24, t, stroke="accent"))
    o.append(text(394, 166, "pBuf[4096]", t, "ink", 10, anchor="middle"))
    o.append(text(394, 194, "read ≤ 4 KB, write, again", t, "faint", 10, anchor="middle"))
    o.append(arrow(452, 120, 536, 120, t, "mute", dashed=True))
    o.append(tcp_buffer(544, 66, t, 2, "TCP buffers"))
    o.append(arrow(614, 120, 672, 120, t, "mute", dashed=True))
    o.append(phone(682, 92, t, 30, 54))
    o.append(text(697, 168, "receiver", t, "ink", 11, "700", anchor="middle"))
    o.append(text(697, 182, "weak signal", t, "faint", 10, anchor="middle"))
    # the causes, right to left in time but read left to right
    steps = ["the phone reads slowly", "the board's write waits",
             "so it stops reading", "the sender's browser slows"]
    bw, gap, y0 = 188, 22, 250
    for i, s in enumerate(steps):
        x = 40 + i * (bw + gap)
        o.append(box(x, y0, bw, 42, t, stroke="accent" if i == 3 else "rule"))
        o.append(text(x + bw / 2, y0 + 26, s, t, "accent" if i == 3 else "ink", 11,
                      anchor="middle"))
        if i < 3:
            o.append(arrow(x + bw + 2, y0 + 21, x + bw + gap - 2, y0 + 21, t))
    o.append(text(40, 322, "Nobody wrote that rule. It is TCP's flow control — why a 320 KB chip "
                  "can move a 500 MB file.", t, "mute", 11))
    o.append("</svg>")
    return "\n".join(o)


def ch7_fig3(t):
    """Two servers on one board: the page on 80, the pipe on 8080."""
    w, h = 900, 400
    o = figure(w, h, t, "7.3",
               "The page and the pipe are different origins, so the upload is cross-origin "
               "and gets a preflight.")
    # the browser, left
    o.append(box(40, 96, 220, 170, t, rx=6))
    o.append(f'<path d="M40 120 L260 120" stroke="{t["rule"]}"/>')
    for i in range(3):
        o.append(f'<circle cx="{54 + i * 10}" cy="108" r="3" fill="{t["faint"]}"/>')
    o.append(text(150, 150, "the page", t, "ink", 12, "700", anchor="middle"))
    o.append(text(150, 168, "http://drop.local", t, "faint", 10, anchor="middle"))
    o.append(text(150, 210, "progress bar", t, "mute", 10, anchor="middle"))
    o.append(f'<rect x="70" y="220" width="160" height="8" rx="4" fill="{t["panel"]}" '
             f'stroke="{t["rule"]}"/>')
    o.append(f'<rect x="70" y="220" width="96" height="8" rx="4" fill="{t["accent"]}"/>')

    # two servers, right
    sx, sw = 500, 360
    o.append(box(sx, 80, sw, 100, t))
    o.append(text(sx + 16, 104, "PORT 80 · WebServer", t, "ink", 12, "700"))
    o.append(text(sx + 16, 124, "/ · /api/state · /api/offer · /api/answer", t, "mute", 10))
    o.append(text(sx + 16, 140, "/api/text · /api/settings · /api/login …", t, "mute", 10))
    o.append(text(sx + 16, 164, "one short request at a time", t, "faint", 10))

    o.append(box(sx, 200, sw, 112, t, stroke="accent"))
    o.append(text(sx + 16, 224, "PORT 8080 · pipe.h, raw sockets", t, "ink", 12, "700"))
    o.append(text(sx + 16, 244, "GET /get — the receiver's download", t, "mute", 10))
    o.append(text(sx + 16, 260, "POST /put — the sender's upload", t, "mute", 10))
    o.append(text(sx + 16, 280, "both held open until the last byte", t, "faint", 10))
    o.append(text(sx + 16, 296, "gives up: 60 s waiting · 20 s with nothing moving", t,
                  "faint", 10))

    o.append(arrow(262, 140, 490, 130, t, "mute"))
    o.append(text(376, 124, "state · offers · notes", t, "mute", 10, anchor="middle"))
    o.append(arrow(262, 224, 490, 256, t))
    o.append(text(376, 226, "OPTIONS → POST /put", t, "ink", 10, anchor="middle"))
    o.append(text(376, 274, "Access-Control-Allow-Origin: *", t, "faint", 10,
                  anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


def ch7_fig4(t):
    """The 4 GiB line: why the counts are 64-bit."""
    w, h = 900, 350
    o = figure(w, h, t, "7.4",
               "Counted in 32 bits, a 4.4 GB file wraps to 105 MB. The pipe counts in 64.")
    x0, x1, y = 60, 840, 120
    full = 4_400_000_000
    gib = 2 ** 32

    def X(b):
        return x0 + b / 4_800_000_000 * (x1 - x0)

    o.append(f'<path d="M{x0} {y} L{x1} {y}" stroke="{t["rule"]}" stroke-width="1.5"/>')
    for b, lab in ((0, "0"), (1_000_000_000, "1 GB"), (2_000_000_000, "2 GB"),
                   (3_000_000_000, "3 GB"), (4_000_000_000, "4 GB")):
        o.append(f'<path d="M{X(b)} {y - 5} L{X(b)} {y + 5}" stroke="{t["faint"]}"/>')
        o.append(text(X(b), y + 22, lab, t, "faint", 10, anchor="middle"))
    o.append(f'<path d="M{X(gib)} {y - 30} L{X(gib)} {y + 30}" stroke="{t["accent"]}" '
             f'stroke-dasharray="3 3"/>')
    o.append(text(X(gib), y - 38, "2³² = 4,294,967,296", t, "accent", 10, anchor="middle"))

    # 64-bit: the whole file
    y64 = 196
    o.append(text(48, y64 - 12, "64-bit", t, "ink", 11, "700"))
    o.append(f'<rect x="{X(0)}" y="{y64}" width="{X(full) - X(0)}" height="12" rx="2" '
             f'fill="{t["accent"]}" opacity="0.85"/>')
    o.append(text(X(full) + 8, y64 + 11, "4,400,000,000 ✓", t, "ink", 10, "700"))

    # 32-bit: wrapped
    y32 = 248
    o.append(text(48, y32 - 12, "32-bit", t, "mute", 11, "700"))
    o.append(f'<rect x="{X(0)}" y="{y32}" width="{X(full - gib) - X(0)}" height="12" rx="2" '
             f'fill="{t["mute"]}"/>')
    o.append(f'<rect x="{X(full - gib)}" y="{y32}" width="{X(full) - X(full - gib)}" '
             f'height="12" rx="2" fill="none" stroke="{t["rule"]}" stroke-dasharray="3 3"/>')
    o.append(text(X(0), y32 + 30, "105,032,704 — wrapped past 2³², the size "
                  "reads as ~105 MB", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch7_opener, "fig-7-1": ch7_fig1, "fig-7-2": ch7_fig2, "fig-7-3": ch7_fig3,
           "fig-7-4": ch7_fig4}
