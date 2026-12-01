// The rules + ink relay on a laptop:  c++ -std=c++17 -I../src/draw game_test.cpp -o t && ./t
#include "game.h"
#include <map>
#include <random>
#include <string>

static std::mt19937 rng(5);
static uint32_t rnd() { return rng(); }
static int fails = 0, passes = 0;
#define CHECK(c) do { if (c) passes++; else { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

struct Args { std::map<std::string, std::string> m; const char *operator()(const char *k) const { auto i = m.find(k); return i == m.end() ? "" : i->second.c_str(); } };
static char buf[16384];
static std::string call(const char *path, Args a, uint32_t now) { Out o = {buf, sizeof buf, 0}; route(path, a, now, o); return std::string(buf, o.n); }
static bool has(const std::string &s, const char *x) { return s.find(x) != std::string::npos; }
static std::string field(const std::string &j, const char *k) {
  const std::string key = std::string("\"") + k + "\":"; size_t p = j.find(key); if (p == std::string::npos) return "";
  size_t e = p + key.size(); if (j[e] == '"') return j.substr(e + 1, j.find('"', e + 1) - e - 1);
  size_t f = e; while (f < j.size() && j[f] != ',' && j[f] != '}' && j[f] != ']') f++; return j.substr(e, f - e);
}

int main() {
  gRand = rnd;
  gameInit();
  uint32_t now = 1000;

  // Join three; need 2+ to start.
  gameInit();
  CHECK(has(call("/start", {}, now), "need2"));
  uint16_t a = join("Asha", now), b = join("Ben", now), c = join("Chen", now);
  CHECK(a && b && c && playerCount() == 3);

  // Start: a drawer is chosen, phase PICK, that drawer gets 3 choices.
  std::string s = call("/start", {}, now);
  CHECK(has(s, "\"phase\":\"pick\"") && D.totalRounds == 3);
  uint16_t drawer = D.drawer;
  // the drawer sees choices; a guesser does not, and sees no word
  s = call("/state", {{{"id", std::to_string(drawer)}}}, now);
  CHECK(has(s, "\"choices\":["));
  uint16_t guesser = (a == drawer) ? b : a;
  s = call("/state", {{{"id", std::to_string(guesser)}}}, now);
  CHECK(!has(s, "\"choices\""));

  // The drawer picks word 1; now the mask is underscores for guessers, real for the drawer.
  const std::string chosen = D.choices[1];
  CHECK(call("/pick", {{{"id", std::to_string(guesser)}, {"i", "1"}}}, now) .find("\"err\"") != std::string::npos);  // only the drawer picks
  CHECK(has(call("/pick", {{{"id", std::to_string(drawer)}, {"i", "1"}}}, now), "\"phase\":\"draw\""));
  CHECK(!strcmp(D.word, chosen.c_str()));
  s = call("/state", {{{"id", std::to_string(guesser)}}}, now);
  CHECK(field(s, "word").find('_') != std::string::npos && field(s, "word").find(chosen[0]) == std::string::npos);
  s = call("/state", {{{"id", std::to_string(drawer)}}}, now);
  CHECK(field(s, "word") == chosen);

  // Ink: only the drawer's ops are taken, and "since" fetches incrementally; a clear resets.
  s = call("/draw", {{{"id", std::to_string(drawer)}, {"d", "0,100,100;1,200,200;1,300,150;3,0,0"}}}, now);
  CHECK(field(s, "ink") == "4");
  CHECK(field(call("/draw", {{{"id", std::to_string(guesser)}, {"d", "0,5,5"}}}, now), "ink") == "4");   // a guesser can't draw
  s = call("/ink", {{{"since", "2"}}}, now);
  CHECK(has(s, "\"from\":2") && has(s, "\"total\":4") && has(s, "[1,300,150]"));
  call("/draw", {{{"id", std::to_string(drawer)}, {"d", "4,0,0"}}}, now);   // clear
  CHECK(D.opN == 0);

  // A correct guess scores the guesser and the drawer, and is hidden; a wrong guess is chat.
  s = call("/guess", {{{"id", std::to_string(guesser)}, {"t", "not it"}}}, now);
  CHECK(field(s, "right") == "0");
  const uint16_t other = (guesser == a) ? (b == drawer ? c : b) : (a == drawer ? c : a);
  s = call("/guess", {{{"id", std::to_string(guesser)}, {"t", chosen.c_str()}}}, now);
  CHECK(field(s, "right") == "1");
  CHECK(findP(guesser)->score == 100 && findP(drawer)->score == 25);
  CHECK(findP(guesser)->guessed);
  // the feed shows "guessed it!" (not the word) and the earlier wrong chat
  s = call("/state", {{{"id", std::to_string(other)}}}, now);
  CHECK(has(s, "guessed it!") && has(s, "not it") && !has(s, chosen.c_str()));
  // guessing again does nothing
  int before = findP(guesser)->score;
  call("/guess", {{{"id", std::to_string(guesser)}, {"t", chosen.c_str()}}}, now);
  CHECK(findP(guesser)->score == (uint32_t)before);
  // the drawer can't guess their own word
  call("/guess", {{{"id", std::to_string(drawer)}, {"t", chosen.c_str()}}}, now);
  CHECK(D.correct == 1);

  // When all guessers get it, the round reveals early.
  CHECK(D.phase == DRAW);
  call("/guess", {{{"id", std::to_string(other)}, {"t", chosen.c_str()}}}, now);
  CHECK(D.phase == REVEAL);
  // the reveal shows the real word to everyone
  CHECK(field(call("/state", {{{"id", std::to_string(other)}}}, now), "word") == chosen);

  // The round advances, rotating the drawer; after everyone drew, the game is over.
  uint16_t d1 = D.drawer;
  tick(now + REVEAL_MS + 1);                      // -> round 2, pick
  CHECK(D.phase == PICK && D.roundNum == 2 && D.drawer != d1);
  pickWord(D.drawer, 0, now + REVEAL_MS + 2);
  for (auto &p : D.players) if (p.id && p.id != D.drawer) guess(p.id, D.word, now + REVEAL_MS + 3);
  CHECK(D.phase == REVEAL);
  uint16_t d2 = D.drawer;
  tick(now + REVEAL_MS + REVEAL_MS + 4);         // -> round 3
  CHECK(D.phase == PICK && D.roundNum == 3 && D.drawer != d1 && D.drawer != d2);
  pickWord(D.drawer, 0, now);
  for (auto &p : D.players) if (p.id && p.id != D.drawer) guess(p.id, D.word, now);
  tick(now + 100000);                            // reveal timer -> over
  CHECK(D.phase == OVER);

  // Timer: with nobody guessing, the round still ends at the clock.
  gameInit(); now = 1000; a = join("A", now); b = join("B", now);
  startGame(now); pickWord(D.drawer, 0, now);
  CHECK(D.phase == DRAW);
  tick(now + ROUND_MS + 1);
  CHECK(D.phase == REVEAL);

  // The ink log is bounded and never overflows; a clear in the middle resets the count.
  gameInit(); now = 1000; a = join("A", now); b = join("B", now); startGame(now); pickWord(D.drawer, 0, now);
  std::string big; for (int i = 0; i < MAX_OPS + 500; i++) big += "1,1,1;";
  call("/draw", {{{"id", std::to_string(D.drawer)}, {"d", big}}}, now);
  CHECK(D.opN <= MAX_OPS);

  // Names and the web plumbing.
  gameInit(); now = 1000;
  CHECK(has(call("/join", {{{"name", "  Zoe  "}}}, now), "\"id\":1") && !strcmp(findP(1)->name, "Zoe"));
  CHECK(has(call("/nope", {}, now), "\"err\":\"what\""));
  char vq[16]; snprintf(vq, sizeof vq, "%lu", (unsigned long)D.ver);
  CHECK(has(call("/state", {{{"v", vq}, {"id", "1"}}}, now), "\"same\":true"));

  printf("%d passed, %d failed\n", passes, fails);
  return fails ? 1 : 0;
}
