"""Draw each chapter's opener and figures, into chapters/<chapter>/figures/.

Every chapter gets an opener (the chapter number, title and a small pictogram, like the first
page of a chapter in a printed book) and numbered figures — Figure 1.1, 1.2, … — that show the
one or two mechanisms the chapter is really about. Light and dark versions of each, in the
palette and monospace of the cover and the plates.

Figures live beside the chapter they belong to, so a chapter folder is complete on its own:
README, sketch, and its pictures. Figures are drawn from the chapter's own numbers — read
from the sketch, the installed core or the build — never invented to look good.

    python scripts/figures.py          # every chapter with a scripts/chapters/chNN.py
    python scripts/figures.py 2        # just chapter 2
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from theme import THEMES, MONO, esc  # noqa: E402
from cover import board  # noqa: E402
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
         "eighteen", "nineteen"]


# --- shared furniture -------------------------------------------------------------------------

def svg_open(w, h, t, label):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">',
            '<defs>'
            f'<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0 L10 5 L0 10 Z" fill="{t["accent"]}"/></marker>'
            f'<marker id="am" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0 L10 5 L0 10 Z" fill="{t["mute"]}"/></marker>'
            '</defs>',
            f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>',
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="none" '
            f'stroke="{t["rule"]}"/>']


def figure(w, h, t, num, caption):
    """A numbered figure: label top-left, caption along the bottom, like a printed book."""
    o = svg_open(w, h, t, f"Figure {num} — {caption}")
    o.append(text(32, 36, f"FIGURE {num}", t, "mute", 11, spacing=3))
    o.append(f'<path d="M32 {h - 40} L{w - 32} {h - 40}" stroke="{t["rule"]}"/>')
    o.append(text(32, h - 18, caption, t, "mute", 11))
    return o


def arrow(x1, y1, x2, y2, t, key="accent", dashed=False, width=1.4):
    d = ' stroke-dasharray="4 4"' if dashed else ""
    m = "ah" if key == "accent" else "am"
    return (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{t[key]}" stroke-width="{width}" '
            f'fill="none" marker-end="url(#{m})"{d}/>')


def box(x, y, w, h, t, stroke="rule", fill="panel", rx=4, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{t[fill]}" '
            f'stroke="{t[stroke]}" stroke-width="1.2"{d}/>')


def mini_board(cx, cy, t, s=1.0):
    """A small schematic board for pictograms: outline, module, antenna."""
    w, h = 74 * s, 34 * s
    x, y = cx - w / 2, cy - h / 2
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="none" '
         f'stroke="{t["mute"]}" stroke-width="1.2"/>',
         f'<rect x="{x + 16 * s}" y="{y + 7 * s}" width="{42 * s}" height="{20 * s}" rx="2" '
         f'fill="{t["panel"]}" stroke="{t["mute"]}" stroke-width="1"/>']
    seg = " ".join(f"M{x + (44 + i * 3) * s} {y + 10 * s} L{x + (44 + i * 3) * s} {y + 16 * s}"
                   for i in range(5))
    o.append(f'<path d="{seg}" stroke="{t["accent"]}" stroke-width="1.1"/>')
    for i in range(9):
        for yy in (y + 3 * s, y + h - 3 * s):
            o.append(f'<circle cx="{x + (5 + i * 8) * s}" cy="{yy}" r="{1 * s}" '
                     f'fill="{t["faint"]}"/>')
    return "".join(o)


def opener(n, title, tagline, picto, t):
    w, h = 900, 230
    o = svg_open(w, h, t, f"Chapter {n} — {title}")
    o.append(f'<rect x="0" y="0" width="5" height="{h}" fill="{t["accent"]}"/>')
    o.append(text(48, 70, f"CHAPTER {WORDS[n].upper()}", t, "mute", 12, spacing=4))
    o.append(text(48, 150, f"{n}", t, "accent", 96, "700", spacing=-4))
    tx = 48 + 62 * len(str(n)) + 24
    o.append(text(tx, 122, title, t, "ink", 30, "700", spacing=-0.5))
    o.append(f'<path d="M{tx} 140 L{tx + 120} 140" stroke="{t["accent"]}" stroke-width="2.5"/>')
    # Grouped so other renderings (the flipbook) can lift the tagline and frame the picture alone.
    o.append(f'<g class="tagline">{text(tx, 172, tagline, t, "mute", 13)}</g>')
    o.append(f'<g class="picto">{picto(t)}</g>')
    o.append("</svg>")
    return "\n".join(o)


def lifeline(x, y1, y2, label, sub, t, ghost=False):
    key = "faint" if ghost else "ink"
    o = [box(x - 70, y1, 140, 40, t, dash=ghost, fill="bg" if ghost else "panel"),
         text(x, y1 + 18, label, t, key, 12, "700", anchor="middle"),
         text(x, y1 + 32, sub, t, "faint", 10, anchor="middle"),
         f'<path d="M{x} {y1 + 40} L{x} {y2}" stroke="{t["rule"]}" stroke-width="1.2" '
         f'stroke-dasharray="{"2 6" if ghost else "1 0"}"/>']
    return "".join(o)


def message(x1, x2, y, label, t, key="accent", note=None, dashed=False):
    o = [arrow(x1, y, x2 - (8 if x2 > x1 else -8), y, t, key, dashed)]
    mx = (x1 + x2) / 2
    o.append(text(mx, y - 8, label, t, "ink" if key == "accent" else "mute", 11,
                  anchor="middle"))
    if note:
        o.append(text(mx, y + 16, note, t, "faint", 10, anchor="middle"))
    return "".join(o)


def step(x, y, n, t):
    return (f'<circle cx="{x}" cy="{y}" r="9" fill="{t["bg"]}" stroke="{t["accent"]}"/>'
            + text(x, y + 4, str(n), t, "accent", 10, "700", anchor="middle"))


def cells(x, y, values, t, labels, hi=(), cw=70):
    o = []
    for i, (v, lab) in enumerate(zip(values, labels)):
        stroke = "accent" if i in hi else "rule"
        o.append(box(x + i * cw, y, cw - 4, 34, t, stroke=stroke))
        o.append(text(x + i * cw + (cw - 4) / 2, y + 22, v, t,
                      "accent" if i in hi else "ink", 12, "700", anchor="middle"))
        o.append(text(x + i * cw + (cw - 4) / 2, y + 50, lab, t, "faint", 9, anchor="middle"))
    return "".join(o)


# --- registry ---------------------------------------------------------------------------------
#
# Each chapter's drawings live in scripts/chapters/chNN.py, which exports FIGURES: a dict of
# {name: draw(theme_dict) -> svg}. A chapter with no module simply has no figures yet.

def chapter_figures(n):
    import importlib
    try:
        return importlib.import_module(f"chapters.ch{n:02d}").FIGURES
    except ModuleNotFoundError as e:
        if e.name == f"chapters.ch{n:02d}":
            return None
        raise


def chapter_dir(n):
    found = [p for p in (ROOT / "chapters").iterdir() if p.name.startswith(f"{n:02d}-")]
    if len(found) != 1:
        sys.exit(f"no single folder for chapter {n}")
    return found[0]


def main(argv):
    every = sorted(int(p.stem[2:]) for p in (pathlib.Path(__file__).parent / "chapters").glob("ch[0-9][0-9].py"))
    wanted = [int(a) for a in argv] or every
    count = 0
    for n in wanted:
        figs = chapter_figures(n)
        if not figs:
            sys.exit(f"chapter {n} has no scripts/chapters/ch{n:02d}.py")
        out = chapter_dir(n) / "figures"
        out.mkdir(exist_ok=True)
        for name, draw in figs.items():
            for theme in THEMES:
                (out / f"{name}-{theme}.svg").write_text(draw(THEMES[theme]), encoding="utf-8")
                count += 1
    print(f"drew {count} figures")


if __name__ == "__main__":
    sys.modules.setdefault("figures", sys.modules["__main__"])
    main(sys.argv[1:])
