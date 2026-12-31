#pragma once
// Just enough DNS to read the one name a device is asking about. This is the same query parser the
// ad-blocker chapter uses, kept to itself here: it reads a standard query with exactly one question
// and hands back the lowercased name, refusing responses, odd opcodes and compressed or malformed
// names rather than forwarding them blind.

#include <stdint.h>
#include <string.h>
#include <ctype.h>

static const int DNS_MAX = 1500, NAME_MAX_LEN = 255;

struct Question {
  uint16_t id;
  char name[NAME_MAX_LEN + 2];
  uint16_t type, klass;
  int end;                       // where the question ends in the packet
};

inline uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
inline void wr16(uint8_t *p, uint16_t v) { p[0] = v >> 8; p[1] = (uint8_t)v; }

inline bool parseQuery(const uint8_t *b, int n, Question &q) {
  if (n < 17) return false;
  const uint16_t flags = rd16(b + 2);
  if (flags & 0x8000) return false;                     // a response, not a question
  if ((flags >> 11) & 0xF) return false;                // only standard queries
  if (rd16(b + 4) != 1) return false;                   // exactly one question
  int at = 12, len = 0;
  for (;;) {
    if (at >= n) return false;
    const uint8_t l = b[at++];
    if (l == 0) break;
    if (l & 0xC0) return false;                         // no compression in a question
    if (at + l > n || len + l + 1 > NAME_MAX_LEN) return false;
    if (len) q.name[len++] = '.';
    for (int i = 0; i < l; i++) {
      const unsigned char c = b[at + i];
      if (c <= ' ' || c == '.' || c == 0x7f) return false;
      q.name[len++] = (char)tolower(c);
    }
    at += l;
  }
  if (!len || at + 4 > n) return false;
  q.name[len] = 0;
  q.id = rd16(b);
  q.type = rd16(b + at);
  q.klass = rd16(b + at + 2);
  q.end = at + 4;
  return true;
}

// "Server failure", so a device whose question we couldn't get answered simply retries.
inline int failAnswer(const uint8_t *query, const Question &q, uint8_t *out) {
  memcpy(out, query, q.end);
  wr16(out + 2, 0x8182);
  wr16(out + 4, 1); wr16(out + 6, 0); wr16(out + 8, 0); wr16(out + 10, 0);
  return q.end;
}
