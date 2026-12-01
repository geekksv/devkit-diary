# 15 · The Controller You Invent

> **Needs:** one ESP32 DevKit V1 on your home WiFi, a phone, and a PC with Bluetooth.
> **Status:** running on the board and verified on hardware — the board pairs to a Mac over
> Bluetooth and is recognised as a real HID device, and the phone → WebSocket → board → Bluetooth
> pipe carries input end to end. The input→HID logic and the full phone-to-report path are also
> covered by laptop tests (figures below).

Turn your phone into a **build-your-own game controller** for any PC. You design the controller
yourself — drag on buttons, sticks, a d-pad, a trackpad, a tilt pad, and map each to whatever you
like — and the board makes it real: to the PC it looks like a plain **Bluetooth keyboard + mouse +
gamepad**. No driver, no app, nothing installed on the PC.

```
your finger ── WiFi (WebSocket) ──► ESP32 ── Bluetooth HID ──► PC game
```

## Getting started

1. Flash **AirController** and give it your WiFi.
2. On the PC: **Bluetooth settings → Add device → "AirController"**. It pairs like any controller.
3. On the phone: open **http://air.local**, turn it landscape. It starts **empty** — this is
   *your* controller, so you build it.

## Building your controller

Tap **Edit**:

- **Add widgets** from the bar: buttons, a d-pad, analog sticks, a trackpad, a tilt-steer pad.
  They drop into free space; drag to move, drag the corner to resize (they snap to a grid).
- **Map a button by pressing the key you want.** Tap the button's pencil, tap **"press a key"**,
  then press that key — on the phone's keyboard, or on a laptop if you're building there. Quick
  chips cover the keys a phone can't type (arrows, Space, Shift…), plus gamepad buttons (A/B/X/Y,
  L/R…) and mouse clicks.
- **D-pads** send WASD, arrows, or a real gamepad d-pad; **sticks** act as an analog stick or as
  WASD; the **trackpad** moves the mouse (tap to click, two fingers to scroll); the **tilt pad**
  steers with the phone's motion sensor.
- **Turbo** makes any button auto-repeat. Each widget shows what it's mapped to, in its own colour.
- **Save, switch and share:** layouts live on the board; **Share** gives a code another phone can
  **Import**. Keep one per game.

Multi-touch throughout — move, jump and shoot at once — with a haptic buzz, a keep-awake lock and
fullscreen.

## How it works

**Why the board is needed.** A phone can't tell a PC "I'm a game controller" — browsers have no
such power — and you don't want to install anything on the PC. The ESP32 bridges the gap: it speaks
**WiFi** to the phone and, to the PC, presents itself over **Bluetooth** as a standard HID device.
Every PC accepts HID with no driver, exactly like plugging in an Xbox controller.

**A dumb board, a smart phone.** The phone owns the layout and decides what each widget *means*; it
sends the board tiny **intents** — a few bytes like `k 44 1` (hold the Space key) or `a 2 114`
(right stick to +114). The board (`pad.h`) turns that stream into the three HID reports the PC
reads — keyboard, mouse, gamepad — and notifies them over Bluetooth. Keeping the board simple makes
it fast and makes the logic testable on a laptop.

**WebSockets, not web requests.** A controller sends many updates a second (an analog stick never
stops). A fresh HTTP request each time would be far too slow, so the taps ride one open
**WebSocket** — a few bytes each way, a few milliseconds.

**Nothing sticks.** A held key only works if its release reliably arrives, so the board releases
everything on connect, on each fresh page load, and when the phone page closes (the page pings a
`/release` endpoint as it leaves). That keeps a dropped touch from jamming a key down on the PC.

**The honest latency.** Round trip is WiFi (~10 ms) plus Bluetooth (~10 ms), and the analog sends
are coalesced and throttled so the link never floods. It's great for platformers, racing,
emulators, strategy and casual games; it is **not** built for competitive first-person shooters —
the two radios share one chip.

## Endpoints

| Path | What it does |
|---|---|
| WebSocket `:81/ws` | the controller intents (the little language is documented in `pad.h`) |
| `GET /status` | is the PC paired, and how many intents have arrived |
| `GET /layouts` · `GET /layout?name=` · `POST /layout` · `GET /dellayout?name=` | the saved layouts |
| `GET /release` | release every key and button (called by the page as it closes) |

## Files

- `src/pad/pad.ino` — the Bluetooth HID device (keyboard + mouse + gamepad), the WebSocket server,
  and the flash store for your layouts.
- `src/pad/pad.h` — intents → HID reports; tested on a laptop.
- `src/pad/pad_page.h` — the controller: play mode and the layout builder.
- `src/pad/wifi_setup.h`, `improv.h`, `ui.h` — WiFi setup, shared with the other chapters.
- `tools/pad_test.cpp` — the HID logic on a laptop:
  `c++ -std=c++17 -I../src/pad pad_test.cpp -o t && ./t`

**Partition scheme:** "No OTA (2MB APP/2MB SPIFFS)" — Bluetooth plus WiFi needs the room. The web
flasher sets it.

## Verified, and not

**On hardware:**
- The board runs on `air.local`, serves the controller, and persists your saved layouts.
- A Mac pairs with it over Bluetooth and lists it as a live HID keyboard device
  (`hidutil list` shows `AirController`, VendorID 0x2e5).
- The WebSocket carries intents end to end — sending controller input increments the board's
  message count while it stays paired, with no stalls.

**On a laptop:**
- The HID state machine: keyboard (held keys, the 6-key limit, modifiers), mouse (relative moves
  drained and clamped per report), gamepad (16 buttons, 4 axes, a hat), "release everything", and
  100,000 random lines that never crash the parser — **24 checks**.
- **End to end in a browser** against a board simulator that runs the real `pad.h`: a button bound
  to a key fired that key, a stick drove the gamepad axis, and a trackpad tap produced a real mouse
  down-then-up (a single click).

**Still to tune with real play:** the exact feel of the latency under a busy WiFi, and the touch
ergonomics of large custom layouts.

## Sources

- The ESP32 core's own `BLEHIDDevice` and Server_Gamepad example for the Bluetooth HID pattern.
- The USB-HID report descriptors for a boot keyboard, a relative mouse, and a gamepad with a hat.
- ESP-IDF's `esp_http_server` WebSocket support for the low-latency input pipe.
