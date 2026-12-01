#pragma once
// What the WiFi sees: the honest, metadata-only model of what a phone's traffic reveals, with
// nothing from Arduino in it so a laptop can test it (tools/activity_test.cpp).
//
// The board is the gateway and the DNS server for every device on its WiFi, so it sees the *names*
// each device looks up — where a phone connects — but never the contents, which are encrypted. This
// file turns that stream of (device, domain, time) into something a person can read: which apps a
// device is talking to, how many trackers it hit, and the burst of names it contacts the moment it
// wakes up and joins. Nothing here captures what you type or see — only which services you reach.
//
// It is deliberately a teaching tool: the dashboard shows a visible "this is recorded" line, and it
// works for ANY device on the network, which is exactly the point — this is what an open WiFi, or
// your router, or your ISP can see about you, shown back to you honestly.

#include <stdint.h>
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>

struct Out {
  char *b;
  int cap, n;
  void add(const char *fmt, ...) {
    va_list a; va_start(a, fmt);
    const int w = vsnprintf(b + n, n < cap ? cap - n : 0, fmt, a); va_end(a);
    if (w > 0) n = n + w < cap ? n + w : cap - 1;
  }
  void str(const char *s) {
    add("\"");
    for (; *s; s++) { if (*s == '"' || *s == '\\') add("\\%c", *s); else if ((unsigned char)*s < 0x20) add(" "); else add("%c", *s); }
    add("\"");
  }
};

static const int DEVICES = 12, NAMELEN = 18, SLOTS = 18, WAKE = 14, APPLEN = 22, FEED = 24, TOP = 7;
static const uint32_t WAKE_MS = 30000, DAY_MS = 86400000UL;

// domain suffix -> the service a person would recognise, and whether it exists only to track you.
struct AppDef { const char *suffix; const char *name; uint8_t tracker; };
static const AppDef APPS[] = {
  // trackers / ad networks — the domains that follow you around
  {"doubleclick.net", "Google Ads", 1}, {"googlesyndication.com", "Google Ads", 1},
  {"googleadservices.com", "Google Ads", 1}, {"google-analytics.com", "Google Analytics", 1},
  {"googletagmanager.com", "Google Tag Manager", 1}, {"scorecardresearch.com", "Scorecard", 1},
  {"adnxs.com", "AppNexus Ads", 1}, {"adsrvr.org", "The Trade Desk", 1},
  {"amazon-adsystem.com", "Amazon Ads", 1}, {"facebook.net", "Meta Pixel", 1},
  {"branch.io", "Branch", 1}, {"appsflyer.com", "AppsFlyer", 1}, {"adjust.com", "Adjust", 1},
  {"crashlytics.com", "Crashlytics", 1}, {"sentry.io", "Sentry", 1}, {"bugsnag.com", "Bugsnag", 1},
  {"mixpanel.com", "Mixpanel", 1}, {"segment.com", "Segment", 1}, {"amplitude.com", "Amplitude", 1},
  {"flurry.com", "Flurry", 1}, {"criteo.com", "Criteo Ads", 1}, {"taboola.com", "Taboola", 1},
  {"outbrain.com", "Outbrain", 1}, {"onesignal.com", "OneSignal", 1}, {"unity3d.com", "Unity Ads", 1},
  // apps and services
  {"cdninstagram.com", "Instagram", 0}, {"instagram.com", "Instagram", 0},
  {"whatsapp.net", "WhatsApp", 0}, {"whatsapp.com", "WhatsApp", 0},
  {"fbcdn.net", "Facebook", 0}, {"facebook.com", "Facebook", 0}, {"messenger.com", "Messenger", 0},
  {"googlevideo.com", "YouTube", 0}, {"youtube.com", "YouTube", 0}, {"ytimg.com", "YouTube", 0},
  {"youtubei.googleapis.com", "YouTube", 0}, {"gstatic.com", "Google", 0}, {"gvt1.com", "Google", 0},
  {"gvt2.com", "Google", 0}, {"googleapis.com", "Google", 0}, {"google.com", "Google", 0},
  {"gmail.com", "Gmail", 0}, {"tiktokcdn.com", "TikTok", 0}, {"tiktokv.com", "TikTok", 0},
  {"tiktok.com", "TikTok", 0}, {"musical.ly", "TikTok", 0}, {"snapchat.com", "Snapchat", 0},
  {"sc-cdn.net", "Snapchat", 0}, {"netflix.com", "Netflix", 0}, {"nflxvideo.net", "Netflix", 0},
  {"nflximg.net", "Netflix", 0}, {"spotify.com", "Spotify", 0}, {"scdn.co", "Spotify", 0},
  {"icloud.com", "iCloud", 0}, {"mzstatic.com", "Apple", 0}, {"aaplimg.com", "Apple", 0},
  {"apple-dns.net", "Apple", 0}, {"apple.com", "Apple", 0}, {"office.com", "Microsoft 365", 0},
  {"windows.com", "Microsoft", 0}, {"live.com", "Microsoft", 0}, {"microsoft.com", "Microsoft", 0},
  {"bing.com", "Bing", 0}, {"media-amazon.com", "Amazon", 0}, {"ssl-images-amazon.com", "Amazon", 0},
  {"primevideo.com", "Prime Video", 0}, {"amazon.com", "Amazon", 0}, {"twimg.com", "X (Twitter)", 0},
  {"twitter.com", "X (Twitter)", 0}, {"x.com", "X (Twitter)", 0}, {"reddit.com", "Reddit", 0},
  {"redd.it", "Reddit", 0}, {"redditmedia.com", "Reddit", 0}, {"discord.com", "Discord", 0},
  {"discordapp.com", "Discord", 0}, {"telegram.org", "Telegram", 0}, {"linkedin.com", "LinkedIn", 0},
  {"licdn.com", "LinkedIn", 0}, {"pinterest.com", "Pinterest", 0}, {"pinimg.com", "Pinterest", 0},
  {"github.com", "GitHub", 0}, {"githubusercontent.com", "GitHub", 0}, {"cloudflare.com", "Cloudflare", 0},
  {"akamaihd.net", "Akamai CDN", 0}, {"akamai.net", "Akamai CDN", 0}, {"cloudfront.net", "CloudFront", 0},
  {"fastly.net", "Fastly CDN", 0}, {"hotstar.com", "Hotstar", 0}, {"jiocinema.com", "JioCinema", 0},
  {"zoom.us", "Zoom", 0}, {"paytm.com", "Paytm", 0}, {"phonepe.com", "PhonePe", 0},
  {"flipkart.com", "Flipkart", 0}, {"swiggy.com", "Swiggy", 0}, {"zomato.com", "Zomato", 0},
};
static const int NAPPS = sizeof APPS / sizeof APPS[0];

// does `domain` end with `suffix` on a label boundary (foo.bar.com ends with bar.com, not ar.com)?
inline bool endsLabel(const char *domain, const char *suffix) {
  const int dl = (int)strlen(domain), sl = (int)strlen(suffix);
  if (sl > dl) return false;
  if (memcmp(domain + dl - sl, suffix, sl) != 0) return false;
  return dl == sl || domain[dl - sl - 1] == '.';
}

// the registrable name (last two labels) for a domain we don't recognise, so unknown traffic still
// groups sensibly: a.b.example.com -> example.com
inline void registrable(const char *domain, char *out, int max) {
  const char *p2 = nullptr, *p1 = nullptr;
  for (const char *c = domain; *c; c++) if (*c == '.') { p1 = p2; p2 = c; }
  const char *start = p1 ? p1 + 1 : domain;
  int i = 0; for (; start[i] && i < max; i++) out[i] = start[i]; out[i] = 0;
}

inline void resolveApp(const char *domain, char *name, uint8_t *tracker) {
  for (int i = 0; i < NAPPS; i++)
    if (endsLabel(domain, APPS[i].suffix)) {
      strncpy(name, APPS[i].name, APPLEN); name[APPLEN] = 0; *tracker = APPS[i].tracker; return;
    }
  registrable(domain, name, APPLEN); *tracker = 0;
}

struct Slot { char app[APPLEN + 1]; uint16_t today, total; uint8_t tracker; uint32_t lastAt; };
struct Device {
  uint32_t ip;
  char name[NAMELEN + 1];
  uint32_t firstSeen, lastSeen, total, day;
  Slot slots[SLOTS]; uint8_t nslots;
  char wake[WAKE][APPLEN + 1]; uint8_t nwake; uint8_t wakeClosed;
};
struct FeedItem { uint32_t ip; char app[APPLEN + 1]; uint8_t tracker; uint32_t at; };

struct World {
  Device dev[DEVICES]; uint8_t ndev;
  FeedItem feed[FEED]; uint8_t feedSeq;
  uint32_t total, trackerHits, ver;
};
static World W;

inline void activityInit() { memset(&W, 0, sizeof W); W.ver = 1; }

inline Device *findDev(uint32_t ip) { for (int i = 0; i < W.ndev; i++) if (W.dev[i].ip == ip) return &W.dev[i]; return nullptr; }

inline Device *getDev(uint32_t ip, uint32_t now) {
  Device *d = findDev(ip);
  if (d) return d;
  if (W.ndev < DEVICES) d = &W.dev[W.ndev++];
  else { d = &W.dev[0]; for (int i = 1; i < W.ndev; i++) if (W.dev[i].lastSeen < d->lastSeen) d = &W.dev[i]; }   // evict the stalest
  memset(d, 0, sizeof *d);
  d->ip = ip; d->firstSeen = now; d->lastSeen = now; d->day = now / DAY_MS;
  return d;
}

inline Slot *getSlot(Device *d, const char *app, uint32_t now) {
  for (int i = 0; i < d->nslots; i++) if (!strcmp(d->slots[i].app, app)) return &d->slots[i];
  Slot *s;
  if (d->nslots < SLOTS) s = &d->slots[d->nslots++];
  else { s = &d->slots[0]; for (int i = 1; i < d->nslots; i++) if (d->slots[i].lastAt < s->lastAt) s = &d->slots[i]; }
  memset(s, 0, sizeof *s);
  strncpy(s->app, app, APPLEN); s->app[APPLEN] = 0;
  return s;
}

// the one call the board makes for every DNS question it forwards.
inline void seen(uint32_t ip, const char *domain, uint32_t now) {
  char app[APPLEN + 1]; uint8_t tracker;
  resolveApp(domain, app, &tracker);
  Device *d = getDev(ip, now);
  d->lastSeen = now;
  const uint32_t curDay = now / DAY_MS;
  if (curDay != d->day) { for (int i = 0; i < d->nslots; i++) d->slots[i].today = 0; d->day = curDay; }
  Slot *s = getSlot(d, app, now);
  if (s->today < 0xffff) s->today++;
  if (s->total < 0xffff) s->total++;
  s->tracker = tracker; s->lastAt = now;
  d->total++; W.total++;
  if (tracker) W.trackerHits++;
  // wake-up: the burst of names in the first WAKE_MS after a device appears
  if (!d->wakeClosed) {
    if (now - d->firstSeen > WAKE_MS) d->wakeClosed = 1;
    else {
      bool have = false; for (int i = 0; i < d->nwake; i++) if (!strcmp(d->wake[i], app)) have = true;
      if (!have && d->nwake < WAKE) { strncpy(d->wake[d->nwake], app, APPLEN); d->wake[d->nwake][APPLEN] = 0; d->nwake++; }
    }
  }
  FeedItem &f = W.feed[W.feedSeq++ % FEED];
  f.ip = ip; strncpy(f.app, app, APPLEN); f.app[APPLEN] = 0; f.tracker = tracker; f.at = now;
  W.ver++;
}

inline bool nameDevice(uint32_t ip, const char *name) {
  Device *d = findDev(ip); if (!d) return false;
  int n = 0; for (const char *c = name; *c && n < NAMELEN; c++) if ((unsigned char)*c >= ' ') d->name[n++] = *c;
  while (n > 0 && d->name[n - 1] == ' ') n--;
  d->name[n] = 0; W.ver++; return true;
}

inline bool forgetDevice(uint32_t ip) {
  for (int i = 0; i < W.ndev; i++) if (W.dev[i].ip == ip) {
    for (int j = i + 1; j < W.ndev; j++) W.dev[j - 1] = W.dev[j];
    W.ndev--; W.ver++; return true;
  }
  return false;
}

inline int trackerCount(const Device *d) { int n = 0; for (int i = 0; i < d->nslots; i++) if (d->slots[i].tracker) n++; return n; }

inline void ipStr(uint32_t ip, char *out) {   // ip is network order (as from sin_addr.s_addr)
  const uint8_t *b = (const uint8_t *)&ip;
  snprintf(out, 16, "%u.%u.%u.%u", b[0], b[1], b[2], b[3]);
}

// top slots by today's count (then total), newest-first tiebreak; fills idx[], returns how many.
inline int topSlots(const Device *d, int idx[], int want) {
  int order[SLOTS]; for (int i = 0; i < d->nslots; i++) order[i] = i;
  for (int i = 0; i < d->nslots; i++)
    for (int j = i + 1; j < d->nslots; j++) {
      const Slot &A = d->slots[order[i]], &B = d->slots[order[j]];
      if (B.today > A.today || (B.today == A.today && B.total > A.total)) { int t = order[i]; order[i] = order[j]; order[j] = t; }
    }
  int n = d->nslots < want ? d->nslots : want;
  for (int i = 0; i < n; i++) idx[i] = order[i];
  return n;
}

inline void deviceJson(Out &o, const Device *d, uint32_t now) {
  char ip[16]; ipStr(d->ip, ip);
  o.add("{\"ip\":"); o.str(ip);
  o.add(",\"name\":"); o.str(d->name);
  o.add(",\"seen\":%lu,\"since\":%lu,\"total\":%lu,\"trackers\":%d,\"apps\":[",
        (unsigned long)((now - d->lastSeen) / 1000), (unsigned long)((now - d->firstSeen) / 1000),
        (unsigned long)d->total, trackerCount(d));
  int idx[TOP]; const int n = topSlots(d, idx, TOP);
  for (int i = 0; i < n; i++) {
    const Slot &s = d->slots[idx[i]];
    o.add(i ? "," : ""); o.add("{\"app\":"); o.str(s.app);
    o.add(",\"today\":%u,\"total\":%u,\"tracker\":%u}", s.today, s.total, s.tracker);
  }
  o.add("],\"wake\":[");
  for (int i = 0; i < d->nwake; i++) { o.add(i ? "," : ""); o.str(d->wake[i]); }
  o.add("]}");
}

inline void stateJson(Out &o, uint32_t now, uint32_t since) {
  if (since == W.ver) { o.add("{\"ok\":true,\"same\":true,\"v\":%lu}", (unsigned long)W.ver); return; }
  o.add("{\"ok\":true,\"v\":%lu,\"total\":%lu,\"trackerHits\":%lu,\"devices\":[",
        (unsigned long)W.ver, (unsigned long)W.total, (unsigned long)W.trackerHits);
  // devices, most recently active first
  int order[DEVICES]; for (int i = 0; i < W.ndev; i++) order[i] = i;
  for (int i = 0; i < W.ndev; i++)
    for (int j = i + 1; j < W.ndev; j++)
      if (W.dev[order[j]].lastSeen > W.dev[order[i]].lastSeen) { int t = order[i]; order[i] = order[j]; order[j] = t; }
  for (int i = 0; i < W.ndev; i++) { o.add(i ? "," : ""); deviceJson(o, &W.dev[order[i]], now); }
  o.add("],\"feed\":[");
  const uint32_t from = W.feedSeq > FEED ? W.feedSeq - FEED : 0;
  bool first = true;
  for (uint32_t i = W.feedSeq; i > from; i--) {               // newest first
    const FeedItem &f = W.feed[(i - 1) % FEED];
    char ip[16]; ipStr(f.ip, ip);
    o.add(first ? "{" : ",{"); o.add("\"ip\":"); o.str(ip); o.add(",\"app\":"); o.str(f.app);
    o.add(",\"tracker\":%u,\"ago\":%lu}", f.tracker, (unsigned long)((now - f.at) / 1000));
    first = false;
  }
  o.add("]}");
}

// parse "a.b.c.d" into the same network-order uint32 the board stores (so /name and /forget match).
inline bool inet_ish(const char *s, uint32_t *out) {
  unsigned b[4]; if (!s || sscanf(s, "%u.%u.%u.%u", &b[0], &b[1], &b[2], &b[3]) != 4) return false;
  uint8_t *p = (uint8_t *)out; p[0] = (uint8_t)b[0]; p[1] = (uint8_t)b[1]; p[2] = (uint8_t)b[2]; p[3] = (uint8_t)b[3]; return true;
}

template <class A> inline void route(const char *path, A arg, uint32_t now, Out &o) {
  if (!strcmp(path, "/state")) { const char *v = arg("v"); return stateJson(o, now, *v ? (uint32_t)strtoul(v, nullptr, 10) : 0); }
  if (!strcmp(path, "/name")) {
    uint32_t ip = 0; inet_ish(arg("ip"), &ip);
    o.add("{\"ok\":%s}", nameDevice(ip, arg("name")) ? "true" : "false"); return;
  }
  if (!strcmp(path, "/forget")) {
    uint32_t ip = 0; inet_ish(arg("ip"), &ip);
    o.add("{\"ok\":%s}", forgetDevice(ip) ? "true" : "false"); return;
  }
  o.add("{\"ok\":false,\"err\":\"what\"}");
}
