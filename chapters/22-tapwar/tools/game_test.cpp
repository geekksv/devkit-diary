// The rules on a laptop:  c++ -std=c++17 -I../src/tapwar game_test.cpp -o t && ./t
#include "game.h"
#include <map>
#include <random>
#include <string>

static std::mt19937 rng(7);
static uint32_t rnd() { return rng(); }
static int fails = 0, passes = 0;
#define CHECK(c) do { if (c) passes++; else { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

struct Args { std::map<std::string, std::string> m; const char *operator()(const char *k) const { auto i = m.find(k); return i == m.end() ? "" : i->second.c_str(); } };
static char buf[8192];
static std::string call(const char *path, Args a, uint32_t now) { Out o = {buf, sizeof buf, 0}; route(path, a, now, o); return std::string(buf, o.n); }
static bool has(const std::string &s, const char *x) { return s.find(x) != std::string::npos; }
static std::string field(const std::string &j, const char *k) {
  const std::string key = std::string("\"") + k + "\":"; size_t p = j.find(key); if (p == std::string::npos) return "";
  size_t e = p + key.size(); if (j[e] == '"') return j.substr(e + 1, j.find('"', e + 1) - e - 1);
  size_t f = e; while (f < j.size() && j[f] != ',' && j[f] != '}') f++; return j.substr(e, f - e);
}

int main() {
  gRand = rnd;
  gameInit();
  uint32_t now = 1000;

  // Joining auto-balances the two teams.
  uint16_t a = join("Asha", now), b = join("Ben", now), c = join("Chen", now);
  CHECK(a == 1 && b == 2 && c == 3);
  CHECK((teamSize(0) == 2 && teamSize(1) == 1) || (teamSize(0) == 1 && teamSize(1) == 2));
  CHECK(findP(a)->team != findP(b)->team);          // first two land on opposite teams
  // Pick a team.
  CHECK(setTeam(c, 0) && findP(c)->team == 0);
  CHECK(!setTeam(999, 1));

  // Need both sides filled to start.
  gameInit(); now = 1000;
  uint16_t r = join("Red", now); setTeam(r, 0);
  CHECK(has(call("/start", {}, now), "\"err\":\"teams\""));
  uint16_t bl = join("Blue", now); setTeam(bl, 1);
  CHECK(has(call("/start", {}, now), "\"phase\":\"countdown\""));

  // Countdown, then playing.
  tick(now + COUNTDOWN_MS - 1); CHECK(G.phase == COUNTDOWN);
  tick(now + COUNTDOWN_MS + 1); CHECK(G.phase == PLAYING);

  // Tapping pulls the rope toward that team. Blue taps -> rope goes positive.
  uint32_t t = now + COUNTDOWN_MS + 10;
  for (int i = 0; i < 5; i++) { tap(bl, 1, t); t += TAP_MIN_MS + 5; }
  CHECK(G.rope > 0);
  int before = G.rope;
  for (int i = 0; i < 5; i++) { tap(r, 1, t); t += TAP_MIN_MS + 5; }
  CHECK(G.rope < before);                            // red pulls it back

  // The rate cap: a flood of taps in one instant counts as about one.
  gameInit(); now = 1000; r = join("R", now); setTeam(r, 0); bl = join("B", now); setTeam(bl, 1);
  startRound(now); tick(now + COUNTDOWN_MS + 1);
  t = now + COUNTDOWN_MS + 10;
  const int ropeA = G.rope;
  tap(bl, 1000, t);                                  // claims 1000 taps at one instant
  CHECK(G.rope - ropeA <= PULL * 2);                 // only ~1 tap's worth counted
  // honest fast tapping over time does accumulate
  for (int i = 0; i < 30; i++) { tap(bl, 1, t); t += TAP_MIN_MS + 2; }
  CHECK(G.rope > PULL * 10);

  // Fairness: a 1-player team keeps up with a 3-player team at the same per-player rate.
  gameInit(); now = 1000;
  uint16_t solo = join("Solo", now); setTeam(solo, 0);
  uint16_t m1 = join("M1", now), m2 = join("M2", now), m3 = join("M3", now);
  setTeam(m1, 1); setTeam(m2, 1); setTeam(m3, 1);
  CHECK(teamSize(0) == 1 && teamSize(1) == 3);
  startRound(now); tick(now + COUNTDOWN_MS + 1);
  t = now + COUNTDOWN_MS + 10;
  // each player taps once; solo should pull as hard as the three combined (per-player normalising)
  tap(solo, 1, t); const int soloPull = -G.rope; G.rope = 0;
  tap(m1, 1, t); tap(m2, 1, t); tap(m3, 1, t); const int teamPull = G.rope;
  CHECK(soloPull > 0 && teamPull > 0 && abs(soloPull - teamPull) <= 2);

  // A side that reaches the line wins at once.
  gameInit(); now = 1000; r = join("R", now); setTeam(r, 0); bl = join("B", now); setTeam(bl, 1);
  startRound(now); tick(now + COUNTDOWN_MS + 1);
  t = now + COUNTDOWN_MS + 10;
  for (int i = 0; i < 200 && G.phase == PLAYING; i++) { tap(bl, 1, t); t += TAP_MIN_MS + 1; }
  CHECK(G.phase == OVER && G.winner == 1 && G.blueWins == 1 && G.rope == WIN);

  // Time running out: whoever is ahead wins.
  gameInit(); now = 1000; r = join("R", now); setTeam(r, 0); bl = join("B", now); setTeam(bl, 1);
  startRound(now); tick(now + COUNTDOWN_MS + 1);
  t = now + COUNTDOWN_MS + 10;
  tap(r, 2, t);                                      // red a little ahead
  findP(r)->lastSeen = findP(bl)->lastSeen = now + COUNTDOWN_MS + ROUND_MS;   // both still connected (polling)
  tick(now + COUNTDOWN_MS + ROUND_MS + 1);
  CHECK(G.phase == OVER && G.winner == 0 && G.redWins == 1);

  // Play again keeps teams and the match score, resets the rope.
  playAgain(now);
  CHECK(G.phase == LOBBY && G.rope == 0 && G.redWins == 1 && teamSize(0) == 1 && teamSize(1) == 1);

  // Names: cleaned, cut, never empty; the web side.
  gameInit(); now = 1000;
  std::string s = call("/join", {{{"name", "  Asha  "}}}, now);
  CHECK(has(s, "\"id\":1"));
  CHECK(!strcmp(findP(1)->name, "Asha"));
  call("/join", {{{"name", ""}}}, now);
  CHECK(!strcmp(findP(2)->name, "Player"));
  s = call("/state", {}, now);
  CHECK(has(s, "\"phase\":\"lobby\"") && has(s, "\"rope\":0") && has(s, "Asha"));
  char vq[16]; snprintf(vq, sizeof vq, "%lu", (unsigned long)G.ver);
  CHECK(has(call("/state", {{{"v", vq}}}, now), "\"same\":true"));
  CHECK(has(call("/nope", {}, now), "\"err\":\"what\""));

  // Full house: an 11th player pushes out the one gone longest.
  gameInit(); now = 1000;
  for (int i = 0; i < PLAYERS; i++) { char n[8]; snprintf(n, sizeof n, "p%d", i); join(n, now + i); }
  CHECK(findP(1));
  join("late", now + 100000);
  int cnt = 0; for (auto &p : G.players) cnt += p.id != 0;
  CHECK(cnt == PLAYERS);

  printf("%d passed, %d failed\n", passes, fails);
  return fails ? 1 : 0;
}
