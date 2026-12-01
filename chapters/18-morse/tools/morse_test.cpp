// The Morse, on a laptop:  c++ -std=c++17 -I../src/morse morse_test.cpp -o t && ./t
#include "morse.h"
#include <map>
#include <random>
#include <string>
#include <vector>

static std::mt19937 rng(3);
static uint32_t hostRand() { return rng(); }
static int fails = 0, passes = 0;
#define CHECK(c) do { if (c) passes++; else { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

struct Args {
  std::map<std::string, std::string> m;
  const char *operator()(const char *k) const { auto i = m.find(k); return i == m.end() ? "" : i->second.c_str(); }
};
static char buf[2048];
static std::string call(const char *path, Args a, uint32_t now) {
  Out o = {buf, sizeof buf, 0};
  route(path, a, now, o);
  return std::string(buf, o.n);
}
static bool has(const std::string &s, const char *x) { return s.find(x) != std::string::npos; }
// What was keyed, without the word space that the final pause adds.
static std::string keyedText() {
  std::string k = m.keyed;
  while (!k.empty() && k.back() == ' ') k.pop_back();
  return k;
}

// Records the LED as (lit, ms) runs while the text is sent.
static std::vector<std::pair<bool, uint32_t>> runLed(uint32_t &now) {
  std::vector<std::pair<bool, uint32_t>> runs;
  bool last = false;
  uint32_t since = now;
  while (m.sendAt >= 0) {
    tick(++now);
    if (m.ledLit != last) {
      if (now > since) runs.push_back({last, now - since});
      last = m.ledLit;
      since = now;
    }
  }
  return runs;
}

// Keys a string of dots, dashes and spaces (' ' between letters, '/' between words) on the
// button, the way a person would at the given speed, with some wobble.
static void keyString(const char *s, uint32_t &now, double wobble) {
  const uint32_t u = unitMs();
  auto w = [&](double units) {
    std::uniform_real_distribution<double> d(1 - wobble, 1 + wobble);
    return (uint32_t)(units * u * d(rng));
  };
  for (const char *p = s; *p; p++) {
    if (*p == '.' || *p == '-') {
      keyDown(now);
      for (uint32_t end = now + w(*p == '.' ? 1 : 3); now < end;) tick(++now);
      keyUp(now);
      const char nx = p[1];
      const double gap = nx == ' ' ? 3 : nx == '/' ? 7 : 1;
      for (uint32_t end = now + w(gap); now < end;) tick(++now);
    }
  }
  for (uint32_t end = now + 10 * u; now < end;) tick(++now);   // let the last letter end
}

int main() {
  mRand = hostRand;
  morseInit();

  // The table: every code is unique, and round-trips.
  for (int i = 0; i < NCODES; i++) {
    CHECK(fromMorse(CODES[i].m) == CODES[i].c);
    for (int j = i + 1; j < NCODES; j++) CHECK(strcmp(CODES[i].m, CODES[j].m) != 0);
  }
  CHECK(!toMorse('#') && !strcmp(toMorse('s'), "..."));

  // Cleaning: upper case, unknown characters fold into single spaces.
  char c[TEXT_MAX + 1];
  cleanText("  sos -- help!  ", c);
  CHECK(!strcmp(c, "SOS -- HELP!"));
  cleanText("a#b  c", c);
  CHECK(!strcmp(c, "A B C"));
  cleanText("###", c);
  CHECK(!c[0]);

  // Sending "SOS" at 10 wpm (120 ms units): exact standard timing.
  m.wpm = 10;
  uint32_t now = 1000;
  startSending("SOS", now);
  auto runs = runLed(now);
  // S = on1 off1 on1 off1 on1, letter gap 3, O = on3 off1 on3 off1 on3, gap 3, S again.
  const int want[][2] = {{1, 1}, {0, 1}, {1, 1}, {0, 1}, {1, 1}, {0, 3}, {1, 3}, {0, 1}, {1, 3}, {0, 1},
                         {1, 3}, {0, 3}, {1, 1}, {0, 1}, {1, 1}, {0, 1}, {1, 1}};
  // the first entry is the off time before sending starts; skip it if present
  size_t off = (!runs.empty() && !runs[0].first) ? 1 : 0;
  CHECK(runs.size() - off == sizeof want / sizeof want[0]);
  bool timing = true;
  for (size_t i = 0; i + off < runs.size() && i < sizeof want / sizeof want[0]; i++)
    timing &= runs[i + off].first == (bool)want[i][0] && runs[i + off].second == (uint32_t)want[i][1] * 120;
  CHECK(timing);
  CHECK(!m.ledLit && m.sendAt == -1);

  // A word gap is 7 units.
  startSending("E E", now);
  runs = runLed(now);
  bool seven = false;
  for (auto &r : runs) seven |= !r.first && r.second == 7 * 120;
  CHECK(seven);

  // "PARIS " is the standard word: 50 units including the word gap. Check speed scaling.
  for (int w : {5, 10, 20, 25}) {
    m.wpm = w;
    startSending("PARIS", now);
    const uint32_t t0 = now;
    runLed(now);
    const uint32_t units = (now - t0) / unitMs();
    CHECK(units >= 42 && units <= 44);   // 43 units without the trailing 7-unit word gap
  }

  // Keying: clean timing at 10 wpm decodes exactly.
  m.wpm = 10;
  call("/clear", {}, now);
  keyString("... --- ...", now, 0);
  CHECK(keyedText() == "SOS");

  // A word gap adds a space.
  call("/clear", {}, now);
  keyString(".... ../-.-. .- -", now, 0);
  CHECK(keyedText() == "HI CAT");

  // A real person wobbles: 25% off on every press and gap still decodes, over many words.
  int good = 0, total = 0;
  const char *words[] = {"HELLO", "ESP32", "MORSE", "QUIZ", "TEST", "PARIS", "KEY"};
  for (int round = 0; round < 200; round++) {
    const char *wd = words[round % 7];
    std::string s;
    for (const char *p = wd; *p; p++) { if (p != wd) s += ' '; s += toMorse(*p); }
    call("/clear", {}, now);
    keyString(s.c_str(), now, 0.25);
    total++;
    good += keyedText() == wd;
  }
  CHECK(good == total);

  // Junk: an unknown pattern is '?'; a bounce under 15 ms is ignored.
  call("/clear", {}, now);
  keyString("........", now, 0);
  CHECK(keyedText() == "?");
  call("/clear", {}, now);
  keyDown(now); keyUp(now + 5);
  for (int i = 0; i < 2000; i++) tick(++now);
  CHECK(!m.keyed[0]);

  // Keyed text keeps the newest when it gets long.
  for (int i = 0; i < 30; i++) keyString(".-", now, 0);
  CHECK(strlen(m.keyed) <= KEYED_MAX && keyedText().back() == 'A');

  // Practice: the board picks a letter and blinks it; keying it right scores, wrong resets.
  setMode(PRACTICE, now);
  CHECK(m.target >= 'A' && m.target <= 'Z' && m.sendAt == 0);
  runLed(now);
  keyString(toMorse(m.target), now, 0);
  CHECK(m.right == 1 && m.streak == 1 && m.lastAnswer != 0);
  runLed(now);
  const char wrongCode[] = "........";
  keyString(wrongCode, now, 0);
  CHECK(m.wrong == 1 && m.streak == 0 && m.best == 1);
  for (int i = 0; i < 5; i++) { runLed(now); keyString(toMorse(m.target), now, 0.2); }
  CHECK(m.streak == 5 && m.best == 5);

  // The web side.
  std::string s = call("/mode", {{{"m", "free"}}}, now);
  CHECK(has(s, "\"mode\":\"free\""));
  s = call("/send", {{{"text", "hi there"}}}, now);
  CHECK(has(s, "\"text\":\"HI THERE\"") && has(s, "\"at\":0"));
  CHECK(has(call("/send", {{{"text", "###"}}}, now), "empty"));
  CHECK(has(call("/speed", {{{"wpm", "40"}}}, now), "range"));
  CHECK(has(call("/speed", {{{"wpm", "15"}}}, now), "\"wpm\":15"));
  char vq[16];
  snprintf(vq, sizeof vq, "%lu", (unsigned long)m.ver);
  CHECK(has(call("/state", {{{"v", vq}}}, now), "\"same\":true"));
  CHECK(has(call("/again", {}, now), "\"err\":\"mode\""));
  CHECK(has(call("/nope", {}, now), "\"err\":\"what\""));

  printf("%d passed, %d failed\n", passes, fails);
  return fails ? 1 : 0;
}
