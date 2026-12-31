<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/opener-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/opener-light.svg">
  <img src="figures/opener-light.svg" width="860" alt="19 · What the WiFi Sees">
</picture>
</h1>

> **Needs:** one ESP32 DevKit V1 and your home WiFi (to pass the devices through to the internet).
> No app.
> **Status:** written and tested on a laptop — the model (28 checks) and the whole dashboard driven
> end to end over the real web interface (two devices' lookups, app tallies, a flagged tracker, the
> wake-up burst, naming and forgetting — 17 checks). Not yet run on the board with real phones.

The board makes its own WiFi and becomes the **gateway and DNS server** for every device that joins.
That means it sees the *names* each device looks up — **where** a phone connects — and it shows them
back to you honestly: which apps each device is talking to, how many **trackers** it hit, and the
burst of names a phone contacts the **moment it wakes up** and joins. It blocks nothing and it reads
nothing private: the contents are encrypted, and that's the whole lesson.

This is the companion to the ad blocker. That chapter *stops* the ad and tracker domains; this one
simply *shows you* what your traffic reveals — the same thing an open café WiFi, your router, or
your internet provider can see about you, handed back to you plainly.

## What it honestly can and can't see

- **Can see — where you go.** Every device asks the board "what's the address of
  `scontent.cdninstagram.com`?" before it connects. Those names arrive in the clear, so the board
  knows you opened Instagram, then a Google ad server, then YouTube.
- **Can't see — what you say.** The actual messages, posts, and video are encrypted (https). The
  board moves those bytes along without being able to read them. The dashboard shows this side as
  `●●●●` on purpose. There is **no** keystroke or message capture here, and over https there couldn't
  be — only the names leak.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-19-1-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-19-1-light.svg">
  <img src="figures/fig-19-1-light.svg" width="860" alt="Figure 19.1 — two lanes through the board: a phone's DNS question for scontent.cdninstagram.com arrives in the clear and is forwarded to 1.1.1.1 or 8.8.8.8, while the https contents pass through the gateway unreadable; the one added line, seen(device, name), turns the questions into the log.">
</picture>
</p>

## Running it

**From the browser:** open the [flasher](https://geekksv.github.io/devkit-diary/), plug the
board in, choose **What the WiFi Sees**, and press Flash (default partition).

**From source:** open `src/watch/watch.ino` in the Arduino IDE, choose **ESP32 Dev Module**, and
upload with the default partition scheme. The other files in `src/watch/` must sit beside it.

Then:

1. On first boot it serves a tiny setup page (`seen.local` or its own
   `devkit-seen` network) to pick your home WiFi.
2. It then makes a WiFi called **devkit-seen** and routes it to the internet. Join it from a phone.
3. Open the dashboard at **http://seen.local** (or **http://192.168.4.1** on its WiFi) from any
   device. Watch the live lookups, the per-device apps and trackers, and each device's wake-up
   burst. **Tap a device's name** to label it; **✕** forgets it.

## The thing worth understanding

**The board is already the DNS server, so watching costs nothing extra.** To give the phones
internet, the board has to answer their "where is this name?" questions and forward them to a real
resolver. That same stream of questions *is* the activity log — no sniffing, no extra work. The
chapter's engine is the ad blocker's DNS forwarder with the blocking removed and one line added: for
every question, `seen(device, name)`.

**Names become apps.** A built-in table maps ~90 domain suffixes to the service a person recognises
(`cdninstagram.com` → Instagram, `googlevideo.com` → YouTube) and flags the ones that exist only to
track you (`doubleclick.net`, `google-analytics.com`). The matching is label-exact, so
`evilgoogle.com` is never mistaken for Google; anything unknown is grouped by its registrable domain.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-19-2-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-19-2-light.svg">
  <img src="figures/fig-19-2-light.svg" width="860" alt="Figure 19.2 — names becoming apps: scontent.cdninstagram.com becomes Instagram, r4---sn.googlevideo.com becomes YouTube, stats.g.doubleclick.net and settings.crashlytics.com are flagged as trackers, evilgoogle.com does not match google.com because there is no dot before it, and a.b.example.com is grouped as example.com.">
</picture>
</p>

**The wake-up burst.** The first thing any phone does on joining a network is phone home — a quick
flurry of names to its maker, its apps, and their trackers, before you've touched anything. The
dashboard captures the names in a device's first 30 seconds, which is often the most revealing list
on the page.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="figures/fig-19-3-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="figures/fig-19-3-light.svg">
  <img src="figures/fig-19-3-light.svg" width="860" alt="Figure 19.3 — a timeline of example lookups from one device: the ten apps reached in the first 30 seconds, trackers among them, form its wake-up burst; a YouTube lookup at 34 seconds falls outside the window.">
</picture>
</p>

> **What you learn:** that a network which answers your device's DNS questions learns where you go
> without reading a single byte of what you say — and that it is the same view a café WiFi, a
> router or an internet provider already has.

## Endpoints

| Path | What it does |
|---|---|
| `GET /state?v=N` | the whole picture — devices, their top apps, trackers, wake-up, and a live feed; `{"same":true}` when nothing changed |
| `POST /name` | `ip`, `name` — label a device |
| `POST /forget` | `ip` — drop a device's card (it returns on its next lookup) |

## Files

- `src/watch/watch.ino`: the board's WiFi, the gateway, the forwarding DNS server, and the dashboard.
- `src/watch/activity.h`: the model — names to apps, trackers, per-device tallies, the wake-up burst
  — tested on a laptop.
- `src/watch/dns.h`: just enough DNS to read the one name in a query (the ad blocker's parser).
- `src/watch/watch_page.h`: the dashboard, including the honest "what I can and can't see" panel.
- `src/watch/wifi_setup.h`, `ui.h`, `improv.h`: shared helpers.
- `tools/activity_test.cpp`: the model on a laptop:
  `c++ -std=c++17 -I../src/watch activity_test.cpp -o t && ./t`

## Verified, and not

**On a laptop:**
- The model — **28 checks**: names resolving to apps and trackers with label-exact matching, unknown
  names grouped by registrable domain, per-device tallies, the day rollover clearing "today" but
  keeping the total, the wake-up window capturing only the first 30 seconds, the newest-first live
  feed, naming and forgetting by IP, and the device and app caps never overflowing.
- **The whole dashboard over the real web interface** against a board simulator running the real
  `activity.h` — **17 checks**: two devices' lookups becoming named apps, Instagram tallied three
  times, an ad domain flagged as a tracker, the wake-up burst excluding a late lookup, naming and
  forgetting, and the tracker badge in the live feed.

**Not yet confirmed:** the board as a real gateway with phones browsing through it — how the live
dashboard feels with a busy phone's worth of lookups, and the forwarder under real load. (The ad
blocker chapter runs the same forwarder on the board, so the plumbing is proven; this chapter's
addition is the model, which is what the tests cover.)

## Sources

- The forwarding DNS server, the AP-then-home-WiFi + NAPT order, and the setup page are the ad
  blocker chapter's (chapter 14).
- The app-and-tracker domain names follow public lists like HaGeZi's, reduced to a small built-in
  table for teaching.

---

<p align="center">
<a href="../18-your-phone-across-the-room/">← Chapter 18 · Your Phone, Across the Room</a> · <a href="../../README.md#contents">Contents</a> · <a href="../../README.md">Back to the beginning →</a>
</p>
