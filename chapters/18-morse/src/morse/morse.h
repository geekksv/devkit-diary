#pragma once
// Morse code both ways, with nothing from Arduino in it, so a laptop can test it
// (tools/morse_test.cpp). morse.ino feeds in the time and the BOOT button, and lights the LED.
//
// Sending: text from the page becomes LED blinks at the chosen speed.
// Keying: BOOT pressed short is a dot, long is a dash; the pauses between presses end letters and
//         words, and the page shows what you keyed.
// Practice: the board blinks a letter, you key it back, and it keeps score.
//
// Timing is the standard one, in "units": dot 1, dash 3, gap inside a letter 1, between letters 3,
// between words 7. At W words a minute a unit is 1200/W ms ("PARIS" is 50 units).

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

struct Code {
  char c;
  const char *m;
};
static const Code CODES[] = {
    {'A', ".-"},    {'B', "-..."},  {'C', "-.-."},  {'D', "-.."},   {'E', "."},     {'F', "..-."},
    {'G', "--."},   {'H', "...."},  {'I', ".."},    {'J', ".---"},  {'K', "-.-"},   {'L', ".-.."},
    {'M', "--"},    {'N', "-."},    {'O', "---"},   {'P', ".--."},  {'Q', "--.-"},  {'R', ".-."},
    {'S', "..."},   {'T', "-"},     {'U', "..-"},   {'V', "...-"},  {'W', ".--"},   {'X', "-..-"},
    {'Y', "-.--"},  {'Z', "--.."},  {'0', "-----"}, {'1', ".----"}, {'2', "..---"}, {'3', "...--"},
    {'4', "....-"}, {'5', "....."}, {'6', "-...."}, {'7', "--..."}, {'8', "---.."}, {'9', "----."},
    {'.', ".-.-.-"}, {',', "--..--"}, {'?', "..--.."}, {'/', "-..-."}, {'=', "-...-"}, {'+', ".-.-."},
    {'@', ".--.-."}, {'-', "-....-"}, {'!', "-.-.--"}, {'\'', ".----."},
};
static const int NCODES = sizeof CODES / sizeof CODES[0];

inline const char *toMorse(char c) {
  c = (char)toupper((unsigned char)c);
  for (int i = 0; i < NCODES; i++)
    if (CODES[i].c == c) return CODES[i].m;
  return nullptr;
}
inline char fromMorse(const char *m) {
  for (int i = 0; i < NCODES; i++)
    if (!strcmp(CODES[i].m, m)) return CODES[i].c;
  return 0;
}

static const int TEXT_MAX = 48, KEYED_MAX = 64, SYM_MAX = 8;
static const int WPM_MIN = 5, WPM_MAX = 25;

enum Mode : uint8_t { FREE, PRACTICE };

struct Morse {
  int wpm;
  // sending
  char text[TEXT_MAX + 1];     // what is being sent, as cleaned
  int16_t sendAt;              // index of the letter on the LED, -1 when nothing is being sent
  uint8_t sendSym;             // which dot/dash inside it
  bool ledLit;
  uint32_t nextAt;             // when the LED changes next
  // keying
  char sym[SYM_MAX + 1];       // dots and dashes of the letter being keyed
  char keyed[KEYED_MAX + 1];   // what was keyed, newest at the end
  bool down, spaced;
  uint32_t downAt, upAt;
  // practice
  Mode mode;
  char target;                 // the letter to key back
  char lastAnswer;
  uint16_t right, wrong, streak, best;
  uint32_t ver;
};

static Morse m;
static uint32_t (*mRand)() = nullptr;

inline uint32_t unitMs() { return 1200 / (uint32_t)m.wpm; }

inline void morseInit() {
  memset(&m, 0, sizeof m);
  m.wpm = 10;
  m.sendAt = -1;
  m.spaced = true;
  m.ver = 1;
}

// Letters it can send, upper-cased; runs of anything else become one space.
inline void cleanText(const char *in, char *out) {
  int n = 0;
  bool space = true;
  for (; *in && n < TEXT_MAX; in++) {
    const char c = (char)toupper((unsigned char)*in);
    if (toMorse(c)) {
      out[n++] = c;
      space = false;
    } else if (!space) {
      out[n++] = ' ';
      space = true;
    }
  }
  while (n && out[n - 1] == ' ') n--;
  out[n] = 0;
}

inline void startSending(const char *text, uint32_t now) {
  cleanText(text, m.text);
  m.sendAt = m.text[0] ? 0 : -1;
  m.sendSym = 0;
  m.ledLit = false;
  m.nextAt = now;
  m.ver++;
}

inline void stopSending() {
  m.sendAt = -1;
  m.ledLit = false;
  m.ver++;
}

// Moves the LED along the text. Called often; does nothing until the next change is due.
inline void tickSend(uint32_t now) {
  if (m.sendAt < 0 || (int32_t)(now - m.nextAt) < 0) return;
  const uint32_t u = unitMs();
  if (m.ledLit) {                                   // a dot or dash just ended
    m.ledLit = false;
    const char *code = toMorse(m.text[m.sendAt]);
    m.sendSym++;
    if (code && code[m.sendSym]) { m.nextAt = now + u; return; }             // gap inside a letter
    m.sendAt++;
    m.sendSym = 0;
    if (!m.text[m.sendAt]) { m.sendAt = -1; m.ver++; return; }               // all sent
    if (m.text[m.sendAt] == ' ') { m.sendAt++; m.nextAt = now + 7 * u; }     // between words
    else m.nextAt = now + 3 * u;                                             // between letters
    m.ver++;
    return;
  }
  const char *code = toMorse(m.text[m.sendAt]);
  if (!code) { m.sendAt = -1; m.ver++; return; }
  m.ledLit = true;
  m.nextAt = now + (code[m.sendSym] == '-' ? 3 : 1) * u;
}

inline void appendKeyed(char c) {
  int n = strlen(m.keyed);
  if (n >= KEYED_MAX) {                              // keep the newest
    memmove(m.keyed, m.keyed + 16, n - 16 + 1);
    n -= 16;
  }
  m.keyed[n] = c;
  m.keyed[n + 1] = 0;
}

inline void pickTarget(uint32_t now) {
  m.target = CODES[(mRand ? mRand() : 0) % 26].c;    // letters only
  char t[2] = {m.target, 0};
  startSending(t, now + 600);
}

// A whole letter was keyed.
inline void letterDone(uint32_t now) {
  const char c = fromMorse(m.sym);
  m.sym[0] = 0;
  if (m.mode == FREE) appendKeyed(c ? c : '?');      // practice answers are scored, not kept
  if (m.mode == PRACTICE && m.target) {
    m.lastAnswer = c ? c : '?';
    if (c == m.target) {
      m.right++;
      m.streak++;
      if (m.streak > m.best) m.best = m.streak;
    } else {
      m.wrong++;
      m.streak = 0;
    }
    pickTarget(now);
  }
  m.ver++;
}

// The button. Times are when the press began and ended.
inline void keyDown(uint32_t now) {
  if (m.down) return;
  m.down = true;
  m.downAt = now;
  if (m.sendAt >= 0 && m.mode == FREE) stopSending();   // keying interrupts sending
}

inline void keyUp(uint32_t now) {
  if (!m.down) return;
  m.down = false;
  m.upAt = now;
  const uint32_t held = now - m.downAt;
  if (held < 15) return;                                  // a bounce, not a press
  const int n = strlen(m.sym);
  if (n < SYM_MAX) {
    m.sym[n] = held < 2 * unitMs() ? '.' : '-';           // halfway between a dot (1) and a dash (3)
    m.sym[n + 1] = 0;
  }
  m.spaced = false;
  m.ver++;
}

// The pauses: after 2 units of quiet the letter ends; after 5 a word ends (halfway to 3 and 7,
// a little early, because people key their gaps short).
inline void tickKey(uint32_t now) {
  if (m.down) return;
  const uint32_t quiet = now - m.upAt, u = unitMs();
  if (m.sym[0] && quiet >= 2 * u) letterDone(now);
  else if (!m.sym[0] && !m.spaced && quiet >= 5 * u && m.mode == FREE) {
    appendKeyed(' ');
    m.spaced = true;
    m.ver++;
  }
}

inline void tick(uint32_t now) {
  tickSend(now);
  tickKey(now);
}

inline void setMode(Mode mode, uint32_t now) {
  m.mode = mode;
  m.sym[0] = 0;
  m.lastAnswer = 0;
  m.target = 0;
  m.text[0] = 0;                                         // nothing left over from the other mode
  stopSending();
  if (mode == PRACTICE) {
    m.right = m.wrong = m.streak = 0;
    pickTarget(now);
  }
  m.ver++;
}

inline void stateJson(Out &o, uint32_t since) {
  if (since == m.ver) return o.add("{\"ok\":true,\"same\":true,\"v\":%lu}", (unsigned long)m.ver);
  o.add("{\"ok\":true,\"v\":%lu,\"wpm\":%d,\"mode\":\"%s\",\"text\":", (unsigned long)m.ver, m.wpm,
        m.mode == PRACTICE ? "practice" : "free");
  o.str(m.text);
  o.add(",\"at\":%d,\"keyed\":", m.sendAt);
  o.str(m.keyed);
  o.add(",\"sym\":");
  o.str(m.sym);
  char t[2] = {(char)(m.mode == PRACTICE ? m.target : 0), 0}, a[2] = {m.lastAnswer, 0};
  o.add(",\"target\":");
  o.str(t);
  o.add(",\"answer\":");
  o.str(a);
  o.add(",\"right\":%u,\"wrong\":%u,\"streak\":%u,\"best\":%u}", m.right, m.wrong, m.streak, m.best);
}

template <class A> inline void route(const char *path, A arg, uint32_t now, Out &o) {
  if (!strcmp(path, "/state")) {
    const char *v = arg("v");
    return stateJson(o, *v ? (uint32_t)strtoul(v, nullptr, 10) : 0);
  }
  if (!strcmp(path, "/send")) {
    if (m.mode == PRACTICE) setMode(FREE, now);
    startSending(arg("text"), now);
    if (m.sendAt < 0) return o.add("{\"ok\":false,\"err\":\"empty\"}");
    return stateJson(o, 0);
  }
  if (!strcmp(path, "/stop")) {
    stopSending();
    return stateJson(o, 0);
  }
  if (!strcmp(path, "/speed")) {
    const int w = atoi(arg("wpm"));
    if (w < WPM_MIN || w > WPM_MAX) return o.add("{\"ok\":false,\"err\":\"range\"}");
    m.wpm = w;
    m.ver++;
    return stateJson(o, 0);
  }
  if (!strcmp(path, "/clear")) {
    m.keyed[0] = 0;
    m.sym[0] = 0;
    m.spaced = true;
    m.ver++;
    return stateJson(o, 0);
  }
  if (!strcmp(path, "/mode")) {
    setMode(!strcmp(arg("m"), "practice") ? PRACTICE : FREE, now);
    return stateJson(o, 0);
  }
  if (!strcmp(path, "/again")) {                 // practice: blink the same letter once more
    if (m.mode != PRACTICE || !m.target) return o.add("{\"ok\":false,\"err\":\"mode\"}");
    char t[2] = {m.target, 0};
    startSending(t, now);
    return stateJson(o, 0);
  }
  o.add("{\"ok\":false,\"err\":\"what\"}");
}
