# 16 · Mash to Win

> **Needs:** one ESP32 DevKit V1 and the phones in the room. A laptop or TV for the big screen is
> nice, not needed. No internet, no router, no app.
> **Status:** written and tested on a laptop — the rules (26 checks) and a full game driven end to
> end over the real web interface (two teams, a countdown, mashing, the rope reaching the line and
> a winner). Not yet run on the board with a real crowd.

A tug-of-war party game. The board makes its own WiFi called **TapWar**; everyone joins, the page
pops up by itself, and two teams **mash their phones** to drag the rope. First team to pull it over
their line wins. The whole screen is the battlefield — it splits red against blue and **leans
toward whoever's winning**, with sparks flying from every tap.

## Playing

1. Flash **Tap War** and power the board where everyone can reach it.
2. On each phone: join the WiFi **TapWar**. The game opens on its own (if not, open
   **http://192.168.4.1**).
3. Type a name, tap **Red** or **Blue** (join whichever you like — new players are auto-balanced).
4. Anyone taps **Start the war**: 3 – 2 – 1 – **GO**.
5. **Mash the screen.** Each tap pulls the rope toward your team. First to the line wins; if the
   30-second clock runs out, whoever pulled furthest wins. **Play again** keeps the teams and the
   match score.

Open the page on a laptop or TV with **#tv** in the address (`http://192.168.4.1/#tv`) for a big
shared screen: the two scores, the battlefield, and the rope.

## The thing worth understanding

**Taps per player, not raw taps.** A tug of war with uneven teams would be unfair if it just counted
total taps — the bigger team always wins. So each team's pull is its taps **divided by its size**:
one determined player pulls as hard as three on the other side tapping at the same rate. The tests
check a 1-against-3 stays fair.

**No autoclickers.** A tap only counts if enough time has passed since the last one (about 28 a
second is the ceiling), so it's thumbs, not scripts. A phone claiming a thousand taps at once gets
one.

**The board is the referee.** Phones count their own taps and send the running total a few times a
second; the board is the single source of truth for the rope, the clock and the winner, and every
phone polls it. The board never trusts a phone's rope — only its taps, rate-capped.

**A living background.** The screen is a canvas split by the rope: the leading team's colour fills
more of it, a glowing seam marks the tension, and each tap throws sparks in your colour. A random
**Golden Tap** window makes taps count triple for a few seconds — enough for a comeback.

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

**Not yet confirmed:** a real crowd on the board at once — how many phones tapping together the
ESP32's own network handles smoothly, and how the game feels on a busy room's worth of thumbs.

## Sources

- The captive-portal trick (own AP + a tiny DNS server so the page pops up on joining), as in
  chapter 1.
- Chapters 8 and 11 for the lobby, teams and per-round state pattern.
