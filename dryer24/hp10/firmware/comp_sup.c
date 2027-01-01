#include "comp_sup.h"
uint8_t comp_sup_1ms(CompSup* s, const AxisCfg* ax, const CompIn* in) {
  const uint8_t on = s->pwm;
  axis_mon_1ms(&s->mon, ax, in->cmd_hz * 60.0f, in->rpm_est, in->emf_v, on);
  uint8_t b = sd_sense_1ms(&s->sd, in->sd_pin, on);
  const uint8_t p = comp_prot_1ms(&s->prot, in->rms, in->inst_sum, on, in->dc);
  if (p || !(in->v15_comp >= CSUP_V15_MIN) || !(in->v_bus >= CSUP_BUS_MIN)) b |= CG_F_FAULT;   // NaN 도 고장
  if (ipm_hot_1ms(&s->hot, in->t_hs)) b |= CG_F_FAULT;
  if (in->oc) b |= CG_F_OC;
  if (!(in->v_in >= CG_IN_LOW_V)) b |= CG_F_IN_LOW;
  s->pwm = comp_guard_1ms(&s->g, in->cmd_hz, s->mon.turning, b);
  const uint8_t dip = p && s->g.st == CG_LOST && s->g.cause == CS_POWER && !s->snap.seen;
  if (dip) s->g.cause = CS_SUPPLY;   // 전류 보호가 끊은 것은 입력이 잠깐 낮았어도 전원 탓이 아님 (인증 12-27). 회전 잃음·기동 실패는 그대로
  const uint8_t id = s->snap.id;
  comp_snap_1ms(&s->snap, &s->g, in->cmd_hz, in->i_peak, in->v_bus);
  if (s->snap.id != id && p && s->g.cause == CS_SUPPLY) s->snap.why = (uint8_t)(cp_why(&s->prot) | (dip ? CS_LOW_BIT : 0) | (s->snap.why & CS_OC_BIT));   // 전류 보호가 멈춘 것: 까닭 7~10
  s->hold = sd_snap_1ms(&s->sd, &s->snap);
  if (p && s->g.st == CG_OFF) comp_prot_ack(&s->prot);               // 지령 0 을 본 뒤에만 풂. 열은 남음
  return s->pwm;
}
uint8_t comp_sup_flag(const CompSup* s, float cmd) { return comp_guard_flag(&s->g, cmd); }
uint8_t comp_sup_stop_frame(CompSup* s, uint8_t f[LINK_LEN]) {
  if (!s->snap.left || s->hold) return 0;
  s->snap.left--; stop_pack(f, s->snap.id, s->snap.why, s->snap.r_hz, s->snap.r_amp, s->snap.r_vbus); return 1;
}
