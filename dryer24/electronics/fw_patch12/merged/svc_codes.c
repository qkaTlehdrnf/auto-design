#include "svc_codes.h"
#include <string.h>
static uint8_t build(uint8_t out[SVC_MAX], const SvcIn* i) {   // QA 12-26: E74 (방전) 맨 앞, 잠금 E50 E31 E35 E37 E39 E49 E44 E45, 그다음 E70~E73, E75
  const uint8_t on[SVC_MAX] = { i->discharge_warn, i->e50, i->e31, i->e35, i->e37, i->e39, i->e49, i->e44, i->e45, i->preheat_ban, i->cal_differ, i->cal_none, i->blower_check, i->coil_check };
  static const uint8_t code[SVC_MAX] = { 74, 50, 31, 35, 37, 39, 49, 44, 45, 70, 71, 72, 73, 75 };
  uint8_t n = 0; for (unsigned k = 0; k < SVC_MAX; k++) if (on[k]) out[n++] = code[k];
  return n;
}
void svc_view_step(SvcView* v, const SvcIn* in, uint8_t mode, uint8_t btn) {
  if (!mode) { memset(v, 0, sizeof *v); v->btn_prev = 1; return; }                       // 들어올 때 눌려 있던 버튼은 세지 않음
  uint8_t l[SVC_MAX] = {0}; const uint8_t n = build(l, in);
  if (!v->open || n != v->n || memcmp(l, v->list, SVC_MAX)) { memcpy(v->list, l, SVC_MAX); v->n = n; v->pos = 0; v->open = 1; }   // 보는 중에 바뀌면 개수부터 다시
  else if (btn && !v->btn_prev) v->pos = v->pos >= v->n ? 0u : (uint8_t)(v->pos + 1u);
  v->btn_prev = btn != 0;
}
void svc_view_text(const SvcView* v, char o[4]) {
  if (!v->open) { o[0] = 0; return; }
  const uint8_t x = v->pos ? v->list[v->pos - 1u] : v->n; o[0] = v->pos ? 'E' : 'n'; o[1] = (char)('0' + x / 10u); o[2] = (char)('0' + x % 10u); o[3] = 0;
}
uint8_t code_customer_ok(uint8_t c) { return c < 70u || c > 79u; }
