# 17 · Draw It, They Guess

> **Needs:** one ESP32 DevKit V1 and the phones in the room. A laptop or TV for the big screen is
> nice, not needed. No internet, no router, no app.
> **Status:** written and tested on a laptop — the rules and the live-drawing relay (34 checks) and
> a full four-round match driven end to end over the real web interface (join, pick, the drawer's
> ink reaching the guessers, guessing, the reveal, the drawer rotating, a winner, play again — 42
> checks). Not yet run on the board with a real crowd.

A local **skribbl**. The board makes its own WiFi called **DrawGuess**; everyone joins, the page
pops up by itself. Each round one player is the **drawer** — they get a secret word and sketch it on
their phone, and the drawing appears **live** on everyone else's screen. The rest race to type the
word. Points for guessing (first gets the most) and for the drawer (per person who gets it).
Everyone takes a turn drawing; highest score after the last round wins.

## Playing

1. Flash **Draw & Guess** and power the board where everyone can reach it.
2. On each phone: join the WiFi **DrawGuess**. The game opens on its own (if not, open
   **http://192.168.4.1**). Type a name.
3. Anyone taps **Start the game** (needs 2+). Each round the drawer picks one of **three words** and
   sketches it — palette, brush sizes, an eraser, and clear.
4. Everyone else sees the strokes appear and types guesses. A right guess scores you and the drawer
   and is hidden from the others — they just see "Asha guessed it!" The round ends when everyone's
   got it or the timer runs out, the word is revealed, and the next player draws.
5. After everyone has drawn, the **winner** shows. **Play again** resets the scores.

Open the page on a laptop or TV with **#tv** in the address (`http://192.168.4.1/#tv`) for a big
shared screen: the drawing large, the guess feed, and the scores.

## The thing worth understanding

**A pen, turned into a few bytes.** The drawer's strokes can't be sent as pictures — that's far too
much for the chip and the little network. Instead the pen becomes a stream of tiny **ink ops**:
*move here*, *line to there*, *this colour and width*, *pen up*, *clear*. Each is three small
numbers, with the coordinates quantised to a 0–1000 grid so a point is a handful of bytes. The board
keeps the current drawing as a bounded log of these ops (about 1400 of them, cleared each round).

**"Anything since op #N?"** Every guesser's phone remembers how many ops it has drawn and keeps
asking the board for the ones after that, then replays them onto its own canvas. It's the same
incremental trick the earlier chapters use for a live list — the board never re-sends the whole
picture, only what's new. A **clear** simply drops the count, and a phone that sees the total fall
below what it has wipes its canvas and catches up from scratch.

**The board is the referee.** It holds the word, the timer, the scores and whose turn it is; it
sends the drawer the real word but every guesser only a row of blanks and the length, so the word
never travels to a phone that could peek. The drawer can't guess their own word, a correct guess is
hidden from the rest, and points fall with each person who's already got it.

## Endpoints

| Path | What it does |
|---|---|
| `GET /state?v=N&id=` | the whole round; the drawer gets the word and choices, guessers get blanks; `{"same":true}` when nothing changed |
| `GET /ink?since=N` | the ink ops after #N (a bounded chunk), to catch the canvas up |
| `POST /join` | join with `name`, returns your id |
| `POST /start` | start the game (needs 2) |
| `POST /pick` | `id`, `i` (0–2) — the drawer picks a word |
| `POST /draw` | `id`, `d` = `t,a,b;t,a,b;…` a batch of ink ops (drawer only) |
| `POST /guess` | `id`, `t` — a guess, also chat |
| `POST /again` | back to the lobby, scores reset |
| `POST /leave` | `id` |

## Files

- `src/draw/draw.ino`: the board's own WiFi, the captive portal, and the web server.
- `src/draw/game.h`: the rules **and** the ink relay — rounds, the drawer rotation, word choice,
  guess-matching, scoring, the timer, and append/fetch-since for the ink — all tested on a laptop.
- `src/draw/draw_page.h`: the page — the name gate, the lobby, the drawing canvas with its tools,
  the live guess view, the reveal, the winner, and the big screen.
- `src/draw/ui.h`, `improv.h`: shared helpers.
- `tools/game_test.cpp`: the rules and relay on a laptop:
  `c++ -std=c++17 -I../src/draw game_test.cpp -o t && ./t`

## Verified, and not

**On a laptop:**
- The rules and the ink relay — **34 checks**: joining, the drawer and choices, the word hidden
  behind blanks for guessers and real for the drawer, ink appended only by the drawer and fetched
  incrementally, a clear resetting the log, a correct guess scoring the guesser and the drawer and
  staying hidden, a wrong guess as chat, no double-scoring, the drawer unable to guess, the round
  revealing when everyone's got it, the drawer rotating, a full game to the winner, the timer ending
  an un-guessed round, the ink log staying bounded, and names.
- **A full four-round match over the real web interface** against a board simulator running the real
  `game.h` — **42 checks**: four players joined and started, and each round the drawer picked a word,
  its ink reached a guesser through `/ink`, guessers saw only blanks, a wrong guess was refused and
  the right one revealed the round, the drawer rotated to a fresh player each time, the match reached
  a winner with real scores, and play-again returned to an empty lobby.
- The page in a browser: the canvas, the palette and tools for the drawer, and the live replay on a
  second phone.

**Not yet confirmed:** a real crowd on the board at once — how many phones drawing and guessing
together the ESP32's own network carries smoothly, and how the drawing lag feels across a busy room.

## Sources

- The captive-portal trick (own AP + a tiny DNS server so the page pops up on joining), as in
  chapter 1.
- The incremental "what's new since N" relay, as in the live-list chapters.
- Chapters 8, 11 and 16 for the lobby, turns and per-round state.
