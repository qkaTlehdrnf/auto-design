#include "pump_test.h"
static uint8_t s_req, s_mode, s_res, s_low; static uint32_t s_t0, s_t_low, s_ms;
void put_reset(void) { s_req = s_mode = s_low = 0; s_res = PUT_NONE; s_ms = 0; }
uint8_t put_cmd(char c, uint8_t permit) {
  if (c == 'X') { s_req = 'X'; return 1; }
  if (!permit || s_req || !((c == 'S' && !s_mode) || (c == 'E' && s_mode == 'S'))) return 0;
  s_req = (uint8_t)c; if (c == 'S') { s_res = PUT_RUN; s_ms = 0; } return 1;
}
static uint8_t end(uint8_t res, uint32_t ms) { s_mode = 0; s_res = res; s_ms = ms; return 0; }
uint8_t put_step(uint32_t t, uint8_t ok, uint8_t sump, uint8_t tank) {
  const uint8_t rq = s_req; s_req = 0;
  if (rq == 'X') { if (s_mode || s_res == PUT_RUN) return end(PUT_STOP, s_mode ? t - s_t0 : 0); return 0; }
  if (rq == 'S' && sump != 1) return end(PUT_NOWATER, 0);   // 센서 없음 (255) 도 여기서 걸림
  if (rq && (rq == 'S' || s_mode)) { s_mode = rq; s_t0 = t; s_low = 0; }
  if (!s_mode) return 0;
  const uint32_t e = t - s_t0;
  if (!ok || tank) return end(PUT_STOP, e);
  if (s_mode == 'S') return e >= PUT_POUR_MS ? end(PUT_SLOW, e) : 1;
  if (sump != 0) s_low = 0; else if (!s_low) { s_low = 1; s_t_low = t; }
  if (s_low && t - s_t_low >= PUT_LOW_MS) return end(PUT_OK, e);
  return e >= PUT_MAX_MS ? end(PUT_SLOW, e) : 1;
}
uint8_t put_result(uint32_t* ms) { if (ms) *ms = s_ms; return s_res; }
