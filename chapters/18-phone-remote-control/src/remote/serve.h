#pragma once
// The two web servers. The phone must have a secure page (https) or the browser won't give out the
// camera (torch), location or notifications — only https and localhost count as "secure". So the
// board serves its own certificate on 443. Plain http on 80 stays for the laptop dashboard (it
// needs no permissions) and to point a phone at the https page.
//
// esp_https_server.h first: it defines HTTP_ANY too, and Arduino's WebServer needs its own.
#include <esp_https_server.h>
#undef HTTP_ANY
#include <WiFi.h>
#include <WebServer.h>
#include <esp_random.h>
#include <esp_log.h>
#include <string>
#include <vector>
#include <atomic>
#include "cert.h"
#include "remote.h"
#include "remote_page.h"

static SemaphoreHandle_t rlock;          // route() runs on two server tasks and loop() reads R
static char reply[12288];
static httpd_handle_t secure = nullptr;
static const int SECURE_SOCKETS = 2;     // each https connection holds ~70 KB; two fit (chapter 13)
static const uint32_t SECURE_IDLE_MS = 4000;

static std::string urlDecode(const char *s, size_t n) {
  std::string o;
  o.reserve(n);
  for (size_t i = 0; i < n; i++) {
    if (s[i] == '+') o += ' ';
    else if (s[i] == '%' && i + 2 < n) { const char h[3] = {s[i + 1], s[i + 2], 0}; o += (char)strtol(h, nullptr, 16); i += 2; }
    else o += s[i];
  }
  return o;
}

struct Args {
  std::vector<std::pair<std::string, std::string>> kv;
  void parse(const char *q, size_t n) {
    size_t a = 0;
    while (a < n) {
      size_t e = a;
      while (e < n && q[e] != '&') e++;
      size_t eq = a;
      while (eq < e && q[eq] != '=') eq++;
      if (eq < e) kv.emplace_back(urlDecode(q + a, eq - a), urlDecode(q + eq + 1, e - eq - 1));
      a = e + 1;
    }
  }
  const char *get(const char *k) const {
    for (auto &p : kv) if (p.first == k) return p.second.c_str();
    return "";
  }
};

// Runs one request through remote.h into the shared buffer, and returns its length.
static size_t answer(const char *path, const Args &a) {
  xSemaphoreTake(rlock, portMAX_DELAY);
  Out o = {reply, sizeof reply, 0};
  reply[0] = 0;
  route(path, [&](const char *k) { return a.get(k); }, millis(), o);
  xSemaphoreGive(rlock);
  return o.n;
}

// ── https, port 443 (ESP-IDF's server, its own task) ────────────────────────
static std::atomic<uint32_t> secureLastUse[64];
static void noteSecureUse(int fd) { secureLastUse[fd & 63] = millis() | 1; }
static esp_err_t onSecureOpen(httpd_handle_t, int fd) { noteSecureUse(fd); return ESP_OK; }
static void closeQuietSecure() {
  if (!secure) return;
  size_t n = 8;
  int fds[8];
  if (httpd_get_client_list(secure, &n, fds) != ESP_OK) return;
  const uint32_t now = millis();
  for (size_t i = 0; i < n; i++) {
    const uint32_t t = secureLastUse[fds[i] & 63];
    if (t && now - t > SECURE_IDLE_MS) { secureLastUse[fds[i] & 63] = 0; httpd_sess_trigger_close(secure, fds[i]); }
  }
}

static esp_err_t sAny(httpd_req_t *r) {
  noteSecureUse(httpd_req_to_sockfd(r));
  const char *q = strchr(r->uri, '?');
  const std::string path(r->uri, q ? q - r->uri : strlen(r->uri));
  if (path == "/favicon.ico") { httpd_resp_set_status(r, "204 No Content"); return httpd_resp_send(r, nullptr, 0); }
  if (path == "/") {
    httpd_resp_set_type(r, "text/html; charset=utf-8");
    httpd_resp_set_hdr(r, "Cache-Control", "no-store");
    return httpd_resp_send(r, REMOTE_PAGE, HTTPD_RESP_USE_STRLEN);
  }
  Args a;
  if (q) a.parse(q + 1, strlen(q + 1));
  const size_t n = r->content_len;
  if (n > 8192) return httpd_resp_send_err(r, HTTPD_400_BAD_REQUEST, "too long");
  if (n) {
    std::string body(n, '\0');
    size_t got = 0;
    while (got < n) {
      const int k = httpd_req_recv(r, &body[got], n - got);
      if (k == HTTPD_SOCK_ERR_TIMEOUT) continue;
      if (k <= 0) return ESP_FAIL;
      got += k;
    }
    a.parse(body.data(), n);
  }
  const size_t len = answer(path.c_str(), a);
  httpd_resp_set_type(r, "application/json");
  httpd_resp_set_hdr(r, "Cache-Control", "no-store");
  return httpd_resp_send(r, reply, len);
}

static void startSecure(const char *host) {
  if (!cert::ready(host, WiFi.localIP())) return;
  esp_log_level_set("esp-tls-mbedtls", ESP_LOG_NONE);   // a phone on the warning page ends handshakes early
  esp_log_level_set("esp_https_server", ESP_LOG_NONE);
  httpd_ssl_config_t conf = HTTPD_SSL_CONFIG_DEFAULT();
  conf.servercert = (const uint8_t *)cert::pem.c_str();
  conf.servercert_len = cert::pem.length() + 1;
  conf.prvtkey_pem = (const uint8_t *)cert::key.c_str();
  conf.prvtkey_len = cert::key.length() + 1;
  conf.httpd.max_open_sockets = SECURE_SOCKETS;
  conf.httpd.lru_purge_enable = true;
  conf.httpd.uri_match_fn = httpd_uri_match_wildcard;
  conf.httpd.stack_size = 8192;
  conf.httpd.open_fn = onSecureOpen;
  conf.tls_handshake_timeout_ms = 5000;
  if (httpd_ssl_start(&secure, &conf) != ESP_OK) { Serial.println("remote: https did not start"); return; }
  static const httpd_uri_t get = {"/*", HTTP_GET, sAny, nullptr};
  static const httpd_uri_t post = {"/*", HTTP_POST, sAny, nullptr};
  httpd_register_uri_handler(secure, &get);
  httpd_register_uri_handler(secure, &post);
  MDNS.addService("https", "tcp", 443);
  Serial.printf("remote: secure page at https://%s or https://%s.local\n", WiFi.localIP().toString().c_str(), host);
}
