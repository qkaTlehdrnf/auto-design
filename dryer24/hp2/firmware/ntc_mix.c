#include "ntc_mix.h"
#include "sensor_const.h"
#include <math.h>
static const float R25[NS_N] = {NTC_AIR_OHM, NTC_OUT_OHM, NTC_WIND_OHM}, B[NS_N] = {NTC_AIR_B, NTC_OUT_B, NTC_WIND_B}, UP[NS_N] = {RUP_AIR_OHM, RUP_OUT_OHM, RUP_WIND_OHM};
static float as(float ohm, uint8_t k) { return 1.0f / (1.0f / 298.15f + logf(ohm / R25[k]) / B[k]) - 273.15f; }
uint8_t ntc_mix_judge(const float r[NS_N], const float* ref, uint8_t n, float t[NS_N], uint8_t* odd) {
  float a = NAN, best = 1e9f; uint8_t m = 0, good = 0, badn = 0, code = 0, in = 0, all = 0, io = 0;
  for (uint8_t i = 0; i < n; i++) if (!isnan(ref[i])) {   // ref[i] 를 가장 낮은 값으로 하는 무리
    uint8_t k = 0, b = 0; float hi = ref[i], sum = 0; all |= (uint8_t)(1u << i);
    for (uint8_t j = 0; j < n; j++) if (!isnan(ref[j]) && ref[j] >= ref[i] && ref[j] - ref[i] <= NM_UNIFORM_K) { k++; b |= (uint8_t)(1u << j); sum += ref[j]; if (ref[j] > hi) hi = ref[j]; }
    if (k >= 3u && (b & 6u) && (k > m || (k == m && hi - ref[i] < best))) { m = k; best = hi - ref[i]; a = sum / (float)k; in = b; } }
  const uint8_t uni = m >= 3u; if (odd) *odd = uni ? (uint8_t)(all & ~in) : 0;
  for (uint8_t s = 0; s < NS_N; s++) {
    t[s] = NAN; if (!(r[s] > 0.002f && r[s] < 0.9995f)) continue;   // 진짜 끊김·단락은 원래 코드 (E11·E25) 가 맡음
    const float ohm = UP[s] * r[s] / (1.0f - r[s]); t[s] = as(ohm, s); if (!uni) continue;
    const float d = t[s] - a; if (d > -NM_MATCH_K && d < (s == NS_WIND ? NM_WIND_K : NM_MATCH_K)) { good++; io += s != NS_WIND; continue; }
    for (uint8_t k = 0; k < NS_N; k++) if (k != s && fabsf(as(ohm, k) - a) <= NM_MATCH_K) { badn++; code = badn > 1u ? NM_MULTI : (uint8_t)(NM_IN + s); break; } }
  if (odd && io == 2u) *odd |= NM_IO_OK;
  return badn ? (uint8_t)(2u + code) : good == NS_N ? 1u : 0u; }
uint8_t ntc_mix_step(NtcMix* m, uint32_t t, uint8_t look, const float r[NS_N], const float* ref, uint8_t n) {
  const uint8_t j = ntc_mix_judge(r, ref, n, m->t, &m->odd);
  const uint8_t w = j == 2u + NM_WIND;
  if (!look || !j || j != m->cand || (w && !(fabsf(m->t[NS_WIND] - m->w0) <= NM_COOL_K))) { m->cand = look ? j : 0; m->t0 = t; m->w0 = m->t[NS_WIND]; return 0; }
  if (t - m->t0 < (w ? NM_WIND_MS : NM_HOLD_MS)) return 0;
  m->code = j == 1u ? NM_OK : (uint8_t)(j - 2u); return j == 1u; }
static uint8_t held(uint8_t on, uint32_t* s, uint32_t t, uint32_t ms) { if (!on) { *s = 0; return 0; } if (!*s) *s = t ? t : 1; return t - *s >= ms; }
uint8_t ntc_mix_warm(NtcMix* m, uint32_t t, uint8_t run, uint8_t flow, float t_cond, float t_fire, float t_amb) {
  const float in = m->t[NS_IN], out = m->t[NS_OUT], w = m->t[NS_WIND]; uint8_t c = 0;   // NAN 이면 비교가 거짓: 끊김·단락은 E11·E25
  const uint8_t o = !run && out < t_fire - NM_OUT_LOW_K;   // 운전 중 출구와 화재 센서의 차이는 E12 가 60초 (처음 10분은 120초) 에 멈춤
  const uint8_t lo = !run && !o && in < t_fire - NM_IN_LOW_K && in < t_cond - NM_IN_LOW_K && in < t_amb - NM_IN_LOW_K;   // 멈춰 있을 때 입구가 응축·출구·실내 모두보다 20 K 넘게 차가울 수는 없음
  if (held(o || lo, &m->w1, t, NM_HOLD_MS)) c = o ? NM_OUT : NM_IN;
  const uint8_t i = flow && (in < t_fire - NM_IN_LOW_K || (in > t_cond + NM_IN_HIGH_K && in > t_fire + NM_IN_HIGH_K)), v = run && flow && w > t_fire + NM_WIND_HI_K && !(w <= t_amb + NM_WIND_HI_K);
  if (held(!o && (i || v), &m->w2, t, NM_RUN_MS)) c = i ? NM_IN : NM_WIND;
  if (!c || m->code) return 0;
  m->code = c; return c; }
