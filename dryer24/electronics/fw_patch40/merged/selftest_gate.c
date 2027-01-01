#include "selftest_gate.h"
#include "panel_cmd.h"
#include <string.h>
void stg_init(StGate* g, uint8_t need) { memset(g, 0, sizeof *g); g->need_refrig = need == 1; }
uint8_t stg_step(StGate* g, uint32_t t, uint8_t idle, uint8_t combo, uint8_t svc, uint8_t done) {
  g->opened = 0;
  if (!idle || done) { g->level = STL_NONE; g->run_item = g->cur = g->btn_up = 0; g->pressing = 0; return STL_NONE; }
  if (g->level == STL_NONE) { if (combo) { g->level = STL_GENERAL; g->opened = 1; g->run_item = g->cur = g->btn_up = 0; g->t_open = t; g->up_seen = 0; g->pressing = 0; } return g->level; }
  if (!svc) { g->up_seen = 1; g->pressing = 0; }                    // 눌린 채 붙은 버튼은 인정하지 않음: 점검을 연 뒤 한 번은 떨어져 있어야 함
  else if (g->up_seen && g->level == STL_GENERAL) {
    if (!g->pressing) { g->pressing = 1; g->t_press = t; }
    if (t - g->t_press >= ST_HOLD_MS && g->t_press - g->t_open <= ST_ARM_MS) g->level = STL_REFRIG;
  }
  return g->level;
}
uint8_t stg_code(const StGate* g, uint8_t code) { return code == 31u && g->level != STL_REFRIG ? 0 : code; }
void stg_module_replaced(StGate* g) { if (g->level == STL_REFRIG) g->need_refrig = 1; }
void stg_refrig_passed(StGate* g) { if (g->level == STL_REFRIG) g->need_refrig = 0; }
uint8_t stg_start_ok(const StGate* g) { return !g->need_refrig; }
static const uint8_t ORDER[8] = { SI_TEST_FAN, SI_AUX_FAN, SI_TEST_PUMP, SI_TEST_DRUM, SI_TEST_HEATER, SI_TEST_COMP, SI_REF_MEASURE, SI_REFRIG_TEST };
static uint8_t count(const StGate* g) { return g->level == STL_REFRIG ? 8u : g->level == STL_GENERAL ? 6u : 0u; }
uint8_t stg_moves(uint8_t i) { for (int k = 0; k < 8; k++) if (ORDER[k] == i) return 1; return 0; }
static uint8_t banned(const StGate* g, uint8_t i) { return (g->comp_ban && (i == SI_TEST_COMP || i == SI_REFRIG_TEST)) || (!g->heater_fit && i == SI_TEST_HEATER); }
static uint8_t skip(const StGate* g, uint8_t c, uint8_t n) { if (c >= n) c = 0; while (banned(g, ORDER[c])) c = (uint8_t)((c + 1u) % n); return c; }   // 팬은 늘 되므로 끝남
uint8_t stg_motion_next(const StGate* g) { const uint8_t n = count(g); return n ? ORDER[skip(g, g->cur, n)] : 0; }
uint8_t stg_motion_step(StGate* g, uint8_t start, uint8_t door, uint8_t end, uint8_t stop) {
  const uint8_t n = count(g);
  if (!n) { g->run_item = 0; return 0; }
  if (banned(g, g->run_item)) { g->run_item = 0; g->btn_up = 0; }
  if (!g->run_item) g->cur = skip(g, g->cur, n);
  if (door != 1u || stop) { g->run_item = 0; g->btn_up = 0; return 0; }                // 문을 열거나 정지: 멈추고 차례는 그대로. 닫힌 뒤 버튼을 떼었다 새로 눌러야 함
  if (g->run_item && end) { g->run_item = 0; g->cur = skip(g, (uint8_t)((g->cur + 1u) % n), n); }
  if (!start) g->btn_up = 1;                                                          // 붙은 버튼은 인정하지 않음
  else if (g->btn_up) { g->btn_up = 0;
    if (g->run_item) { g->run_item = 0; g->cur = skip(g, (uint8_t)((g->cur + 1u) % n), n); } else g->run_item = ORDER[g->cur]; }
  return g->run_item;
}
