# 18 · Your Phone, Across the Room

> **Needs:** one ESP32 DevKit V1 and the phone you want to control. No app, no internet.
> **Status:** written. The board, its own WiFi, the secure page, and the buttons (torch, ring,
> vibrate, popup) are built; the **live camera stream and picture-in-picture are coded but not yet
> confirmed on real hardware** — that's the piece still being finalized.

A remote for your *own* phone. The board makes its own WiFi and serves a **secure dashboard**; the
phone that joins can flash its torch, ring out loud, buzz, throw a popup on its own screen, and
**stream its camera back to the dashboard** — all from another device across the room. No app
installed, nothing in the cloud.

## Why a secure page

A browser only hands a page the torch, the camera or vibration when the page is served over
**https**. So the board serves the dashboard over TLS with a self-signed certificate (as in the
clipboard chapter): you accept it once, and from then on the phone's own browser trusts the page
enough to give it the hardware. Everything stays on the board's WiFi — the stream never leaves the
room.

## Using it

1. Flash **Your Phone, Across the Room** and power the board.
2. On the phone you want to control: join the board's WiFi and open **https://192.168.4.1**
   (accept the certificate once). Leave that tab open — it keeps working minimized.
3. On any other device (a laptop, a second phone), open the same page. Its buttons now reach the
   first phone: **torch**, **ring**, **vibrate**, **popup**, and **camera**.

## The thing worth understanding

**The phone is the one with the hardware; the board is the bridge.** The controlling device never
talks to the phone directly. It tells the board, the board tells the phone's open page, and the
page — because it's a trusted https page — is allowed to light the torch or open the camera. The
camera stream rides a direct **WebRTC** connection with the board only passing the setup messages
(signalling), so the video itself goes phone-to-viewer, not through the little chip.

## Files

- `src/remote/remote.ino`: the board's own WiFi, the secure server, and the command bridge.
- `src/remote/remote_page.h`: the dashboard — the buttons and the camera view.
- `src/remote/serve.h`, `cert.h`, `wifi_setup.h`, `ui.h`, `improv.h`: the TLS server, the
  self-signed certificate, and shared helpers.

## Verified, and not

**Built and compiling** (86% of flash, default partition): the secure page serves, and the torch,
ring, vibrate and popup commands reach a joined phone.

**Not yet confirmed on hardware:** the live camera stream appearing on the dashboard, and
picture-in-picture staying up when the controlled phone's tab is minimized. WebRTC handshakes fail
in quiet, specific ways that only show on real devices — this is the part being finalized.

## Sources

- The self-signed-TLS trick for a hardware-permitted page, as in the clipboard chapter.
- The captive secure page and own-AP pattern from chapter 1 and the ad-blocker chapter.
