#include "svc_codes.h"
#include <string.h>
enum { P_WHY = 100, P_OC = 200, P_LOW = 201 };   // 코드가 아닌 화면
static uint8_t build(uint8_t out[SVC_LIST], const SvcIn* i, uint8_t* codes) {   // QA 12-26: E74 (방전) 맨 앞, 잠금 E50 E31 E35 E52 E37 E39 E49 E44 E45 E53, 그다음 E70~E73, E75
  const uint8_t on[SVC_MAX] = { i->discharge_warn, i->e50, i->e31, i->e35, i->e52, i->e37, i->e39, i->e49, i->e44, i->e45, i->e53, i->preheat_ban, i->cal_differ, i->cal_none, i->blower_check, i->coil_check };
  static const uint8_t code[SVC_MAX] = { 74, 50, 31, 35, 52, 37, 39, 49, 44, 45, 53, 70, 71, 72, 73, 75 };
  uint8_t n = 0, c = 0, done = !i->stop_ok;
  for (unsigned k = 0; k < SVC_MAX; k++) if (on[k]) {
    out[n++] = code[k]; c++; if (code[k] == 31 && i->e31 <= 3u) out[n++] = (uint8_t)(P_WHY + i->e31);
    if (!done && (code[k] == 52 || code[k] == 37 || code[k] == 39 || code[k] == 49)) {
      const uint8_t w = i->stop_why & 0x3Fu; out[n++] = (uint8_t)(P_WHY + (w < 99u ? w : 99u)); if (i->stop_why & 0x80u) out[n++] = P_OC; if (i->stop_why & 0x40u) out[n++] = P_LOW; done = 1;
    }
  }
  *codes = c;
  return n;
}
void svc_view_step(SvcView* v, const SvcIn* in, uint8_t mode, uint8_t btn) {
  if (!mode) { memset(v, 0, sizeof *v); v->btn_prev = 1; return; }                       // 들어올 때 눌려 있던 버튼은 세지 않음
  uint8_t l[SVC_LIST] = {0}, codes; const uint8_t n = build(l, in, &codes);
  if (!v->open || n != v->all || memcmp(l, v->list, SVC_LIST)) { memcpy(v->list, l, SVC_LIST); v->all = n; v->n = codes; v->pos = 0; v->open = 1; }   // 보는 중에 바뀌면 개수부터 다시
  else if (btn && !v->btn_prev) v->pos = v->pos >= v->all ? 0u : (uint8_t)(v->pos + 1u);
  v->btn_prev = btn != 0;
}
void svc_view_text(const SvcView* v, char o[4]) {
  if (!v->open) { o[0] = 0; return; }
  uint8_t x = v->pos ? v->list[v->pos - 1u] : v->n;
  if (v->pos && x >= P_OC) { o[0] = x == P_OC ? 'o' : 'u'; o[1] = '1'; o[2] = 0; return; }
  o[0] = !v->pos ? 'n' : x >= P_WHY ? 'c' : 'E'; if (v->pos && x >= P_WHY) x = (uint8_t)(x - P_WHY);
  o[1] = (char)('0' + x / 10u); o[2] = (char)('0' + x % 10u); o[3] = 0;
}
uint8_t code_customer_ok(uint8_t c) { return c < 70u || c > 79u; }
void svc_stop_in(SvcIn* in, const HpLog* g) {
  const CompRec* r = &g->comp_rec[(g->comp_rec_i + 4u) % 5u];
  in->stop_ok = r->why || r->hz || r->vbus; in->stop_why = r->why;   // 기록을 못 받은 멈춤도 회전수는 남음 -> c00
}
