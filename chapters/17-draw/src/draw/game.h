#pragma once
// Draw & Guess: the rules AND the live-drawing relay, with nothing from Arduino in them, so a
// laptop can test both (tools/game_test.cpp). drawguess.ino runs the board's own WiFi; this file is
// the referee and the canvas.
//
// Each round one player is the DRAWER: they get a secret word and sketch it. Their pen becomes tiny
// "ink ops" (move, line, colour, pen-up, clear), kept here in a bounded log; everyone else asks
// "any ink since op #N?" and replays it onto their own canvas. Guessers type guesses; a correct one
// scores them (first gets the most) and the drawer too, and is hidden from the others.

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

static const int PLAYERS = 10, NAME_LEN = 14, WORD_LEN = 18, FEED = 12;
static const int MAX_OPS = 1400, INK_CHUNK = 260;
static const uint32_t PICK_MS = 15000, ROUND_MS = 75000, REVEAL_MS = 4500, GONE_MS = 15000;

static const char *const WORDS[] = {
  "cat", "dog", "house", "tree", "car", "sun", "moon", "star", "fish", "bird", "apple", "banana",
  "pizza", "cake", "phone", "clock", "chair", "table", "door", "key", "boat", "plane", "train", "bike",
  "flower", "cloud", "rain", "snowman", "ghost", "robot", "rocket", "guitar", "drum", "crown", "ring",
  "shoe", "hat", "glasses", "umbrella", "ladder", "bridge", "mountain", "river", "beach", "island",
  "camera", "book", "pencil", "scissors", "bottle", "cup", "spoon", "fork", "candle", "balloon",
  "kite", "snake", "spider", "butterfly", "elephant", "lion", "frog", "turtle", "whale", "octopus",
  "heart", "smile", "eye", "hand", "football", "basket", "sandwich", "icecream", "donut", "lamp",
};
static const int NWORDS = sizeof WORDS / sizeof WORDS[0];

enum Phase : uint8_t { LOBBY, PICK, DRAW, REVEAL, OVER };
static const char *const PHASE_NAME[] = {"lobby", "pick", "draw", "reveal", "over"};

// an ink op: t=0 move,1 line,2 colour,3 pen-up,4 clear. move/line: a=x,b=y (0..1000).
// colour: a=rgb565, b=width.
struct Op { uint8_t t; uint16_t a, b; };

struct Player {
  uint16_t id;
  char name[NAME_LEN + 1];
  uint32_t score;
  int32_t roundScore;
  bool guessed, drawn;
  uint32_t lastSeen;
};

struct Feed { char name[NAME_LEN + 1]; char text[WORD_LEN + 2]; uint8_t kind; };   // kind 0 chat, 1 correct, 2 join/system

struct Game {
  Phase phase;
  Player players[PLAYERS];
  uint16_t nextId, drawer;
  char word[WORD_LEN + 1];
  char choices[3][WORD_LEN + 1];
  uint32_t phaseEnd;
  uint16_t roundNum, totalRounds;
  uint8_t correct;                 // guessers right this round
  Op ops[MAX_OPS];
  int opN;
  Feed feed[FEED];
  uint8_t feedSeq;
  int8_t winner;
  uint32_t ver;
};

static Game D;
static uint32_t (*gRand)() = nullptr;

inline void gameInit() { memset(&D, 0, sizeof D); D.nextId = 1; D.winner = -1; D.ver = 1; }

inline void cleanStr(const char *in, char *out, int max) {
  while (*in == ' ') in++;
  int n = 0;
  for (; *in && n < max; in++) { const unsigned char c = *in; if (c < 0x20 || c == 0x7f) continue; out[n++] = (char)c; }
  if (*in) { while (n > 0 && ((unsigned char)out[n - 1] & 0xC0) == 0x80) n--; if (n > 0 && ((unsigned char)out[n - 1] & 0xC0) == 0xC0) n--; }
  while (n > 0 && out[n - 1] == ' ') n--;
  out[n] = 0;
}
inline void lower(const char *in, char *out) { int i = 0; for (; in[i] && i < WORD_LEN; i++) out[i] = (char)tolower((unsigned char)in[i]); out[i] = 0; while (i > 0 && out[i - 1] == ' ') out[--i] = 0; }

inline Player *findP(uint16_t id) { if (!id) return nullptr; for (auto &p : D.players) if (p.id == id) return &p; return nullptr; }
inline int playerCount() { int n = 0; for (auto &p : D.players) n += p.id != 0; return n; }

inline void pushFeed(const char *name, const char *text, uint8_t kind) {
  Feed &f = D.feed[D.feedSeq++ % FEED];
  strncpy(f.name, name, NAME_LEN); f.name[NAME_LEN] = 0;
  strncpy(f.text, text, WORD_LEN + 1); f.text[WORD_LEN + 1] = 0;
  f.kind = kind;
}

inline uint16_t join(const char *name, uint32_t now) {
  Player *slot = nullptr;
  for (auto &p : D.players) if (!p.id) { slot = &p; break; }
  if (!slot) { slot = &D.players[0]; for (auto &p : D.players) if (p.lastSeen < slot->lastSeen) slot = &p; }
  memset(slot, 0, sizeof *slot);
  slot->id = D.nextId++; if (!D.nextId) D.nextId = 1;
  cleanStr(name, slot->name, NAME_LEN); if (!slot->name[0]) strcpy(slot->name, "Player");
  slot->lastSeen = now;
  pushFeed(slot->name, "joined", 2);
  D.ver++;
  return slot->id;
}

inline void pickChoices() {
  for (int i = 0; i < 3; i++) {
    for (;;) {
      const char *w = WORDS[(gRand ? gRand() : i * 7) % NWORDS];
      bool dup = false;
      for (int j = 0; j < i; j++) if (!strcmp(D.choices[j], w)) dup = true;
      if (!dup) { strncpy(D.choices[i], w, WORD_LEN); D.choices[i][WORD_LEN] = 0; break; }
    }
  }
}

// Picks the next drawer (someone who hasn't drawn yet). Returns false when everyone has.
inline bool nextDrawer() {
  Player *first = nullptr;
  for (auto &p : D.players) if (p.id && !p.drawn) { first = &p; break; }
  if (!first) return false;
  D.drawer = first->id;
  first->drawn = true;
  return true;
}

inline void beginPick(uint32_t now) {
  D.phase = PICK;
  D.word[0] = 0;
  D.opN = 0;
  for (auto &p : D.players) { p.guessed = false; p.roundScore = 0; }
  D.correct = 0;
  pickChoices();
  D.phaseEnd = now + PICK_MS;
  D.ver++;
}

inline bool startGame(uint32_t now) {
  if (playerCount() < 2) return false;
  for (auto &p : D.players) { p.score = 0; p.drawn = false; }
  D.roundNum = 1;
  D.totalRounds = playerCount();            // everyone draws once
  D.winner = -1;
  nextDrawer();
  beginPick(now);
  return true;
}

inline bool pickWord(uint16_t drawerId, int idx, uint32_t now) {
  if (D.phase != PICK || drawerId != D.drawer || idx < 0 || idx > 2) return false;
  strncpy(D.word, D.choices[idx], WORD_LEN); D.word[WORD_LEN] = 0;
  D.phase = DRAW;
  D.phaseEnd = now + ROUND_MS;
  D.opN = 0;
  D.ver++;
  return true;
}

inline void addOp(uint8_t t, uint16_t a, uint16_t b) {
  if (t == 4) { D.opN = 0; return; }        // clear: reset the log; guessers see the total drop and wipe their canvas
  if (D.opN < MAX_OPS) D.ops[D.opN++] = {t, a, b};
}

// The drawer sends a batch of ink. Returns the new op count. Only the drawer, only while DRAW.
inline int addInk(uint16_t drawerId, const Op *in, int n) {
  if (D.phase != DRAW || drawerId != D.drawer) return D.opN;
  for (int i = 0; i < n; i++) addOp(in[i].t, in[i].a, in[i].b);
  D.ver++;
  return D.opN;
}

inline int nonDrawerCount() { int n = 0; for (auto &p : D.players) if (p.id && p.id != D.drawer) n++; return n; }

inline void endRound(uint32_t now) {
  D.phase = REVEAL;
  D.phaseEnd = now + REVEAL_MS;
  D.ver++;
}

// A guess (also chat). Returns 1 correct, 0 wrong.
inline int guess(uint16_t id, const char *text, uint32_t now) {
  Player *p = findP(id);
  if (!p) return 0;
  p->lastSeen = now;
  char clean[WORD_LEN + 2];
  cleanStr(text, clean, WORD_LEN + 1);
  if (!clean[0]) return 0;
  if (D.phase == DRAW && id != D.drawer && !p->guessed) {
    char g[WORD_LEN + 1], w[WORD_LEN + 1];
    lower(clean, g); lower(D.word, w);
    if (!strcmp(g, w)) {
      p->guessed = true;
      int pts = 100 - D.correct * 18; if (pts < 30) pts = 30;
      p->roundScore = pts; p->score += pts;
      Player *dr = findP(D.drawer); if (dr) { dr->roundScore += 25; dr->score += 25; }
      D.correct++;
      pushFeed(p->name, "guessed it!", 1);
      D.ver++;
      if (D.correct >= nonDrawerCount()) endRound(now);   // everyone got it
      return 1;
    }
  }
  // wrong guess / chat, shown to all (but not the exact word if somehow it matches after round)
  pushFeed(p->name, clean, 0);
  D.ver++;
  return 0;
}

inline void finish() {
  D.phase = OVER;
  int best = -1; D.winner = -1;
  for (auto &p : D.players) if (p.id && (int)p.score > best) { best = p.score; D.winner = 0; }
  // winner is a flag only; the page reads the scores
  D.ver++;
}

inline void tick(uint32_t now) {
  if (D.phase == PICK && (int32_t)(now - D.phaseEnd) >= 0) { pickWord(D.drawer, 0, now); }     // auto-pick
  else if (D.phase == DRAW && (int32_t)(now - D.phaseEnd) >= 0) { endRound(now); }
  else if (D.phase == REVEAL && (int32_t)(now - D.phaseEnd) >= 0) {
    if (D.roundNum >= D.totalRounds || !nextDrawer()) finish();
    else { D.roundNum++; beginPick(now); }
  }
  if (D.phase == LOBBY || D.phase == OVER)
    for (auto &p : D.players) if (p.id && now - p.lastSeen > GONE_MS) { memset(&p, 0, sizeof p); D.ver++; }
}

inline void playAgain(uint32_t now) { for (auto &p : D.players) { p.score = 0; p.drawn = false; } D.phase = LOBBY; D.winner = -1; D.opN = 0; D.ver++; (void)now; }

// ink from op index `since`, at most INK_CHUNK ops.
inline void inkJson(Out &o, int since) {
  if (since < 0) since = 0;
  int to = D.opN; if (to - since > INK_CHUNK) to = since + INK_CHUNK;
  o.add("{\"ok\":true,\"from\":%d,\"total\":%d,\"ops\":[", since, D.opN);
  for (int i = since; i < to; i++) o.add(i == since ? "[%u,%u,%u]" : ",[%u,%u,%u]", D.ops[i].t, D.ops[i].a, D.ops[i].b);
  o.add("]}");
}

// The word a guesser is allowed to see: underscores, spaces kept, with the length.
inline void maskedWord(char *out) {
  int i = 0; for (; D.word[i] && i < WORD_LEN; i++) out[i] = D.word[i] == ' ' ? ' ' : '_'; out[i] = 0;
}

inline void stateJson(Out &o, uint16_t asker, uint32_t now, uint32_t since) {
  if (since == D.ver) { o.add("{\"ok\":true,\"same\":true,\"v\":%lu}", (unsigned long)D.ver); return; }
  const bool isDrawer = asker == D.drawer;
  const uint32_t left = (D.phase == PICK || D.phase == DRAW || D.phase == REVEAL) && D.phaseEnd > now ? (D.phaseEnd - now) : 0;
  o.add("{\"ok\":true,\"v\":%lu,\"phase\":\"%s\",\"drawer\":%u,\"round\":%u,\"rounds\":%u,\"left\":%lu,\"ink\":%d,\"me\":%u,\"word\":",
        (unsigned long)D.ver, PHASE_NAME[D.phase], D.drawer, D.roundNum, D.totalRounds, (unsigned long)left, D.opN, asker);
  if (D.phase == REVEAL || D.phase == OVER || isDrawer) o.str(D.word);    // the drawer and the reveal see the real word
  else { char m[WORD_LEN + 1]; maskedWord(m); o.str(m); }
  if (isDrawer && D.phase == PICK) { o.add(",\"choices\":["); for (int i = 0; i < 3; i++) { if (i) o.add(","); o.str(D.choices[i]); } o.add("]"); }
  o.add(",\"players\":[");
  bool first = true;
  for (auto &p : D.players) {
    if (!p.id) continue;
    o.add(first ? "{\"id\":%u,\"score\":%lu,\"round\":%ld,\"guessed\":%s,\"name\":" : ",{\"id\":%u,\"score\":%lu,\"round\":%ld,\"guessed\":%s,\"name\":",
          p.id, (unsigned long)p.score, (long)p.roundScore, p.guessed ? "true" : "false");
    o.str(p.name); o.add("}");
    first = false;
  }
  o.add("],\"feed\":[");
  const uint32_t from = D.feedSeq > FEED ? D.feedSeq - FEED : 0;
  first = true;
  for (uint32_t i = from; i < D.feedSeq; i++) {
    const Feed &f = D.feed[i % FEED];
    o.add(first ? "{\"n\":" : ",{\"n\":"); o.str(f.name); o.add(",\"t\":"); o.str(f.text); o.add(",\"k\":%u}", f.kind);
    first = false;
  }
  o.add("]}");
}

template <class A> inline void route(const char *path, A arg, uint32_t now, Out &o) {
  auto fail = [&](const char *why) { o.add("{\"ok\":false,\"err\":\"%s\"}", why); };
  const uint16_t id = (uint16_t)strtoul(arg("id"), nullptr, 10);
  Player *p = findP(id); if (p) p->lastSeen = now;
  if (!strcmp(path, "/state")) { const char *v = arg("v"); return stateJson(o, id, now, *v ? (uint32_t)strtoul(v, nullptr, 10) : 0); }
  if (!strcmp(path, "/ink")) { return inkJson(o, atoi(arg("since"))); }
  if (!strcmp(path, "/join")) { o.add("{\"ok\":true,\"id\":%u}", join(arg("name"), now)); return; }
  if (!strcmp(path, "/start")) { if (!startGame(now)) return fail("need2"); return stateJson(o, id, now, 0); }
  if (!strcmp(path, "/pick")) { if (!pickWord(id, atoi(arg("i")), now)) return fail("no"); return stateJson(o, id, now, 0); }
  if (!strcmp(path, "/guess")) { o.add("{\"ok\":true,\"right\":%d}", guess(id, arg("t"), now)); return; }
  if (!strcmp(path, "/draw")) {                 // a batch of ops: "t,a,b;t,a,b;..."
    static Op in[INK_CHUNK]; int n = 0;
    const char *s = arg("d");
    while (*s && n < INK_CHUNK) { int t, a = 0, b = 0; if (sscanf(s, "%d,%d,%d", &t, &a, &b) >= 1) in[n++] = {(uint8_t)t, (uint16_t)a, (uint16_t)b}; const char *semi = strchr(s, ';'); if (!semi) break; s = semi + 1; }
    o.add("{\"ok\":true,\"ink\":%d}", addInk(id, in, n));
    return;
  }
  if (!strcmp(path, "/again")) { playAgain(now); return stateJson(o, id, now, 0); }
  if (!strcmp(path, "/leave")) { if (p) { memset(p, 0, sizeof *p); D.ver++; } o.add("{\"ok\":true}"); return; }
  fail("what");
}
