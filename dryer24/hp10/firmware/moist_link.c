#include "moist_link.h"
#include "hp_ctrl.h"
#include <math.h>
#include <string.h>
uint8_t ml_classify(float v, float q) {
  if (isnan(v) || isnan(q)) return ML_UNK;
  if (v > 0.70f) return ML_OPEN;
  return q >= 0.5f * ML_CV ? ML_OK : ML_UNK;   // 젖은 덩어리가 전극 A 와 드럼만 잇는 순간은 "모름": 드럼이 돌면 풀림
}
void ml_init(MoistLink* m) { memset(m, 0, sizeof *m); }
static void begin(MoistLink* m, uint32_t t) { m->busy = 1; m->n_open = 0; m->t_camp = t; m->t_try = t - ML_RETRY_MS; }
uint8_t ml_step(MoistLink* m, uint32_t t, uint8_t st, uint8_t start, uint8_t turning, uint8_t dry, uint8_t has, uint8_t res) {
  const uint8_t run = st == ST_RUN || st == ST_CONFIRM, was = m->st_was == ST_RUN || m->st_was == ST_CONFIRM;
  if (has) {
    if (res == ML_OK) { m->open = 0; m->busy = 0; m->n_open = 0; m->t_ok = t; }
    else if (m->busy) {
      if (res == ML_OPEN) { if (m->n_open < 255u) m->n_open++; } else m->n_open = 0;
      if (m->n_open >= ML_OPEN_N || (run && t - m->t_camp >= ML_UNK_MS)) { m->open = 1; m->busy = 0; m->t_ok = t; }
    }
  }
  if (!turning && run && res != ML_OPEN && m->busy && has) m->t_camp += ML_RETRY_MS;   // 정역 사이 멈춤은 "모름" 시간에 넣지 않음
  if (!m->started) { m->started = 1; begin(m, t); }                                    // 전원을 켤 때
  else if (!m->busy) {
    if (run && !was) begin(m, t);                                                       // 운전 시작·다시 시작
    else if (run && dry && !m->dry_was) begin(m, t);                                    // "말랐다" 고 읽기 시작한 때: 끊겨서 마른 것처럼 보이는지
    else if (run && t - m->t_ok >= ML_PERIOD_MS) begin(m, t);
    else if (!run && m->open && t - m->t_ok >= 2u * ML_RETRY_MS) begin(m, t);           // 고쳤는지 계속 봄 (수리 뒤 전원을 안 꺼도 풀림)
    else if (!run && start) begin(m, t);
  }
  m->st_was = st; m->dry_was = dry;
  if (m->busy && t - m->t_try >= ML_RETRY_MS) { m->t_try = t; return 1; }
  return 0;
}
