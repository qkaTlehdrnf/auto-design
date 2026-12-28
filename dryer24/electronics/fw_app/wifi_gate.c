#include "wifi_gate.h"
uint8_t wg_rl78_step(HpPower* p, uint8_t level) {
  if (!level) return 0;
  p->remote_armed = 0; p->delay_on = 0; p->t_delay_end = 0;   // 점검이 열린 동안 매번: 순서가 어긋나 늦게 들어온 예약도 지움. 점검을 끝내도 되살아나지 않음
  return 1;
}
void wg_esp_init(WifiGate* g) { g->heard = 0; g->svc = 1; g->on = 0; }
uint8_t wg_esp_step(WifiGate* g, uint8_t rx_new, uint8_t rx_svc, uint8_t user_on) {
  if (rx_new) { g->heard = 1; g->svc = rx_svc ? 1 : 0; }
  g->on = g->heard && !g->svc && user_on; return g->on;
}
