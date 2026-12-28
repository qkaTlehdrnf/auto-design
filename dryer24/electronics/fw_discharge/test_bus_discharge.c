#include "bus_discharge_test.h"
#include <stdio.h>
#include <math.h>
static float drop(float v, float C, float P, float R) { for (int i = 0; i < 100; i++) v -= (P / v + (R > 0 ? v / R : 0)) / C * 1e-3f; return v; }
int main(void) {
  int bad = 0; BusDisLog g = {0, 0, 0, 0, 0};
  for (int c = 0; c < 3; c++) for (int p = 1; p <= 11; p += 5) for (int vac = 98; vac <= 264; vac += 83) for (int ok = 0; ok < 2; ok++) for (int e = -1; e <= 1; e++) {   // 콘덴서 ±20 %, 부하 1~11 W, 입력, 방전 정상·열림, 읽기 오차 ±0.2 V
    float C = 330e-6f * (0.8f + 0.2f * c), v0 = 385, v1 = drop(v0, C, p, 0), v2 = drop(v1, C, p, ok ? 37.8e3f : 0);
    uint8_t r = bus_discharge_eval(&g, v0, v1 + 0.2f * e, v2 - 0.2f * e, 1.414f * vac);
    if (r != BD_SKIP && r != (ok ? BD_OK : BD_FAIL)) { bad++; printf("틀림 C %.0f uF P %d Vac %d ok %d: %d dv %.2f\n", C * 1e6, p, vac, ok, r, g.last_dv); }
    if (vac < 250 && r == BD_SKIP) { bad++; puts("건너뜀 (기대 안 함)"); }
  }
  g = (BusDisLog){0, 0, 0, 0, 0}; for (int i = 0; i < 3; i++) bus_discharge_eval(&g, 385, 381, 377, 325); bad += !bus_discharge_show(&g);
  bus_discharge_eval(&g, 385, 381, 374, 325); bad += bus_discharge_show(&g) || g.fail_n != 3; bad += bus_discharge_eval(&g, NAN, 381, 374, 325) != BD_SKIP;
  printf("불합격 %d\n", bad); return bad != 0;
}
