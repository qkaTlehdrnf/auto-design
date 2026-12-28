#include "ntc_conv.h"
#include <math.h>
#include <stdio.h>
static float ratio(float tc, float r25, float b, float leak) {
  float r = r25 * expf(b * (1.0f / (tc + 273.15f) - 1.0f / 298.15f)); r = r * leak / (r + leak); return r / (r + 24900.0f); }
int main(void) {
  int bad = 0; const float inf = 1e12f;
  for (int t = -40; t <= 125; t += 5) { float q = roundf(ratio(t, 10000, 3977, inf) * 4095) / 4095, v = ntc_c(q); if (!(fabsf(v - t) < 0.6f)) { bad++; printf("%d -> %.2f\n", t, v); } }
  for (int k = 0; k < 4; k++) { float v = ntc_c(ratio(-40, k & 1 ? 10100 : 9900, k & 2 ? 4007 : 3947, inf)); bad += isnan(v) || fabsf(v + 40) > 2; }   // 공차에서도 단선으로 안 봄
  bad += !isnan(ntc_c(1.0f)) + !isnan(ntc_c(0.0f)) + !isnan(ntc_c(NAN));
  float wet = 1e6f / (1e6f + 24900.0f); bad += !isnan(ntc_c(wet));                        // 단선 + 1 Mohm 누설도 단선
  printf("단선이 추위로 보이기 시작하는 누설 %.0f kohm, 그때 %.0f C\n", 24.9 * .97 / .03, ntc_c(0.9699f));
for (int d = -30; d <= 125; d += 5) { float q = roundf(ratio(d, 85000, 4092, inf) * 4095) / 4095, v = ntc_ipm_c(q); bad += !(fabsf(v - d) < 1.5f); }
  bad += isnan(ntc_ipm_c(ratio(-30, 85000 * 1.05f, 4092 * 1.01f, inf))); bad += !isnan(ntc_ipm_c(1.0f)) + !isnan(ntc_ipm_c(0.0f)) + !isnan(ntc_ipm_c(NAN));
  for (int d = -30; d <= 125; d += 5) { float r = 10000 * expf(3977 * (1 / (d + 273.15f) - 1 / 298.15f)); bad += !(fabsf(ntc_dis_c(r / (r + 10000)) - d) < 0.1f); }
  bad += !isnan(ntc_dis_c(1.0f)) + !isnan(ntc_dis_c(0.0f));
  printf("불합격 %d\n", bad); return bad;
}
