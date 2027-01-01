#include "drum_ilim.h"
#include <math.h>
float drum_ilim(float dir, float rpm, float v) {
  const float m = dir < 0.0f ? DI_REV_A : DI_MAX_A;
  float p = v >= DI_V_LOW ? DI_P_W : DI_P_W - DI_W_PER_V * (DI_V_LOW - v);
  if (!(p >= DI_P_MIN_W)) p = DI_P_MIN_W;                                  // NaN 포함
  const float n = isfinite(rpm) ? fabsf(rpm) : DM_RPM_MAX;
  const float a = 1.5f * DI_R_OHM, b = 1.5f * DI_KE * n, i = (sqrtf(b * b + 4.0f * a * p) - b) / (2.0f * a);
  return i < m ? i : m;
}
float drum_motor_cmd(float d) {
  if (!isfinite(d)) return 0.0f;
  const float m = d * DM_RATIO;
  return m > DM_RPM_MAX ? DM_RPM_MAX : m < -DM_RPM_MAX ? -DM_RPM_MAX : m;
}
float drum_ilim_soft(float lim, uint32_t ms) {
  if (ms >= DI_FULL_MS) return lim;
  const float s = ms < DI_SOFT_MS ? DI_SOFT_A : DI_SOFT_A + (DI_MAX_A - DI_SOFT_A) * (float)(ms - DI_SOFT_MS) / (float)(DI_FULL_MS - DI_SOFT_MS);
  return s < lim ? s : lim;
}
