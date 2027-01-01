#include "drum_drive.h"
#include <math.h>
uint8_t drum_drive_1ms(DrumDrive* d, float cmd, float est, float emf, float v_in, uint8_t ok) {
  static const AxisCfg ax = DM_AXIS;
  const float m = drum_motor_cmd(cmd); const int8_t want = m > 0.0f ? 1 : m < 0.0f ? -1 : 0;
  axis_mon_1ms(&d->mon, &ax, m, est, emf, d->pwm);
  if (!want) { if (d->rest < DD_REST_MS) d->rest++; else { d->flow = 0; d->cut = 0; } } else d->rest = 0;
  if (d->pwm) { if (d->mon.turning) d->flow = 0; else if (++d->flow >= DD_STALL_MS) d->cut = 1; }
  if (d->pwm && (!ok || d->cut || want != d->dir)) d->pwm = 0;
  if (!d->pwm) {
    d->ref = 0.0f; d->i_max = 0.0f; d->on = 0;
    const uint8_t slow = fabsf(est) < DD_STOP_RPM;   // 아직 도는 모터에는 전류를 안 줌. NaN 이면 안 켬
    if (want && ok && !d->cut && slow) { d->pwm = 1; d->dir = want; } else return 0;
  }
  const float top = fabsf(m), r = fabsf(d->ref) + DD_RAMP_RPM_S * 0.001f;
  if ((float)d->dir * est >= fabsf(d->ref) - DD_LAG_RPM) d->ref = (float)d->dir * (r < top ? r : top);   // 축이 못 따라오면 지령이 기다림: 떨어진 만큼 한꺼번에 따라잡느라 튀지 않게
  d->i_max = drum_ilim_soft(drum_ilim((float)d->dir, est, v_in), d->on); if (d->on < DI_FULL_MS) d->on++;
  return 1;
}
float drum_drive_iq(const DrumDrive* d, float iq) {
  if (!d->pwm || !isfinite(iq)) return 0.0f;
  return iq > d->i_max ? d->i_max : iq < -d->i_max ? -d->i_max : iq;
}
float drum_drive_pi(const DrumDrive* d, float p, float* integ) {
  if (!d->pwm || !isfinite(p) || !isfinite(*integ)) { *integ = 0.0f; return 0.0f; }
  *integ = drum_drive_iq(d, *integ);
  return drum_drive_iq(d, p + *integ);
}
