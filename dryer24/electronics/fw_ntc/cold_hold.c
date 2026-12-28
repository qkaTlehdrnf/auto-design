#include "cold_hold.h"
#include <math.h>
#define COLD_C 5.0f
#ifndef WARM_NEED_S
#define WARM_NEED_S 7200u   // QA 12-26 갱신: 예열이 안 되는 기계의 "4시간" 에 쓸 때는 14400
#endif
static uint32_t s_last, s_rem;
void cold_hold_init(ColdHold* c, uint8_t saved_flag, uint32_t now_ms) { c->cold_flag = saved_flag != 0; c->warm_s = 0; s_last = now_ms; s_rem = 0; }
uint8_t cold_hold(ColdHold* c, float t_room, float t_evap, uint32_t now_ms, uint8_t* save) {
  const uint32_t el = now_ms - s_last + s_rem; s_last = now_ms; s_rem = el % 1000u;
  *save = 0;
  if (t_room < COLD_C || t_evap < COLD_C) {   // NAN 은 비교가 거짓이라 추위로 보지 않음
    c->warm_s = 0;
    if (!c->cold_flag) { c->cold_flag = 1; *save = 1; }
    return 1;
  }
  if (!c->cold_flag) return 0;
  if (isnan(t_room) || isnan(t_evap)) return 1;
  c->warm_s += el / 1000u;
  if (c->warm_s >= WARM_NEED_S) { c->cold_flag = 0; c->warm_s = 0; *save = 1; return 0; }
  return 1;
}
