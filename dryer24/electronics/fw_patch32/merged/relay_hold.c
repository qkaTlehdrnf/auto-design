#include "relay_hold.h"
#include <math.h>
uint8_t rh_step(RelayHold* r, uint32_t t, uint8_t want, uint8_t ac_ok, float v24, float vbus, float vpk) {
  if (ac_ok) r->no_ac = 0; else if (!r->no_ac) { r->no_ac = 1; r->t_ac = t; }
  if (!want || isnan(v24) || v24 < RH_V_OFF || (r->no_ac && t - r->t_ac >= RH_AC_MS)) { r->on = 0; r->rdy = 0; return 0; }
  if (!r->on) {
    const uint8_t full = ac_ok && v24 >= RH_V_FULL && !isnan(vbus) && !isnan(vpk) && vpk > 50.0f && vbus >= vpk * RH_VBUS_K;
    if (!full) { r->rdy = 0; return 0; }
    if (!r->rdy) { r->rdy = 1; r->t_rdy = t; }
    if (t - r->t_rdy < RH_READY_MS) return 0;
    r->on = 1; r->t_on = t;
  }
  if (v24 < RH_V_FULL) { r->t_on = t; return 100; }   // 낮아졌다 돌아오면 다시 붙이는 시간만큼 전전압
  return t - r->t_on < RH_PULL_MS ? 100 : RH_HOLD_PCT;
}
