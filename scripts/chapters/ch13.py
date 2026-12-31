"""Chapter 13's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 13 · Copy Here, Paste There ------------------------------------------------------


def lock(cx, cy, t, s=1.0, key="accent"):
    """A small padlock: shackle and body."""
    c = t[key]
    return (f'<path d="M{cx - 4 * s} {cy} L{cx - 4 * s} {cy - 4 * s} '
            f'A{4 * s} {4 * s} 0 0 1 {cx + 4 * s} {cy - 4 * s} L{cx + 4 * s} {cy}" '
            f'fill="none" stroke="{c}" stroke-width="{1.4 * s}"/>'
            f'<rect x="{cx - 6 * s}" y="{cy}" width="{12 * s}" height="{9 * s}" rx="{1.5 * s}" '
            f'fill="{c}"/>')


def ch13_picto(t):
    o = [f'<g transform="translate(612 92) scale(0.72)">{laptop(0, 0, t)}</g>',
         arrow(682, 116, 722, 116, t),
         mini_board(760, 116, t, 0.72),
         arrow(798, 116, 836, 116, t),
         phone(842, 94, t, 24, 42),
         lock(700, 100, t, 0.9),
         lock(818, 100, t, 0.9),
         icon_home(760, 78, t["accent"], 1.2)]
    return "".join(o)


def ch13_opener(t):
    return opener(13, "Copy Here, Paste There",
                  "Sealed where it was copied. The board only carries scrambled bytes.",
                  ch13_picto, t)


def ch13_fig1(t):
    """The keys, and the one that is allowed to leave the device."""
    w, h = 900, 430
    o = figure(w, h, t, "13.1",
               "Three keys from one passphrase. Two never leave your devices; the board gets "
               "only the one that proves you.")
    # passphrase -> master
    o.append(box(48, 70, 196, 50, t))
    o.append(text(146, 91, "passphrase", t, "ink", 12, "700", anchor="middle"))
    o.append(text(146, 108, "+ \"devkit-clip/1\" + group salt", t, "faint", 9, anchor="middle"))
    o.append(arrow(244, 95, 318, 95, t))
    o.append(text(281, 86, "PBKDF2", t, "mute", 9, anchor="middle"))
    o.append(text(281, 112, "200,000", t, "faint", 9, anchor="middle"))
    o.append(box(326, 70, 130, 50, t, stroke="accent"))
    o.append(text(391, 92, "master", t, "ink", 12, "700", anchor="middle"))
    o.append(text(391, 108, "HMAC-SHA256", t, "faint", 9, anchor="middle"))

    # three derived keys
    keys = [("enc", "AES-256-CTR key", 70), ("mac", "HMAC seal key", 136), ("auth", "proof key", 202)]
    for name, sub, y in keys:
        o.append(f'<path d="M456 95 L500 95 L500 {y + 22} L540 {y + 22}" fill="none" '
                 f'stroke="{t["accent"]}" stroke-width="1.2" marker-end="url(#ah)"/>')
        stroke = "accent" if name == "auth" else "rule"
        o.append(box(548, y, 120, 44, t, stroke=stroke))
        o.append(text(608, y + 20, f'HMAC(master, "{name}")', t, "ink", 9, "700",
                      anchor="middle"))
        o.append(text(608, y + 35, sub, t, "faint", 9, anchor="middle"))
    # where they live
    o.append(box(690, 70, 178, 110, t, fill="bg", dash=True))
    o.append(text(779, 92, "STAY ON YOUR DEVICES", t, "mute", 9, "700", anchor="middle",
                  spacing=1))
    o.append(lock(779, 116, t, 1.4))
    o.append(text(779, 148, "they seal and open", t, "faint", 9, anchor="middle"))
    o.append(text(779, 162, "every item", t, "faint", 9, anchor="middle"))
    o.append(arrow(668, 224, 732, 224, t))
    o.append(mini_board(790, 224, t, 0.72))
    o.append(text(790, 260, "the board: knows you,", t, "faint", 9, anchor="middle"))
    o.append(text(790, 273, "cannot read you", t, "faint", 9, anchor="middle"))

    # an item on the wire
    y = 316
    o.append(text(48, y - 14, "AN ITEM, AS THE BOARD STORES IT", t, "mute", 10, "700", spacing=1))
    parts = [("0x01", 46, "format", "rule"), ("iv · 16 bytes", 130, "fresh every seal", "rule"),
             ("AES-256-CTR(enc, iv, plaintext)", 374, "the item, scrambled", "accent"),
             ("HMAC-SHA256(mac, …)", 200, "seal over everything before", "rule")]
    x = 48
    for label, pw, sub, key in parts:
        o.append(box(x, y, pw - 4, 34, t, stroke=key))
        o.append(text(x + (pw - 4) / 2, y + 21, label, t, "accent" if key == "accent" else "ink",
                      10, "700", anchor="middle"))
        o.append(text(x + (pw - 4) / 2, y + 50, sub, t, "faint", 9, anchor="middle"))
        x += pw
    o.append("</svg>")
    return "\n".join(o)


def ch13_fig2(t):
    """Joining: proving the passphrase without telling it."""
    w, h = 900, 470
    o = figure(w, h, t, "13.2",
               "A device proves it knows the passphrase by answering a fresh challenge. The "
               "passphrase is never sent.")
    xd, xb = 200, 640
    o.append(lifeline(xd, 56, h - 82, "New device", "has the passphrase", t))
    o.append(lifeline(xb, 56, h - 82, "Board", "has only auth", t))
    y = 130
    o.append(step(40, y, 1, t))
    o.append(message(xd, xb, y, "/hello", t))
    y += 46
    o.append(step(40, y, 2, t))
    o.append(message(xb, xd, y, "a group exists · its salt", t,
                     note="the device now derives master, enc, mac, auth"))
    y += 56
    o.append(step(40, y, 3, t))
    o.append(message(xd, xb, y, "/challenge", t))
    y += 46
    o.append(step(40, y, 4, t))
    o.append(message(xb, xd, y, "n — random, good once, for 60 s", t))
    y += 56
    o.append(step(40, y, 5, t))
    o.append(message(xd, xb, y, "/join  n, a = HMAC(auth, n), name, kind", t,
                     note="checked with the board's own SHA-256 (clip_sha.h)"))
    y += 56
    o.append(step(40, y, 6, t))
    o.append(message(xb, xd, y, "token t", t))
    o.append(box(xb + 86, 236, 150, 70, t, stroke="accent"))
    o.append(text(xb + 161, 256, "5 wrong answers", t, "ink", 10, "700", anchor="middle"))
    o.append(text(xb + 161, 272, "in a row: joining", t, "faint", 9, anchor="middle"))
    o.append(text(xb + 161, 286, "pauses for a minute", t, "faint", 9, anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


def ch13_fig3(t):
    """One copy, across the house: sealed, stored, fetched, opened — and not echoed back."""
    w, h = 900, 420
    o = figure(w, h, t, "13.3",
               "The board stores and passes on sealed bytes. It sees who sent what to whom — "
               "never a word of it.")
    # computer A
    o.append(f'<g transform="translate(48 84)">{laptop(0, 0, t)}</g>')
    o.append(text(92, 160, "Computer A", t, "ink", 11, "700", anchor="middle"))
    o.append(text(92, 174, "copies \"hello\"", t, "faint", 9, anchor="middle"))
    o.append(lock(92, 66, t, 1.1))
    o.append(arrow(144, 112, 340, 112, t))
    o.append(text(242, 102, "/put  sealed item", t, "ink", 10, anchor="middle"))
    o.append(text(242, 128, "plain http — already sealed", t, "faint", 9, anchor="middle"))

    # the board
    o.append(board(352, 66, t))
    o.append(text(450, 176, "the board", t, "ink", 11, "700", anchor="middle"))
    o.append(text(450, 190, "items are files on flash · 1 MB budget", t, "faint", 9,
                  anchor="middle"))

    # computer B
    o.append(f'<g transform="translate(724 84)">{laptop(0, 0, t)}</g>')
    o.append(text(768, 160, "Computer B", t, "ink", 11, "700", anchor="middle"))
    o.append(text(768, 174, "opens it → clipboard", t, "faint", 9, anchor="middle"))
    o.append(lock(768, 66, t, 1.1))
    o.append(arrow(712, 104, 556, 104, t, "mute"))
    o.append(text(634, 94, "/state  ·  /blob id", t, "mute", 10, anchor="middle"))
    o.append(arrow(556, 124, 712, 124, t))
    o.append(text(634, 142, "the sealed item", t, "ink", 10, anchor="middle"))
    o.append(text(634, 156, "small ones inline in /state", t, "faint", 9, anchor="middle"))

    # what the board sees
    y = 214
    o.append(box(48, y, 392, 122, t))
    o.append(text(64, y + 22, "THE BOARD SEES", t, "mute", 10, "700", spacing=1))
    for i, s in enumerate(("device names", "item sizes and times",
                           "which device sent what to whom")):
        o.append(text(64, y + 46 + i * 18, "· " + s, t, "ink", 10))
    o.append(box(460, y, 392, 122, t, stroke="accent"))
    o.append(text(476, y + 22, "THE BOARD NEVER SEES", t, "accent", 10, "700", spacing=1))
    o.append(text(476, y + 46, "· one word of any item", t, "ink", 10))
    o.append(text(476, y + 64, "· the passphrase, or the enc and mac keys", t, "ink", 10))
    o.append(text(476, y + 88, "no loop: B remembers the item's fingerprint", t, "faint", 9))
    o.append(text(476, y + 100, "and the clipboard's change counter", t, "faint", 9))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch13_opener, "fig-13-1": ch13_fig1, "fig-13-2": ch13_fig2,
           "fig-13-3": ch13_fig3}
