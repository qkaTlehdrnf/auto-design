#include "cold_hold.h"
#include <math.h>
#include <stdio.h>
static ColdHold c; static uint32_t t; static int wr;
static uint8_t run(float room, float evap, uint32_t sec, uint32_t step_ms) { uint8_t s, r = 0; for (uint64_t k = 0; k < sec * 1000ull; k += step_ms) { t += step_ms; r = cold_hold(&c, room, evap, t, &s); wr += s; } return r; }
int main(void) {
  int bad = 0;
  for (int m = 0; m < 3; m++) { const uint32_t st = m == 0 ? 1000 : m == 1 ? 60000 : 1700;
    t = 0xFFFFFFFFu - 3600000u; wr = 0; cold_hold_init(&c, 0, t);                 // 카운터가 중간에 넘침
    bad += run(23, 23, 600, st) != 0; bad += run(-25, -25, 57600, st) != 1; bad += wr != 1;
    bad += run(23, 3, 7200, st) != 1;                                            // 방만 따뜻하고 관은 아직 추움
    bad += run(23, 20, 7100, st) != 1; bad += run(23, 20, 200, st) != 0; bad += wr != 2;
    run(-25, -25, 600, st); run(23, 20, 7000, st); run(4, 20, 120, st); bad += run(23, 20, 7000, st) != 1; bad += run(23, 20, 300, st) != 0;   // 끊기면 다시
    run(-25, -25, 600, st); run(23, 20, 7000, st); cold_hold_init(&c, c.cold_flag, t); bad += run(23, 20, 7000, st) != 1; bad += run(23, 20, 300, st) != 0;   // 정전
    cold_hold_init(&c, 0, t); bad += run(NAN, 20, 600, st) != 0; run(-25, -25, 600, st); bad += run(NAN, 20, 9000, st) != 1; }
  printf("불합격 %d\n", bad); return bad;
}
