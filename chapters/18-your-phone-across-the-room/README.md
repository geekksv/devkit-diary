<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/opener-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/opener-light.svg">
  <img src="figures/opener-light.svg" width="860" alt="18 · Your Phone, Across the Room">
</picture>
</h1>

> **Needs:** one ESP32 DevKit V1 and the phone you want to control. No app, no internet.
> **Status:** written. The board, its own WiFi, the secure page, and the buttons (torch, ring,
> vibrate, popup) are built; the **live camera stream and picture-in-picture are coded but not yet
> confirmed on real hardware** — that's the piece still being finalized.

A remote for your *own* phone. The board makes its own WiFi and serves a **secure dashboard**; the
phone that joins can flash its torch, ring out loud, buzz, throw a popup on its own screen, and
**stream its camera back to the dashboard** — all from another device across the room. No app
installed, nothing in the cloud.

---

## Why a secure page

A browser only hands a page the torch, the camera or vibration when the page is served over
**https**. So the board serves the phone's page over TLS with a self-signed certificate (as in
chapter 13, *Copy Here, Paste There*): you accept it once, and from then on the phone's own
browser trusts the page enough to give it the hardware. Everything stays on the board's WiFi —
the stream never leaves the room.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-18-1-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-18-1-light.svg">
  <img src="figures/fig-18-1-light.svg" width="860" alt="Figure 18.1 — one board, two doors: the dashboard on plain http, port 80, needs no permissions; the phone's page on https, port 443, with a self-signed certificate, is the one the browser lends the camera, torch and vibration.">
</picture>
</p>

## Using it

1. Flash **Your Phone, Across the Room** and power the board.
2. On the phone you want to control: join the board's WiFi and open **https://192.168.4.1**
   (accept the certificate once). Leave that tab open — it keeps working minimized.
3. On any other device (a laptop, a second phone), open the same page. Its buttons now reach the
   first phone: **torch**, **ring**, **vibrate**, **popup**, and **camera**.

## The thing worth understanding

**The phone is the one with the hardware; the board is the bridge.** The controlling device never
talks to the phone directly. It tells the board, the board tells the phone's open page, and the
page — because it's a trusted https page — is allowed to light the torch or open the camera.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-18-2-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-18-2-light.svg">
  <img src="figures/fig-18-2-light.svg" width="860" alt="Figure 18.2 — the dashboard posts a command to the board, which queues it; the phone's page polls every 1.2 seconds (3 while hidden), receives the command, lights the torch, and acknowledges it with its result; the dashboard reads the result from /state every 2 seconds.">
</picture>
</p>

The board holds up to 8 phones, each with a queue of up to 6 pending commands. A phone acks the
highest command id it has done, so a reply lost on the way only repeats; a phone not heard from
for 8 seconds shows as offline.

The camera stream rides a direct **WebRTC** connection with the board only passing the setup
messages (signalling), so the video itself goes phone-to-viewer, not through the little chip.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-18-3-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-18-3-light.svg">
  <img src="figures/fig-18-3-light.svg" width="860" alt="Figure 18.3 — the viewer's offer and the phone's answer and network candidates pass through two small mailboxes on the board at /signal; the picture itself is meant to go directly from the phone to the viewer. Coded, not yet confirmed on hardware.">
</picture>
</p>

> **What you learn:** that a browser's hardware is lent to a page, not to a device — and that a
> board too small to carry a video can still introduce the two ends that do.

## Endpoints

| | Who calls it | Does |
|---|---|---|
| `/join` | the phone | registers it by name and what it can do; returns its id |
| `/poll` | the phone | hands back pending commands; carries the ack and the last result |
| `/state` | the dashboard | every phone, online or not, with its last result |
| `/cmd` | the dashboard | queues one command for one phone |
| `/rename`, `/forget` | the dashboard | renames or removes a phone |
| `/signal` | both | posts or drains the WebRTC setup messages |

## Files

- `src/remote/remote.ino`: the board's own WiFi, the secure server, and the command bridge.
- `src/remote/remote.h`: the phone list, the command queues and the signalling mailboxes, with
  nothing from Arduino in it, so a laptop can test it.
- `src/remote/remote_page.h`: the dashboard — the buttons and the camera view.
- `src/remote/serve.h`, `cert.h`, `wifi_setup.h`, `ui.h`, `improv.h`: the TLS server, the
  self-signed certificate, and shared helpers.

## Running it

**From the browser:** open the [flasher](https://geekksv.github.io/devkit-diary/), plug the
board in, choose **Your Phone, Across the Room**, and press Flash; the flasher asks for the
board's own network name and password as it flashes. Then join the board's WiFi and open the
secure page, **https://192.168.4.1**.

**From source:** open `src/remote/remote.ino` in the Arduino IDE, choose **ESP32 Dev Module**
with the default partition scheme, and upload. The other files in `src/remote/` must sit beside
the `.ino`.

## Verified, and not

**Built and compiling** (86% of flash, default partition): the secure page serves, and the torch,
ring, vibrate and popup commands reach a joined phone.

**Not yet confirmed on hardware:** the live camera stream appearing on the dashboard, and
picture-in-picture staying up when the controlled phone's tab is minimized. WebRTC handshakes fail
in quiet, specific ways that only show on real devices — this is the part being finalized.

**Found on the way, and fixed:** the board's `/cmd` only accepted the button actions, so the
dashboard's `camera` and `stopcam` were refused with `"err":"action"` and the phone never heard
them — the stream could not have started on any hardware. Both are now accepted, and the laptop
test checks that a camera request reaches the phone (34 checks).

## Sources

- The self-signed-TLS trick for a hardware-permitted page, as in chapter 13.
- The captive page and own-network pattern from chapter 1, and the board's own network beside
  home WiFi from chapter 14.

---

<p align="center">
<a href="../17-draw-it-they-guess/">← Chapter 17 · Draw It, They Guess</a> · <a href="../../README.md#contents">Contents</a> · <a href="../19-what-the-wifi-sees/">Chapter 19 · What the WiFi Sees →</a>
</p>
