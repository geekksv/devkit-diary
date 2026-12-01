// Draw & Guess: a local skribbl on the board's own WiFi. The board makes a network called
// "DrawGuess"; everyone joins, the page pops up by itself. Each round one player is the drawer —
// they get a secret word and sketch it, their pen becomes tiny ink ops relayed through the board,
// and everyone else watches it appear and races to guess. No router, no internet, no app.
//
// The rules and the ink relay live in game.h, tested on a laptop. This file runs the network and
// the web server.
//
// Board: ESP32 DevKit V1, nothing attached. Default partition scheme.

#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <esp_random.h>
#include "ui.h"
#include "improv.h"
#include "game.h"
#include "draw_page.h"

const char *AP_NAME = "DrawGuess";
const int MAX_PHONES = 10;

WebServer web(80);
DNSServer dns;
static char reply[8192];                    // ink chunks are the biggest reply; 260 ops fit here
static uint32_t hwRand() { return esp_random(); }

static const char *arg(const char *key) {
  static String held[4];
  static int at = 0;
  at = (at + 1) % 4;
  held[at] = web.arg(key);
  return held[at].c_str();
}

static void handle() {
  Out o = {reply, sizeof reply, 0};
  route(web.uri().c_str(), arg, millis(), o);
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "application/json", reply);
}

// Any other address a phone asks for lands on the page (this is what makes it pop up on joining).
static void page() {
  if (web.hostHeader() != WiFi.softAPIP().toString()) {
    web.sendHeader("Location", String("http://") + WiFi.softAPIP().toString() + "/", true);
    web.send(302, "text/plain", "");
    return;
  }
  web.sendHeader("Cache-Control", "no-store");
  web.send_P(200, "text/html; charset=utf-8", DRAW_PAGE);
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\ndraw: starting");
  gRand = hwRand;
  gameInit();

  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_NAME, nullptr, 1, 0, MAX_PHONES);
  dns.start(53, "*", WiFi.softAPIP());

  for (const char *p : {"/state", "/ink", "/join", "/start", "/pick", "/guess", "/draw", "/again", "/leave"})
    web.on(p, handle);
  web.on("/favicon.ico", [] { web.send(204); });
  web.onNotFound(page);
  web.begin();
  Serial.printf("draw: join \"%s\" and the game opens (or go to http://%s)\n", AP_NAME,
                WiFi.softAPIP().toString().c_str());
}

void loop() {
  dns.processNextRequest();
  web.handleClient();
  static uint32_t lastTick = 0;
  const uint32_t now = millis();
  if (now - lastTick >= 50) {               // the game clock: pick timeout, round end, reveal, finish
    lastTick = now;
    tick(now);
  }
  static uint32_t lastLog = 0;
  if (now - lastLog >= 60000) {
    lastLog = now;
    Serial.printf("draw: %s, %d phones, round %u/%u, ink %d, %lu bytes free\n", PHASE_NAME[D.phase],
                  WiFi.softAPgetStationNum(), D.roundNum, D.totalRounds, D.opN,
                  (unsigned long)ESP.getFreeHeap());
  }
}
