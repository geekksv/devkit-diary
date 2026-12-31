// Tap War: a tug-of-war party game on the board's own WiFi. The board makes a network called
// "TapWar"; everyone joins, the page pops up by itself, and two teams mash their phones to drag the
// rope. No router, no internet, no app.
//
// The rules live in game.h, tested on a laptop. This file runs the network and the web server.
//
// Board: ESP32 DevKit V1, nothing attached. Default partition scheme.

#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <esp_random.h>
#include "ui.h"
#include "improv.h"
#include "game.h"
#include "tapwar_page.h"

const char *AP_NAME = "TapWar";
const int MAX_PHONES = 10;

WebServer web(80);
DNSServer dns;
static char reply[4096];
static uint32_t hwRand() { return esp_random(); }

static const char *arg(const char *key) {
  static String held[3];
  static int at = 0;
  at = (at + 1) % 3;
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
  web.send_P(200, "text/html; charset=utf-8", TAPWAR_PAGE);
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\ntapwar: starting");
  gRand = hwRand;
  gameInit();

  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_NAME, nullptr, 1, 0, MAX_PHONES);
  dns.start(53, "*", WiFi.softAPIP());

  for (const char *p : {"/state", "/join", "/team", "/start", "/tap", "/again", "/leave"}) web.on(p, handle);
  web.on("/favicon.ico", [] { web.send(204); });
  web.onNotFound(page);
  web.begin();
  Serial.printf("tapwar: join \"%s\" and the game opens (or go to http://%s)\n", AP_NAME,
                WiFi.softAPIP().toString().c_str());
}

void loop() {
  dns.processNextRequest();
  web.handleClient();
  static uint32_t lastTick = 0;
  const uint32_t now = millis();
  if (now - lastTick >= 40) {              // the game clock: countdown, golden windows, the finish
    lastTick = now;
    tick(now);
  }
  static uint32_t lastLog = 0;
  if (now - lastLog >= 60000) {
    lastLog = now;
    Serial.printf("tapwar: %s, %d phones, rope %ld, %lu bytes free\n", PHASE_NAME[G.phase],
                  WiFi.softAPgetStationNum(), (long)G.rope, (unsigned long)ESP.getFreeHeap());
  }
}
