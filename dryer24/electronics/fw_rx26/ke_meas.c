#include "ke_meas.h"
#include <math.h>
#include <string.h>
static float lam_t(const KeCfg* c, float t) { if (!(t > -30.0f && t < 130.0f)) t = c->t_ref; return c->lam_nom * (1.0f + c->alpha * (t - c->t_ref)); }
void ke_init(KeMeas* k, float g, uint16_t runs) { memset(k, 0, sizeof *k); k->gain = 1.0f; if (g >= KE_G_LO && g <= KE_G_HI && runs != 0xFFFFu) { k->gain = g; k->runs = runs; } }
void ke_begin(KeMeas* k, uint8_t ok) { k->active = ok == 1; k->sw = k->sv = k->sww = k->swv = k->svv = 0.0; k->n = 0; }
void ke_sample_1ms(KeMeas* k, const KeCfg* c, float vd, float vq, float id, float iq, float w) {
  w = fabsf(w);
  if (!k->active || !(w >= c->w_lo && w <= c->w_hi) || !(fabsf(id) <= c->i_max && fabsf(iq) <= c->i_max)) return;
  const float v = sqrtf(vd * vd + vq * vq);
  if (!(v > 0.0f && v < 3.0f * c->lam_nom * w)) return;
  k->sw += w; k->sv += v; k->sww += (double)w * w; k->swv += (double)w * v; k->svv += (double)v * v; k->n++;
}
uint8_t ke_end(KeMeas* k, const KeCfg* c, float t) {
  const uint8_t a = k->active; k->active = 0;
  if (!a || k->n < KE_MIN_N || !(t > -30.0f && t < 130.0f)) return 0;
  const double N = k->n, vw = k->sww - k->sw * k->sw / N, cv = k->swv - k->sw * k->sv / N, vv = k->svv - k->sv * k->sv / N;
  if (vw < 0.02 * k->sww || vv <= 0.0 || cv * cv < 0.99 * vw * vv) return 0;     // 속도 범위가 좁거나 직선이 아니면 버림
  const float g = (float)(cv / vw) / lam_t(c, t);
  if (!(g >= KE_G_LO && g <= KE_G_HI)) return 0;                                 // 범위 밖도 버릴 뿐 고장으로 보지 않음 (법률)
  const float f = k->runs < 7u ? 1.0f / (float)(k->runs + 1u) : 0.125f;         // 처음엔 평균, 그 뒤 1/8 씩
  k->gain += f * (g - k->gain); if (k->runs < 60000u) k->runs++;
  return 1;
}
float ke_kt(const KeCfg* c, float scale, float pp, float t) { return 1.5f * pp * scale * lam_t(c, t); }
