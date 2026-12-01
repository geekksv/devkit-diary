// A Morse code trainer with the board's own LED and BOOT button.
//
// Type on the page and the blue LED blinks it in Morse. Key with BOOT (short for a dot, long for a
// dash) and the page shows the letters you keyed. Practice mode blinks a random letter for you to
// key back, and keeps score.
//
// All the Morse lives in morse.h, which is tested on a laptop. This file only connects it to the
// LED, the button, WiFi and the web server.
//
// Board: ESP32 DevKit V1, nothing attached. Default partition scheme.

#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <esp_random.h>
#include "ui.h"
#include "improv.h"
#include "wifi_setup.h"
#include "morse.h"
#include "morse_page.h"

const char *HOST = "morse";
const int LED = 2;                       // the blue LED on a DevKit V1
const int BOOT_BUTTON = 0;               // BOOT: reads LOW while pressed

WebServer web(80);
static char reply[1024];

static uint32_t hwRand() { return esp_random(); }

static const char *arg(const char *key) {
  static String held[3];
  static int at = 0;
  at = (at + 1) % 3;
  held[at] = web.arg(key);
  return held[at].c_str();
}

static void handle() {
  const int wpm = m.wpm;
  Out o = {reply, sizeof reply, 0};
  route(web.uri().c_str(), arg, millis(), o);
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "application/json", reply);
  if (m.wpm != wpm) {                    // the speed is kept through restarts
    Preferences p;
    p.begin("morse", false);
    p.putUChar("wpm", m.wpm);
    p.end();
  }
}

// The button: a change counts once it has held for 8 ms, timed from when it first changed.
static void readButton(uint32_t now) {
  static bool down = false;
  static uint32_t changedAt = 0;
  const bool low = digitalRead(BOOT_BUTTON) == LOW;
  if (low == down) { changedAt = 0; return; }
  if (!changedAt) { changedAt = now; return; }
  if (now - changedAt < 8) return;
  down = low;
  if (down) keyDown(changedAt);
  else keyUp(changedAt);
  changedAt = 0;
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\nmorse: starting");
  pinMode(LED, OUTPUT);
  digitalWrite(LED, LOW);
  pinMode(BOOT_BUTTON, INPUT_PULLUP);
  mRand = hwRand;
  morseInit();
  Preferences p;
  p.begin("morse", true);
  const int w = p.getUChar("wpm", 10);
  p.end();
  if (w >= WPM_MIN && w <= WPM_MAX) m.wpm = w;

  const wifisetup::Config cfg = {HOST, "devkit-morse", "devkit-morse", "16", true};
  wifisetup::begin(cfg, web);

  web.on("/", [] {
    web.sendHeader("Cache-Control", "no-store");
    web.send_P(200, "text/html; charset=utf-8", MORSE_PAGE);
  });
  for (const char *path : {"/state", "/send", "/stop", "/speed", "/clear", "/mode", "/again"}) web.on(path, handle);
  web.on("/favicon.ico", [] { web.send(204); });
  web.onNotFound([] {
    if (wifisetup::portal()) {
      web.sendHeader("Location", String("http://") + WiFi.softAPIP().toString() + "/", true);
      web.send(302, "text/plain", "");
    } else web.send(404, "text/plain", "not here");
  });
  web.begin();

  startSending("HI", millis() + 500);    // says hello, so you know the LED works
  Serial.printf("morse: ready, %d words a minute\n", m.wpm);
}

void loop() {
  wifisetup::loop();
  web.handleClient();
  const uint32_t now = millis();
  readButton(now);
  tick(now);
  // While you key, the LED follows the button, like a real key's sidetone light.
  digitalWrite(LED, (m.ledLit || m.down) ? HIGH : LOW);
  delay(1);
}
