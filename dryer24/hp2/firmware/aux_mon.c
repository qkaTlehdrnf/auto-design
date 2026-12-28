#include "aux_mon.h"
void aux_mon_init(AuxMon* m) { AuxMon z = {0}; *m = z; }
uint8_t aux_mon_step(AuxMon* m, uint32_t t, uint8_t cmd, uint16_t np) {
  if (!cmd) { uint8_t f = m->fault; aux_mon_init(m); m->fault = f; return f; }   // 끈 동안은 새로 판정하지 않고 지난 결과를 유지
  if (!m->was) { m->was = 1; m->on_ms = m->win_ms = m->low_ms = t; m->pulses = 0; m->rpm = 0; }
  m->pulses = (uint16_t)(m->pulses + np);
  uint32_t w = t - m->win_ms;
  if (w >= 1000u) { m->rpm = m->pulses * 60000.0f / ((float)AUX_PPR * w); m->pulses = 0; m->win_ms = t; }
  if (t - m->on_ms < AUX_START_MS) { m->low_ms = t; return m->fault; }
  if (m->rpm >= AUX_MIN_RPM) { m->low_ms = t; m->fault = 0; }
  else if (t - m->low_ms >= AUX_LOST_MS) m->fault = 1;
  return m->fault;
}
