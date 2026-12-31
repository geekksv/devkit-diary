<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/opener-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/opener-light.svg">
  <img src="figures/opener-light.svg" width="860" alt="16 · Tug of War">
</picture>
</h1>

> **Needs:** one ESP32 DevKit V1 and the phones in the room. A laptop or TV for the big screen is
> nice, not needed. No internet, no router, no app.
> **Status:** played on the board with real phones, and tested on a laptop — the rules (26 checks) and a full game driven end to
> end over the real web interface (two teams, a countdown, mashing, the rope reaching the line and
> a winner). Not yet run on the board with a real crowd.

A tug-of-war party game. The board makes its own WiFi called **TapWar**; everyone joins, the page
pops up by itself, and two teams **mash their phones** to drag the rope. First team to pull it over
their line wins. The whole screen is the battlefield — it splits red against blue and **leans
toward whoever's winning**, with sparks flying from every tap.

---

## Playing

1. Flash the board (see [Running it](#running-it)) and power it where everyone can reach it.
2. On each phone: join the WiFi **TapWar**. The game opens on its own (if not, open
   **http://192.168.4.1**).
3. Type a name, tap **Red** or **Blue** (join whichever you like — new players are auto-balanced).
4. Anyone taps **Start the war**: 3 – 2 – 1 – **GO**.
5. **Mash the screen.** Each tap pulls the rope toward your team. First to the line wins; if the
   30-second clock runs out, whoever pulled furthest wins. **Play again** keeps the teams and the
   match score.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-16-3-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-16-3-light.svg">
  <img src="figures/fig-16-3-light.svg" width="860" alt="Figure 16.3 — one round: the lobby, a 3-second countdown, then up to 30 seconds of pulling with occasional 2.5-second golden windows where taps count triple; reaching ±1000 ends it at once, otherwise the furthest pull wins when time runs out.">
</picture>
</p>

Open the page on a laptop or TV with **#tv** in the address (`http://192.168.4.1/#tv`) for a big
shared screen: the two scores, the battlefield, and the rope.

## The thing worth understanding

**Taps per player, not raw taps.** A tug of war with uneven teams would be unfair if it just counted
total taps — the bigger team always wins. So each team's pull is its taps **divided by its size**:
one determined player pulls as hard as three on the other side tapping at the same rate. The tests
check a 1-against-3 stays fair.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-16-1-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-16-1-light.svg">
  <img src="figures/fig-16-1-light.svg" width="860" alt="Figure 16.1 — the rope runs from −1000 (Red's line) to +1000 (Blue's line); with everyone tapping 10 times, one Red player pulls 20 × 10 ÷ 1 = 200 and three Blue players pull 66 each, 198 in all.">
</picture>
</p>

**No autoclickers.** A tap only counts if enough time has passed since the last one (about 28 a
second is the ceiling), so it's thumbs, not scripts. A phone claiming a thousand taps at once gets
one.

**The board is the referee.** Phones count their own taps and send the running total a few times a
second; the board is the single source of truth for the rope, the clock and the winner, and every
phone polls it. The board never trusts a phone's rope — only its taps, rate-capped.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-16-2-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-16-2-light.svg">
  <img src="figures/fig-16-2-light.svg" width="860" alt="Figure 16.2 — the phone posts how many taps it has made every 120 ms; the board caps the count to one per 35 ms since the last counted tap, moves the rope by 20 × n ÷ team size, and every phone polls /state for the result.">
</picture>
</p>

**A living background.** The screen is a canvas split by the rope: the leading team's colour fills
more of it, a glowing seam marks the tension, and each tap throws sparks in your colour. A random
**Golden Tap** window makes taps count triple for a few seconds — enough for a comeback.

> **What you learn:** that fairness is a formula you choose — divide by team size and one player
> can hold off three — and that a referee should count what players *did*, capped to what a thumb
> can do, never what they *claim* the result is.

## Endpoints

| Path | What it does |
|---|---|
| `GET /state?v=N&id=` | the whole game; `{"same":true}` when nothing changed; `id` keeps you in |
| `POST /join` | join with `name`, returns your id (auto-balanced team) |
| `POST /team` | `id`, `t` (0 red, 1 blue) in the lobby |
| `POST /start` | start a round (needs someone on each side) |
| `POST /tap` | `id`, `n` taps since last time |
| `POST /again` | back to the lobby, teams and score kept |
| `POST /leave` | `id` |

## Files

- `src/tapwar/tapwar.ino`: the board's own WiFi, the captive portal, and the web server.
- `src/tapwar/game.h`: the rules — teams, the rope, the rate cap, winning — tested on a laptop.
- `src/tapwar/tapwar_page.h`: the page — lobby, countdown, the tap battle, the winner, the big
  screen, and the reactive canvas.
- `src/tapwar/ui.h`, `improv.h`: shared helpers.
- `tools/game_test.cpp`: the rules on a laptop:
  `c++ -std=c++17 -I../src/tapwar game_test.cpp -o t && ./t`

## Running it

**From the browser:** open the [flasher](https://geekksv.github.io/devkit-diary/), plug the
board in, choose **Tug of War**, and press Flash. Then join the WiFi **TapWar** and the game
opens (or visit `http://192.168.4.1`). Add `#tv` on a laptop or TV for the big screen.

**From source:** open `src/tapwar/tapwar.ino` in the Arduino IDE, choose **ESP32 Dev Module**
with the default partition scheme, and upload. `game.h`, `tapwar_page.h`, `ui.h` and `improv.h`
must sit beside the `.ino`.

## Verified, and not

**On a laptop:**
- The rules — **26 checks**: team auto-balance and picking sides, the countdown and the clock,
  tapping and the rope, a 1-against-3 staying fair, the rate cap turning a 1000-tap burst into one,
  a side reaching the line, a time-out going to whoever's ahead, play-again, names, and a full
  lobby.
- **A full game over the real web interface** against a board simulator running the real `game.h`:
  two players joined, picked sides, started, and the faster-tapping team pulled the rope to the
  line and won.
- The page in a browser: the lobby with both teams, and the big-screen battlefield leaning toward
  the leading colour.

**On the board, with real phones:** joining **TapWar** opens the game by itself; players pick
Red and Blue; **Start the war** counts down on every phone together; mashing pulls the rope toward
the faster team; a golden moment appears mid-round; pulling over the line ends it at once with
the same winner on every phone; **Play again** keeps the teams and the match score; and the
`#tv` big screen works on a separate device.

**Found on the board, and fixed:** the countdown sat on **3** and jumped straight to GO. Each
phone asks `/state?v=N` and the board answers `"same"` until the game changes — and nothing
changes during a countdown, so the number was drawn once and never again. The round's clock had
the same flaw whenever nobody tapped. The page now runs both from the last `left` it was given.
The fix is flashed; seeing **3 → 2 → 1 → GO** on phones again is still to do.

**Not yet confirmed:** a real crowd on the board at once — how many phones tapping together the
ESP32's own network handles smoothly, and how the game feels on a busy room's worth of thumbs.

## Sources

- The captive-portal trick (own AP + a tiny DNS server so the page pops up on joining), as in
  chapter 1.
- Chapters 8 and 11 for the lobby, teams and per-round state pattern.

---

<p align="center">
<a href="../15-custom-game-controller/">← Chapter 15 · Custom Game Controller</a> · <a href="../../README.md#contents">Contents</a> · <a href="../17-draw-and-guess/">Chapter 17 · Draw and Guess →</a>
</p>
