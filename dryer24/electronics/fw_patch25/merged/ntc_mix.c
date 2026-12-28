#include "ntc_mix.h"
#include "sensor_const.h"
#include <math.h>
static const float R25[NS_N] = {NTC_AIR_OHM, NTC_OUT_OHM, NTC_WIND_OHM}, B[NS_N] = {NTC_AIR_B, NTC_OUT_B, NTC_WIND_B}, UP[NS_N] = {RUP_AIR_OHM, RUP_OUT_OHM, RUP_WIND_OHM};
static float as(float ohm, uint8_t k) { return 1.0f / (1.0f / 298.15f + logf(ohm / R25[k]) / B[k]) - 273.15f; }
uint8_t ntc_mix_judge(const float r[NS_N], const float* ref, uint8_t n, float t[NS_N]) {
  float lo = 1e9f, hi = -1e9f, sum = 0; uint8_t m = 0, good = 0, badn = 0, code = 0;
  for (uint8_t i = 0; i < n; i++) if (!isnan(ref[i])) { m++; sum += ref[i]; if (ref[i] < lo) lo = ref[i]; if (ref[i] > hi) hi = ref[i]; }
  const uint8_t uni = m >= 3u && hi - lo <= NM_UNIFORM_K; const float a = m ? sum / (float)m : NAN;
  for (uint8_t s = 0; s < NS_N; s++) {
    t[s] = NAN; if (!(r[s] > 0.002f && r[s] < 0.9995f)) continue;   // 진짜 끊김·단락은 원래 코드 (E11·E25) 가 맡음
    const float ohm = UP[s] * r[s] / (1.0f - r[s]); t[s] = as(ohm, s); if (!uni) continue;
    const float d = t[s] - a; if (d > -NM_MATCH_K && d < (s == NS_WIND ? NM_WIND_K : NM_MATCH_K)) { good++; continue; }
    for (uint8_t k = 0; k < NS_N; k++) if (k != s && fabsf(as(ohm, k) - a) <= NM_MATCH_K) { badn++; code = badn > 1u ? NM_MULTI : (uint8_t)(NM_IN + s); break; } }
  return badn ? (uint8_t)(2u + code) : good == NS_N ? 1u : 0u; }
uint8_t ntc_mix_step(NtcMix* m, uint32_t t, uint8_t look, const float r[NS_N], const float* ref, uint8_t n) {
  const uint8_t j = ntc_mix_judge(r, ref, n, m->t);
  const uint8_t w = j == 2u + NM_WIND;
  if (!look || !j || j != m->cand || (w && !(fabsf(m->t[NS_WIND] - m->w0) <= NM_COOL_K))) { m->cand = look ? j : 0; m->t0 = t; m->w0 = m->t[NS_WIND]; return 0; }
  if (t - m->t0 < (w ? NM_WIND_MS : NM_HOLD_MS)) return 0;
  m->code = j == 1u ? NM_OK : (uint8_t)(j - 2u); return j == 1u; }
