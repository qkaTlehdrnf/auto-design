#include "comp_prot.h"
#include <string.h>
static uint8_t up(uint16_t* n, uint8_t c, uint16_t lim) { if (!c) { *n = 0; return 0; } if (*n < lim) ++*n; return *n >= lim; }
uint8_t comp_prot_1ms(CompProt* p, const float r[3], float sum, uint8_t on, uint8_t dc) {
  float hi = r[0], lo = r[0]; uint8_t ok = 1;
  for (int i = 0; i < 3; i++) { if (!(r[i] >= 0.0f && r[i] < 50.0f)) ok = 0; if (r[i] > hi) hi = r[i]; if (r[i] < lo) lo = r[i]; }
  if (!(sum > -CP_OFFSET_A && sum < CP_OFFSET_A)) ok = 0;                       // NaN 도 고장
  if (!on && hi > CP_OFFSET_A) ok = 0;                                          // 끈 동안 전류가 읽힘
  const float x = ok ? hi / CP_CONT_A : 1.5f;                                   // 모르면 뜨거워지는 쪽
  p->heat += ((on || hi > CP_OFFSET_A ? x * x : 0.0f) - p->heat) * (0.001f / CP_TAU_S);
  if (!(p->heat >= 0.0f)) p->heat = 1.0f;
  const uint8_t s = up(&p->sens, !ok, 100), f = up(&p->fast, on && hi > CP_FAST_A, 2000), ph = up(&p->phase, on && !dc && hi > 0.4f && lo < 0.3f * hi, 1000), op = up(&p->open, on && hi < CP_MIN_A, 2000);
  if (!p->trip) p->trip = s ? CP_SENSOR : (f || p->heat >= 1.0f) ? CP_OVERLOAD : ph ? CP_PHASE : op ? CP_OPEN : CP_OK;
  return p->trip;
}
void comp_prot_ack(CompProt* p) { if (p->heat < 0.9f) { p->trip = CP_OK; p->fast = p->phase = p->open = p->sens = 0; } }
uint8_t cp_why(const CompProt* p) { return p->trip ? (uint8_t)(6u + p->trip) : 0; }
uint8_t cp_imbalance(const float r[3]) { float hi = r[0], lo = r[0]; for (int i = 1; i < 3; i++) { if (r[i] > hi) hi = r[i]; if (r[i] < lo) lo = r[i]; } return hi > 0.05f ? (uint8_t)(100.0f * (hi - lo) / hi) : 0; }
static uint16_t crc16(const uint8_t* p, unsigned n) { uint16_t c = 0xFFFFu; while (n--) { c ^= (uint16_t)((uint16_t)*p++ << 8); for (int i = 0; i < 8; i++) c = (uint16_t)((c & 0x8000u) ? ((unsigned)c << 1) ^ 0x1021u : (unsigned)c << 1); } return c; }
static uint8_t pct(float v) { return v > 0.0f ? (v < 2.0f ? (uint8_t)(v * 100.0f) : 200) : 0; }
void cur_pack(uint8_t f[CUR_LEN], const CurStat* s) {
  memset(f, 0, CUR_LEN); f[0] = 0xA8; f[1] = s->seq;
  for (int i = 0; i < 3; i++) { const float v = s->a[i] >= 0.0f ? s->a[i] * 100.0f + 0.5f : 65535.0f; const uint16_t u = v < 65535.0f ? (uint16_t)v : 65535u; f[2 + 2 * i] = (uint8_t)u; f[3 + 2 * i] = (uint8_t)(u >> 8); f[8 + i] = s->imb[i]; }   // NaN 은 가장 큰 값
  f[11] = s->heat; const uint16_t c = crc16(f, 14); f[14] = (uint8_t)c; f[15] = (uint8_t)(c >> 8);
}
int cur_unpack(const uint8_t f[CUR_LEN], CurStat* s) {
  if (f[0] != 0xA8 || (uint16_t)(f[14] | f[15] << 8) != crc16(f, 14)) return 0;
  s->seq = f[1]; for (int i = 0; i < 3; i++) { s->a[i] = (float)(uint16_t)(f[2 + 2 * i] | f[3 + 2 * i] << 8) * 0.01f; s->imb[i] = f[8 + i]; } s->heat = f[11]; return 1;
}
uint8_t cp_heat_pct(const CompProt* p) { return pct(p->heat); }
uint8_t ipm_hot_1ms(IpmHot* h, float c) {
  if (c >= IPM_HOT_C) { if (h->n < IPM_HOT_MS) h->n++; if (h->n >= IPM_HOT_MS) h->hot = 1; } else { h->n = 0; if (c < IPM_COOL_C) h->hot = 0; }   // NaN: 켜진 것은 그대로
  return h->hot; }
