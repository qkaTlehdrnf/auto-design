#include "cal_store.h"
#include <string.h>
#include <math.h>
static uint16_t crc(const uint8_t* p, unsigned n) { uint16_t c = 0xFFFFu; while (n--) { c ^= (uint16_t)((uint16_t)*p++ << 8); for (int i = 0; i < 8; i++) c = (uint16_t)((c & 0x8000u) ? ((unsigned)c << 1) ^ 0x1021u : (unsigned)c << 1); } return c; }
static uint8_t in(float v, float lo, float hi) { return v >= lo && v <= hi; }
static uint8_t good(const CalRec* r) {
  if (r->unit == 0u || r->unit == 0xFFFFFFFFu) return 0;
  if (r->kind == CAL_PENDING) return r->flow_gain == 0.0f && r->ke_gain == 0.0f && r->ref_cool == 0.0f && r->ref_still == 0.0f;
  if (r->kind == CAL_FACTORY ? !(in(r->flow_gain, CAL_FLOW_LO, CAL_FLOW_HI) && r->ke_gain == 0.0f) : !((r->kind == CAL_FIELD || r->kind == CAL_FIELD_BLOWER) && in(r->ke_gain, .85f, 1.15f) && r->flow_gain == 0.0f)) return 0;
  return in(r->ref_cool, 500.f, 4000.f) && in(r->ref_still, 500.f, 4000.f) && in(r->rho_cool, .5f, 1.3f) && in(r->rho_still, .5f, 1.3f);
}
static void p16(uint8_t* p, uint32_t v) { p[0] = (uint8_t)(v & 0xFFu); p[1] = (uint8_t)((v >> 8) & 0xFFu); }
static uint32_t g16(const uint8_t* p) { return (uint32_t)p[0] | (uint32_t)p[1] << 8; }
static uint32_t q(float v, float s) { return v > 0.0f && v * s < 65535.0f ? (uint32_t)(v * s + .5f) : 0u; }
void cal_pack(uint8_t f[CAL_LEN], const CalRec* r) {
  memset(f, 0, CAL_LEN); f[0] = 0xC5; f[1] = 1; f[2] = r->kind; p16(f + 4, r->seq); p16(f + 6, r->unit & 0xFFFFu); p16(f + 8, r->unit >> 16);
  p16(f + 10, q(r->flow_gain, 1e4f)); p16(f + 12, q(r->ke_gain, 1e4f)); p16(f + 14, q(r->ref_cool, 10.f)); p16(f + 16, q(r->ref_still, 10.f)); p16(f + 18, q(r->rho_cool, 1e4f)); p16(f + 20, q(r->rho_still, 1e4f)); p16(f + 30, crc(f, 30));
}
uint8_t cal_unpack(const uint8_t f[CAL_LEN], CalRec* r) {
  memset(r, 0, sizeof *r);
  if (f[0] != 0xC5 || f[1] != 1 || g16(f + 30) != crc(f, 30)) return 0;
  CalRec x; x.kind = f[2]; x.seq = (uint16_t)g16(f + 4); x.unit = g16(f + 6) | g16(f + 8) << 16; x.flow_gain = (float)g16(f + 10) * 1e-4f; x.ke_gain = (float)g16(f + 12) * 1e-4f;
  x.ref_cool = (float)g16(f + 14) * .1f; x.ref_still = (float)g16(f + 16) * .1f; x.rho_cool = (float)g16(f + 18) * 1e-4f; x.rho_still = (float)g16(f + 20) * 1e-4f;
  if (!good(&x)) return 0;
  *r = x; return 1;
}
uint8_t cal_sync(const uint8_t* mf, const uint8_t* pf, CalRec* use) {
  CalRec m, p; const uint8_t mo = cal_unpack(mf, &m), po = pf ? cal_unpack(pf, &p) : 0;
  *use = m;                                                         // 둘 다 없으면 값 없음 (kind 0). 기본값을 써 넣지 않음
  if (!mo && !po) return CAL_NONE;
  if (!pf) return CAL_OK;
  if (mo && !po) return CAL_COPY_TO_PANEL;
  if (!mo) { *use = p; return CAL_COPY_TO_MAIN; }
  if (!memcmp(mf, pf, CAL_LEN)) return CAL_OK;
  if (m.unit != p.unit) { cal_unpack((const uint8_t[CAL_LEN]){0}, use); return CAL_CONFLICT; }   // 다른 제품에서 쓰던 기판: 어느 쪽이 이 제품 것인지 알 수 없음. 덮어쓰지 않음
  return CAL_COPY_TO_PANEL;                                         // 같은 제품: 늘 주 기판 값. 쓰는 순서가 주 기판 먼저라 조작 기판이 더 새것일 수 없음 (Wi-Fi 쪽에서 새 번호로 바꿔치기하는 것도 막음)
}
uint8_t cal_field(CalRec* r, uint32_t unit, uint16_t seq, float ke, uint8_t runs, float rc, float dc, float rs, float ds, uint8_t blower) {
  if (!runs) return 0;                                              // 토크 상수를 한 번도 안 쟀으면 송풍기를 돌렸다 끄는 것부터
  CalRec x = { blower ? CAL_FIELD_BLOWER : CAL_FIELD, (uint16_t)(seq + 1u), unit, 0.0f, ke, rc, rs, dc, ds }; if (!good(&x)) return 0;
  *r = x; return 1;
}
float cal_flow_gain(const CalRec* r) { return r->kind == CAL_FACTORY ? r->flow_gain : 1.0f; }
float cal_ke_gain(const CalRec* r) { return r->kind == CAL_FIELD || r->kind == CAL_FIELD_BLOWER ? r->ke_gain : 1.0f; }
float cal_run_ke(const CalRec* r, float ke, uint8_t runs) {
  if (r->kind != 0u && r->kind != CAL_PENDING) return cal_ke_gain(r);
  return runs && in(ke, .85f, 1.15f) ? ke : 1.0f;
}
uint8_t cal_choose(uint8_t which, const uint8_t* mf, const uint8_t* pf, uint8_t out[CAL_LEN]) {
  const uint8_t* s = which == 1 ? mf : which == 2 ? pf : 0; CalRec r; if (!s || !cal_unpack(s, &r)) return 0;
  memcpy(out, s, CAL_LEN); return 1;
}
uint8_t cal_blower_changed(CalRec* r, uint32_t unit, uint16_t seq) { CalRec x; memset(&x, 0, sizeof x); x.kind = CAL_PENDING; x.unit = unit; x.seq = (uint16_t)(seq + 1u); if (!good(&x)) return 0; *r = x; return 1; }
uint8_t cal_ke_jump(const CalRec* r, float ref, float ke, uint8_t runs) { return CAL_KE_JUMP_CHECK && runs && r->kind == CAL_FACTORY && ref > 0.0f && !in(ke / ref, .9f, 1.1f); }
float cal_flow_guess(const CalRec* r, float ke, float q) { return q * powf(ke, 1.3f) / r->flow_gain; }   // 토크 5 % 가 풍량 5~8 % 인 어림의 가운데
uint8_t cal_flow_suspect(const CalRec* r, uint8_t restored, float ke, uint8_t runs, float q) {
  if (!restored || r->kind != CAL_FACTORY || runs < 3u || !in(ke, .85f, 1.15f)) return 0;
  return !in(cal_flow_guess(r, ke, q), 268.f, 302.f);
}
