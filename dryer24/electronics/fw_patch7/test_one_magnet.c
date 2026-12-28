// 자석이 하나만 남은 정상 제품: 거짓 E22 가 없어야 함 (QA 12-26: 정역 전환 100회). 실제 회전은 지령의 90~100 %
#include "drum_hall.h"
#include <stdio.h>
#include <math.h>
int main(void) { float R[] = {20,25,28,30,35,46,50}; int bad = 0, n = 0;
  for (int r = 0; r < 7; r++) for (int s = 0; s < 3; s++) for (int a = 0; a < 5; a++) for (int m = 1; m <= 2; m++) { DrumHall d; drum_hall_init(&d); float w = 0, th = a*.2f, act = R[r]*(.9f+.05f*s); uint32_t e = 0; uint8_t ne = 0, f = 0;
    for (uint32_t t = 0; t < 50u*276000u && !f; t += 20) { uint32_t p = t % 276000u; uint8_t dir = p < 240000u ? 1 : p < 243000u ? 0 : p < 273000u ? 2 : 0; float tg = dir ? act : 0, l = act*.02f; w += tg-w > l ? l : tg-w < -l ? -l : tg-w;
      float o = th; th += w/60.f*.02f*(float)m; if (floorf(o) != floorf(th)) { e = t; ne = 1; } if (th > 1000) th -= 1000; if (t % 100u == 0) { f = drum_hall_step(&d, t, dir, R[r], ne, e, 1); ne = 0; } }
    n++; if (f) { bad++; printf("거짓 E%d: %.0f rpm x %.2f 자석 %d\n", f, R[r], act/R[r], m); } }
  { uint32_t mx = 0; int miss = 0; for (uint32_t tb = 200000; tb < 276000; tb += 137) { DrumHall d; drum_hall_init(&d); float w = 0, th = 0; uint32_t e = 0; uint8_t ne = 0, f = 0; uint32_t t = 0;
      for (; t < 400000u && !f; t += 20) { uint32_t p = t % 276000u; uint8_t dir = p < 240000u ? 1 : p < 243000u ? 0 : p < 273000u ? 2 : 0; float tg = dir && t < tb ? 46.f : 0; w += (tg-w)*.1f; float q = th; th += w/60.f*.02f; if (floorf(q) != floorf(th)) { e = t; ne = 1; } if (t % 100u == 0) { f = drum_hall_step(&d, t, dir, 46.f, ne, e, 1); ne = 0; } }
      if (!f) miss++; else if (t - tb > mx) mx = t - tb; }
    n++; if (miss || mx > 15000u) bad++; printf("자석 하나 + 벨트 끊김 (46 rpm): 놓침 %d, 최악 %.1f s\n", miss, mx/1000.f); }
  printf("자석 하나 시험 %d, 거짓 %d\n", n, bad); return bad != 0; }
