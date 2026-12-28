#include "comp_guard.h"
uint8_t comp_guard_1ms(CompGuard* g, float cmd, uint8_t turning, uint8_t bits) {
  const uint8_t fault = (bits & (CG_F_FAULT | CG_F_OC)) != 0, was = g->st;
  if (bits & CG_F_IN_LOW) g->low = CG_PWR_MS; else if (g->low) g->low--;
  const uint8_t on = cmd > 0.0f;                                  // NaN 은 0 과 같음
  if (!on) { if (g->st == CG_LOST) { if (++g->off >= CG_CMD_OK_MS) { g->st = CG_OFF; g->cause = CS_NONE; } } else g->st = CG_OFF; g->t = 0; return 0; }
  g->off = 0;
  switch (g->st) {
    case CG_OFF: g->st = fault ? CG_LOST : CG_START; g->t = 0; break;
    case CG_START: if (fault || ++g->t >= CG_START_MS) g->st = CG_LOST; else if (turning) g->st = CG_RUN; break;
    case CG_RUN: if (fault || !turning) g->st = CG_LOST; break;
    default: break;
  }
  if (g->st == CG_LOST && g->cause == CS_NONE) { g->oc = (bits & CG_F_OC) != 0; g->cause = g->low ? CS_POWER : was == CG_LOST ? CS_RESTART : g->oc ? CS_OC : fault ? CS_SUPPLY : was == CG_START ? CS_START : CS_STALL; }
  return g->st == CG_START || g->st == CG_RUN;
}
uint8_t comp_guard_flag(const CompGuard* g, float cmd) { return g->st == CG_LOST && cmd > 0.0f ? (g->cause == CS_POWER ? 2 : 1) : 0; }
void comp_snap_1ms(CompSnap* s, const CompGuard* g, float hz, float i, float v) {
  if (g->st == CG_START || g->st == CG_RUN || (g->cause && !s->seen && s->had)) {
    if (!s->had) { s->had = 1; s->n = 0; s->hz[0] = s->hz[1] = hz; s->amp[0] = s->amp[1] = 0; s->vbus[0] = s->vbus[1] = v; }
    if (++s->n >= 100u) { s->n = 0; s->hz[1] = s->hz[0]; s->amp[1] = s->amp[0]; s->vbus[1] = s->vbus[0]; s->hz[0] = hz; s->amp[0] = 0; s->vbus[0] = v; }
    if (i > s->amp[0]) s->amp[0] = i;
    if (v < s->vbus[0]) s->vbus[0] = v;
  }
  if (g->cause && !s->seen) {
    s->seen = 1; s->left = 10; s->id++; s->why = (uint8_t)(g->cause | (g->oc ? CS_OC_BIT : 0));
    if (s->had) { s->r_hz = s->hz[1]; s->r_amp = s->amp[0] > s->amp[1] ? s->amp[0] : s->amp[1]; s->r_vbus = s->vbus[0] < s->vbus[1] ? s->vbus[0] : s->vbus[1]; }
    else s->r_hz = s->r_amp = s->r_vbus = 0;   // 칩이 막 다시 켜짐: 앞 값을 모름
    s->had = 0;
  }
  if (!g->cause) s->seen = 0;
}
