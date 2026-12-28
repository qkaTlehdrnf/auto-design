#include "drum_hall.h"
void drum_hall_init(DrumHall *d) { DrumHall z = {0}; *d = z; }
uint8_t drum_hall_step(DrumHall *d, uint32_t t, uint8_t run_dir, float rpm_cmd, uint8_t new_edge, uint32_t edge_ms, uint8_t motor_ok) {
  if (d->fault) return d->fault;
  if (!run_dir) { d->on = 0; return 0; }
  if (!d->on || d->dir != run_dir) { d->on = 1; d->dir = run_dir; d->t_on = t; d->t_last = t; d->t_win = t; d->edges = 0; d->seen = 0; d->raw = 0; return 0; }   // 새로 돌기 시작: 3 s 를 여기서부터
  // 앞 방향에서 남은 신호 (시작 전 시각) 는 버림
  if (new_edge && (int32_t)(edge_ms - d->t_on) >= 0 && (int32_t)(t - edge_ms) >= 0) {
#if DH_GAP_CHECK
    // 간격은 버린 신호까지 포함해 바로 앞 신호에서 잼 -> 빠른 잡음이 이어지면 하나도 통과 못 함
    const float gap = (float)(edge_ms - d->t_raw), want = rpm_cmd > 1.0f ? 60000.0f / (rpm_cmd * (float)DH_MAGNETS) : 0.0f;
    const uint8_t ok = d->raw && gap >= (float)DH_MIN_GAP_MS && ((gap >= 0.65f * want && gap <= 1.35f * want) || (gap >= 1.4f * want && gap <= 2.6f * want));
#else
    const uint8_t ok = !d->seen || edge_ms - d->t_last >= DH_MIN_GAP_MS;
#endif
    if (ok) { d->t_last = edge_ms; d->seen = 1; d->edges++; }
    d->t_raw = edge_ms; d->raw = 1;
  }
  if (t - d->t_on < DH_SETTLE_MS) { d->t_win = t; d->edges = 0; return 0; }
  uint32_t lim = DH_NO_TURN_MS, gap3 = rpm_cmd > 1.0f ? (uint32_t)(210000.0f / (rpm_cmd * (float)DH_MAGNETS)) : 0u;
  if (gap3 > lim) lim = gap3;
  uint32_t from = d->seen && (int32_t)(d->t_last - (d->t_on + DH_SETTLE_MS)) > 0 ? d->t_last : d->t_on + DH_SETTLE_MS;
  uint8_t bad = (t - from) > lim;
#if DH_SLIP_CHECK
  uint32_t win = DH_SLIP_WIN_MS, w24 = rpm_cmd > 1.0f ? (uint32_t)(1440000.0f / (rpm_cmd * (float)DH_MAGNETS)) : 0u;   // 기대 신호 24개 이상 모일 때까지 (느린 코스)
  if (w24 > win) win = w24;
  if (t - d->t_win >= win) {
    float r = (float)d->edges / (rpm_cmd / 60.0f * (float)DH_MAGNETS * (float)(t - d->t_win) * 0.001f);
    if (r < 0.4f) bad = 1;
    d->half = r < 0.65f;   // 기록만 (법률 12-26 허용): 자석 하나로도 같은 시간 안에 멈추고, 둘 다 잃으면 멈춤
    d->t_win = t; d->edges = 0;
  }
#endif
  if (bad) d->fault = (motor_ok == 0) ? 23 : 22;     // 통신이 없으면 (255) 22 로 두고 E46 이 따로 뜸
  return d->fault;
}
uint8_t drum_hall_pin_1ms(DhPin *p, uint8_t active) {
  if ((active != 0) == p->lvl) { p->n = 0; return 0; }
  if (++p->n < DH_PULSE_MS) return 0;
  p->n = 0; p->lvl = active != 0; return p->lvl;
}
