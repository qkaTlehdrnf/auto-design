#include "door_power.h"
#include <string.h>
void door_power_init(DoorPower* p) { memset(p, 0, sizeof *p); }
uint8_t dp_can_sleep(uint8_t idle, uint8_t fire, uint8_t cool, uint8_t pre, uint8_t sched, float td, float tf) { return idle && !fire && !cool && !pre && !sched && td < DP_COLD_C && tf < DP_COLD_C; }   // NaN 은 거짓
DoorPowerOut door_power_step(DoorPower* p, uint32_t t, uint8_t a, uint8_t btn, uint8_t start, uint8_t sleep_ok, uint8_t lows) {
  a = a != 0; btn = btn || start;
  if (!p->inited || a != p->a_prev || btn != p->btn_prev || btn || !sleep_ok) {
    if (p->inited && a && !p->a_prev && !btn && sleep_ok) { if (p->on) { p->on = 0; p->t_off = t; } p->test = 1; }   // 닫힘: 잠깐 끄고 봄
    p->t_act = t; p->inited = 1;
    if (!p->on && !p->test) { p->on = 1; p->t_on = t; p->start_free = 0; }
  }
  if (!p->on && t - p->t_off >= DP_TEST_MS / 2u) {   // 꺼진 동안: 3번 이어서 같은 선이 낮아야 붙은 것으로
    if (lows & ~p->low) { if (++p->cnt >= 3u) { p->low |= lows; p->cnt = 0; } } else { p->cnt = 0; if (t - p->t_off >= DP_TEST_MS) p->low = lows; }
  }
  if (p->test && t - p->t_off >= DP_TEST_MS) { p->test = 0; p->on = 1; p->t_on = t; p->start_free = 0; }
  p->a_prev = a; p->btn_prev = btn;
  if (p->on && t - p->t_act >= DP_KEEP_MS) { p->on = 0; p->t_off = t; p->cnt = 0; }
  if (!start) p->start_free = 1;
  DoorPowerOut o = { p->on, p->on && t - p->t_on >= DP_SETTLE_MS, 0, p->low };
  if (!p->on) p->start_free = 0;
  o.start = o.run && p->start_free && start;
  return o;
}
