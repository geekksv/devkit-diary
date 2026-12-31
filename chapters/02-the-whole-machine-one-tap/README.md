<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/opener-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/opener-light.svg">
  <img src="figures/opener-light.svg" width="860" alt="2 · The Whole Machine, One Tap">
</picture>
</h1>

> **Needs:** one ESP32 DevKit V1. A laptop to pair it to, and a phone to drive it from.
> **Status:** flashed and working. On the **Huge APP** partition (the default overflows — see
> below) it pairs to a laptop with no PIN, serves the page to a phone, and the buttons drive the
> laptop. With both radios up it boots with about **51 KB** of free heap.

Pair the board to a laptop the way you would pair any Bluetooth keyboard. From then on it can
press keys on that laptop — move slides, work the media keys, type whole sentences. The buttons
live on a web page the board serves to your phone over its own WiFi. Tap a button on the phone,
a key is pressed on the laptop.

The board is holding both radios open at once and bridging them. The phone never speaks to the
laptop; only the board does, and only as a keyboard the laptop already trusts.

---

## What makes it different from chapter 1

Chapter 1 was the board as a server: it made a network, something joined it, and the thing it
served **was** the output. The chat room is the whole of chapter 1 on one screen.

This one splits in half. The page the board serves to your phone is not the output — it is the
**control surface**, the row of buttons. The output is on a different screen entirely, the
laptop's, and the board reaches it over a different radio. The first time you watch a tab open
on your laptop because you tapped your phone, the two-radio bridge stops being a diagram and
becomes obvious.

It is also the first chapter to run WiFi and Bluetooth together — chapter 15 does it again,
as a full game controller. That is not free, and the section on coexistence below is about the
bill.

## How it works

**Two radios, one chip, at the same time.**

- **`WIFI_AP` + `WebServer` + `DNSServer`** — the same captive-portal trio as chapter 1. The
  phone joins `devkit-remote`, the page opens by itself, and every button is a `fetch` to the
  board.
- **`BLEHIDDevice`** — the board advertises itself as a Bluetooth keyboard. The laptop pairs
  it with no PIN (`ESP_IO_CAP_NONE`, "just works" bonding, exactly like a shop-bought
  keyboard), remembers it, and reconnects on its own next time.

A request lands on the board over WiFi; the board translates it to a HID report and notifies it
over Bluetooth; the laptop's input stack treats that report as a key press. Nothing on the
laptop can tell it apart from a key pressed on a real keyboard, because at the HID layer there
is nothing to tell apart.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-2-1-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-2-1-light.svg">
  <img src="figures/fig-2-1-light.svg" width="860" alt="Figure 2.1 — the phone sends POST /key over the board's WiFi; the board sends a HID report over Bluetooth LE to the laptop; underneath, one antenna is time-sliced between WiFi and Bluetooth.">
</picture>
</p>

## The thing worth understanding

The laptop accepts this board as a keyboard because **it says it is a keyboard**, and nothing
checks.

There is no step in the pairing where the laptop verifies the claim — HID has no such step, by
design, because a keyboard is the thing you would use to approve the keyboard. The device
declares a *report map* (here, "I am a keyboard, and separately a set of media keys"), the OS
files it under keyboards, and from then on it believes whatever reports arrive. The whole of
`HID_REPORT_MAP` in the sketch is the board making that declaration.

This is the same mechanism behind the standing advice never to plug in a USB stick you found in
a car park: the port cannot tell a keyboard from a storage device from a thing that is both,
because the device is the only one who says. Here it is doing something you asked for, on a
laptop you own, after a pairing you approved — but the reason it *can* is the same reason that
advice exists.

> **What you learn:** how a device declares what it is, and that nothing downstream verifies
> the claim.

## Two reports in one device

A HID device describes itself with a *report map*. This board's declares two reports:

| Report ID | What it is | Why both |
|---|---|---|
| 1 | **Keyboard** — modifier byte, a reserved byte, six key slots | arrows, letters, function keys, typed text |
| 2 | **Consumer control** — one 16-bit usage | the media keys |

They are separate on purpose. The arrow keys and letter keys are *keyboard* usages, and they
only do anything in whatever app has focus — Right Arrow moves a slide only if the slideshow is
in front. The media keys live on a different HID page, **Consumer**, and the OS routes those
system-wide: Play/Pause reaches whatever is playing, even when the browser is buried three
windows down. That is why the media row on the page is the reliable one, and the slide row is
not — it has nothing to do with Bluetooth and everything to do with which usage page the key
comes from.

## The report carries no ID — a detail that bites

Each input report here installs a **Report Reference descriptor** (`inputReport(1)` and
`inputReport(2)` in the sketch). That descriptor is where the report ID lives, so the host
learns it during enumeration. The value the board then notifies is **just the data** — eight
bytes for a key, two for a media usage — with **no report-ID byte in front**.

This is worth stating because the core's own `Server_Gamepad` example does the opposite: it
prepends the report ID into the payload. With a single gamepad and a lenient test page that
survives, because a byte of slop reads as a slightly-off joystick axis. A keyboard host is not
lenient — an extra leading byte is read as the modifier, every byte after it shifts one slot
along, and the press either does nothing or does the wrong thing. The sketch follows the spec
(and the common keyboard libraries), not the example.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-2-2-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-2-2-light.svg">
  <img src="figures/fig-2-2-light.svg" width="860" alt="Figure 2.2 — the eight-byte keyboard report: sent as data only, 4F in key 1 is Right Arrow; with a report ID 01 in front, the 01 is read as Left Ctrl and the key shifts to slot 2, giving Ctrl plus Right.">
</picture>
</p>

## Typing without a lookup table of my own

Typing a URL or a sentence means turning each character into a key position and a shift state —
`y` is usage `0x1C` with no modifier, `!` is `0x1E` with Shift. The core already ships that
table: `HIDKeyboardTypes.h` carries a 128-entry ASCII map, compiled in only when you
`#define US_KEYBOARD` first. The sketch reuses it rather than hand-rolling one, which keeps the
promise the book makes everywhere — nothing to install beyond the board support.

The limit comes with it: it is a **US layout**. Characters it cannot reach, and anything that
needs a dead key or a different physical layout, are skipped rather than mistyped. A `£` on a
UK-set laptop will not come out right, and the honest fix is a layout the board cannot know
without being told.

## The buttons

| Group | Buttons | Sends |
|---|---|---|
| **Slides** | Back · Next · Start · Black · Exit | Left/Right arrow, F5, B, Esc — *keyboard* |
| **Media** | ⏮ · ⏯ · ⏭ · Vol− · Mute · Vol+ | Consumer usages — *system-wide* |
| **Browser** | open a site · New tab · Close tab · Fullscreen | Ctrl/Cmd+T, Ctrl/Cmd+W, F11 |
| **Type** | a text box | each character, as a key press |

**The PC / Mac switch** flips exactly one thing: the command key the browser shortcuts use —
Control on a PC, Command on a Mac. Arrows and media keys are identical on both, so the switch
touches only New tab, Close tab, Fullscreen and the address-bar step of "open a site".

## "Open a site" is the flashy one, and the fragile one

Tap **YouTube** and a new tab opens on the laptop with youtube.com loading. It looks like magic
and it is held together with tape: there is no HID key for "launch the browser", so the macro
assumes a browser window is already the focused app. It presses Ctrl/Cmd+T — which puts the
cursor in the address bar on every major browser — waits 300 ms for that to land, types the
address, and presses Enter.

If the focused app is not a browser, it types the address into whatever is. The pause is a
guess that is usually right and occasionally too short. This is kept, not hidden, because it is
the honest shape of the trick: a keyboard can only press keys, and "open a site" is a little
play performed on the assumption that the stage is set.

## Coexistence: the bill for two radios

WiFi and Bluetooth share one antenna and one 2.4 GHz front end. Running both means the radio is
time-sliced between them, which the core supports because it is compiled with
`CONFIG_ESP_COEX_SW_COEXIST_ENABLE=y` — you can read that flag out of the installed
`sdkconfig`. Without it, bringing up the second radio would fail outright.

With it, both run, but neither gets the whole radio. In practice:

- The control page feels a touch less instant than chapter 1's chat, because serving your phone
  and notifying the laptop are taking turns on the same hardware.
- It is one of the **heaviest sketches in the book** for memory. The free heap at boot is
  printed on the serial line on purpose — it is the first number to watch if the board starts
  rebooting under load, and the one figure here that only a flash can fill in, since it is a
  run-time measurement rather than something the compiler reports. Measured: **about 51 KB**
  (50,828 to 51,012 bytes over three boots). The compiler's 258 KB is what is left after the
  globals; the two stacks take most of it the moment they start.

An honest chapter about a board doing two things it was not quite built to do at once has to
include the cost, not just the trick.

## It does not fit the default partition — and that is the first lesson of the build

The very first time this compiled, it failed, and not for a bug:

```
Sketch uses 1710515 bytes (130%) of program storage space. Maximum is 1310720 bytes.
Sketch too big
```

Nothing is wrong with the code — there is simply too much of it. The Bluetooth stack
(Bluedroid) and the full WiFi stack are *both* linked in, and together the binary is about
**1.71 MB**. The board's default partition layout — "Default 4MB with spiffs" — gives the
application only **1.31 MB**, because it reserves the rest for a second copy for over-the-air
updates and a filesystem. Chapter 1 fits inside that with room to spare. This is the first
chapter that does not, and the reason is exactly the two-radios trick the chapter is about: you
pay for the second stack in flash whether you like it or not. It will not be the last —
chapters 10, 14 and 15 each choose a different table for reasons of their own.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-2-3-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-2-3-light.svg">
  <img src="figures/fig-2-3-light.svg" width="860" alt="Figure 2.3 — the 4 MB flash under two partition tables: Default gives app0 1.25 MB and the 1.71 MB sketch overflows it; Huge APP gives app0 3 MB and the 1.70 MB sketch fills 53%.">
</picture>
</p>

The fix is a board menu, not a code change. **Tools → Partition Scheme → "Huge APP (3MB No OTA
/ 1MB SPIFFS)"** hands the application 3 MB by giving up the OTA slot this sketch was never
going to use. With that selected the binary reports **1,695,403 bytes — 53% of 3 MB** —
and global variables sit at 19% of RAM, leaving about 258 KB for the stacks and buffers the two
radios need at run time. Giving up OTA is the honest trade: a remote you reflash over USB does
not need the ability to update itself wirelessly.

> **What you learn:** that "it compiled" and "it fits" are two different questions, and that the
> partition table is a real decision, not a default to ignore.

## Endpoints

| | Method | Takes | Does |
|---|---|---|---|
| `/` | GET | — | the control page; also served for any unknown path, so portal probes work |
| `/state` | GET | — | `{ble, stations, heap, up}` — is a laptop connected, and board health |
| `/key` | POST | `k`, `os` | one named action — slide, media or browser key |
| `/type` | POST | `x` | types the text onto the laptop |
| `/open` | POST | `u`, `os` | new tab, type the address, Enter |

Every action that reaches the laptop first checks a host is connected; with none, it answers
`{ok:false, err:"noble"}` and the page shows **no laptop paired** rather than tapping into
nothing. The page polls `/state` so that pill stays honest even if the laptop wanders out of
range.

## Limits

- **Pair it to one laptop at a time.** It bonds with whoever pairs it; point it somewhere else
  and you re-pair. That is how a single keyboard behaves.
- **US keyboard layout only** — see the typing section. Non-US characters are skipped.
- **"Open a site" assumes a browser is focused.** It is a macro, not a protocol.
- **No encryption of the control page.** Anyone on the board's WiFi can drive the laptop.
  Set `AP_PASS` to 8+ characters if the room is not yours.

## Running it

**From the browser:** open the [flasher](https://geekksv.github.io/devkit-diary/), plug the
board in, choose **The Whole Machine, One Tap**, and press Flash. The flasher already uses the
Huge APP partition table.

**From source:** open `src/remote/remote.ino` in the Arduino IDE, choose **ESP32 Dev Module**,
and set **Tools → Partition Scheme → "Huge APP (3MB No OTA / 1MB SPIFFS)"**, or the build
overflows the default partition (see above). `ui.h` must sit beside the `.ino`.

Then:

1. On the **laptop**: Bluetooth settings → add device → pick **devkit-remote**. It pairs with
   no PIN.
2. On the **phone**: join the WiFi **devkit-remote**; the page should open by itself, or visit
   `http://192.168.4.1`.
3. The page's top-left pill turns green when the laptop is connected. Tap away.

Serial at 115200 prints both names and the free heap on boot.

## Verified, and not

The HID report map, the two-report (keyboard + consumer) split, the report-reference descriptor
behaviour that keeps the report ID out of the payload, the bundled `US_KEYBOARD` ASCII table,
and the coexistence flag were all read out of the installed core (3.3.11). The sketch compiles
against it for ESP32 Dev Module — overflowing the default partition at 1.71 MB and fitting Huge
APP at 53% of 3 MB, both found by compiling, not guessed.

Then it was flashed. **Confirmed on hardware:** the "just works" pairing is accepted with no
PIN prompt, the laptop files the board under keyboards, the phone gets the page over the board's
WiFi, and the buttons move slides, work the media keys, open a site and type onto the laptop —
all with both radios up at once. The **free heap at boot** is measured too: 50,828, 51,008 and
51,012 bytes over three boots of the same build, read off the serial line (core 3.3.11, Huge APP).

## Sources

- [HID over GATT (HOGP) — report reference descriptors](https://www.bluetooth.com/specifications/specs/hid-over-gatt-profile-1-0/)
- [USB HID Usage Tables — Keyboard (0x07) and Consumer (0x0C) pages](https://usb.org/document-library/hid-usage-tables-15)
- The ESP32 Arduino core's bundled `BLEHIDDevice`, `HIDKeyboardTypes.h`, and the
  `Server_Gamepad` example it ships.

---

<p align="center">
<a href="../01-a-room-in-thin-air/">← Chapter 1 · A Room in Thin Air</a> · <a href="../../README.md#contents">Contents</a> · <a href="../03-the-board-that-forgets/">Chapter 3 · The Board That Forgets →</a>
</p>
