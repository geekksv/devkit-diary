"""Chapter 19's opener and figures. Drawn by scripts/figures.py — see that file."""

from figures import *  # noqa: F401,F403 — the shared furniture
from plates import phone, laptop, router, text, icon_own, icon_bt, icon_home  # noqa: F401
from cover import board  # noqa: F401

# --- chapter 19 · WiFi Activity Monitor ----------------------------------------------------------
#
# Every constant here is from src/watch: upstream 1.1.1.1 / 8.8.8.8 on port 53 (watch.ino);
# WAKE_MS = 30000, WAKE = 14 names, DEVICES = 12, SLOTS = 18, FEED = 24 (activity.h); the suffix
# table and label-exact matching are activity.h's APPS[] and endsLabel().


def ch19_picto(t):
    o = [phone(628, 88, t, 24, 42),
         arrow(658, 100, 716, 100, t),
         text(687, 92, "names", t, "accent", 9, anchor="middle"),
         f'<path d="M658 122 L716 122" stroke="{t["faint"]}" stroke-width="1.2" '
         f'stroke-dasharray="2 3"/>',
         text(687, 138, "●●●●", t, "faint", 9, anchor="middle"),
         mini_board(756, 111, t, 0.7),
         arrow(784, 111, 826, 111, t, "mute"),
         icon_home(842, 111, t["mute"], 1.3)]
    return "".join(o)


def ch19_opener(t):
    return opener(19, "WiFi Activity Monitor",
                  "Where you go, never what you say — handed back to you.",
                  ch19_picto, t)


def ch19_fig1(t):
    """Two lanes through the board: the names in the clear, the contents sealed."""
    w, h = 900, 380
    o = figure(w, h, t, "19.1",
               "The board must answer every \"where is this name?\" to give internet. "
               "That stream is the whole log.")
    o.append(phone(60, 120, t, 34, 60))
    o.append(text(77, 202, "a phone", t, "ink", 11, "700", anchor="middle"))
    o.append(text(77, 216, "on devkit-seen", t, "faint", 10, anchor="middle"))
    o.append(board(300, 104, t))
    o.append(text(398, 216, "the board · 192.168.4.1", t, "ink", 11, "700", anchor="middle"))
    o.append(text(398, 230, "DNS on port 53 + NAPT gateway", t, "faint", 10, anchor="middle"))
    o.append(f'<g transform="translate(712 132)">{router(0, 0, t)}</g>')
    o.append(text(751, 202, "home WiFi", t, "ink", 11, "700", anchor="middle"))
    o.append(text(751, 216, "→ 1.1.1.1 · 8.8.8.8", t, "faint", 10, anchor="middle"))

    # lane 1: the names, readable
    o.append(text(110, 92, "1 · THE NAME — in the clear", t, "accent", 10, "700", spacing=1))
    o.append(arrow(102, 130, 290, 130, t))
    o.append(text(196, 122, "where is", t, "ink", 10, anchor="middle"))
    o.append(text(196, 146, "scontent.cdninstagram.com?", t, "ink", 10, anchor="middle"))
    o.append(arrow(506, 130, 704, 146, t))
    o.append(text(606, 126, "forwarded, unblocked", t, "mute", 10, anchor="middle"))

    # lane 2: the contents, sealed
    o.append(f'<path d="M102 168 L290 168" stroke="{t["faint"]}" stroke-width="1.4" '
             f'stroke-dasharray="3 4"/>')
    o.append(text(196, 184, "https ●●●●●●●●", t, "faint", 10, anchor="middle"))
    o.append(f'<path d="M506 168 L704 168" stroke="{t["faint"]}" stroke-width="1.4" '
             f'stroke-dasharray="3 4"/>')
    o.append(text(606, 184, "passed along, unreadable", t, "faint", 10, anchor="middle"))
    o.append(text(110, 252, "2 · THE CONTENT — encrypted", t, "faint", 10, "700", spacing=1))

    # the one line
    o.append(box(300, 270, 300, 46, t, stroke="accent"))
    o.append(text(450, 290, "seen(device, name)", t, "accent", 12, "700", anchor="middle"))
    o.append(text(450, 306, "the one line added to chapter 14's forwarder", t, "mute", 10,
                  anchor="middle"))
    o.append(arrow(398, 236, 398, 266, t))
    o.append(text(620, 290, "The board blocks nothing", t, "mute", 10))
    o.append(text(620, 306, "and reads nothing private.", t, "mute", 10))
    o.append("</svg>")
    return "\n".join(o)


def ch19_fig2(t):
    """Names become apps: label-exact suffix matching, and the registrable-domain fallback."""
    w, h = 900, 390
    o = figure(w, h, t, "19.2",
               "A suffix matches only on a dot, so evilgoogle.com is never Google. "
               "Unknown names group by their last two labels.")
    xs = (48, 362, 572, 742)
    for x, head in zip(xs, ("the name a device asked for", "matched suffix", "becomes",
                            "tracker?")):
        o.append(text(x, 72, head.upper(), t, "mute", 10, "700", spacing=1))
    o.append(f'<path d="M48 82 L852 82" stroke="{t["rule"]}"/>')
    rows = [
        ("scontent.cdninstagram.com", "cdninstagram.com", "Instagram", False, "ink"),
        ("r4---sn.googlevideo.com", "googlevideo.com", "YouTube", False, "ink"),
        ("stats.g.doubleclick.net", "doubleclick.net", "Google Ads", True, "ink"),
        ("settings.crashlytics.com", "crashlytics.com", "Crashlytics", True, "ink"),
        ("evilgoogle.com", "google.com ✗ no dot", "evilgoogle.com", False, "faint"),
        ("a.b.example.com", "— none —", "example.com", False, "faint"),
    ]
    y = 110
    for name, suffix, app, tracker, key in rows:
        # split the name so the matched suffix is drawn in the accent
        if key == "ink" and name.endswith(suffix):
            head = name[: len(name) - len(suffix)]
            o.append(f'<text x="48" y="{y}" font-family="{MONO}" font-size="11">'
                     f'<tspan fill="{t["mute"]}">{esc(head)}</tspan>'
                     f'<tspan fill="{t["accent"]}" font-weight="700">{esc(suffix)}</tspan>'
                     f'</text>')
        else:
            o.append(text(48, y, name, t, "mute", 11))
        o.append(text(xs[1], y, suffix, t, "accent" if key == "ink" else "faint", 11))
        o.append(arrow(xs[2] - 32, y - 4, xs[2] - 8, y - 4, t, "mute"))
        o.append(text(xs[2], y, app, t, key, 11, "700"))
        if tracker:
            o.append(box(xs[3], y - 14, 64, 20, t, stroke="accent", rx=10))
            o.append(text(xs[3] + 32, y, "tracker", t, "accent", 10, "700", anchor="middle"))
        else:
            o.append(text(xs[3] + 32, y, "—", t, "faint", 11, anchor="middle"))
        y += 34
    o.append(f'<path d="M48 {y - 18} L852 {y - 18}" stroke="{t["rule"]}"/>')
    o.append(text(48, y + 6, "Example names. The table is 95 suffixes in activity.h (APPS[]); "
                  "first match wins, so the more specific suffix is listed first.", t, "faint",
                  10))
    o.append("</svg>")
    return "\n".join(o)


def ch19_fig3(t):
    """The wake-up burst: the distinct apps a device reaches in its first 30 seconds."""
    w, h = 900, 400
    o = figure(w, h, t, "19.3",
               "The first 30 s after a device appears are kept as its wake-up burst — "
               "at most 14 distinct apps.")
    x0, x1, y = 80, 840, 150
    span = 45.0                         # seconds drawn

    def X(s):
        return x0 + s / span * (x1 - x0)

    o.append(f'<rect x="{X(0)}" y="{y - 46}" width="{X(30) - X(0)}" height="92" rx="4" '
             f'fill="{t["accent"]}" opacity="0.10" stroke="{t["accent"]}" stroke-width="1"/>')
    o.append(text(X(15), y - 54, "WAKE_MS = 30000 — the wake-up window", t, "accent", 10, "700",
                  anchor="middle"))
    o.append(f'<path d="M{x0} {y} L{x1} {y}" stroke="{t["rule"]}" stroke-width="1.4"/>')
    for s in range(0, 46, 5):
        o.append(f'<path d="M{X(s)} {y + 46} L{X(s)} {y + 52}" stroke="{t["faint"]}"/>')
        o.append(text(X(s), y + 66, f"{s} s", t, "faint", 9, anchor="middle"))
    o.append(text(X(0), y + 82, "first lookup", t, "mute", 9, anchor="middle"))

    # example lookups: (seconds, app, tracker, above?)
    looks = [(0.4, "Apple", 0, 1), (1.1, "iCloud", 0, 0), (1.9, "Google", 0, 1),
             (2.6, "Crashlytics", 1, 0), (4.0, "WhatsApp", 0, 1), (5.2, "Instagram", 0, 0),
             (6.8, "Meta Pixel", 1, 1), (9.5, "AppsFlyer", 1, 0), (14.0, "Spotify", 0, 1),
             (22.0, "Google Ads", 1, 0), (34.0, "YouTube", 0, 1)]
    for i, (s, app, tr, up) in enumerate(looks, 1):
        inside = s <= 30
        key = ("accent" if tr else "ink") if inside else "faint"
        o.append(f'<circle cx="{X(s)}" cy="{y}" r="4" fill="{t[key]}"/>')
        ty = y - 14 if up else y + 22
        o.append(text(X(s), ty, str(i), t, key, 9, "700", anchor="middle"))
    o.append(text(X(34), y + 36, "late: not in the burst", t, "faint", 9, anchor="middle"))

    # the key: numbered names in two rows
    lx, ly = 80, y + 106
    for i, (s, app, tr, up) in enumerate(looks, 1):
        inside = s <= 30
        key = ("accent" if tr else "ink") if inside else "faint"
        col, row = (i - 1) % 6, (i - 1) // 6
        o.append(text(lx + col * 128, ly + row * 18, f"{i} {app}", t, key, 10,
                      "700" if tr and inside else None))
    y2 = ly + 40
    o.append(f'<circle cx="86" cy="{y2}" r="4" fill="{t["accent"]}"/>')
    o.append(text(96, y2 + 4, "tracker", t, "mute", 10))
    o.append(f'<circle cx="166" cy="{y2}" r="4" fill="{t["ink"]}"/>')
    o.append(text(176, y2 + 4, "app", t, "mute", 10))
    o.append(text(230, y2 + 4, "Example lookups — the window and the 14-name cap are "
                  "activity.h's; the times and names are illustrative.", t, "faint", 10))
    o.append("</svg>")
    return "\n".join(o)


FIGURES = {"opener": ch19_opener, "fig-19-1": ch19_fig1, "fig-19-2": ch19_fig2,
           "fig-19-3": ch19_fig3}
