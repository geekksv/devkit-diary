"""Build the flipbook: the whole of devkit-diary as a lab notebook you turn page by page.

    python3 flipbook/build.py site/book       # what the Firmware workflow runs
    python3 flipbook/build.py /tmp/book       # anywhere, to look at it locally

It writes a static site: index.html (the flipbook), print.html (the same pages one after
another, which headless Chrome prints to devkit-diary.pdf), the stylesheet and script from
this folder, the light version of every drawing, and book-data.js — everything the pages are
made from, as one script so the book also opens from a file:// path.

This script only gathers and cleans text; it never lays out a page. Pagination happens in the
browser (book.js), so the flipbook and the PDF are cut by the same code and cannot disagree.

What it takes from where:
  - the front matter: the front page's Foreword, How to read this book, Before you begin and
    Colophon (README.md);
  - each chapter: its README, with the opener picture lifted out, the Needs/Status card lifted
    out for the chapter's first page, the footer navigation dropped, and every picture turned
    into a <figure> of its light drawing with the alt text as the caption;
  - radios per chapter: scripts/plates.py; flasher ids: workbench/projects.json;
  - the glossary: glossary.json here, with each term's chapters found by searching the text;
  - the endpoint index: every `/path` in a chapter's tables.
"""

import html
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
from plates import CHAPTERS  # noqa: E402

REPO = "https://github.com/geekksv/devkit-diary/blob/main/"
STATIC = ["index.html", "print.html", "book.css", "book.js", "grid.svg", "vendor"]

# What each chapter's Status line says, as a stamp. Kept by hand: a stamp is a claim, and a
# keyword guess must never be the thing that makes it.
STAMP = {**{n: "hardware" for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16)},
         **{n: "laptop" for n in (10, 11, 13, 17, 19)},
         12: "partly", 18: "progress"}

PICTURE = re.compile(
    r'(?:<p align="center">\s*|<div align="center">\s*(?:<br>\s*)?)?'
    r'<picture>.*?<img src="([^"]+)"[^>]*?alt="([^"]*)"[^>]*>\s*</picture>'
    r'(?:\s*</p>|\s*</div>)?', re.S)
OPENER = re.compile(r'<h1 align="center">\s*<picture>.*?<img src="([^"]+)"[^>]*?alt="([^"]*)"'
                    r'[^>]*>\s*</picture>\s*</h1>', re.S)
FOOTER = re.compile(r"\n---\s*\n+<p align=\"center\">\s*<a href=.*?</p>\s*$", re.S)


class Images:
    """Copies each drawing once, as its light version, and remembers its size."""

    def __init__(self, out):
        self.out = out
        self.seen = {}

    def add(self, src: pathlib.Path):
        src = pathlib.Path(str(src).replace("-dark.svg", "-light.svg"))
        if src in self.seen:
            return self.seen[src]
        rel = src.relative_to(ROOT)
        name = "img/" + "-".join(rel.parts[-3:] if rel.parts[0] == "chapters" else rel.parts[-1:])
        name = re.sub(r"^img/(\d\d)-[^-]+(?:-[^-]+)*?-figures-", r"img/\1-", name) \
            if rel.parts[0] == "chapters" else name
        dest = self.out / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        head = src.read_text(encoding="utf-8")[:400]
        w = re.search(r'width="(\d+)"', head)
        h = re.search(r'height="(\d+)"', head)
        self.seen[src] = (name, int(w.group(1)) if w else 900, int(h.group(1)) if h else 400)
        return self.seen[src]


def figures(text, base, images, cls="taped"):
    def sub(m):
        name, w, h = images.add((base / m.group(1)).resolve())
        alt = m.group(2)
        cap = alt.split(" — ", 1)
        label = cap[0] if len(cap) == 2 else ""
        body = cap[1] if len(cap) == 2 else alt
        num = f'<b>{label}</b> ' if label else ""
        return (f'\n\n<figure class="{cls}"><img src="{name}" width="{w}" height="{h}" alt="{esc(alt)}">'
                f'<figcaption>{num}{esc(body)}</figcaption></figure>\n\n')
    return PICTURE.sub(sub, text)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def links(text, base, folders):
    """Chapter links jump inside the book; in-page anchors become plain text; files go to GitHub."""
    def sub(m):
        label, target = m.group(1), m.group(2)
        if target.startswith(("http:", "https:", "mailto:")):
            return m.group(0)
        if target.startswith("#"):
            return label
        path = (base / target.split("#")[0]).resolve()
        for n, folder in folders.items():
            if path in (folder, folder / "README.md"):
                return f"[{label}](#ch-{n})"
        if path in (ROOT, ROOT / "README.md"):
            return f"[{label}](#contents)"
        try:
            return f"[{label}]({REPO}{path.relative_to(ROOT).as_posix()})"
        except ValueError:
            return label
    return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", sub, text)


def html_links(text, base, folders):
    """The same for <a href> left in raw HTML."""
    def sub(m):
        target = m.group(1)
        if target.startswith(("http:", "https:", "#", "mailto:")):
            return m.group(0)
        path = (base / target.split("#")[0]).resolve()
        for n, folder in folders.items():
            if path in (folder, folder / "README.md"):
                return f'href="#ch-{n}"'
        try:
            return f'href="{REPO}{path.relative_to(ROOT).as_posix()}"'
        except ValueError:
            return m.group(0)
    return re.sub(r'href="([^"]+)"', sub, text)


def front_matter(images, folders):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    sections = re.split(r"(?m)^(?=## )", text)
    out = []
    for key, title in (("## Foreword", "Foreword"), ("## How to read this book", "How to read this book"),
                       ("## Before you begin", "Before you begin"), ("## Colophon", "Colophon")):
        s = next(x for x in sections if x.startswith(key))
        s = s.split("\n", 1)[1]
        s = re.sub(r"\n---\s*$", "\n", s.strip())
        s = figures(s, ROOT, images, cls="plate")
        s = re.sub(r'<div align="center">(?:(?!<figure).)*?</div>', "", s, flags=re.S)
        s = links(s, ROOT, folders)
        out.append({"title": title, "md": s.strip()})
    return out


def card(text):
    """Lift the '> **Needs:** … > **Status:** … > **What you learn:** …' card off a chapter's top."""
    m = re.match(r"\s*((?:>.*\n)+)", text)
    if not m:
        return {}, text
    joined = " ".join(l[1:].strip() for l in m.group(1).splitlines())
    parts = re.split(r"\*\*(Needs|Status|What you learn):\*\*", joined)
    found = {k.lower(): v.strip() for k, v in zip(parts[1::2], parts[2::2])}
    return ({"needs": found.get("needs", ""), "status": found.get("status", ""),
             "learn": found.get("what you learn", "")}, text[m.end():])


def chapter(n, folder, images, folders, radios, flash):
    text = (folder / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    m = OPENER.search(text)
    svg, tagline, title = "", "", folder.name
    if m:
        # The opener goes in inline: the notebook frames only its picture (<g class="picto">)
        # as a taped photo, and writes its tagline underneath by hand.
        src = (folder / m.group(1).replace("-dark.svg", "-light.svg")).resolve()
        svg = re.sub(r"^<\?xml[^>]*>\s*", "", src.read_text(encoding="utf-8"))
        t = re.search(r'<g class="tagline"><text[^>]*>(.*?)</text>', svg, re.S)
        tagline = html.unescape(t.group(1)) if t else ""
        title = m.group(2).split(" · ", 1)[-1]
        text = text[m.end():]
    info, text = card(text.lstrip())
    text = FOOTER.sub("\n", text)
    text = figures(text, folder, images)
    text = links(text, folder, folders)
    text = html_links(text, folder, folders)
    text = re.sub(r"^\s*---\s*\n", "", text.lstrip())
    return {"n": n, "title": title, "svg": svg, "tagline": tagline, "radios": radios, "flash": flash,
            "stamp": STAMP.get(n, "laptop"), **info, "md": text.strip()}


def endpoints(folders):
    found = {}
    row = re.compile(r"^\|\s*`(?:(GET|POST|PUT|DELETE|OPTIONS)\s+)?(/[^`\s?]*)[^`]*`", re.M)
    for n, folder in folders.items():
        for m in row.finditer((folder / "README.md").read_text(encoding="utf-8")):
            found.setdefault(m.group(2), set()).add(n)
    return [{"path": p, "chapters": sorted(c)} for p, c in sorted(found.items())]


def glossary(folders):
    terms = json.loads((HERE / "glossary.json").read_text(encoding="utf-8"))
    texts = {n: (f / "README.md").read_text(encoding="utf-8") for n, f in folders.items()}
    out = []
    for t in terms:
        rx = re.compile(t["find"])
        out.append({"term": t["term"], "def": t["def"],
                    "chapters": [n for n, s in texts.items() if rx.search(s)]})
    return sorted(out, key=lambda t: t["term"].lower())


def main(argv):
    if len(argv) != 1:
        sys.exit("usage: flipbook/build.py OUTDIR")
    out = pathlib.Path(argv[0]).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    images = Images(out)
    folders = {int(p.name[:2]): p for p in sorted((ROOT / "chapters").iterdir()) if p.is_dir()}
    radios = {n: r.split() for n, _, r in CHAPTERS}
    images.add(ROOT / "assets" / "plate-map-light.svg")     # Plate II, on the contents spread
    projects = json.loads((ROOT / "workbench" / "projects.json").read_text(encoding="utf-8"))
    projects = projects if isinstance(projects, list) else projects["projects"]
    flash = {p["chapter"]: p["id"] for p in projects}

    book = {
        "title": "devkit-diary",
        "subtitle": "What one ESP32 can do with nothing attached to it",
        "author": "Keshav Kumar",
        "flasher": "https://geekksv.github.io/devkit-diary/",
        "repo": "https://github.com/geekksv/devkit-diary",
        "front": front_matter(images, folders),
        "chapters": [chapter(n, f, images, folders, radios.get(n, []),
                             flash.get(f"chapters/{f.name}")) for n, f in folders.items()],
        "glossary": glossary(folders),
        "endpoints": endpoints(folders),
    }
    (out / "book-data.js").write_text("window.BOOK = " + json.dumps(book, ensure_ascii=False) + ";\n",
                                      encoding="utf-8")
    for name in STATIC:
        (shutil.copytree if (HERE / name).is_dir() else shutil.copyfile)(HERE / name, out / name)
    words = sum(len(re.findall(r"\w+", c["md"])) for c in book["chapters"])
    print(f"flipbook: {len(book['chapters'])} chapters, {len(images.seen)} drawings, "
          f"~{words:,} words, {len(book['glossary'])} glossary terms, "
          f"{len(book['endpoints'])} endpoints -> {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
