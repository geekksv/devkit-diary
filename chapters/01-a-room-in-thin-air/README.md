<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/opener-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/opener-light.svg">
  <img src="figures/opener-light.svg" width="860" alt="1 · A Room in Thin Air">
</picture>
</h1>

> **Needs:** one ESP32 DevKit V1. Nothing else — not even a router.
> **Status:** flashed from the flasher and run with real phones: the chat opens by itself on
> joining, messages cross between phones, a taken name is refused, and it holds up a room away.

The board becomes the WiFi network. Phones join it and type to each other. No router, no
internet, no account — and nothing said in the room is written anywhere, so pulling the power
ends the conversation.

Joining the network opens the chat by itself, without anyone being told an address.

---

## How it works

Three pieces of the Arduino core, and nothing else:

- **`WIFI_AP` mode** makes the board the access point rather than a client. The phones join
  *it*; there is no router in the picture.
- **`WebServer`** serves the chat as a web page, so there is nothing to install on any phone.
- **`DNSServer`** answers every name lookup, for every name, with the board's own address,
  `192.168.4.1`.

The third is the one that makes the room feel like magic, and it gets the next section to
itself.

## The thing worth understanding

Every phone, the moment it joins a WiFi network it does not know, checks whether the network
reaches the internet. It looks up a well-known name — Apple's devices ask for
`captive.apple.com`, Android and Windows have names of their own — fetches a tiny page, and
compares the answer with what it expects. If the answer is wrong, the phone concludes it is
behind a hotel-style sign-in page and opens that page on its own.

The board exploits that check on purpose. Its DNS server lies about **every** name, so the
check reaches the board instead of the internet; and its web server answers **every** unknown
path with the chat. The phone gets a page where it expected the word *Success*, decides this is
a sign-in page, and shows it. The chat opens itself.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-1-1-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-1-1-light.svg">
  <img src="figures/fig-1-1-light.svg" width="860" alt="Figure 1.1 — the captive portal: the phone asks where captive.apple.com is, the board answers with its own address for every name, the phone's connectivity check gets the chat page instead of Success, and the OS opens it as a sign-in sheet.">
</picture>
</p>

It is the same mechanism a café uses to show you its terms and conditions. Here there is
nothing to agree to — the "sign-in page" is the whole application.

> **What you learn:** that a phone joining WiFi runs a test it never tells you about, and that
> answering every DNS question with your own address is enough to pass it on your terms.

## Identity

The first version sent a name with every message. That let anyone rename themselves
mid-conversation, or type someone else's name and speak as them — the design trusted the sender
to say who it was.

Identity now lives on the board. You pick a name once; the board checks it is unused, stores it,
and returns a random 32-bit token from `esp_random()`. **Every message carries the token and
never a name**, and the board stamps the name from its own table. No request a client can send
posts under another name, because the protocol has no field for one.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-1-2-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-1-2-light.svg">
  <img src="figures/fig-1-2-light.svg" width="860" alt="Figure 1.2 — before: each message carried a name, so a second phone could post as Asha; now: a message carries only a token, and the board looks the name up in its own table.">
</picture>
</p>

A valid token also short-circuits `/join`, returning the name you already hold — so a hand-made
rename request bounces, not just the UI. The token lives in `localStorage`, so a reload keeps
you in; a reboot invalidates it and bounces the page back to the join screen.

## Capacity

| | Value | Set by |
|---|---|---|
| Phones at once | **8** | `MAX_STATIONS` → `softAP()` |
| *Default if not passed* | *4* | 5th positional arg of `WiFi.softAP()` |
| DHCP leases | 8 | `CONFIG_LWIP_DHCPS_MAX_STATION_NUM` |
| Names held | 24 | `MAX_USERS` |
| Messages kept | 40 | `MAX_MSGS` ring buffer |
| Name / message length | 15 / 140 | `NAME_LEN`, `MAX_LEN` |
| Name released after | 120 s idle | `IDLE_MS` |

Two notes on that table:

**`WiFi.softAP(ssid, pass)` caps the room at four phones.** `max_connection` is the fifth
positional argument, it defaults to 4, and nothing warns you — the fifth person simply cannot
join. This sketch passes 8.

**Eight is the ceiling worth asking for.** The core ships with a DHCP pool of 8, so a ninth
phone associates and then waits for an address that never arrives — a network that looks
connected and broken, which is worse than being told the room is full.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-1-3-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-1-3-light.svg">
  <img src="figures/fig-1-3-light.svg" width="860" alt="Figure 1.3 — eight phones fill the room's eight radio slots and eight DHCP leases; a ninth phone associates but never gets an address.">
</picture>
</p>

The roster is deliberately larger than the radio limit: a name is held for `IDLE_MS` after its
phone stops polling, so closing a browser briefly does not hand your name to someone else.

## Range

ESP32-WROOM-32, PCB trace antenna, +20 dBm maximum transmit power (adjustable via
`WiFi.setTxPower()`). What that gives you depends on the room, so the page measures it instead:
`esp_wifi_ap_get_sta_list()` reports each associated phone's RSSI, shown as one bar per radio,
weakest called out.

| RSSI | |
|---|---|
| better than −55 dBm | strong — same room |
| −55 to −67 | good — through a wall |
| −67 to −78 | weak but working |
| below −78 | about to drop |

Worth knowing: a phone at the edge does not disconnect cleanly. It stays associated, polling
times out, and the page reports *lost the board* while the WiFi icon still shows connected.

The bars are radios, not people. An HTTP request carries no MAC address, so labelling them with
names would be guesswork.

## Endpoints

| | Method | Takes | Returns |
|---|---|---|---|
| `/` | GET | — | the page — also served for any unknown path, so every portal probe works |
| `/join` | POST | `n`, optional `t` | `{ok, token, name}` or `{ok:false, err}` — `taken` · `empty` · `full` |
| `/msgs` | GET | `since`, `t` | messages after `since`, roster, signals; also the liveness ping |
| `/say` | POST | `t`, `x` | `{ok}` — no name parameter exists |
| `/leave` | POST | `t` | `{ok}` — frees the name immediately |

Each phone polls `/msgs` every 900 ms. `since` is a monotonic counter, so a response carries
only unseen messages — usually none. `WebServer` services one request at a time, which is the
limit that gives out first if the station count is raised.

## Limits

- **Not private between people in the room** — everyone on the network reads everything. It is
  private from outside the room, which is a different claim.
- **No authentication.** The token prevents impersonating a *present* name, not strangers
  joining. Set `AP_PASS` to 8+ characters if that matters.
- **Forgets everything on reboot.** 40 messages in RAM, no flash, no history.

## Running it

**From the browser:** open the [flasher](https://geekksv.github.io/devkit-diary/), plug the
board in, choose **A Room in Thin Air**, and press Flash.

**From source:** open `src/local-chat/local-chat.ino` in the Arduino IDE, choose **ESP32 Dev
Module**, and upload. `ui.h` must sit beside the `.ino`.

Then join the WiFi **`devkit-chat`** on each phone. The chat should open by itself; if it does
not, visit `http://192.168.4.1`. Serial at 115200 prints the network name and address.

## Verified, and not

The capacity and DHCP limits, the `wifi_sta_info_t.rssi` field, and the fact that
`esp_random()` needs `<esp_random.h>` explicitly — it is not reachable through `Arduino.h` on
core 3.x — were read from the installed core (3.3.11). The page's logic is tested against a stub
board.

Then it was flashed from the flasher and run with real phones. **Confirmed on hardware:**
joining `devkit-chat` opens the chat by itself, with no address typed; messages sent on one phone
appear on the other; a second phone asking for a name already in the room is told it is taken;
and walking one phone into another room drops its signal bars while the chat keeps working.

**Still an expectation:** the point at which polling stutters with a full room of eight phones,
and the portal's behaviour on every OS version — it was checked on the phones at hand, not on
each Android and iOS release.

## Sources

- [ESP32 Wi-Fi API guide — SoftAP and `max_connection`](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-guides/wifi.html)
- [`esp_wifi_ap_get_sta_list()` and `wifi_sta_info_t`](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_wifi.html)
- [ESP32-WROOM-32 datasheet — antenna, +20 dBm](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf)

---

<p align="center">
<a href="../../README.md#contents">Contents</a> · <a href="../02-the-whole-machine-one-tap/">Chapter 2 · The Whole Machine, One Tap →</a>
</p>
