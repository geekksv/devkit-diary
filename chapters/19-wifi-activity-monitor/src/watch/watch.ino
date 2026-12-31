// What the WiFi sees: the board makes its own WiFi and becomes the gateway and DNS server for every
// device that joins, so it sees the *names* each device looks up — where a phone connects. It
// forwards every question on to a real DNS server (it blocks nothing), and keeps an honest,
// metadata-only picture of what that traffic reveals: which apps each device is talking to, how many
// trackers it hit, and the burst of names it contacts the moment it wakes up. It never sees the
// contents — those are encrypted — which is exactly the lesson.
//
// The rules live in activity.h, tested on a laptop. This file moves the DNS packets (the forwarder
// is the ad-blocker chapter's, with the blocking taken out) and serves the dashboard.
//
// Board: ESP32 DevKit V1, nothing attached. Default partition scheme.

#include <WiFi.h>
#include <WebServer.h>
#include <lwip/sockets.h>
#include <esp_random.h>
#include "ui.h"
#include "improv.h"
#include "wifi_setup.h"
#include "dns.h"
#include "activity.h"
#include "watch_page.h"

const char *HOST = "seen";
static IPAddress upstream[2] = {IPAddress(1, 1, 1, 1), IPAddress(8, 8, 8, 8)};

WebServer web(80);
static SemaphoreHandle_t lock;
static volatile bool routing = false;
static char reply[12288];

// ── the forwarding DNS server (its own task) — the ad-blocker's, minus the blocking ──────────────
static const int IN_FLIGHT = 16, QUERY_KEEP = 300;
struct Flight {
  bool used; uint16_t upId, clientId; sockaddr_in client; Question q;
  uint8_t query[QUERY_KEEP]; uint16_t queryLen; uint32_t sentAt; uint8_t tries;
};
static Flight flights[IN_FLIGHT];
static uint8_t pkt[DNS_MAX], ans[DNS_MAX];

static void dnsTask(void *) {
  auto sendUp = [](int up, Flight &p) {
    sockaddr_in to = {}; to.sin_family = AF_INET; to.sin_port = htons(53);
    to.sin_addr.s_addr = (uint32_t)upstream[p.tries % 2];
    sendto(up, p.query, p.queryLen, 0, (sockaddr *)&to, sizeof to);
    p.sentAt = millis(); p.tries++;
  };
  int s = socket(AF_INET, SOCK_DGRAM, 0), up = socket(AF_INET, SOCK_DGRAM, 0);
  sockaddr_in a = {}; a.sin_family = AF_INET; a.sin_port = htons(53); a.sin_addr.s_addr = htonl(INADDR_ANY);
  if (s < 0 || up < 0 || bind(s, (sockaddr *)&a, sizeof a) < 0) { Serial.println("seen: DNS could not start"); vTaskDelete(nullptr); }
  Serial.println("seen: DNS answering on port 53");
  for (;;) {
    fd_set fs; FD_ZERO(&fs); FD_SET(s, &fs); FD_SET(up, &fs);
    timeval tv = {0, 100000};
    const int ready = select((s > up ? s : up) + 1, &fs, nullptr, nullptr, &tv);
    const uint32_t now = millis();

    if (ready > 0 && FD_ISSET(s, &fs)) {                 // a question from a device
      sockaddr_in from; socklen_t fl = sizeof from;
      const int n = recvfrom(s, pkt, sizeof pkt, 0, (sockaddr *)&from, &fl);
      Question q;
      if (n > 0 && parseQuery(pkt, n, q)) {
        xSemaphoreTake(lock, portMAX_DELAY);
        seen(from.sin_addr.s_addr, q.name, now);         // the one thing this chapter adds
        xSemaphoreGive(lock);
        Flight *p = nullptr;
        for (int fi = 0; fi < IN_FLIGHT; fi++) if (!flights[fi].used) { p = &flights[fi]; break; }
        if (!p || n > QUERY_KEEP) { const int m = failAnswer(pkt, q, ans); sendto(s, ans, m, 0, (sockaddr *)&from, sizeof from); }
        else {
          p->used = true; p->client = from; p->clientId = q.id; p->q = q;
          p->upId = (uint16_t)esp_random();
          memcpy(p->query, pkt, n); wr16(p->query, p->upId); p->queryLen = n; p->tries = 0;
          sendUp(up, *p);
        }
      }
    }

    if (ready > 0 && FD_ISSET(up, &fs)) {                // an answer from the real DNS server
      sockaddr_in from; socklen_t fl = sizeof from;
      const int n = recvfrom(up, ans, sizeof ans, 0, (sockaddr *)&from, &fl);
      const bool known = from.sin_addr.s_addr == (uint32_t)upstream[0] || from.sin_addr.s_addr == (uint32_t)upstream[1];
      if (n >= 12 && known && ntohs(from.sin_port) == 53) {
        const uint16_t id = rd16(ans);
        for (int fi = 0; fi < IN_FLIGHT; fi++) {
          Flight &p = flights[fi];
          if (!p.used || p.upId != id) continue;
          wr16(ans, p.clientId);
          sendto(s, ans, n, 0, (sockaddr *)&p.client, sizeof p.client);
          p.used = false; break;
        }
      }
    }

    for (int fi = 0; fi < IN_FLIGHT; fi++) {             // slow answers: the other server, then give up
      Flight &p = flights[fi];
      if (!p.used || now - p.sentAt < 1500) continue;
      if (p.tries < 2) sendUp(up, p);
      else { const int m = failAnswer(p.query, p.q, ans); sendto(s, ans, m, 0, (sockaddr *)&p.client, sizeof p.client); p.used = false; }
    }
  }
}

// ── the web dashboard ────────────────────────────────────────────────────────
static const char *arg(const char *key) {
  static String held[4]; static int at = 0;
  at = (at + 1) % 4; held[at] = web.arg(key); return held[at].c_str();
}
static void handle() {
  Out o = {reply, sizeof reply, 0};
  xSemaphoreTake(lock, portMAX_DELAY);
  route(web.uri().c_str(), arg, millis(), o);
  xSemaphoreGive(lock);
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "application/json", reply);
}

// ── the networks (AP first, then home WiFi, NAPT on each address — the WiFiExtender order) ────────
static void startAP(const char *apName, const char *apPass) {
  Network.onEvent([](arduino_event_id_t e, arduino_event_info_t) {
    if (e == ARDUINO_EVENT_WIFI_STA_GOT_IP) { routing = WiFi.AP.enableNAPT(true); Serial.printf("seen: routing %s\n", routing ? "on" : "off"); }
    else if (e == ARDUINO_EVENT_WIFI_STA_LOST_IP || e == ARDUINO_EVENT_WIFI_STA_DISCONNECTED) { if (routing) WiFi.AP.enableNAPT(false); routing = false; }
  });
  WiFi.AP.begin();
  WiFi.AP.config(IPAddress(192, 168, 4, 1), IPAddress(192, 168, 4, 1), IPAddress(255, 255, 255, 0),
                 IPAddress(192, 168, 4, 2), IPAddress(192, 168, 4, 1));
  if (!WiFi.AP.create(apName, apPass, 1, 0, 8)) { Serial.println("seen: network did not start"); return; }
  WiFi.AP.waitStatusBits(ESP_NETIF_STARTED_BIT, 1000);
  Serial.printf("seen: network \"%s\" is up\n", apName);
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\nseen: starting");
  lock = xSemaphoreCreateMutex();
  activityInit();

  startAP("devkit-seen", "devkit-seen");                 // before joining home WiFi: see startAP()

  // false: the board's own setup network is only for choosing your home WiFi, which this needs to
  // forward DNS and give the devices internet.
  const wifisetup::Config cfg = {HOST, "devkit-seen", "devkit-seen", "19", false};
  if (!wifisetup::begin(cfg, web)) return;

  web.on("/", [] { web.sendHeader("Cache-Control", "no-store"); web.send_P(200, "text/html; charset=utf-8", WATCH_PAGE); });
  for (const char *p : {"/state", "/name", "/forget"}) web.on(p, handle);
  web.on("/favicon.ico", [] { web.send(204); });
  web.onNotFound([] { web.send(404, "text/plain", "not here"); });
  web.begin();

  xTaskCreatePinnedToCore(dnsTask, "dns", 6144, nullptr, 3, nullptr, 1);
  Serial.printf("seen: dashboard at http://%s.local or http://192.168.4.1 (on the board's WiFi)\n", HOST);
}

void loop() {
  wifisetup::loop();
  if (!wifisetup::online() && wifisetup::portal()) { delay(5); return; }
  web.handleClient();
  static uint32_t lastLog = 0;
  const uint32_t now = millis();
  if (now - lastLog > 60000) {
    lastLog = now;
    xSemaphoreTake(lock, portMAX_DELAY);
    const unsigned long total = W.total, tr = W.trackerHits; const int nd = W.ndev;
    xSemaphoreGive(lock);
    Serial.printf("seen: %lu lookups, %lu tracker hits, %d devices, %lu bytes free\n", total, tr, nd,
                  (unsigned long)ESP.getFreeHeap());
  }
  delay(2);
}
