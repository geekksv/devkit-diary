<!--
  The front page of a book, not a repo readme with chapters bolted on.

  Every image here is an SVG in assets/, drawn by a script in scripts/ and committed: the cover
  and progress bar by cover.py and progress.py, the three plates by plates.py. Nothing on this
  page is fetched from a chart service at render time.

  The book is content-complete at nineteen chapters. When a title changes, update the contents
  table below, the CHAPTERS list in scripts/plates.py, and workbench/projects.json together.
-->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/cover-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/cover-light.svg">
  <img src="assets/cover-dark.svg" width="860" alt="devkit-diary — what one ESP32 can do with nothing attached to it">
</picture>

<br><br>

<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/progress-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/progress-light.svg">
  <img src="assets/progress-dark.svg" width="720" alt="writing progress">
</picture>

<br><br>

**[⚡ Flash any chapter onto your ESP32 from the browser →](https://geekksv.github.io/devkit-diary/)**
<br><sub>Plug the board in, pick a chapter, press Flash. No Arduino IDE, nothing to install — desktop Chrome or Edge.</sub>

<br>

[Foreword](#foreword) · [Contents](#contents) · [How to read this book](#how-to-read-this-book) · [Before you begin](#before-you-begin) · [Colophon](#colophon)

</div>

---

## Foreword

Every ESP32 guide starts with a shopping list. A sensor, a display, a breadboard, jumper
wires, and then — eventually — the board itself.

This one never does. Everything in this book runs on a single ESP32 DevKit V1 with **nothing
attached to it**. No modules, no breadboard, no wires. The screen is the phone already in your
pocket; the keyboard is whichever laptop is nearest; the network is either your home WiFi or
one the board makes for itself.

That turns out to be plenty. A board that costs less than lunch can host a room full of phones
playing the same game, carry a file from a phone to a laptop, translate a conversation five
ways at once, pretend to be a Bluetooth keyboard, keep the ads off every device in the house,
or show you — honestly — what your phone talks to the moment it wakes up. None of it needs
anything you would have to buy.

What it needs is the board understood properly: its two radios, its small memory, the ways it
can be in two networks at once, and the places where it simply runs out. That is what the
nineteen chapters are really about.

<div align="center">
<br>
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/plate-one-board-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/plate-one-board-light.svg">
  <img src="assets/plate-one-board-dark.svg" width="860" alt="Plate I — one board, three ways out: a room of phones on the board's own WiFi; your home WiFi and the internet beyond it; a laptop over Bluetooth. Each lists the chapters that use it.">
</picture>
</div>

---

## Contents

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/plate-map-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/plate-map-light.svg">
  <img src="assets/plate-map-dark.svg" width="860" alt="Plate II — the nineteen chapters as tiles, each marked with the radio it uses: the board's own WiFi, your home WiFi, or Bluetooth.">
</picture>
</div>

<br>

| | Chapter | What the board does | Besides the board |
|--:|---|---|---|
| **1** | [A Room in Thin Air](chapters/01-a-room-in-thin-air/) | becomes a WiFi network that phones chat on — and forgets every word when unplugged | phones |
| **2** | [The Whole Machine, One Tap](chapters/02-the-whole-machine-one-tap/) | pairs to a laptop as a Bluetooth keyboard and drives it from a phone | a laptop, a phone |
| **3** | [The Board That Forgets](chapters/03-the-board-that-forgets/) | referees tic-tac-toe between phones, including a variant where moves vanish | phones |
| **4** | [Hiding in Plain Sight](chapters/04-hiding-in-plain-sight/) | gets hidden in the house while phones hunt it by signal strength | a power bank, phones |
| **5** | [A Duel of Dots](chapters/05-a-duel-of-dots/) | serves dots and boxes for two to four players | phones |
| **6** | [The Mirror Knows the Day](chapters/06-the-mirror-knows-the-day/) | is the brain of a smart mirror — weather, air, headlines, holidays | home WiFi, any screen |
| **7** | [Drop It, Catch It](chapters/07-drop-it-catch-it/) | sends a file between two devices with no cable, cloud or app | two devices |
| **8** | [Four Phones, One Board](chapters/08-four-phones-one-board/) | rolls the die and rules on every move of Ludo, with spectators | phones |
| **9** | [A Pet Made of WiFi](chapters/09-a-pet-made-of-wifi/) | keeps a desktop pet alive as it wanders from one computer to another | home WiFi, computers |
| **10** | [Who Else Is Here?](chapters/10-who-else-is-here/) | scans your network, names every device and tells you when a new one joins | home WiFi |
| **11** | [Tambola for a Full House](chapters/11-tambola-for-a-full-house/) | calls Tambola, deals the tickets and checks every claim | phones |
| **12** | [Nothing Lost in Translation](chapters/12-nothing-lost-in-translation/) | holds a room where everyone speaks and reads in their own language | home WiFi, phones |
| **13** | [Copy Here, Paste There](chapters/13-copy-here-paste-there/) | shares one encrypted clipboard across your computers and phones | home WiFi |
| **14** | [The Ads Stop Here](chapters/14-the-ads-stop-here/) | blocks ads for every device that joins its network — nothing to install | home WiFi |
| **15** | [The Controller You Invent](chapters/15-the-controller-you-invent/) | turns a controller you design on your phone into a real Bluetooth gamepad | home WiFi, a PC |
| **16** | [Mash to Win](chapters/16-mash-to-win/) | runs a tug-of-war where two teams mash their phones | phones |
| **17** | [Draw It, They Guess](chapters/17-draw-it-they-guess/) | relays one player's drawing live to everyone racing to guess it | phones |
| **18** | [Your Phone, Across the Room](chapters/18-your-phone-across-the-room/) | serves a secure dashboard that rings, lights and sees through your own phone | your phone |
| **19** | [What the WiFi Sees](chapters/19-what-the-wifi-sees/) | shows which apps and trackers each device reaches — names only, never contents | home WiFi |

### Three ways in

> **For a party** — 3 · 5 · 8 · 11 · 16 · 17. The board makes its own WiFi, the game page
> pops up on every phone that joins, and nobody installs anything.
>
> **For the house** — 6 · 13 · 14. Flash once, leave it plugged in behind the TV, and forget
> it is there.
>
> **To see how far one chip stretches** — 12 · 15 · 19. Live translation between phones, a
> Bluetooth gamepad you design yourself, and a gateway that tells you what your devices do
> when you are not looking.

---

## How to read this book

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="assets/plate-anatomy-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/plate-anatomy-light.svg">
  <img src="assets/plate-anatomy-dark.svg" width="860" alt="Plate III — anatomy of a chapter: Needs and Status first; what it does; how it works; running it; the thing worth understanding; limits and failures; verified, and not; sources.">
</picture>
</div>

<br>

**Chapters stand alone.** Start anywhere. Each one opens with two lines — what it **needs** and
its honest **status** — then says what it does, what the board is actually doing underneath,
the limits it runs into, and where it went wrong.

**The numbers are real.** Capacity, memory and radio figures are read out of the installed
core and its `sdkconfig` rather than repeated from a tutorial, and every chapter ends with
*Verified, and not*: which of its claims were measured on the board, and which have so far
only been tested on a laptop.

**The failures are kept.** Where a design had to be thrown away, the chapter says so and says
why — the version that was wrong is usually more instructive than the one that works. An
account where nothing goes wrong is not an account of building anything.

**The logic is tested without the board.** Each chapter keeps its rules in a plain C++ header
with no Arduino in it, so the same code that runs on the chip also runs thousands of times on
a laptop — five hundred games of dots and boxes, twenty thousand of Ludo, two thousand of
Tambola — before it ever meets a real phone.

---

## Before you begin

| You need | Notes |
|---|---|
| An **ESP32 DevKit V1** | the common 30-pin ESP32-WROOM-32 board — the one in [HARDWARE.md](HARDWARE.md) |
| A **USB data cable** | a charge-only cable is the most common reason nothing happens |
| **Desktop Chrome or Edge** | the flasher talks to the board over Web Serial, which only these support |
| Phones, laptops, a router | only what the chapter's *Needs* line asks for |

**Flashing takes three steps:**

1. Open the **[flasher](https://geekksv.github.io/devkit-diary/)** and plug the board in.
2. Pick a chapter and press **Flash**. Every chapter is prebuilt, with the right partition
   layout already chosen.
3. If the chapter uses your home WiFi, the flasher asks for it once and hands it to the board.
   Then open the address the chapter gives — usually a `.local` name or the page that pops up
   when a phone joins.

To build from source instead, open the chapter's sketch folder in `src/` and compile it for
`esp32:esp32:esp32` with the Arduino IDE or `arduino-cli`; a chapter that needs a non-default
partition scheme says so near the top.

---

## Colophon

| | |
|---|---|
| Board | ESP32 DevKit V1 — ESP32-WROOM-32, 30-pin |
| Core | arduino-esp32 3.x · *exact version pinned in [HARDWARE.md](HARDWARE.md)* |
| Flasher | every chapter prebuilt by GitHub Actions and flashed from the browser |
| Illustrations | the cover, plates and every chapter's figures are drawn by `scripts/` — `cover.py`, `plates.py`, `figures.py` — not photographed |
| Count | drawn by `scripts/progress.py`, counted from `chapters/` rather than hand-kept |
| Type | monospace throughout — a book about a dev board should not pretend otherwise |
| Licence | MIT — take any of it |

The drawing scripts need Python and nothing else:

```
python scripts/cover.py
python scripts/progress.py
python scripts/plates.py
python scripts/figures.py
```

The whole book as one manuscript — the front matter and all nineteen chapters, light figures,
no GitHub navigation — ready for Pandoc to make an EPUB or a PDF:

```
python scripts/book.py          # writes book/devkit-diary.md
pandoc book/devkit-diary.md -o devkit-diary.epub --resource-path=.
```

<div align="center">
<br>

Written in the open, one chapter at a time, by **[Keshav Kumar](https://github.com/geekksv)**.

</div>
