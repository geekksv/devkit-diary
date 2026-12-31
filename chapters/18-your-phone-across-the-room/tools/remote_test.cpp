// The remote's logic on a laptop:  c++ -std=c++17 -I../src/remote remote_test.cpp -o t && ./t
#include "remote.h"
#include <map>
#include <string>

static int fails = 0, passes = 0;
#define CHECK(c) do { if (c) passes++; else { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

struct Args {
  std::map<std::string, std::string> m;
  const char *operator()(const char *k) const { auto i = m.find(k); return i == m.end() ? "" : i->second.c_str(); }
};
static char buf[8192];
static std::string call(const char *path, Args a, uint32_t now) {
  Out o = {buf, sizeof buf, 0};
  route(path, a, now, o);
  return std::string(buf, o.n);
}
static bool has(const std::string &s, const char *x) { return s.find(x) != std::string::npos; }
static std::string field(const std::string &j, const char *key) {
  const std::string k = std::string("\"") + key + "\":";
  const size_t p = j.find(k);
  if (p == std::string::npos) return "";
  size_t e = p + k.size();
  if (j[e] == '"') return j.substr(e + 1, j.find('"', e + 1) - e - 1);
  size_t f = e;
  while (f < j.size() && j[f] != ',' && j[f] != '}' && j[f] != ']') f++;
  return j.substr(e, f - e);
}

int main() {
  remoteInit();
  uint32_t now = 1000;

  // Cleaning.
  char nm[64];
  clean("  Keshav's phone  ", nm, NAME_LEN);
  CHECK(!strcmp(nm, "Keshav's phone"));
  clean("", nm, NAME_LEN);
  CHECK(!nm[0]);
  std::string longHindi;
  for (int i = 0; i < 20; i++) longHindi += "फ़ोन";
  clean(longHindi.c_str(), nm, NAME_LEN);
  CHECK((int)strlen(nm) <= NAME_LEN && ((unsigned char)nm[strlen(nm) - 1] & 0xC0) != 0xC0);

  // A phone joins.
  std::string s = call("/join", {{{"name", "My phone"}, {"caps", "torch,vibrate,notify,geo"}}}, now);
  CHECK(has(s, "\"ok\":true") && field(s, "id") == "1");

  // Re-joining with the same name keeps the id (a reload, not a new phone).
  s = call("/join", {{{"name", "My phone"}, {"caps", "notify"}}}, now + 100);
  CHECK(field(s, "id") == "1");
  // A different name is a different phone.
  s = call("/join", {{{"name", "Laptop phone"}, {"caps", ""}}}, now + 200);
  CHECK(field(s, "id") == "2");

  // The dashboard sees both.
  s = call("/state", {}, now + 300);
  CHECK(has(s, "\"name\":\"My phone\"") && has(s, "\"name\":\"Laptop phone\"") && has(s, "\"online\":true"));

  // "same" when nothing changed.
  char vq[16];
  snprintf(vq, sizeof vq, "%lu", (unsigned long)R.ver);
  CHECK(has(call("/state", {{{"v", vq}}}, now + 300), "\"same\":true"));

  // A command: the dashboard queues it, the phone polls and gets it.
  s = call("/cmd", {{{"id", "1"}, {"action", "torch"}, {"arg", "on"}}}, now + 400);
  CHECK(has(s, "\"pending\":1"));
  CHECK(has(call("/cmd", {{{"id", "1"}, {"action", "nope"}}}, now), "\"err\":\"action\""));
  CHECK(has(call("/cmd", {{{"id", "99"}, {"action", "torch"}}}, now), "\"err\":\"gone\""));
  s = call("/poll", {{{"id", "1"}}}, now + 500);
  CHECK(has(s, "\"action\":\"torch\"") && has(s, "\"arg\":\"on\""));
  const std::string cmdId = field(s.substr(s.find("cmds")), "id");
  // Until acked, the command repeats (a dropped reply is safe).
  s = call("/poll", {{{"id", "1"}}}, now + 600);
  CHECK(has(s, "\"action\":\"torch\""));
  // Ack it: now the queue is empty.
  s = call("/poll", {{{"id", "1"}, {"ack", cmdId.c_str()}}}, now + 700);
  CHECK(has(s, "\"cmds\":[]"));

  // A popup with text, and quotes escaped.
  call("/cmd", {{{"id", "1"}, {"action", "popup"}, {"arg", "Dinner is \"ready\"!"}}}, now + 800);
  s = call("/poll", {{{"id", "1"}}}, now + 900);
  CHECK(has(s, "\"action\":\"popup\"") && has(s, "Dinner is \\\"ready\\\"!"));

  // The dashboard's camera buttons: "camera" (arg "mic" for sound too) and "stopcam" must reach
  // the phone, or its startCam() never runs.
  CHECK(!has(call("/cmd", {{{"id", "1"}, {"action", "camera"}, {"arg", "mic"}}}, now + 850), "\"err\""));
  CHECK(!has(call("/cmd", {{{"id", "1"}, {"action", "stopcam"}}}, now + 860), "\"err\""));
  s = call("/poll", {{{"id", "1"}}}, now + 870);
  CHECK(has(s, "\"action\":\"camera\"") && has(s, "\"arg\":\"mic\"") && has(s, "\"action\":\"stopcam\""));

  // The phone reports a result (a location), the dashboard shows it.
  call("/poll", {{{"id", "1"}, {"result", "28.6139, 77.2090"}}}, now + 1000);
  s = call("/state", {}, now + 1000);
  CHECK(has(s, "\"result\":\"28.6139, 77.2090\""));

  // A phone goes quiet: offline after ONLINE_MS.
  s = call("/state", {}, now + 1000 + ONLINE_MS + 1);
  CHECK(field(s.substr(s.find("Laptop phone")), "online") == "false");
  // Polling makes it online again.
  call("/poll", {{{"id", "2"}}}, now + 1000 + ONLINE_MS + 100);
  s = call("/state", {}, now + 1000 + ONLINE_MS + 100);
  CHECK(has(s.substr(s.find("Laptop phone")), "\"online\":true"));

  // The queue is bounded: many commands, the oldest drop, no overflow.
  for (int i = 0; i < QUEUE + 10; i++) {
    char a[8];
    snprintf(a, sizeof a, "%d", i);
    call("/cmd", {{{"id", "1"}, {"action", "flash"}, {"arg", a}}}, now + 2000 + i);
  }
  s = call("/poll", {{{"id", "1"}}}, now + 3000);
  int cmds = 0;
  for (size_t p = s.find("\"action\""); p != std::string::npos; p = s.find("\"action\"", p + 1)) cmds++;
  CHECK(cmds == QUEUE);

  // Rename and forget.
  CHECK(has(call("/rename", {{{"id", "1"}, {"name", "Bedroom phone"}}}, now), "Bedroom phone"));
  CHECK(has(call("/rename", {{{"id", "1"}, {"name", "  "}}}, now), "\"err\":\"name\""));
  CHECK(has(call("/forget", {{{"id", "2"}}}, now), "\"ok\":true") && !findPhone(2));
  CHECK(has(call("/forget", {{{"id", "2"}}}, now), "\"err\":\"gone\""));

  // Full: an eighth phone pushes out the one quiet longest.
  remoteInit();
  now = 100000;
  uint32_t ids[PHONES];
  for (int i = 0; i < PHONES; i++) {
    char n[16];
    snprintf(n, sizeof n, "p%d", i);
    ids[i] = (uint32_t)strtoul(field(call("/join", {{{"name", n}}}, now + i * 10), "id").c_str(), nullptr, 10);
  }
  CHECK(findPhone(ids[0]));
  // p1..p7 poll recently; p0 stays quiet; a new phone takes p0's slot.
  for (int i = 1; i < PHONES; i++) { char n[8]; snprintf(n, sizeof n, "%u", ids[i]); call("/poll", {{{"id", n}}}, now + 5000); }
  call("/join", {{{"name", "newcomer"}}}, now + 6000);
  int count = 0;
  for (auto &p : R.phones) count += p.id != 0;
  CHECK(count == PHONES && !findPhone(ids[0]));

  // Signaling relay: the viewer sends an offer, the phone drains it and answers, both drain theirs.
  remoteInit();
  call("/signal", {{{"id", "5"}, {"from", "viewer"}, {"msg", "OFFER-base64"}}}, now);
  s = call("/signal", {{{"id", "5"}, {"from", "phone"}}}, now);          // phone drains
  CHECK(has(s, "\"msgs\":[\"OFFER-base64\"]"));
  CHECK(has(call("/signal", {{{"id", "5"}, {"from", "phone"}}}, now), "\"msgs\":[]"));   // drained once
  call("/signal", {{{"id", "5"}, {"from", "phone"}, {"msg", "ANSWER-b64"}}}, now);
  call("/signal", {{{"id", "5"}, {"from", "phone"}, {"msg", "ICE-1"}}}, now);
  s = call("/signal", {{{"id", "5"}, {"from", "viewer"}}}, now);         // viewer drains both
  CHECK(has(s, "ANSWER-b64") && has(s, "ICE-1"));
  // A new phone's viewer resets the session.
  call("/signal", {{{"id", "5"}, {"from", "phone"}, {"msg", "STALE"}}}, now);
  call("/signal", {{{"id", "6"}, {"from", "viewer"}, {"msg", "NEW-OFFER"}}}, now);
  CHECK(!has(call("/signal", {{{"id", "6"}, {"from", "viewer"}}}, now), "STALE"));

  // Unknown path.
  CHECK(has(call("/nope", {}, now), "\"err\":\"what\""));

  // The dashboard reply for a busy house fits a sane buffer.
  CHECK(call("/state", {}, now).size() < 8192);

  printf("%d passed, %d failed\n", passes, fails);
  return fails ? 1 : 0;
}
