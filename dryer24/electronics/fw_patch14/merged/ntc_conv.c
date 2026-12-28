#include "ntc_conv.h"
#include <math.h>
#define T25 298.15f
static float conv(float ratio, float r25, float b, float r_up) {
  const float r = r_up * ratio / (1.0f - ratio);
  return 1.0f / (1.0f / T25 + logf(r / r25) / b) - 273.15f;
}
float ntc_c(float ratio) {
  if (!(ratio > NTC_SHORT_RATIO && ratio < NTC_OPEN_RATIO)) return NAN;   // NAN 입력도 여기서 걸림
  return conv(ratio, 10000.0f, 3977.0f, 24900.0f);
}
float ntc_shell_c(float ratio) {   // 인증·QA 12-27: 115 °C 문턱 공차를 줄이려고 당김 1 kohm (최악 112.2~117.9 °C, 10 kohm 이면 110~120)
  if (!(ratio > 0.02f && ratio < 0.9985f)) return NAN;   // 0.9985 = 약 -46 °C. 하드웨어 비교기는 0.9825 (-9 °C) 부터 끊김으로 봄 -> 추위 거절 (H61) 이 먼저여야 함
  return conv(ratio, 10000.0f, 3977.0f, 1000.0f);
}
float ntc_dis_c(float ratio) {
  if (!(ratio > 0.005f && ratio < NTC_OPEN_RATIO)) return NAN;
  return conv(ratio, 10000.0f, 3977.0f, 10000.0f);
}
// STGIB10CH60TS-L 의 상수와 당김 저항은 회로도를 그릴 때 자료표로 확정
float ntc_ipm_c(float ratio) {
  if (!(ratio > 0.002f && ratio < 0.992f)) return NAN;   // 0.992 = 약 3.1 Mohm = 약 -37 °C
  return conv(ratio, 85000.0f, 4092.0f, 24900.0f);
}
