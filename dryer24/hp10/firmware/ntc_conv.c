#include "ntc_conv.h"
#include "sensor_const.h"   // 부품표에서 만듦 (QA 규칙 12-27). 저항 값을 여기에 손으로 쓰지 말 것
#include <math.h>
#define T25 298.15f
static float conv(float ratio, float r25, float b, float r_up) {
  const float r = r_up * ratio / (1.0f - ratio);
  return 1.0f / (1.0f / T25 + logf(r / r25) / b) - 273.15f;
}
float ntc_c(float ratio) {
  if (!(ratio > NTC_SHORT_RATIO && ratio < NTC_OPEN_RATIO)) return NAN;   // NAN 입력도 여기서 걸림
  return conv(ratio, NTC_AIR_OHM, NTC_AIR_B, RUP_AIR_OHM);
}
float ntc_shell_c(float ratio) {   // 인증·QA 12-27: 115 °C 문턱 공차를 줄이려고 당김 1 kohm (최악 112.2~117.9 °C, 10 kohm 이면 110~120)
  if (!(ratio > 0.02f && ratio < 0.9985f)) return NAN;   // 0.9985 = 약 -46 °C. 하드웨어 비교기는 0.9825 (-9 °C) 부터 끊김으로 봄 -> 추위 거절 (H61) 이 먼저여야 함
  return conv(ratio, NTC_SHELL_OHM, NTC_SHELL_B, RUP_SHELL_OHM);
}
float ntc_out_c(float ratio) {   // 드럼 출구 (제어용) 1.5 kohm. 화재 센서는 10 kohm 그대로
  if (!(ratio > NTC_SHORT_RATIO && ratio < NTC_OPEN_RATIO)) return NAN;
  return conv(ratio, NTC_OUT_OHM, NTC_OUT_B, RUP_OUT_OHM);
}
float ntc_wind_c(float ratio) {   // 송풍기 권선 100 kohm
  if (!(ratio > 0.02f && ratio < 0.9985f)) return NAN;   // 약 263 ~ -44 °C
  return conv(ratio, NTC_WIND_OHM, NTC_WIND_B, RUP_WIND_OHM);
}
float ntc_dis_c(float ratio) {
  if (!(ratio > 0.005f && ratio < NTC_OPEN_RATIO)) return NAN;
  return conv(ratio, NTC_DIS_OHM, NTC_DIS_B, RUP_DIS_OHM);
}
// STGIB10CH60TS-L 의 상수와 당김 저항은 회로도를 그릴 때 자료표로 확정
float ntc_ipm_c(float ratio) {
  if (!(ratio > 0.002f && ratio < 0.992f)) return NAN;   // 0.992 = 약 3.1 Mohm = 약 -37 °C
  return conv(ratio, NTC_IPM_OHM, NTC_IPM_B, RUP_IPM_OHM);
}
