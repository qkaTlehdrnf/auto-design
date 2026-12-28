#include "belt_detect.h"
void belt_init(BeltDet *b) { BeltDet z = {0}; *b = z; b->since_ok_ms = BELT_KICK_GAP_MS; }
static void judge(BeltDet *b) {
  if (b->n && b->iq_sum / (float)b->n < BELT_IQ_RAMP_A) { if (b->fails < 255) b->fails++; b->since_ok_ms = BELT_KICK_GAP_MS; }
  else { b->fails = 0; b->since_ok_ms = 0; }
  b->iq_sum = 0; b->n = 0; b->low_ms = 0;
}
BeltOut belt_step_1ms(BeltDet *b, float iq, uint8_t ramping) {
  BeltOut o = {0, 0};
  if (b->since_ok_ms < BELT_KICK_GAP_MS) b->since_ok_ms++;
  if (ramping) { b->iq_sum += iq; b->n++; b->ramp_valid = 1; b->kick_ms = 0; b->iq_run = 0; b->started = 0; }
  else if (b->ramp_valid) { b->ramp_valid = 0; judge(b); }          // 기동 가속이 막 끝남
  else if (b->kick_ms) {                                             // 확인 가속 중
    b->iq_sum += iq; b->n++;
    if (b->kick_ms >= BELT_KICK_MS) { b->kick_ms = 0; judge(b); }
    else { b->kick_ms++; o.add_rpm = BELT_KICK_RPM * (float)b->kick_ms / (float)BELT_KICK_MS; }
  } else {
    if (!b->started) { b->iq_run = iq; b->started = 1; }
    b->iq_run += (iq - b->iq_run) * 0.002f;                          // 0.5 s 평균
    b->low_ms = b->iq_run < BELT_IQ_RUN_A ? b->low_ms + 1u : 0u;
    // 첫 실패 뒤에는 0.5 s 뒤에 바로 한 번 더 본다
    if ((b->fails && b->low_ms >= 500u) || (b->low_ms >= BELT_RUN_MS && b->since_ok_ms >= BELT_KICK_GAP_MS)) {
      b->iq_sum = 0; b->n = 0; b->kick_ms = 1; }
  }
  o.broken = b->fails >= 2;                                          // 두 번 잇달아 실패해야 E22
  return o;
}
