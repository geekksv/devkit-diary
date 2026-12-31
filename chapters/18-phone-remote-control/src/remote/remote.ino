// Phone Remote: control your own phone from a dashboard — torch, ring, find-my-phone, a popup, a
// notification, its location.
//
// The board makes its own WiFi ("PhoneRemote") and passes the internet through, like chapter 14.
// The phone joins it and opens the SECURE page (https://192.168.4.1): a browser only gives out the
// camera (for the torch), location and notifications on a secure page. Accept the one-time "not
// private" warning. Then tap "This is my phone", grant the permissions, and leave the tab open.
// Open the dashboard on a laptop (http://<board>/) and press the buttons.
//
// The logic lives in remote.h (tested on a laptop); serve.h holds the two web servers. The board
// moves small messages; it never sees the camera, microphone or anything you type.
//
// Board: ESP32 DevKit V1, nothing attached. Default partition scheme.

// esp_https_server.h first: it defines HTTP_ANY too, and Arduino's WebServer needs its own.
#include <esp_https_server.h>
#undef HTTP_ANY
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <esp_random.h>
#include "ui.h"
#include "improv.h"
#include "wifi_setup.h"
#include "cert.h"
#include "remote.h"
#include "remote_page.h"
#include "serve.h"

const char *HOST = "remote";

WebServer web(80);                       // the laptop dashboard, and a push toward the https page
static Preferences prefs;

// The board's own WiFi, so the phone joins the board like it joins NoAds and gets the internet
// through it. Same working order as chapter 14: make the network first, then join home WiFi, and
// switch routing (NAPT) on each time the home connection gets an address.
static char apName[33] = "PhoneRemote", apPass[65] = "";
static volatile bool routing = false;

static void startAP() {
  Network.onEvent([](arduino_event_id_t e, arduino_event_info_t) {
    if (e == ARDUINO_EVENT_WIFI_STA_GOT_IP) {
      routing = WiFi.AP.enableNAPT(true);
      Serial.printf("remote: routing %s\n", routing ? "on" : "did not start");
    } else if (e == ARDUINO_EVENT_WIFI_STA_LOST_IP || e == ARDUINO_EVENT_WIFI_STA_DISCONNECTED) {
      if (routing) WiFi.AP.enableNAPT(false);
      routing = false;
    }
  });
  WiFi.AP.begin();
  // Gateway is the board; DNS is Google, reached out through the board — no DNS server needed here.
  WiFi.AP.config(IPAddress(192, 168, 4, 1), IPAddress(192, 168, 4, 1), IPAddress(255, 255, 255, 0),
                 IPAddress(192, 168, 4, 2), IPAddress(8, 8, 4, 4));
  if (!WiFi.AP.create(apName, apPass, 1, 0, 8)) { Serial.println("remote: the PhoneRemote network did not start"); return; }
  WiFi.AP.waitStatusBits(ESP_NETIF_STARTED_BIT, 1000);
  Serial.printf("remote: network \"%s\" is up (password %s)\n", apName, apPass);
}

static uint32_t hwRand() { return esp_random(); }

// ── http, port 80 (Arduino's WebServer, on loop()) — the dashboard needs no permissions ─────
static const char *arg(const char *key) {
  static String held[5];
  static int at = 0;
  at = (at + 1) % 5;
  held[at] = web.arg(key);
  return held[at].c_str();
}

static void handle() {
  xSemaphoreTake(rlock, portMAX_DELAY);
  Out o = {reply, sizeof reply, 0};
  reply[0] = 0;
  route(web.uri().c_str(), arg, millis(), o);
  String out(reply);
  xSemaphoreGive(rlock);
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "application/json", out);
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\nremote: starting");
  rRand = hwRand;
  rlock = xSemaphoreCreateMutex();
  remoteInit();

  prefs.begin("remote", false);
  String pass = prefs.getString("pass", "");
  if (pass.length() < 8) {                    // first start: a password of its own, shown on the dashboard
    char pw[16];
    snprintf(pw, sizeof pw, "remote-%04lu", (unsigned long)(esp_random() % 10000));
    pass = pw;
    prefs.putString("pass", pass);
  }
  pass.toCharArray(apPass, sizeof apPass);

  startAP();                                   // the board's WiFi, before joining home WiFi

  const wifisetup::Config cfg = {HOST, "devkit-remote", "devkit-remote", "20", false};
  if (!wifisetup::begin(cfg, web)) return;   // the setup page runs from loop() until WiFi is chosen

  startSecure(HOST);                           // the phone's secure page on 443

  web.on("/", [] {                             // on http: the page works for the laptop (no permissions needed)
    web.sendHeader("Cache-Control", "no-store");
    web.send_P(200, "text/html; charset=utf-8", REMOTE_PAGE);
  });
  for (const char *p : {"/join", "/poll", "/state", "/cmd", "/rename", "/forget", "/signal"}) web.on(p, handle);
  web.on("/net", [] {
    char b[220];
    snprintf(b, sizeof b,
             "{\"ok\":true,\"ap\":\"%s\",\"pass\":\"%s\",\"routing\":%s,\"secure\":%s,\"apIp\":\"192.168.4.1\",\"homeIp\":\"%s\",\"home\":\"%s\"}",
             apName, apPass, routing ? "true" : "false", secure ? "true" : "false", WiFi.localIP().toString().c_str(),
             WiFi.SSID().c_str());
    web.sendHeader("Cache-Control", "no-store");
    web.send(200, "application/json", b);
  });
  web.on("/favicon.ico", [] { web.send(204); });
  web.onNotFound([] { web.send(404, "text/plain", "not here"); });
  web.begin();
  Serial.printf("remote: dashboard at http://%s or http://%s.local\n", WiFi.localIP().toString().c_str(), HOST);
}

void loop() {
  wifisetup::loop();
  web.handleClient();
  closeQuietSecure();
  static uint32_t lastLog = 0;
  const uint32_t now = millis();
  if (now - lastLog >= 60000) {
    lastLog = now;
    int on = 0;
    for (auto &p : R.phones) on += online(p, now);
    Serial.printf("remote: %d phone(s) online, routing %s, %lu bytes free\n", on, routing ? "on" : "off",
                  (unsigned long)ESP.getFreeHeap());
  }
  delay(2);
}
