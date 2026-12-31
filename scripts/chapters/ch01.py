"""Chapter 1's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 1 · A Room in Thin Air -----------------------------------------------------------

def ch1_picto(t):
    cx, cy = 760, 128
    o = []
    for px, py in ((640, 64), (650, 150), (842, 70), (836, 156)):
        o.append(f'<path d="M{px + 11} {py + 19} L{cx} {cy}" stroke="{t["accent"]}" '
                 f'stroke-width="1" stroke-dasharray="2 4" opacity="0.8"/>')
    o.append(f'<rect x="{cx - 38}" y="{cy - 18}" width="76" height="36" fill="{t["bg"]}"/>')
    o.append(mini_board(cx, cy, t))
    o.append(icon_own(cx, cy - 46, t["accent"], 1.5))
    for px, py in ((640, 64), (650, 150), (842, 70), (836, 156)):
        o.append(phone(px, py, t, 22, 38))
    return "".join(o)


def ch1_opener(t):
    return opener(1, "A Room in Thin Air",
                  "The board is the network. Pull the plug and the room is gone.",
                  ch1_picto, t)


def ch1_fig1(t):
    """The captive portal: how a phone is talked into opening the chat by itself."""
    w, h = 900, 450
    o = figure(w, h, t, "1.1",
               "Every name resolves to the board, so the phone's \"am I online?\" check "
               "lands on the chat.")
    xp, xb, xi = 150, 520, 790
    o.append(lifeline(xp, 56, h - 110, "Phone", "joins devkit-chat", t))
    o.append(lifeline(xb, 56, h - 110, "Board", "192.168.4.1", t))
    o.append(lifeline(xi, 56, h - 110, "The internet", "not in this room", t, ghost=True))

    y = 132
    o.append(step(40, y, 1, t))
    o.append(message(xp, xb, y, "join the WiFi · DHCP gives 192.168.4.x", t))
    y += 52
    o.append(step(40, y, 2, t))
    o.append(message(xp, xb, y, "DNS: where is captive.apple.com?", t,
                     note="any name at all — dns.start(53, \"*\", ip)"))
    o.append(f'<path d="M{xb + 20} {y - 10} L{xi - 20} {y + 10} M{xb + 20} {y + 10} '
             f'L{xi - 20} {y - 10}" stroke="{t["faint"]}" stroke-width="1" opacity="0.6"/>')
    o.append(text((xb + xi) / 2, y - 16, "never asked", t, "faint", 10, anchor="middle"))
    y += 52
    o.append(step(40, y, 3, t))
    o.append(message(xb, xp, y, "it is me: 192.168.4.1", t))
    y += 52
    o.append(step(40, y, 4, t))
    o.append(message(xp, xb, y, "GET /hotspot-detect.html", t,
                     note="expects the word \"Success\""))
    y += 52
    o.append(step(40, y, 5, t))
    o.append(message(xb, xp, y, "the chat page instead", t,
                     note="unknown path → the page, every time"))
    o.append(box(xp - 120, y + 30, 240, 26, t, stroke="accent"))
    o.append(text(xp, y + 47, "→ the OS opens it as a sign-in sheet", t, "ink", 10,
                  anchor="middle"))
    o.append("</svg>")
    return "\n".join(o)


def ch1_fig2(t):
    """Identity: the sender used to say who it was; now the board does."""
    w, h = 900, 330
    o = figure(w, h, t, "1.2",
               "A message carries a token, never a name. The name comes from the board's "
               "own table.")
    # left: the first version
    o.append(text(48, 74, "FIRST VERSION — the sender says who it is", t, "mute", 11, "700"))
    o.append(phone(48, 100, t))
    o.append(phone(48, 182, t))
    o.append(arrow(84, 123, 186, 140, t, "mute"))
    o.append(arrow(84, 205, 186, 172, t, "mute"))
    o.append(box(196, 122, 200, 30, t))
    o.append(text(206, 141, '{name:"Asha", x:"hi"}', t, "ink", 11))
    o.append(box(196, 160, 200, 30, t, stroke="accent"))
    o.append(text(206, 179, '{name:"Asha", x:"pay me"}', t, "accent", 11))
    o.append(text(196, 214, "the second phone is not Asha.", t, "faint", 10))
    o.append(text(196, 228, "nothing could tell.", t, "faint", 10))

    o.append(f'<path d="M450 70 L450 {h - 56}" stroke="{t["rule"]}"/>')

    # right: identity on the board
    x0 = 484
    o.append(text(x0, 74, "NOW — the board says who it is", t, "mute", 11, "700"))
    o.append(phone(x0, 120, t))
    o.append(arrow(x0 + 36, 143, x0 + 92, 143, t))
    o.append(box(x0 + 100, 128, 152, 30, t))
    o.append(text(x0 + 110, 147, '{t:9f3a…, x:"hi"}', t, "ink", 11))
    o.append(arrow(x0 + 252, 143, x0 + 280, 143, t))
    # the board's table
    tx, ty = x0 + 288, 96
    o.append(box(tx, ty, 116, 96, t, stroke="accent"))
    o.append(text(tx + 58, ty + 18, "board's table", t, "mute", 10, anchor="middle"))
    for i, (tok, name) in enumerate((("9f3a…", "Asha"), ("41c7…", "Ravi"),
                                     ("e20b…", "Meera"))):
        key = "accent" if i == 0 else "ink"
        o.append(text(tx + 12, ty + 40 + i * 18, tok, t, "faint", 10))
        o.append(text(tx + 62, ty + 40 + i * 18, name, t, key, 10, "700" if i == 0 else None))
    o.append(arrow(tx + 58, ty + 96, tx + 58, ty + 128, t))
    o.append(text(tx + 58, ty + 146, "Asha: hi", t, "ink", 12, "700", anchor="middle"))
    o.append(text(x0, 224, "/say has no name field at all.", t, "faint", 10))
    o.append(text(x0, 238, "the token comes from esp_random() at /join.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch1_fig3(t):
    """Capacity: eight radios, eight leases, and the ninth phone that never gets in."""
    w, h = 900, 320
    o = figure(w, h, t, "1.3",
               "Eight phones fill the room. A ninth associates and then waits for an address "
               "that never comes.")
    rx, ry, rw, rh = 48, 70, 560, 126
    o.append(box(rx, ry, rw, rh, t, stroke="accent", fill="bg", rx=8))
    o.append(text(rx + 14, ry + 20, "the room · softAP(…, max_connection = 8)", t, "mute", 10))
    for i in range(8):
        px = rx + 22 + i * 66
        o.append(phone(px, ry + 36, t))
        o.append(text(px + 13, ry + 100, f"lease {i + 1}", t, "accent", 10, anchor="middle"))
    o.append(text(rx + 14, ry + rh + 20, "DHCP pool: 8 leases  "
                  "(CONFIG_LWIP_DHCPS_MAX_STATION_NUM = 8)", t, "faint", 10))
    # the ninth
    nx = 700
    o.append(phone(nx, ry + 36, t))
    o.append(f'<rect x="{nx - 4}" y="{ry + 32}" width="34" height="54" rx="7" fill="none" '
             f'stroke="{t["faint"]}" stroke-dasharray="3 3"/>')
    o.append(arrow(nx - 8, ry + 59, rx + rw + 8, ry + 59, t, "mute", dashed=True))
    o.append(text(nx + 13, ry + 106, "the ninth", t, "ink", 11, "700", anchor="middle"))
    o.append(text(nx + 13, ry + 122, "WiFi icon: connected", t, "faint", 10, anchor="middle"))
    o.append(text(nx + 13, ry + 136, "address: never", t, "accent", 10, anchor="middle"))
    o.append(text(48, 248, "Leave out the fifth argument and softAP() quietly stops at four.",
                  t, "mute", 11))
    o.append(text(48, 264, "Names outlive radios: 24 held, each for 120 s after its phone "
                  "goes quiet.", t, "mute", 11))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch1_opener, "fig-1-1": ch1_fig1, "fig-1-2": ch1_fig2, "fig-1-3": ch1_fig3}
