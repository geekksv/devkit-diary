"""Stitch the front page and every chapter into one manuscript: book/devkit-diary.md.

The repo is written for GitHub: pictures switch between light and dark, chapters link to each
other by folder, and every page ends in a row of next/previous links. A book needs none of
that. This writes a single Markdown file that a typesetter (Pandoc, for one) can turn into an
EPUB or a PDF:

    python scripts/book.py
    pandoc book/devkit-diary.md -o devkit-diary.epub --resource-path=.
    pandoc book/devkit-diary.md -o devkit-diary.pdf  --resource-path=. --pdf-engine=xelatex

What it changes, and nothing else:
  - each <picture> becomes a plain image of its light version, its alt text as the caption;
  - a chapter's opener heading becomes "# N · Title", with the opener drawn beneath it;
  - the footer navigation and the front page's link row are dropped;
  - links between chapters become links to the chapter's heading inside the book;
  - image and file paths are rewritten to be relative to the repo root.

The front matter is the front page's Foreword, How to read this book, Before you begin and
Colophon. Its Contents is dropped: the typesetter makes a real table of contents.
book/ is a build product and is not committed.
"""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "book" / "devkit-diary.md"

PICTURE = re.compile(
    r'(?:<p align="center">\s*|<div align="center">\s*(?:<br>\s*)?)?'
    r"<picture>.*?<img src=\"([^\"]+)\"[^>]*?alt=\"([^\"]*)\"[^>]*>\s*</picture>"
    r"(?:\s*</p>|\s*</div>)?",
    re.S)
OPENER_H1 = re.compile(r'<h1 align="center">\s*(<picture>.*?</picture>)\s*</h1>', re.S)
FOOTER = re.compile(r"\n---\s*\n+<p align=\"center\">\s*<a href=.*?</p>\s*$", re.S)


def light(src):
    return src.replace("-dark.svg", "-light.svg")


def images(text, base):
    def sub(m):
        src = light(m.group(1))
        if not src.startswith(("http:", "https:", "/")):
            src = (base / src).relative_to(ROOT).as_posix()
        return f"\n![{m.group(2)}]({src})\n"
    return PICTURE.sub(sub, text)


def links(text, base, slugs):
    """Chapter-to-chapter links point at the chapter's heading; other relative links go to root."""
    def sub(m):
        label, target = m.group(1), m.group(2)
        if target.startswith(("http:", "https:", "#", "mailto:")):
            return m.group(0)
        path = (base / target.split("#")[0]).resolve()
        for n, folder in slugs.items():
            if path == folder or path == folder / "README.md":
                return f"[{label}](#chapter-{n})"
        if path == ROOT / "README.md" or path == ROOT:
            return f"[{label}](#foreword)"
        try:
            return f"[{label}]({path.relative_to(ROOT).as_posix()})"
        except ValueError:
            return m.group(0)
    return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", sub, text)


def front_matter(slugs):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    sections = re.split(r"(?m)^(?=## )", text)
    keep = [s for s in sections
            if s.startswith(("## Foreword", "## How to read this book", "## Before you begin",
                             "## Colophon"))]
    out = []
    for s in keep:
        s = images(s, ROOT)
        s = re.sub(r"\n---\s*$", "\n", s.strip()) + "\n"
        s = s.replace("## Foreword", "# Foreword {#foreword}", 1)
        s = re.sub(r"(?m)^## (How to read this book|Before you begin|Colophon)", r"# \1", s)
        s = re.sub(r'<div align="center">.*?</div>', "", s, flags=re.S)
        out.append(links(s, ROOT, slugs))
    return out


def chapter(n, folder, slugs):
    text = (folder / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    m = OPENER_H1.search(text)
    if m:
        alt = re.search(r'alt="([^"]*)"', m.group(1)).group(1)
        src = re.search(r'<img src="([^"]+)"', m.group(1)).group(1)
        opener = (folder / light(src)).relative_to(ROOT).as_posix()
        text = text.replace(m.group(0), f"# {alt} {{#chapter-{n}}}\n\n![]({opener})\n", 1)
    else:
        text = re.sub(r"(?m)^# (.+)$", rf"# \1 {{#chapter-{n}}}", text, count=1)
    text = FOOTER.sub("\n", text)
    text = images(text, folder)
    return links(text.strip() + "\n", folder, slugs)


def main():
    folders = sorted(p for p in (ROOT / "chapters").iterdir() if p.is_dir())
    slugs = {int(p.name[:2]): p for p in folders}
    parts = ["---\ntitle: devkit-diary\nsubtitle: What one ESP32 can do with nothing attached to it\n"
             "author: Keshav Kumar\nlang: en\n---\n"]
    parts += front_matter(slugs)
    for n, folder in slugs.items():
        parts.append(chapter(n, folder, slugs))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n\n".join(parts), encoding="utf-8")
    words = len(re.findall(r"\w+", OUT.read_text(encoding="utf-8")))
    figs = len(re.findall(r"!\[", OUT.read_text(encoding="utf-8")))
    print(f"wrote {OUT.relative_to(ROOT)}: {len(slugs)} chapters, {figs} images, ~{words:,} words")


if __name__ == "__main__":
    main()
