#include "time_left.h"
#include "hp_ctrl.h"
#include <math.h>
#include <string.h>
#define TAIL_K    1.10f     // 끝으로 갈수록 느리게 마르는 몫
#define TAIL_MIN  5.0f      // 확인 회전 + 끝 식힘
#define DROP_MIN  2.5f      // 폭 안에서 이만큼 (%p) 내려가야 빠르기를 믿음
#define COOL_SHOW 3.0f
#if TL_LOAD
// 빨래 양 어림 (떼어 낼 수 있음). 드럼 토크 = 젖은 무게 x 9.81 x 0.27 x 0.3 (성능 12-27). 1~4분의 평균을 문턱 두 개, 세 단계로 나눔 (3 kg 이하, 7 kg 이하, 그 위). 시간은 코스 표의 cls_min (디자인)
static const float TQ[2] = { 4.4f, 9.5f };
#endif
void tl_init(TimeLeft* x) { memset(x, 0, sizeof *x); }
static float slope(const TimeLeft* x) {   // %p/분. 0 = 아직 모름
  const float d = x->n > TL_WIN ? x->h[TL_WIN] - x->h[0] : 0.0f, s = x->n > 5u ? x->h[5] - x->h[0] : 0.0f;
  const float a = d >= DROP_MIN ? d / (float)TL_WIN : 0.0f, b = s >= 1.5f ? s / 5.0f : 0.0f; return a > b ? a : b;   // 전극이 젖은 쪽을 못 보다가 막 내려가기 시작하면 짧은 폭이 먼저 앎
}
static void minute(TimeLeft* x, const TlIn* in) {
  memmove(&x->h[1], &x->h[0], sizeof x->h - sizeof x->h[0]); x->h[0] = x->m; if (x->n < TL_WIN + 1u) x->n++;
  const float act = (float)x->ms / 60000.0f, r = slope(x); float cls = 0.0f;   // cls: 양 어림으로 본 전체 시간
#if TL_LOAD
  if (x->tq_n && in->cls1) { const float q = x->tq_sum / x->tq_n; uint8_t k = 0; while (k < 2 && q > TQ[k]) k++; x->cls = (uint8_t)(k + 1u); cls = k == 0 ? in->cls1 : k == 1 && in->cls2 < x->full ? in->cls2 : x->full; }
#endif
  x->left -= 1.0f;
  float fix = 0.35f * (float)x->full; if (fix > (float)TL_FIX_MIN) fix = TL_FIX_MIN; if (fix < 6.0f) fix = 6.0f;   // 짧은 코스는 더 일찍, 5분 안에는 절대 안 함 (법률)
  if (!x->fixed && cls > 0.0f && act >= (float)TL_CLS_MIN) { x->fixed = 1; if (cls - act < x->left) x->left = cls - act; return; }
  if (!x->fixed && act >= (float)TL_CALC_MIN) x->fixed = 1;
  if (act < fix || in->held_wait) return;
  if (x->hold && x->m > in->target + 15.0f) return;   // 압축기가 쉬는 동안의 느린 기울기로 이리저리 바꾸지 않음
  if (x->m > in->target + 0.6f) x->dry_at = 0.0f; else if (x->dry_at <= 0.0f) x->dry_at = act;
  float e;
  if (r > 0.0f || x->dry_at > 0.0f) { e = x->m > in->target && r > 0.0f ? (x->m - in->target) / r * TAIL_K : 0.0f; float more = in->more_add + in->more_k * (x->dry_at > 0.0f ? x->dry_at : act + e); if (more > 36.0f) more = 36.0f;
    if (x->dry_at > 0.0f) more -= act - x->dry_at;
    e += TAIL_MIN + (more > 0.0f ? more : 0.0f);
    if (cls > 0.0f && act < 0.6f * cls && x->m > in->target + 25.0f) { const float g = cls - act; if (e > 1.2f * g) e = 1.2f * g; if (e < 0.35f * g) e = 0.35f * g; } }   // 앞쪽에서는 양 어림에서 너무 벗어나지 않게
  else {
    e = (cls > 0.0f ? cls : (float)x->full) - act;
    if (e < 30.0f && x->full > 60u) e = 30.0f;   // 내려가는 것을 보기 전에는 30분 아래로 안 감 (QA)
  }
  if (act + e < (float)in->min_min + TAIL_MIN) e = (float)in->min_min + TAIL_MIN - act;
  if (e > (float)x->full) e = x->full;
  if (!x->fixed || !x->slo) { x->fixed = 1; if (r > 0.0f) x->slo = 1; if (r > 0.0f || in->cls1) { x->left = e < x->left || e - x->left >= 10.0f ? e : x->left; } return; }
  const float d = e - x->left;
  if (d < 0.0f) x->left += d * 0.25f;
  else if (x->left < 30.0f || d < 10.0f) x->left += d < 1.0f ? d : 1.0f;     // 늘리지 않고 그 자리에서 기다림
  else x->left = e;                                                           // 10분 넘게 모자라면 한 번에 바꿈 (디자인: 3초 깜박임, 소리 없음)
}
TlOut tl_step(TimeLeft* x, const TlIn* in) {
  TlOut o = {0, 0, 0}; uint32_t dt = in->t_ms - x->t_prev; x->t_prev = in->t_ms; if (dt > 1000u) dt = 1000u;
  const uint8_t dry = in->state == ST_RUN || in->state == ST_CONFIRM, pause = in->state == ST_PAUSE_DOOR || in->state == ST_PAUSE_TANK;
  if (in->state == ST_IDLE || in->state == ST_FAULT) { x->on = 0; return o; }
  if (in->state == ST_DONE || in->state == ST_CREASE) { o.show = x->on || x->was; x->was = o.show; x->on = 0; return o; }   // 0:00 은 여기서만
  if (!x->on) { if (!dry && !pause) return o; tl_init(x); x->t_prev = in->t_ms; x->on = 1; x->full = in->full_min; x->left = in->full_min; x->m = NAN; dt = 0; }
  if (in->hot_min > x->full && !x->hot) { x->hot = 1; x->hot_t = in->t_ms; x->left += (float)(in->hot_min - x->full); x->full = in->hot_min; }   // 고정 값 둘 가운데 하나로 한 번에 (법률·디자인 12-28)
  if (in->held_min && !x->hold) { x->hold = 1; const float a = (float)in->held_min - (float)x->ms / 60000.0f; x->full = in->held_min; if (a > x->left) { x->left = a; x->hot = 1; x->hot_t = in->t_ms; } }
  o.show = 1;
  if (dry) {
    const uint32_t m0 = x->ms / 60000u; x->ms += dt; x->cool_ms = 0;
    if (!isnan(in->moist)) x->m = isnan(x->m) ? in->moist : x->m + (in->moist - x->m) * (float)dt / 120000.0f;
#if TL_LOAD
    if (!isnan(in->torque) && x->ms >= 60000u && x->ms < 240000u && x->tq_n < 65535u) { x->tq_sum += in->torque; x->tq_n++; }
#endif
    if (x->ms / 60000u != m0 && !in->timed_min) minute(x, in);
  } else if (in->state == ST_COOL) x->cool_ms += dt;
  float v = in->timed_min ? (float)in->timed_min - (float)x->ms / 60000.0f + COOL_SHOW : x->left;
  if (dry && v < 4.0f) v = 4.0f;                                             // 식힘이 남아 있음
  if (in->state == ST_COOL) { v = COOL_SHOW - (float)x->cool_ms / 60000.0f; if (v < 1.0f) v = 1.0f; }
  if (dry && !in->timed_min && v < 30.0f && x->fixed && x->left < 30.0f && slope(x) <= 0.0f && in->state == ST_RUN && x->m > in->target + 3.0f) v = x->left = 30.0f;
  o.calc = in->cls1 && !in->timed_min && !x->fixed && in->state != ST_COOL;
  o.min = v > 10.0f ? (uint16_t)(ceilf(v / 5.0f - 0.01f) * 5.0f) : (uint16_t)ceilf(v - 0.001f);
  return o;
}
void fl_step(Flip* f, uint8_t duvet, uint8_t state, uint32_t ms, float moist, uint8_t* show, uint8_t* beep) {
  *show = *beep = 0;
  if (!duvet || state == ST_IDLE || state == ST_FAULT || state == ST_DONE) { f->st = 0; return; }
  if (f->st && f->st < 3 && state != ST_RUN) f->st = 3;                      // 문을 열었거나 거의 끝남
  if (state != ST_RUN) return;
  if (!f->st && (ms >= FLIP_MIN * 60000u || (ms >= FLIP_EARLY * 60000u && moist <= FLIP_PCT))) { f->st = 1; f->t0 = ms; *beep = 3; }
  if (f->st == 1 && ms - f->t0 >= 300000u) { f->st = 2; *beep = 1; }
  if (f->st == 2 && ms - f->t0 >= 600000u) f->st = 3;
  *show = f->st == 1 || f->st == 2;
}
