"""Build the notebook: devkit-diary as a short lab notebook you flip through, two pages a chapter.

    python3 flipbook/build.py site/book       # what the Firmware workflow runs
    python3 flipbook/build.py /tmp/book       # anywhere, to look at it locally

Every chapter is one spread. The left page is its opener: number, title, the opener's picture
taped in with its tagline, what you need, and a stamp for where it was tested. The right page is
a synopsis: what it is, how it works in three lines, what you learn, how to try it, and a
ribbon to the flasher. The full chapter stays on GitHub, a tap away.

Writes a static site: index.html (the flipbook), print.html (the same pages one after another,
which headless Chrome prints to devkit-diary.pdf), the stylesheet, script and libraries from
this folder, and book-data.js — everything the pages are made from, as one script so the book
also opens from a file:// path.

Where each piece comes from:
  - synopses.json, front.json  — written for the notebook (this folder);
  - title, opener picture and tagline, Needs, What you learn — each chapter's README and opener;
  - radios — scripts/plates.py; flasher id and "try it" line — workbench/projects.json;
  - the stamp — STAMP below, kept by hand: a stamp is a claim, never a keyword guess.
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

REPO = "https://github.com/geekksv/devkit-diary/tree/main/"
STATIC = ["index.html", "print.html", "book.css", "book.js", "grid.svg", "vendor"]
PLATES = ["plate-map-light.svg", "plate-one-board-light.svg"]

STAMP = {**{n: "hardware" for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16)},
         **{n: "laptop" for n in (10, 11, 13, 17, 19)},
         12: "partly", 18: "progress"}

OPENER = re.compile(r'<h1 align="center">\s*<picture>.*?<img src="([^"]+)"[^>]*?alt="([^"]*)"', re.S)


def field(text, label):
    """A '> **Label:** …' line from a chapter, joined across its continuation lines."""
    m = re.search(r"^> \*\*" + re.escape(label) + r":\*\*(.*(?:\n>(?! \*\*).*)*)", text, re.M)
    return re.sub(r"\s*\n>\s*", " ", m.group(1)).strip() if m else ""


def chapter(n, folder, radios, project, synopsis):
    text = (folder / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    m = OPENER.search(text)
    if not m:
        sys.exit(f"{folder.name}: no opener picture")
    src = (folder / m.group(1).replace("-dark.svg", "-light.svg")).resolve()
    svg = re.sub(r"^<\?xml[^>]*>\s*", "", src.read_text(encoding="utf-8"))
    t = re.search(r'<g class="tagline"><text[^>]*>(.*?)</text>', svg, re.S)
    if not synopsis or not synopsis.get("story") or len(synopsis.get("how", [])) != 3:
        sys.exit(f"{folder.name}: synopses.json needs a story and three 'how' lines")
    return {
        "n": n, "title": m.group(2).split(" · ", 1)[-1], "svg": svg,
        "tagline": html.unescape(t.group(1)) if t else "",
        "needs": field(text, "Needs"), "learn": field(text, "What you learn"),
        "radios": radios, "stamp": STAMP.get(n, "laptop"),
        "flash": project.get("id"), "try": project.get("after", ""),
        "full": REPO + folder.relative_to(ROOT).as_posix(),
        **synopsis,
    }


def main(argv):
    if len(argv) != 1:
        sys.exit("usage: flipbook/build.py OUTDIR")
    out = pathlib.Path(argv[0]).resolve()
    if out.exists():
        shutil.rmtree(out)
    (out / "img").mkdir(parents=True)
    for name in PLATES:
        shutil.copyfile(ROOT / "assets" / name, out / "img" / name)

    folders = {int(p.name[:2]): p for p in sorted((ROOT / "chapters").iterdir()) if p.is_dir()}
    radios = {n: r.split() for n, _, r in CHAPTERS}
    projects = json.loads((ROOT / "workbench" / "projects.json").read_text(encoding="utf-8"))
    projects = projects if isinstance(projects, list) else projects["projects"]
    by_folder = {p["chapter"]: p for p in projects}
    synopses = json.loads((HERE / "synopses.json").read_text(encoding="utf-8"))

    book = {
        "title": "devkit-diary",
        "subtitle": "What one ESP32 can do with nothing attached to it",
        "author": "Keshav Kumar",
        "flasher": "https://geekksv.github.io/devkit-diary/",
        "repo": "https://github.com/geekksv/devkit-diary",
        "front": json.loads((HERE / "front.json").read_text(encoding="utf-8")),
        "chapters": [chapter(n, f, radios.get(n, []), by_folder.get(f"chapters/{f.name}", {}),
                             synopses.get(str(n))) for n, f in folders.items()],
    }
    (out / "book-data.js").write_text("window.BOOK = " + json.dumps(book, ensure_ascii=False) + ";\n",
                                      encoding="utf-8")
    for name in STATIC:
        (shutil.copytree if (HERE / name).is_dir() else shutil.copyfile)(HERE / name, out / name)
    words = sum(len(re.findall(r"\w+", c["story"] + " ".join(c["how"]))) for c in book["chapters"])
    print(f"notebook: {len(book['chapters'])} chapters, two pages each, ~{words:,} words of synopsis -> {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
