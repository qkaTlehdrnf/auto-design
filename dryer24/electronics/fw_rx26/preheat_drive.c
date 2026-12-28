#include "preheat_drive.h"
#include <math.h>
float preheat_i_fixed(float r){ if (!(r > 0.1f)) return 0; float i = sqrtf(40.0f / (1.5f * r)); return i > PRE_I_MAX_A ? PRE_I_MAX_A : i; }
void preheat_drive_1ms(Preheat* p, uint8_t allow, float i_fixed, float r, const float i[3]){
  if (!allow) { *p = (Preheat){ 0 }; return; }
  if (p->st >= PRE_TRIP_OVER) { p->i_cmd = 0; return; }
  if (!(i_fixed > 0)) { p->i_cmd = 0; return; }
  if (i_fixed > PRE_I_MAX_A) i_fixed = PRE_I_MAX_A;
  // 재 놓은 전류는 직전 지령에 대한 것이므로 지령을 올리기 전에 본다
  float a = fabsf(i[0]), b = fabsf(i[1]), c = fabsf(i[2]), m = a > b ? a : b; if (c > m) m = c;
  float w = r * (a * a + b * b + c * c);
  uint8_t bad = !(m <= PRE_TRIP_A) || !(w <= PRE_TRIP_W);                       // NaN 도 나쁨
  if (!bad) p->over = 0; else if (++p->over >= PRE_TRIP_MS) { p->st = PRE_TRIP_OVER; p->i_cmd = 0; return; }
  uint8_t open = p->i_cmd > 1.0f && (!(a >= .5f * p->i_cmd) || !(b >= .25f * p->i_cmd) || !(c >= .25f * p->i_cmd));   // +I, -I/2, -I/2 의 절반
  if (!open) p->open = 0; else if (++p->open >= PRE_OPEN_MS) { p->st = PRE_TRIP_OPEN; p->i_cmd = 0; return; }
  if (p->t < PRE_RAMP_MS) { p->st = PRE_RAMP; p->t++; p->i_cmd = i_fixed * p->t / PRE_RAMP_MS; } else { p->st = PRE_HOLD; p->i_cmd = i_fixed; }
}
