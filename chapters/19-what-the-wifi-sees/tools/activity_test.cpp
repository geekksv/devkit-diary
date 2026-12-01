// The activity model on a laptop:  c++ -std=c++17 -I../src/watch activity_test.cpp -o t && ./t
#include "activity.h"
#include <map>
#include <string>

static int fails = 0, passes = 0;
#define CHECK(c) do { if (c) passes++; else { fails++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

struct Args { std::map<std::string, std::string> m; const char *operator()(const char *k) const { auto i = m.find(k); return i == m.end() ? "" : i->second.c_str(); } };
static char buf[16384];
static std::string call(const char *path, Args a, uint32_t now) { Out o = {buf, sizeof buf, 0}; route(path, a, now, o); return std::string(buf, o.n); }
static bool has(const std::string &s, const char *x) { return s.find(x) != std::string::npos; }
static int countOf(const std::string &s, const char *x) { int n = 0; size_t p = 0; while ((p = s.find(x, p)) != std::string::npos) { n++; p += strlen(x); } return n; }

static uint32_t ip(int a, int b, int c, int d) { uint32_t x; uint8_t *p = (uint8_t *)&x; p[0]=a;p[1]=b;p[2]=c;p[3]=d; return x; }

int main() {
  // domain -> app resolution, including label-boundary safety and trackers
  char app[APPLEN + 1]; uint8_t tr;
  resolveApp("scontent.cdninstagram.com", app, &tr); CHECK(!strcmp(app, "Instagram") && !tr);
  resolveApp("rr3---sn-x.googlevideo.com", app, &tr); CHECK(!strcmp(app, "YouTube") && !tr);
  resolveApp("pagead2.googlesyndication.com", app, &tr); CHECK(!strcmp(app, "Google Ads") && tr == 1);
  resolveApp("www.google-analytics.com", app, &tr); CHECK(!strcmp(app, "Google Analytics") && tr == 1);
  resolveApp("api.notarealsite.co.in", app, &tr); CHECK(!strcmp(app, "co.in") && !tr);     // unknown -> registrable
  resolveApp("evilgoogle.com", app, &tr); CHECK(!strcmp(app, "evilgoogle.com") && !tr);    // NOT a google.com label boundary -> unknown
  resolveApp("google.com", app, &tr); CHECK(!strcmp(app, "Google"));

  // boundary: a suffix only matches at a dot
  CHECK(endsLabel("a.instagram.com", "instagram.com"));
  CHECK(endsLabel("instagram.com", "instagram.com"));
  CHECK(!endsLabel("notinstagram.com", "instagram.com"));   // no dot boundary
  CHECK(!endsLabel("instagram.com", "gram.com"));

  // ingest builds per-device app tallies
  activityInit();
  uint32_t now = 100000;
  uint32_t phone = ip(192,168,4,21), laptop = ip(192,168,4,34);
  seen(phone, "scontent.cdninstagram.com", now);
  seen(phone, "i.instagram.com", now);
  seen(phone, "graph.instagram.com", now);
  seen(phone, "pagead2.googlesyndication.com", now);       // a tracker
  seen(laptop, "github.com", now);
  std::string s = call("/state", {}, now);
  CHECK(has(s, "192.168.4.21") && has(s, "192.168.4.34"));
  CHECK(has(s, "Instagram") && has(s, "GitHub"));
  // Instagram counted 3 times for the phone
  CHECK(has(s, "\"app\":\"Instagram\",\"today\":3,\"total\":3"));
  // the phone shows 1 tracker, the laptop 0
  CHECK(has(s, "Google Ads") && has(s, "\"tracker\":1"));

  // wake-up: the first apps within 30s are captured, later ones are not
  activityInit();
  now = 50000; uint32_t ph = ip(192,168,4,50);
  seen(ph, "i.instagram.com", now);
  seen(ph, "clients3.google.com", now + 5000);
  seen(ph, "graph.facebook.com", now + 60000);            // past the 30s window
  s = call("/state", {}, now + 60000);
  // wake list has Instagram and Google but NOT Facebook
  size_t wk = s.find("\"wake\":[");
  std::string wake = s.substr(wk, s.find(']', wk) - wk);
  CHECK(wake.find("Instagram") != std::string::npos && wake.find("Google") != std::string::npos);
  CHECK(wake.find("Facebook") == std::string::npos);

  // the live feed is newest-first and marks trackers
  activityInit(); now = 1000;
  seen(ip(10,0,0,2), "youtube.com", now);
  seen(ip(10,0,0,2), "doubleclick.net", now + 10);
  s = call("/state", {}, now + 20);
  size_t fp = s.find("\"feed\":[");
  CHECK(s.find("Google Ads", fp) < s.find("YouTube", fp));   // the tracker (newest) comes first in the feed
  CHECK(has(s, "Google Ads"));

  // naming and forgetting a device, addressed by its ip string
  activityInit(); now = 1;
  seen(ip(192,168,4,77), "spotify.com", now);
  CHECK(has(call("/name", {{{"ip","192.168.4.77"},{"name","Asha's phone"}}}, now), "\"ok\":true"));
  CHECK(has(call("/state", {}, now), "Asha's phone"));
  CHECK(has(call("/forget", {{{"ip","192.168.4.77"}}}, now), "\"ok\":true"));
  CHECK(!has(call("/state", {}, now), "Asha's phone") && W.ndev == 0);

  // day rollover clears "today" but keeps "total"
  activityInit(); now = 10000;
  seen(ip(1,1,1,1), "netflix.com", now);
  seen(ip(1,1,1,1), "netflix.com", now);
  CHECK(has(call("/state", {}, now), "\"app\":\"Netflix\",\"today\":2,\"total\":2"));
  seen(ip(1,1,1,1), "netflix.com", now + DAY_MS + 5);       // next day
  CHECK(has(call("/state", {}, now + DAY_MS + 5), "\"app\":\"Netflix\",\"today\":1,\"total\":3"));

  // version short-circuit
  activityInit(); seen(ip(2,2,2,2), "x.com", 5);
  char vq[16]; snprintf(vq, sizeof vq, "%lu", (unsigned long)W.ver);
  CHECK(has(call("/state", {{{"v", vq}}}, 5), "\"same\":true"));

  // devices evict the stalest when full, never overflow
  activityInit(); now = 1;
  for (int i = 0; i < DEVICES + 6; i++) seen(ip(10,0,1,i), "google.com", now + i);
  CHECK(W.ndev == DEVICES);

  // slots cap per device, never overflow
  activityInit(); now = 1;
  for (int i = 0; i < SLOTS + 10; i++) { char dom[32]; snprintf(dom, sizeof dom, "host%d.unknown%d.com", i, i); seen(ip(5,5,5,5), dom, now + i); }
  CHECK(W.dev[0].nslots == SLOTS);

  printf("%d passed, %d failed\n", passes, fails);
  return fails ? 1 : 0;
}
