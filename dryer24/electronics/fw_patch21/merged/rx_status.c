#include "rx_status.h"
#include <math.h>
void axis_mon_1ms(AxisMon* m, const AxisCfg* c, float cmd, float est, float emf, uint8_t driving) {
  const float s = fabsf(est), r = fabsf(cmd), want = c->ke_v_per_rpm * s;
  // NaN 이면 모든 비교가 거짓 -> 안 도는 쪽
  const uint8_t ok = driving && r > 0.0f && est * cmd > 0.0f && s >= c->turn_frac * r && s <= 1.5f * r && emf >= 0.6f * want && emf <= 1.5f * want;
  if (ok == m->turning) m->cnt = 0;
  else if (++m->cnt >= (ok ? c->on_ms : c->off_ms)) { m->turning = ok; m->cnt = 0; }
  if (!driving) { m->turning = 0; m->cnt = 0; }
  m->rpm = m->turning ? s : 0.0f;
}
uint8_t axis_stall_1ms(AxisStall* s, float cmd, uint8_t turning) {
  if (s->rest) s->rest--;                                            // 지령을 껐다 켜도 쉬는 시간은 채움
  if (!(cmd > 0.0f || cmd < 0.0f)) { s->n = 0; if (++s->idle >= STALL_REST_MS) { s->idle = STALL_REST_MS; s->ms = 0; } return 1; }   // 0 이나 NaN
  s->idle = 0;
  if (s->n >= 3u || s->rest) return 1;
  if (turning) { s->ms = 0; s->n = 0; return 0; }
  if (++s->ms < STALL_MS) return 0;
  s->ms = 0; s->n++; s->rest = STALL_REST_MS; return 1; }
static float lim(float v, float hi) { return v > 0.0f ? (v < hi ? v : hi) : 0.0f; }   // NaN -> 0 (전원 없음 쪽)
void rx_status_make_sd(uint8_t f[LINK_LEN], uint8_t* seq, const AxisMon* d, const AxisMon* b, float v_in, float vf, float vc, float hs, uint8_t comp_stop, uint8_t sd_low) {
  RxStat s; s.seq = ++*seq; s.flags = (uint8_t)((d->turning ? RXF_DRUM_TURN : 0) | (comp_stop ? RXF_COMP_STOP : 0) | (comp_stop == 2 ? RXF_COMP_PWR : 0) | (sd_low ? RXF_SD_LOW : 0)); s.v_in = lim(v_in, 400.0f); s.v15_fan = lim(vf, 30.0f); s.v15_comp = lim(vc, 30.0f);
  s.t_hs = (hs > -60.0f && hs < 200.0f) ? hs : NAN; s.fan_rpm = lim(b->rpm, 6000.0f); link_pack(f, &s);
}
void rx_status_make(uint8_t f[LINK_LEN], uint8_t* seq, const AxisMon* d, const AxisMon* b, float v_in, float vf, float vc, float hs, uint8_t comp_stop) { rx_status_make_sd(f, seq, d, b, v_in, vf, vc, hs, comp_stop, 0); }
