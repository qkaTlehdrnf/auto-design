#include "sd_sense.h"
uint8_t sd_sense_1ms(SdSense* s, uint8_t pin, uint8_t on) {
  const uint8_t low = !pin;
  if (low == s->low) { s->cnt = 0; if (!s->low) s->was_on = 0; }
  else {
    if (low && !s->cnt) s->was_on = on != 0;                       // 눌리기 시작한 순간에 돌고 있었나
    if (++s->cnt >= SD_DEB_MS) { s->low = low; s->cnt = 0; s->held = 0; if (!low) s->was_on = 0; }
  }
  if (s->low && s->held < 60000u) s->held++;
  return s->low ? CG_F_FAULT : 0;
}
uint8_t sd_snap_1ms(const SdSense* s, CompSnap* r) {
  if (!r->left || !s->was_on) return 0;
  if (!s->low) return s->cnt != 0;                                 // 막 눌린 참: 5 ms 안에 갈림
  if (s->held < SD_SLOW_MS) return 1;
  r->why = (uint8_t)(SD_WHY_SLOW | (r->why & CS_OC_BIT)); return 0;
}
