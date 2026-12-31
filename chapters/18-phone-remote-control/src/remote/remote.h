#pragma once
// The brain of the phone remote, with nothing from Arduino in it, so a laptop can test it
// (tools/remote_test.cpp). remote.ino connects it to WiFi and the web server; remote_page.h is the
// page the phone and the dashboard share.
//
// Two kinds of browser talk to the board:
//   - a phone ("target"): opens the page, grants permissions, and keeps it open. Every second or
//     two it asks "any command for me?" and does what comes back (torch, ring, popup, locate...).
//   - a dashboard ("controller"): lists the phones and sends them commands.
//
// The board holds a small list of phones and, for each, a short queue of pending commands. It
// never sees anything but these little messages: no camera, no microphone, no content.

#include <stdint.h>
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>
#include <string>
#include <vector>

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
      else if (*s == '\n') add("\\n");
      else if (*s == '\r') add("\\r");
      else if (*s == '\t') add("\\t");
      else if ((unsigned char)*s < 0x20) add(" ");
      else add("%c", *s);
    }
    add("\"");
  }
};

static const int PHONES = 8, QUEUE = 6, NAME_LEN = 24, ARG_LEN = 140, RESULT_LEN = 96, CAPS_LEN = 48;
static const uint32_t ONLINE_MS = 8000;        // a phone quiet longer than this is "offline"

// The commands the dashboard can send. Kept as short tags; the phone knows what each means.
struct Command {
  uint32_t id;                 // so a phone never does the same one twice
  char action[16];             // "torch", "ring", … "camera", "stopcam" — see known[] in /cmd
  char arg[ARG_LEN + 1];       // popup/notify text; "on"/"off" for torch; empty otherwise
};

struct Phone {
  uint32_t id;                 // 0: a free slot
  char name[NAME_LEN + 1];
  char caps[CAPS_LEN + 1];     // what the phone said it can do: e.g. "torch,vibrate,notify,geo"
  uint32_t lastSeen;           // millis() of its last poll
  Command queue[QUEUE];
  int qHead, qTail;            // a ring: items qHead..qTail-1
  char result[RESULT_LEN + 1]; // what the phone last reported (a location, or "torch on")
  uint32_t resultAt;
};

struct Remote {
  Phone phones[PHONES];
  uint32_t nextPhoneId, nextCmdId, ver;
};

static Remote R;
static uint32_t (*rRand)() = nullptr;

// ── WebRTC signaling for one live view at a time ────────────────────────────
// The dashboard and the phone set up a direct connection (the picture never touches the board);
// the board only passes the small "hello" messages (offer, answer, network candidates) between
// them. They come base64-encoded from the browsers, so to the board they are opaque text.
static const int SIG_MAX = 20, SIG_LEN = 6000;
static std::vector<std::string> sigToPhone, sigToViewer;
static uint32_t sigPhone = 0;
inline void sigReset(uint32_t phone) {
  if (sigPhone != phone) { sigToPhone.clear(); sigToViewer.clear(); sigPhone = phone; }
}
inline void sigPush(std::vector<std::string> &box, const char *msg) {
  if (strlen(msg) > SIG_LEN) return;
  if ((int)box.size() >= SIG_MAX) box.erase(box.begin());
  box.emplace_back(msg);
}

inline void remoteInit() {
  memset(&R, 0, sizeof R);
  R.nextPhoneId = 1;
  R.nextCmdId = 1;
  R.ver = 1;
}

// Printable, trimmed, cut to `max` bytes without breaking a UTF-8 letter.
inline void clean(const char *in, char *out, int max) {
  while (*in == ' ') in++;
  int n = 0;
  for (; *in && n < max; in++) {
    const unsigned char c = *in;
    if (c < 0x20 || c == 0x7f) { out[n++] = ' '; continue; }
    out[n++] = (char)c;
  }
  if (*in) {
    while (n > 0 && ((unsigned char)out[n - 1] & 0xC0) == 0x80) n--;
    if (n > 0 && ((unsigned char)out[n - 1] & 0xC0) == 0xC0) n--;
  }
  while (n > 0 && out[n - 1] == ' ') n--;
  out[n] = 0;
}

inline Phone *findPhone(uint32_t id) {
  if (!id) return nullptr;
  for (auto &p : R.phones)
    if (p.id == id) return &p;
  return nullptr;
}

inline bool online(const Phone &p, uint32_t now) { return p.id && now - p.lastSeen < ONLINE_MS; }

// A phone registers (or re-registers after a reload). Returns its id.
inline uint32_t joinPhone(const char *name, const char *caps, uint32_t now) {
  char nm[NAME_LEN + 1], cp[CAPS_LEN + 1];
  clean(name, nm, NAME_LEN);
  clean(caps, cp, CAPS_LEN);
  if (!nm[0]) strcpy(nm, "Phone");
  // Re-use a slot with the same name, so a reload doesn't pile up duplicates.
  Phone *slot = nullptr;
  for (auto &p : R.phones)
    if (p.id && !strcmp(p.name, nm)) { slot = &p; break; }
  if (!slot)
    for (auto &p : R.phones)
      if (!p.id) { slot = &p; break; }
  if (!slot) {                                   // full: the one quiet longest goes
    slot = &R.phones[0];
    for (auto &p : R.phones)
      if (p.lastSeen < slot->lastSeen) slot = &p;
  }
  const uint32_t keepId = (slot->id && !strcmp(slot->name, nm)) ? slot->id : R.nextPhoneId++;
  memset(slot, 0, sizeof *slot);
  slot->id = keepId;
  strcpy(slot->name, nm);
  strcpy(slot->caps, cp);
  slot->lastSeen = now;
  R.ver++;
  return slot->id;
}

inline bool queueCommand(uint32_t phoneId, const char *action, const char *arg) {
  Phone *p = findPhone(phoneId);
  if (!p) return false;
  if (p->qTail - p->qHead >= QUEUE) p->qHead++;  // full: drop the oldest
  Command &c = p->queue[p->qTail % QUEUE];
  c.id = R.nextCmdId++;
  clean(action, c.action, sizeof c.action - 1);
  clean(arg, c.arg, ARG_LEN);
  p->qTail++;
  R.ver++;
  return true;
}

// A phone polls: marks it seen, and hands back every pending command as JSON. The phone clears them
// by acking the highest id it did (ackCommands), so a dropped reply just repeats.
inline void pollJson(Out &o, Phone &p, uint32_t now) {
  p.lastSeen = now;
  o.add("{\"ok\":true,\"id\":%lu,\"cmds\":[", (unsigned long)p.id);
  bool first = true;
  for (int i = p.qHead; i < p.qTail; i++) {
    const Command &c = p.queue[i % QUEUE];
    o.add(first ? "{\"id\":%lu,\"action\":" : ",{\"id\":%lu,\"action\":", (unsigned long)c.id);
    o.str(c.action);
    o.add(",\"arg\":");
    o.str(c.arg);
    o.add("}");
    first = false;
  }
  o.add("]}");
}

inline void ackCommands(Phone &p, uint32_t upto) {
  while (p.qHead < p.qTail && p.queue[p.qHead % QUEUE].id <= upto) p.qHead++;
  R.ver++;
}

inline void setResult(Phone &p, const char *text, uint32_t now) {
  clean(text, p.result, RESULT_LEN);
  p.resultAt = now;
  R.ver++;
}

// The dashboard's view: every phone, online or not, with its last result.
inline void stateJson(Out &o, uint32_t now, uint32_t since) {
  if (since == R.ver) { o.add("{\"ok\":true,\"same\":true,\"v\":%lu}", (unsigned long)R.ver); return; }
  o.add("{\"ok\":true,\"v\":%lu,\"phones\":[", (unsigned long)R.ver);
  bool first = true;
  for (auto &p : R.phones) {
    if (!p.id) continue;
    o.add(first ? "{\"id\":%lu,\"name\":" : ",{\"id\":%lu,\"name\":", (unsigned long)p.id);
    o.str(p.name);
    o.add(",\"caps\":");
    o.str(p.caps);
    o.add(",\"online\":%s,\"seen\":%lu,\"result\":", online(p, now) ? "true" : "false",
          (unsigned long)((now - p.lastSeen) / 1000));
    o.str(p.result);
    o.add(",\"resultAge\":%lu,\"pending\":%d}", p.resultAt ? (unsigned long)((now - p.resultAt) / 1000) : 0UL,
          p.qTail - p.qHead);
    first = false;
  }
  o.add("]}");
}

// Every request: path, arg(key) for its values, now = millis(). Writes the reply into o.
template <class A> inline void route(const char *path, A arg, uint32_t now, Out &o) {
  auto fail = [&](const char *why) { o.add("{\"ok\":false,\"err\":\"%s\"}", why); };

  if (!strcmp(path, "/join")) {                  // a phone registers
    const uint32_t id = joinPhone(arg("name"), arg("caps"), now);
    o.add("{\"ok\":true,\"id\":%lu}", (unsigned long)id);
    return;
  }
  if (!strcmp(path, "/poll")) {                  // a phone asks for commands
    Phone *p = findPhone((uint32_t)strtoul(arg("id"), nullptr, 10));
    if (!p) return fail("gone");                 // the board restarted; the phone re-joins
    const char *ack = arg("ack");
    if (*ack) ackCommands(*p, (uint32_t)strtoul(ack, nullptr, 10));
    const char *res = arg("result");
    if (*res) setResult(*p, res, now);
    pollJson(o, *p, now);
    return;
  }
  if (!strcmp(path, "/state")) {                 // the dashboard
    const char *v = arg("v");
    return stateJson(o, now, *v ? (uint32_t)strtoul(v, nullptr, 10) : 0);
  }
  if (!strcmp(path, "/cmd")) {                   // the dashboard sends a command
    const uint32_t id = (uint32_t)strtoul(arg("id"), nullptr, 10);
    const char *action = arg("action");
    static const char *known[] = {"torch", "ring", "stop", "popup", "notify", "locate", "flash", "vibrate",
                                  "camera", "stopcam"};  // the dashboard's camera on / off
    bool ok = false;
    for (auto k : known) ok |= !strcmp(action, k);
    if (!ok) return fail("action");
    if (!queueCommand(id, action, arg("arg"))) return fail("gone");
    stateJson(o, now, 0);
    return;
  }
  if (!strcmp(path, "/rename")) {
    Phone *p = findPhone((uint32_t)strtoul(arg("id"), nullptr, 10));
    if (!p) return fail("gone");
    char nm[NAME_LEN + 1];
    clean(arg("name"), nm, NAME_LEN);
    if (!nm[0]) return fail("name");
    strcpy(p->name, nm);
    R.ver++;
    stateJson(o, now, 0);
    return;
  }
  if (!strcmp(path, "/forget")) {
    Phone *p = findPhone((uint32_t)strtoul(arg("id"), nullptr, 10));
    if (!p) return fail("gone");
    memset(p, 0, sizeof *p);
    R.ver++;
    stateJson(o, now, 0);
    return;
  }
  if (!strcmp(path, "/signal")) {
    const uint32_t id = (uint32_t)strtoul(arg("id"), nullptr, 10);
    const bool isViewer = !strcmp(arg("from"), "viewer");
    const char *msg = arg("msg");
    if (*msg) {                                  // sending to the other side
      if (isViewer) { sigReset(id); sigPush(sigToPhone, msg); }
      else sigPush(sigToViewer, msg);
      o.add("{\"ok\":true}");
    } else {                                     // draining what's waiting for me
      std::vector<std::string> &box = isViewer ? sigToViewer : sigToPhone;
      o.add("{\"ok\":true,\"msgs\":[");
      for (size_t i = 0; i < box.size(); i++) { if (i) o.add(","); o.str(box[i].c_str()); }
      o.add("]}");
      box.clear();
    }
    return;
  }
  fail("what");
}
