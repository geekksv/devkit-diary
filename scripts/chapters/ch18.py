"""Chapter 18's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 18 · Your Phone, Across the Room -------------------------------------------------
#
# Every constant below is read from src/remote: PHONES, QUEUE, ONLINE_MS, SIG_MAX, SIG_LEN in
# remote.h; the poll intervals (1200 ms / 3000 ms hidden, dashboard 2000 ms, signalling 700 ms)
# and ICE = {iceServers: []} in remote_page.h; ports 80 / 443 and the PhoneRemote network in
# remote.ino; SECURE_SOCKETS = 2 in serve.h.


def ch18_picto(t):
    # small, top-right, above the long title: laptop -> board -> phone with its torch lit
    y = 52
    o = [f'<g transform="translate(700 {y - 16}) scale(0.5)">{laptop(0, 0, t)}</g>',
         arrow(748, y, 772, y, t),
         mini_board(800, y, t, 0.5),
         arrow(822, y, 844, y, t),
         phone(850, y - 18, t, 20, 36)]
    for dx, dy in ((-7, -10), (0, -13), (7, -10)):
        o.append(f'<path d="M{860 + dx * 0.4} {y - 22 + dy * 0.2} L{860 + dx} {y - 22 + dy}" '
                 f'stroke="{t["accent"]}" stroke-width="1.3" stroke-linecap="round"/>')
    return "".join(o)


def ch18_opener(t):
    return opener(18, "Your Phone, Across the Room",
                  "The phone has the hardware. The board is only the bridge.",
                  ch18_picto, t)


def ch18_fig1(t):
    """Two doors on one board: plain http for the dashboard, https for the phone."""
    w, h = 900, 360
    o = figure(w, h, t, "18.1",
               "A browser lends a page the camera, torch and vibration only over https. "
               "The dashboard needs none of it.")
    # the board in the middle
    o.append(mini_board(450, 120, t, 1.3))
    o.append(text(450, 168, "192.168.4.1 · network PhoneRemote", t, "faint", 10, anchor="middle"))

    # left door: http
    o.append(f'<g transform="translate(48 88)">{laptop(0, 0, t)}</g>')
    o.append(text(92, 164, "dashboard", t, "ink", 11, "700", anchor="middle"))
    o.append(arrow(144, 118, 394, 118, t, "mute"))
    o.append(text(270, 108, "http://  · port 80", t, "ink", 11, anchor="middle"))
    o.append(text(270, 134, "Arduino WebServer", t, "faint", 10, anchor="middle"))

    # right door: https
    o.append(phone(800, 90, t, 34, 60))
    o.append(text(817, 168, "the phone", t, "ink", 11, "700", anchor="middle"))
    o.append(arrow(786, 118, 506, 118, t))
    o.append(text(646, 108, "https://  · port 443", t, "accent", 11, "700", anchor="middle"))
    o.append(text(646, 134, "esp_https_server, self-signed", t, "faint", 10, anchor="middle"))

    # what each side is allowed
    o.append(box(48, 200, 380, 84, t))
    o.append(text(64, 222, "ON PLAIN HTTP", t, "mute", 10, "700", spacing=2))
    o.append(text(64, 242, "buttons, the phone list, the live view", t, "ink", 11))
    o.append(text(64, 260, "no permission needed — it only sends", t, "faint", 10))
    o.append(text(64, 274, "small commands", t, "faint", 10))

    o.append(box(472, 200, 380, 84, t, stroke="accent"))
    o.append(text(488, 222, "ON HTTPS, ONCE THE CERTIFICATE IS ACCEPTED", t, "accent", 10, "700",
                  spacing=1))
    o.append(text(488, 242, "camera (and through it the torch), vibrate", t, "ink", 11))
    o.append(text(488, 260, "SECURE_SOCKETS = 2 — each https", t, "faint", 10))
    o.append(text(488, 274, "connection holds about 70 KB", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch18_fig2(t):
    """The command bridge: a queue per phone, and a phone that polls for it."""
    w, h = 900, 450
    o = figure(w, h, t, "18.2",
               "The dashboard never reaches the phone. It leaves a command on the board; the "
               "phone's open page collects it.")
    xd, xb, xp = 150, 450, 750
    o.append(lifeline(xd, 56, h - 110, "Dashboard", "any device", t))
    o.append(lifeline(xb, 56, h - 110, "Board", "8 phones · 6 queued each", t))
    o.append(lifeline(xp, 56, h - 110, "Phone", "its page left open", t))

    y = 132
    o.append(step(40, y, 1, t))
    o.append(message(xd, xb, y, "POST /cmd  id, action=torch", t,
                     note="queued; a full queue drops its oldest"))
    y += 54
    o.append(step(40, y, 2, t))
    o.append(message(xp, xb, y, "GET /poll  id, ack", t,
                     note="every 1.2 s — 3 s while the tab is hidden"))
    y += 54
    o.append(step(40, y, 3, t))
    o.append(message(xb, xp, y, "cmds: [{id, action: \"torch\"}]", t))
    o.append(box(xp - 92, y + 14, 184, 24, t, stroke="accent"))
    o.append(text(xp, y + 30, "the page lights the torch", t, "ink", 10, anchor="middle"))
    y += 66
    o.append(step(40, y, 4, t))
    o.append(message(xp, xb, y, "GET /poll  ack=id, result=\"torch on\"", t,
                     note="acked by id, so a lost reply only repeats"))
    y += 54
    o.append(step(40, y, 5, t))
    o.append(message(xd, xb, y, "GET /state  every 2 s", t, key="mute",
                     note="a phone quiet for 8 s shows offline"))
    o.append("</svg>")
    return "\n".join(o)


def ch18_fig3(t):
    """WebRTC: the board carries the hellos; the picture would go phone to viewer."""
    w, h = 900, 390
    o = figure(w, h, t, "18.3",
               "The board passes only the setup messages. The video is meant to go phone to "
               "viewer — coded, not yet confirmed on hardware.")
    # three actors
    o.append(f'<g transform="translate(60 120)">{laptop(0, 0, t)}</g>')
    o.append(text(104, 196, "viewer", t, "ink", 11, "700", anchor="middle"))
    o.append(text(104, 210, "the dashboard", t, "faint", 10, anchor="middle"))
    o.append(phone(780, 112, t, 34, 60))
    o.append(text(797, 196, "the phone", t, "ink", 11, "700", anchor="middle"))
    o.append(text(797, 210, "its camera", t, "faint", 10, anchor="middle"))

    # the board's two mailboxes
    bx, by = 330, 96
    o.append(box(bx, by, 240, 108, t))
    o.append(text(bx + 120, by + 20, "the board · /signal", t, "mute", 10, "700",
                  anchor="middle"))
    o.append(box(bx + 16, by + 32, 208, 26, t, stroke="accent", fill="bg"))
    o.append(text(bx + 120, by + 49, "sigToPhone  · offer, ice →", t, "ink", 10,
                  anchor="middle"))
    o.append(box(bx + 16, by + 66, 208, 26, t, stroke="accent", fill="bg"))
    o.append(text(bx + 120, by + 83, "← answer, ice ·  sigToViewer", t, "ink", 10,
                  anchor="middle"))

    o.append(arrow(152, 141, bx + 8, 141, t))
    o.append(arrow(bx + 232, 141, 772, 141, t))
    o.append(arrow(772, 175, bx + 240 + 8, 175, t))
    o.append(arrow(bx - 8 + 0, 175, 152, 175, t))
    o.append(text(240, 128, "offer", t, "ink", 10, anchor="middle"))
    o.append(text(670, 128, "drained every 700 ms", t, "faint", 10, anchor="middle"))
    o.append(text(670, 192, "answer", t, "ink", 10, anchor="middle"))
    o.append(text(240, 192, "answer", t, "ink", 10, anchor="middle"))

    # the media path, direct, unconfirmed
    o.append(f'<path d="M152 226 Q450 290 772 226" fill="none" stroke="{t["accent"]}" '
             f'stroke-width="1.6" stroke-dasharray="6 5" marker-start="url(#ah)" />')
    o.append(text(450, 284, "the picture: phone → viewer, direct, never through the chip", t,
                  "ink", 11, "700", anchor="middle"))
    o.append(text(450, 302, "coded, not yet confirmed on hardware", t, "accent", 11,
                  anchor="middle"))
    o.append(text(48, 332, "Each message base64 text, at most 6000 bytes; a mailbox keeps the "
                  "last 20. ICE: no STUN or TURN — same WiFi, local candidates only.",
                  t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch18_opener, "fig-18-1": ch18_fig1, "fig-18-2": ch18_fig2,
           "fig-18-3": ch18_fig3}
