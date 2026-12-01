# 16 · Morse

> **Needs:** one ESP32 DevKit V1 and a phone.
> **Status:** written and tested on a laptop. The Morse both ways (1,111 checks, including 200
> words keyed with human wobble), and the real page in a browser against a laptop build of the
> board. Not yet run on the board itself.

The board's blue LED talks Morse and its BOOT button listens. Type a word on your phone and
watch the LED blink it. Key with BOOT, short for a dot and long for a dash, and the page shows
the letters you keyed. **Practice** blinks a random letter for you to key back, and keeps score.

## Using it

Open **http://morse.local**. On start, the LED blinks "HI", so you know it works.

- **Send and key:**
  - Type up to 48 characters and tap **Blink it**. The page lights up each letter as the LED
    sends it.
  - Press BOOT to key. Pause to end a letter, and pause longer for a space.
  - While you key, the LED follows the button, like the light on a real telegraph key.
- **Practice:** the LED blinks one letter. Key it back on BOOT. Right adds to your streak, and
  the next letter comes by itself. **Blink again** repeats the letter.
- **Speed:** 5 to 25 words a minute. It sets both the sending and how your keying is read. Start
  at 10. The board remembers it.

## The thing worth understanding

**Morse timing is in units.** A dot is 1 unit and a dash is 3. The gap inside a letter is 1,
between letters 3, and between words 7. At W words a minute a unit is 1200/W ms. The standard
word "PARIS" is exactly 50 units, which is what "words a minute" means.

**Reading a human.** Nobody keys exactly, so the board decides by halfway marks:
- a press shorter than 2 units is a dot, longer is a dash;
- quiet for 2 units ends a letter;
- quiet for 5 units ends a word.

The tests key 200 words with every press and gap up to 25% off, and every one decodes.

## Endpoints

| Path | What it does |
|---|---|
| `GET /state?v=N` | What's being sent, what was keyed, the practice score |
| `POST /send` | Blinks `text` |
| `POST /stop` | Stops sending |
| `POST /speed` | Sets `wpm` (5 to 25) |
| `POST /clear` | Clears what was keyed |
| `POST /mode` | `m=free` or `m=practice` |
| `POST /again` | Practice: blinks the same letter again |

## Files

- `src/morse/morse.ino`: the LED, the button, WiFi and the web server.
- `src/morse/morse.h`: the Morse table, sending, keying and practice, testable on a laptop.
- `src/morse/morse_page.h`: the page, with a chart of all the codes.
- `src/morse/wifi_setup.h`, `improv.h`, `ui.h`: WiFi setup, shared with chapters 7 to 15.
- `tools/morse_test.cpp`: `c++ -std=c++17 -I../src/morse morse_test.cpp -o t && ./t`

## Verified, and not

**On a laptop:**
- Every code is unique and round-trips.
- "SOS" blinks with exact standard timing, and "PARIS" takes 43 units plus the word gap at every
  speed.
- Clean and wobbly keying both decode. Unknown patterns become `?`, and bounces under 15 ms are
  ignored.
- Practice scoring, streaks and the best streak.
- The page in Chrome: sending SOS letter by letter, keying SOS on the (simulated) button, a
  practice letter answered right, and changing the speed.

**Not yet confirmed:** keying on the real BOOT button, which may need the 8 ms debounce tuned.
