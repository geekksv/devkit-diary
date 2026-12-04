"""Draw the book's plates — the illustrations inside the front page.

    assets/plate-one-board-{dark,light}.svg   one board, three ways out (who each chapter talks to)
    assets/plate-map-{dark,light}.svg         the nineteen chapters at a glance
    assets/plate-anatomy-{dark,light}.svg     what every chapter is made of

Drawn for the same reason as the cover: a file in the repo renders the same for everyone, with
no service behind it. Same palette, same monospace, same schematic board.

The chapter list below is the one place the plates learn about chapters. Keep it in step with
chapters/ when a title changes; `check()` fails loudly if a folder is missing.

    python scripts/plates.py
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from theme import THEMES, MONO, esc  # noqa: E402
from cover import board  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# (number, title, radios) — radios: "own" = the board's own WiFi, "home" = your home WiFi,
# "bt" = Bluetooth. A chapter that works either way lists both.
CHAPTERS = [
    (1, "A Room in Thin Air", "own"),
    (2, "The Whole Machine, One Tap", "own bt"),
    (3, "The Board That Forgets", "own"),
    (4, "Hiding in Plain Sight", "own"),
    (5, "A Duel of Dots", "own"),
    (6, "The Mirror Knows the Day", "home"),
    (7, "Drop It, Catch It", "home own"),
    (8, "Four Phones, One Board", "own"),
    (9, "A Pet Made of WiFi", "home"),
    (10, "Who Else Is Here?", "home"),
    (11, "Tambola for a Full House", "own"),
    (12, "Nothing Lost in Translation", "home"),
    (13, "Copy Here, Paste There", "home"),
    (14, "The Ads Stop Here", "home"),
    (15, "The Controller You Invent", "home bt"),
    (16, "Mash to Win", "own"),
    (17, "Draw It, They Guess", "own"),
    (18, "Your Phone, Across the Room", "own"),
    (19, "What the WiFi Sees", "home"),
]


def check():
    folders = sorted(p.name for p in (ROOT / "chapters").iterdir() if p.is_dir())
    if len(folders) != len(CHAPTERS):
        sys.exit(f"plates.py lists {len(CHAPTERS)} chapters, chapters/ has {len(folders)}")
    for (n, _, _), folder in zip(CHAPTERS, folders):
        if not folder.startswith(f"{n:02d}-"):
            sys.exit(f"chapter {n} does not match folder {folder}")


def numbers(radio):
    return [n for n, _, r in CHAPTERS if radio in r.split()]


# --- small pictograms -------------------------------------------------------------------------

def icon_own(cx, cy, c, s=1.0):
    """The board's own network: a source with arcs leaving it."""
    o = [f'<circle cx="{cx}" cy="{cy + 4 * s}" r="{1.6 * s}" fill="{c}"/>']
    for r in (4.5, 8):
        r *= s
        o.append(f'<path d="M{cx - r * 0.8} {cy + 4 * s - r * 0.6} '
                 f'A{r} {r} 0 0 1 {cx + r * 0.8} {cy + 4 * s - r * 0.6}" '
                 f'fill="none" stroke="{c}" stroke-width="{1.3 * s}" stroke-linecap="round"/>')
    return "".join(o)


def icon_home(cx, cy, c, s=1.0):
    """Your home WiFi: a house."""
    p = (f"M{cx - 6 * s} {cy + 6 * s} L{cx - 6 * s} {cy - 1 * s} L{cx} {cy - 6 * s} "
         f"L{cx + 6 * s} {cy - 1 * s} L{cx + 6 * s} {cy + 6 * s} Z")
    return (f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{1.3 * s}" '
            f'stroke-linejoin="round"/>'
            f'<rect x="{cx - 1.6 * s}" y="{cy + 1.5 * s}" width="{3.2 * s}" height="{4.5 * s}" '
            f'fill="{c}"/>')


def icon_bt(cx, cy, c, s=1.0):
    """Bluetooth: the rune."""
    k = 3.6 * s
    p = (f"M{cx - k} {cy - k} L{cx + k} {cy + k} L{cx} {cy + 2 * k} L{cx} {cy - 2 * k} "
         f"L{cx + k} {cy - k} L{cx - k} {cy + k}")
    return (f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{1.3 * s}" '
            f'stroke-linejoin="round" stroke-linecap="round"/>')


ICONS = {"own": icon_own, "home": icon_home, "bt": icon_bt}


def phone(x, y, t, w=26, h=46):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{t["panel"]}" '
            f'stroke="{t["mute"]}" stroke-width="1.3"/>'
            f'<rect x="{x + 3}" y="{y + 6}" width="{w - 6}" height="{h - 13}" rx="1.5" '
            f'fill="none" stroke="{t["rule"]}" stroke-width="1"/>'
            f'<path d="M{x + w / 2 - 4} {y + h - 3.5} L{x + w / 2 + 4} {y + h - 3.5}" '
            f'stroke="{t["faint"]}" stroke-width="1.3" stroke-linecap="round"/>')


def laptop(x, y, t):
    return (f'<rect x="{x + 8}" y="{y}" width="72" height="46" rx="3" fill="{t["panel"]}" '
            f'stroke="{t["mute"]}" stroke-width="1.3"/>'
            f'<rect x="{x + 13}" y="{y + 5}" width="62" height="36" fill="none" '
            f'stroke="{t["rule"]}" stroke-width="1"/>'
            f'<path d="M{x} {y + 54} L{x + 88} {y + 54} L{x + 80} {y + 46} L{x + 8} {y + 46} Z" '
            f'fill="{t["panel"]}" stroke="{t["mute"]}" stroke-width="1.3" '
            f'stroke-linejoin="round"/>')


def router(x, y, t):
    return (f'<rect x="{x}" y="{y + 16}" width="78" height="24" rx="4" fill="{t["panel"]}" '
            f'stroke="{t["mute"]}" stroke-width="1.3"/>'
            f'<path d="M{x + 14} {y + 16} L{x + 8} {y}" stroke="{t["mute"]}" stroke-width="1.6" '
            f'stroke-linecap="round"/>'
            f'<path d="M{x + 64} {y + 16} L{x + 70} {y}" stroke="{t["mute"]}" stroke-width="1.6" '
            f'stroke-linecap="round"/>'
            + "".join(f'<circle cx="{x + 14 + i * 9}" cy="{y + 28}" r="1.8" fill="{t["accent"]}"/>'
                      for i in range(4)))


def text(x, y, s, t, key="ink", size=12, weight=None, anchor=None, spacing=None):
    a = f' text-anchor="{anchor}"' if anchor else ""
    w = f' font-weight="{weight}"' if weight else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" fill="{t[key]}" font-family="{MONO}" font-size="{size}"'
            f'{w}{a}{ls}>{esc(s)}</text>')


def frame(w, h, t, label, plate):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
         f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">',
         f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>',
         f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="none" '
         f'stroke="{t["rule"]}"/>',
         text(32, 38, plate, t, "mute", 11, spacing=3)]
    return o


def wire(x1, y1, x2, y2, t, dashed=True):
    d = ' stroke-dasharray="3 5"' if dashed else ""
    return (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{t["accent"]}" stroke-width="1.3" '
            f'opacity="0.75" stroke-linecap="round"{d}/>')


def chapter_list(nums):
    return "ch " + " · ".join(str(n) for n in nums)


# --- plate I: one board, three ways out -------------------------------------------------------

def plate_one_board(theme):
    t = THEMES[theme]
    w, h = 900, 430
    o = frame(w, h, t, "One board, three ways out: its own WiFi, your home WiFi, Bluetooth",
              "PLATE I · ONE BOARD, THREE WAYS OUT")

    bx, by = 352, 172            # the board, centred
    o.append(board(bx, by, t))
    o.append(text(bx + 98, by + 118, "ESP32 DevKit V1 · nothing attached", t, "faint", 11,
                  anchor="middle"))

    # left: a room of phones on the board's own network
    phones = [(70, 110), (132, 86), (70, 200), (150, 176), (96, 290), (162, 266)]
    for px, py in phones:
        o.append(wire(px + 13, py + 23, bx, by + 46, t))
    for px, py in phones:
        o.append(phone(px, py, t))
    o.append(icon_own(250, 112, t["accent"], 1.6))
    o.append(text(32, 372, "ITS OWN WIFI", t, "ink", 12, "700", spacing=1.5))
    o.append(text(32, 390, "no router, no internet — the room is the network", t, "mute", 11))
    o.append(text(32, 408, chapter_list(numbers("own")), t, "accent", 11))

    # right top: your home WiFi, out to the internet
    rx, ry = 676, 84
    o.append(wire(bx + 196, by + 30, rx, ry + 28, t))
    o.append(router(rx, ry, t))
    o.append(wire(rx + 78, ry + 28, rx + 118, ry + 28, t, dashed=False))
    o.append(text(rx + 124, ry + 32, "↗", t, "accent", 14))
    o.append(icon_home(rx - 22, ry - 8, t["accent"], 1.4))
    o.append(text(rx - 40, ry + 66, "YOUR HOME WIFI", t, "ink", 12, "700", spacing=1.5))
    o.append(text(rx - 40, ry + 84, "on the network you already have", t, "mute", 11))
    home = numbers("home")
    o.append(text(rx - 40, ry + 102, chapter_list(home[:5]), t, "accent", 11))
    o.append(text(rx - 40, ry + 118, "   " + " · ".join(map(str, home[5:])), t, "accent", 11))

    # right bottom: Bluetooth to a computer
    lx, ly = 714, 272
    o.append(wire(bx + 196, by + 66, lx, ly + 28, t))
    o.append(laptop(lx, ly, t))
    o.append(icon_bt(lx - 18, ly + 4, t["accent"], 1.5))
    o.append(text(lx - 54, ly + 84, "BLUETOOTH", t, "ink", 12, "700", spacing=1.5))
    o.append(text(lx - 54, ly + 102, "a keyboard, mouse, gamepad", t, "mute", 11))
    o.append(text(lx - 54, ly + 120, chapter_list(numbers("bt")), t, "accent", 11))

    o.append(text(w / 2, 58, "The board never grows a part. It only changes who it talks to.",
                  t, "mute", 12, anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


# --- plate II: the chapters at a glance -------------------------------------------------------

def wrap(s, width):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    lines.append(cur)
    return lines


def plate_map(theme):
    t = THEMES[theme]
    cols, tw, th, gap, left, top = 5, 156, 92, 10, 32, 64
    rows = -(-(len(CHAPTERS) + 1) // cols)
    w = left * 2 + cols * tw + (cols - 1) * gap
    h = top + rows * (th + gap) - gap + 64
    o = frame(w, h, t, "The nineteen chapters of devkit-diary", "PLATE II · THE CHAPTERS")

    for i, (n, title, radios) in enumerate(CHAPTERS):
        x = left + (i % cols) * (tw + gap)
        y = top + (i // cols) * (th + gap)
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="6" fill="{t["panel"]}" '
                 f'stroke="{t["rule"]}"/>')
        o.append(f'<rect x="{x}" y="{y + 12}" width="3" height="24" fill="{t["accent"]}"/>')
        o.append(text(x + 14, y + 33, f"{n:02d}", t, "ink", 22, "700", spacing=-0.5))
        for k, r in enumerate(radios.split()):
            o.append(ICONS[r](x + tw - 18 - k * 20, y + 24, t["mute"]))
        for j, line in enumerate(wrap(title, 19)[:2]):
            o.append(text(x + 14, y + 58 + j * 15, line, t, "mute", 11))

    # the twentieth tile is the way in
    i = len(CHAPTERS)
    x = left + (i % cols) * (tw + gap)
    y = top + (i // cols) * (th + gap)
    o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="6" fill="none" '
             f'stroke="{t["accent"]}" stroke-dasharray="4 4"/>')
    o.append(text(x + 14, y + 36, "flash any one", t, "accent", 12, "700"))
    o.append(text(x + 14, y + 56, "from the browser", t, "mute", 11))
    o.append(text(x + 14, y + 71, "— no IDE, no wires", t, "mute", 11))

    ky = h - 28
    kx = left
    for r, label in (("own", "the board's own WiFi"), ("home", "your home WiFi"),
                     ("bt", "Bluetooth")):
        o.append(ICONS[r](kx + 7, ky - 4, t["mute"]))
        o.append(text(kx + 22, ky, label, t, "faint", 11))
        kx += 52 + len(label) * 7
    o.append("</svg>")
    return "\n".join(o)


# --- plate III: anatomy of a chapter ----------------------------------------------------------

def bars(x, y, width, n, t, step=11):
    o = []
    for i in range(n):
        frac = 0.62 if i == n - 1 else (0.97 if i % 2 else 0.9)
        o.append(f'<rect x="{x}" y="{y + i * step}" width="{width * frac:.0f}" height="4" '
                 f'rx="2" fill="{t["rule"]}"/>')
    return "".join(o)


def plate_anatomy(theme):
    t = THEMES[theme]
    w, h = 900, 410
    o = frame(w, h, t, "Anatomy of a chapter", "PLATE III · ANATOMY OF A CHAPTER")

    pw, ph, px, py = 240, 300, 210, 66     # each page
    lx, rx = px, px + pw + 2

    for x in (lx, rx):
        o.append(f'<rect x="{x}" y="{py}" width="{pw}" height="{ph}" fill="{t["panel"]}" '
                 f'stroke="{t["rule"]}"/>')
    o.append(f'<path d="M{rx - 1} {py} L{rx - 1} {py + ph}" stroke="{t["mute"]}" '
             f'stroke-width="1" opacity="0.6"/>')

    def callout(side, y, ty, title, note):
        """A label in the margin with a leader line to the block at page height ty."""
        if side == "left":
            o.append(f'<path d="M{lx - 8} {ty} L{lx - 30} {ty} L{lx - 40} {y - 4}" '
                     f'stroke="{t["accent"]}" fill="none" stroke-width="1"/>')
            o.append(text(lx - 44, y, title, t, "ink", 11, "700", anchor="end"))
            o.append(text(lx - 44, y + 14, note, t, "faint", 10, anchor="end"))
        else:
            o.append(f'<path d="M{rx + pw + 8} {ty} L{rx + pw + 30} {ty} L{rx + pw + 40} {y - 4}" '
                     f'stroke="{t["accent"]}" fill="none" stroke-width="1"/>')
            o.append(text(rx + pw + 44, y, title, t, "ink", 11, "700"))
            o.append(text(rx + pw + 44, y + 14, note, t, "faint", 10))

    ix = lx + 20
    iw = pw - 40
    # left page: the opening
    o.append(text(ix, py + 34, "7 · Drop It, Catch It", t, "ink", 13, "700"))
    o.append(f'<rect x="{ix}" y="{py + 50}" width="{iw}" height="40" rx="3" fill="none" '
             f'stroke="{t["accent"]}" stroke-width="1.2"/>')
    o.append(text(ix + 8, py + 66, "Needs: one board, two…", t, "mute", 10))
    o.append(text(ix + 8, py + 81, "Status: flashed, working", t, "mute", 10))
    o.append(bars(ix, py + 110, iw, 5, t))
    o.append(bars(ix, py + 180, iw, 6, t))
    o.append(f'<rect x="{ix}" y="{py + 252}" width="{iw}" height="26" rx="3" '
             f'fill="{t["bg"]}" stroke="{t["rule"]}"/>')
    o.append(bars(ix + 8, py + 260, iw - 16, 2, t, step=8))

    callout("left", py + 46, py + 70, "Needs · Status", "first, and honest")
    callout("left", py + 134, py + 130, "What it does", "the story, plainly")
    callout("left", py + 218, py + 205, "How it works", "the board, underneath")
    callout("left", py + 280, py + 265, "Running it", "flash, join, open")

    # right page: the depth
    jx = rx + 20
    o.append(text(jx, py + 34, "The thing worth understanding", t, "ink", 10, "700"))
    o.append(bars(jx, py + 46, iw, 4, t))
    o.append(text(jx, py + 110, "Limits · When it went wrong", t, "ink", 10, "700"))
    o.append(bars(jx, py + 122, iw, 4, t))
    o.append(text(jx, py + 186, "Verified, and not", t, "ink", 10, "700"))
    for i, ok in enumerate((True, True, False)):
        cy = py + 202 + i * 14
        mark = "✓" if ok else "…"
        o.append(text(jx, cy + 4, mark, t, "accent" if ok else "faint", 11))
        o.append(f'<rect x="{jx + 16}" y="{cy}" width="{iw * (0.8 if ok else 0.6):.0f}" '
                 f'height="4" rx="2" fill="{t["rule"]}"/>')
    o.append(text(jx, py + 266, "Sources", t, "ink", 10, "700"))
    o.append(bars(jx, py + 276, iw, 2, t, step=8))

    callout("right", py + 40, py + 30, "The idea", "the one takeaway")
    callout("right", py + 116, py + 106, "The failures", "kept, not hidden")
    callout("right", py + 192, py + 182, "The ledger", "board vs laptop")
    callout("right", py + 268, py + 262, "Sources", "where numbers came from")

    o.append(text(w / 2, h - 16, "Every chapter has the same shape, so you can read just "
                  "the part you need.", t, "mute", 11, anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


PLATES = {"one-board": plate_one_board, "map": plate_map, "anatomy": plate_anatomy}


def main():
    check()
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, draw in PLATES.items():
        for theme in THEMES:
            (ASSETS / f"plate-{name}-{theme}.svg").write_text(draw(theme), encoding="utf-8")
    print(f"drew {len(PLATES) * len(THEMES)} plates")


if __name__ == "__main__":
    main()
