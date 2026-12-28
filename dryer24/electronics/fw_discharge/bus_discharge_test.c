#include "bus_discharge_test.h"
#include <math.h>
#define DV_MIN 1.6f   // 정상 330 uF, 36 kohm, 385 V 에서 3.2 V 의 절반. 시제품에서 확정
#define HEAD_V 5.0f   // 입력 꼭대기 가까이 내려가면 정류 다이오드가 다시 채워 잴 수 없음
uint8_t bus_discharge_eval(BusDisLog* g, float v0, float v1, float v2, float vac_pk) {
  if (!(v0 > 0.0f && v1 > 0.0f && v2 > 0.0f && vac_pk > 0.0f) || v2 < vac_pk + HEAD_V || v0 < 350.0f) return BD_SKIP;   // NAN 도 여기서 빠짐
  g->dv_off = v0 - v1; g->dv_on = v1 - v2;
  g->last_dv = g->dv_on - g->dv_off;
  if (g->last_dv >= DV_MIN) { g->fail_run_n = 0; return BD_OK; }
  if (g->fail_n < 65535u) g->fail_n++;
  if (g->fail_run_n < 65535u) g->fail_run_n++;
  return BD_FAIL;
}
uint8_t bus_discharge_show(const BusDisLog* g) { return g->fail_run_n >= 3u; }
