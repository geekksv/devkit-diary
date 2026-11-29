#pragma once
// Tap War's rules, with nothing from Arduino in them, so a laptop can test them
// (tools/game_test.cpp). tapwar.ino runs the board's own WiFi and web server; this file is the
// referee: who is on which team, how hard each side pulls, where the rope is, and who wins.
//
// The rope is a number from -1000 (Red has pulled it all the way) to +1000 (Blue has). Each tap
// pulls the rope toward that team, divided by the team's size so a small team is not doomed — it's
// taps PER PLAYER that count. Mashing faster than a thumb can is capped, so no autoclickers.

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
    va_list a;
    va_start(a, fmt);
    const int w = vsnprintf(b + n, n < cap ? cap - n : 0, fmt, a);
    va_end(a);
    if (w > 0) n = n + w < cap ? n + w : cap - 1;
  }
  void str(const char *s) {
    add("\"");
    for (; *s; s++) {
      if (*s == '"' || *s == '\\') add("\\%c", *s);
      else if ((unsigned char)*s < 0x20) add(" ");
      else add("%c", *s);
    }
    add("\"");
  }
};

static const int PLAYERS = 10, NAME_LEN = 14;
static const int WIN = 1000;                      // rope reaches +/- this: that team wins
static const uint32_t COUNTDOWN_MS = 3000, ROUND_MS = 30000, GONE_MS = 12000;
static const int PULL = 20;                       // rope units per normalized tap
static const uint32_t TAP_MIN_MS = 35;            // a counted tap at most this often (~28/s) — no autoclickers
static const uint32_t GOLDEN_MS = 2500;           // a golden window: taps count triple

enum Phase : uint8_t { LOBBY, COUNTDOWN, PLAYING, OVER };
static const char *const PHASE_NAME[] = {"lobby", "countdown", "playing", "over"};

struct Player {
  uint16_t id;                 // 0: free
  int8_t team;                 // 0 red, 1 blue, -1 unassigned
  char name[NAME_LEN + 1];
  uint32_t taps;               // this round
  uint32_t lastTapAt;          // for the rate cap
  uint32_t lastSeen;
};

struct Game {
  Phase phase;
  int32_t rope;                // -1000..1000
  Player players[PLAYERS];
  uint16_t nextId;
  uint32_t phaseEnd;           // countdown end, or round end
  uint32_t goldenUntil, lastGolden;
  int8_t winner;               // -1 none, 0 red, 1 blue
  uint16_t redWins, blueWins;
  uint32_t ver;
};

static Game G;
static uint32_t (*gRand)() = nullptr;

inline void gameInit() {
  memset(&G, 0, sizeof G);
  G.nextId = 1;
  G.winner = -1;
  G.ver = 1;
}

inline void cleanName(const char *in, char *out) {
  while (*in == ' ') in++;
  int n = 0;
  for (; *in && n < NAME_LEN; in++) {
    const unsigned char c = *in;
    if (c < 0x20 || c == 0x7f) continue;
    out[n++] = (char)c;
  }
  if (*in) { while (n > 0 && ((unsigned char)out[n - 1] & 0xC0) == 0x80) n--; if (n > 0 && ((unsigned char)out[n - 1] & 0xC0) == 0xC0) n--; }
  while (n > 0 && out[n - 1] == ' ') n--;
  out[n] = 0;
  if (!n) strcpy(out, "Player");
}

inline Player *findP(uint16_t id) {
  if (!id) return nullptr;
  for (auto &p : G.players) if (p.id == id) return &p;
  return nullptr;
}
inline int teamSize(int team) {
  int n = 0;
  for (auto &p : G.players) if (p.id && p.team == team) n++;
  return n;
}

// Joins the smaller team (keeps the sides even). Returns the id.
inline uint16_t join(const char *name, uint32_t now) {
  Player *slot = nullptr;
  for (auto &p : G.players) if (!p.id) { slot = &p; break; }
  if (!slot) {                                    // full: reuse the one gone longest
    slot = &G.players[0];
    for (auto &p : G.players) if (p.lastSeen < slot->lastSeen) slot = &p;
  }
  memset(slot, 0, sizeof *slot);
  slot->id = G.nextId++;
  if (!G.nextId) G.nextId = 1;
  cleanName(name, slot->name);
  slot->team = teamSize(0) <= teamSize(1) ? 0 : 1;
  slot->lastSeen = now;
  G.ver++;
  return slot->id;
}

inline bool setTeam(uint16_t id, int team) {
  Player *p = findP(id);
  if (!p || team < 0 || team > 1 || G.phase == PLAYING) return false;
  p->team = (int8_t)team;
  G.ver++;
  return true;
}

inline void startRound(uint32_t now) {
  for (auto &p : G.players) p.taps = 0;
  G.rope = 0;
  G.winner = -1;
  G.phase = COUNTDOWN;
  G.phaseEnd = now + COUNTDOWN_MS;
  G.goldenUntil = 0;
  G.lastGolden = now;
  G.ver++;
}

// A burst of taps from one player. `count` is how many since they last told us; it's capped to a
// human rate, and only counts while PLAYING.
inline void tap(uint16_t id, int count, uint32_t now) {
  Player *p = findP(id);
  if (!p) return;
  p->lastSeen = now;
  if (G.phase != PLAYING || count <= 0 || p->team < 0) return;
  // cap to the time since the last counted tap, so nobody can script it
  const uint32_t since = now - p->lastTapAt;
  int allowed = (int)(since / TAP_MIN_MS) + 1;
  if (count > allowed) count = allowed;
  if (count <= 0) return;
  p->lastTapAt = now;
  p->taps += count;
  const int size = teamSize(p->team) > 0 ? teamSize(p->team) : 1;
  int pull = PULL * count / size;
  if (pull < 1) pull = 1;
  if (G.goldenUntil && now < G.goldenUntil) pull *= 3;   // golden window
  G.rope += (p->team == 1 ? pull : -pull);
  if (G.rope > WIN) G.rope = WIN;
  if (G.rope < -WIN) G.rope = -WIN;
  if (G.rope == WIN || G.rope == -WIN) {
    G.phase = OVER;
    G.winner = G.rope > 0 ? 1 : 0;
    if (G.winner == 1) G.blueWins++; else G.redWins++;
  }
  G.ver++;
}

inline void tick(uint32_t now) {
  if (G.phase == COUNTDOWN && (int32_t)(now - G.phaseEnd) >= 0) {
    G.phase = PLAYING;
    G.phaseEnd = now + ROUND_MS;
    for (auto &p : G.players) p.lastTapAt = now;    // the rate cap starts counting from GO
    G.ver++;
  } else if (G.phase == PLAYING) {
    // a random golden window now and then
    if (!G.goldenUntil && now - G.lastGolden > 6000 && gRand && gRand() % 100 < 2) {
      G.goldenUntil = now + GOLDEN_MS;
      G.lastGolden = now;
      G.ver++;
    } else if (G.goldenUntil && now >= G.goldenUntil) {
      G.goldenUntil = 0;
      G.lastGolden = now;
      G.ver++;
    }
    if ((int32_t)(now - G.phaseEnd) >= 0) {       // time up: whoever pulled furthest wins
      G.phase = OVER;
      G.winner = G.rope > 0 ? 1 : (G.rope < 0 ? 0 : -1);
      if (G.winner == 1) G.blueWins++; else if (G.winner == 0) G.redWins++;
      G.ver++;
    }
  }
  // drop players who left (not during a live round, to avoid resizing mid-pull)
  if (G.phase == LOBBY || G.phase == OVER) {
    for (auto &p : G.players) if (p.id && now - p.lastSeen > GONE_MS) { memset(&p, 0, sizeof p); G.ver++; }
  }
}

inline void playAgain(uint32_t now) {
  G.phase = LOBBY;
  G.rope = 0;
  G.winner = -1;
  for (auto &p : G.players) p.taps = 0;
  G.ver++;
  (void)now;
}

inline void stateJson(Out &o, uint32_t now, uint32_t since) {
  if (since == G.ver) { o.add("{\"ok\":true,\"same\":true,\"v\":%lu}", (unsigned long)G.ver); return; }
  const uint32_t left = (G.phase == COUNTDOWN || G.phase == PLAYING) && G.phaseEnd > now ? (G.phaseEnd - now) : 0;
  o.add("{\"ok\":true,\"v\":%lu,\"phase\":\"%s\",\"rope\":%ld,\"win\":%d,\"left\":%lu,\"golden\":%s,"
        "\"red\":%d,\"blue\":%d,\"redWins\":%u,\"blueWins\":%u,\"players\":[",
        (unsigned long)G.ver, PHASE_NAME[G.phase], (long)G.rope, G.winner, (unsigned long)left,
        (G.goldenUntil && now < G.goldenUntil) ? "true" : "false", teamSize(0), teamSize(1), G.redWins, G.blueWins);
  bool first = true;
  for (auto &p : G.players) {
    if (!p.id) continue;
    o.add(first ? "{\"id\":%u,\"team\":%d,\"taps\":%lu,\"name\":" : ",{\"id\":%u,\"team\":%d,\"taps\":%lu,\"name\":",
          p.id, p.team, (unsigned long)p.taps);
    o.str(p.name);
    o.add("}");
    first = false;
  }
  o.add("]}");
}

template <class A> inline void route(const char *path, A arg, uint32_t now, Out &o) {
  auto fail = [&](const char *why) { o.add("{\"ok\":false,\"err\":\"%s\"}", why); };
  const uint16_t id = (uint16_t)strtoul(arg("id"), nullptr, 10);
  if (!strcmp(path, "/state")) { Player *pp = findP(id); if (pp) pp->lastSeen = now; const char *v = arg("v"); return stateJson(o, now, *v ? (uint32_t)strtoul(v, nullptr, 10) : 0); }
  if (!strcmp(path, "/join")) { o.add("{\"ok\":true,\"id\":%u}", join(arg("name"), now)); return; }
  if (!strcmp(path, "/team")) { if (!setTeam(id, atoi(arg("t")))) return fail("no"); return stateJson(o, now, 0); }
  if (!strcmp(path, "/start")) {
    if (G.phase == PLAYING || G.phase == COUNTDOWN) return fail("running");
    if (teamSize(0) == 0 || teamSize(1) == 0) return fail("teams");    // need someone on each side
    startRound(now);
    return stateJson(o, now, 0);
  }
  if (!strcmp(path, "/tap")) { tap(id, atoi(arg("n")), now); o.add("{\"ok\":true,\"rope\":%ld}", (long)G.rope); return; }
  if (!strcmp(path, "/again")) { playAgain(now); return stateJson(o, now, 0); }
  if (!strcmp(path, "/leave")) { Player *p = findP(id); if (p) { memset(p, 0, sizeof *p); G.ver++; } o.add("{\"ok\":true}"); return; }
  fail("what");
}
