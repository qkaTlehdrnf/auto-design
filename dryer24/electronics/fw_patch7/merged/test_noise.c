// QA 12-26: 드럼은 묶였고 모터는 도는데 잡음이 홀 신호처럼 들어옴 / 정상 회전에 잡음 한 번 / 벨트 끊김 최악 시간 (한도 20 s)
#include "drum_hall.h"
#include <stdio.h>
#include <math.h>
static uint32_t rs = 7; static float rnd(void) { rs = rs*1664525u + 1013904223u; return (float)(rs >> 8) / 16777216.f; }
static uint8_t dir_at(uint32_t p) { return p < 240000u ? 1 : p < 243000u ? 0 : p < 273000u ? 2 : 0; }
int main(void) { int bad = 0, n = 0; float R[] = {20, 28, 35, 46, 50};
  // 1) 핀 단계 + 판정 단계: 드럼 묶임, 버스트 15 ms/300 ms (읽을 때 켜짐으로 보일 확률 q) + 1 s 마다 정전기 2 ms, 자석 폭 8 ms
  { float Q[] = {.1f, .3f, .5f}; for (int k = 0; k < 3; k++) { DhPin p = {0}; int c = 0, late = 0; uint32_t mx = 0; for (int s = 0; s < 20; s++) { DrumHall d; drum_hall_init(&d); uint32_t e = 0, t = 0; uint8_t ne = 0, f = 0;
      for (; t < 600000u && !f; t++) { uint8_t a = t % 300u < 15u ? rnd() < Q[k] : t % 1000u >= 500u && t % 1000u < 502u; if (drum_hall_pin_1ms(&p, a)) { e = t; ne = 1; c++; } if (t % 100u == 0) { f = drum_hall_step(&d, t, 1, 46.f, ne, e, 1); ne = 0; } } if (t > mx) mx = t; late += t > 20000u; }
    n++; if (DH_GAP_CHECK && k == 0 && late) bad++; printf("버스트+정전기 (겹침 %.0f %%): 핀 통과 %d, 멈춤 최악 %.1f s, 20 s 넘음 %d/20\n", Q[k]*100, c, mx/1000.f, late); }
    DhPin q = {0}; int m = 0; for (uint32_t t = 0; t < 652u*100u; t++) m += drum_hall_pin_1ms(&q, t % 652u < 8u); n++; if (m != 100) { bad++; printf("자석 신호 놓침 %d\n", 100-m); } }
  // 2) 핀 단계를 지났다고 치고 판정 단계만: 고정 간격 / 무작위 잡음
  for (int r = 0; r < 5; r++) for (int k = 0; k < 9; k++) { float T = 30000.f/R[r]; float G[] = {20, 100, 300, .5f*T, 1000, T, 0, 0, 0}; DrumHall d; drum_hall_init(&d); uint32_t e = 0, nx = 100; uint8_t ne = 0, f = 0; uint32_t t = 0;
    float mean = k == 6 ? 100 : k == 7 ? 300 : T; for (; t < 240000u && !f; t += 1) { if (t >= nx) { e = t; ne = 1; nx = t + 1 + (uint32_t)(k < 6 ? G[k] : -mean*logf(1.f-rnd()*.9999f)); } if (t % 100u == 0) { f = drum_hall_step(&d, t, 1, R[r], ne, e, 1); ne = 0; } }
    const char* nm[] = {"20 ms","100 ms","300 ms","예상의 절반","1 s","예상과 같음","무작위 100 ms","무작위 300 ms","무작위 예상 평균"}; n++;
    int expect = DH_GAP_CHECK && k < 4; if (expect && !f) { bad++; printf("불합격: "); } if (!f || k >= 6) printf("%2.0f rpm 잡음 %s: %s %.1f s\n", R[r], nm[k], f ? "멈춤" : "4분 안에 못 멈춤", t/1000.f); }
  // 3) 정상 회전 + 가끔 잡음 한 번 (평균 60 s 마다)
  for (int r = 0; r < 5; r++) for (int m = 1; m <= 2; m++) { int f_n = 0; for (int s = 0; s < 40; s++) { DrumHall d; drum_hall_init(&d); float w = 0, th = rnd(); uint32_t e = 0; uint8_t ne = 0, f = 0; for (uint32_t t = 0; t < 5u*276000u && !f; t += 10) { uint8_t dir = dir_at(t % 276000u); float tg = dir ? R[r]*(.9f+.05f*(float)(s%3)) : 0, o = th; w += (tg-w)*.05f; th += w/60.f*.01f*(float)m; if (floorf(o) != floorf(th) || rnd() < 10.f/60000.f) { e = t; ne = 1; } if (t % 100u == 0) { f = drum_hall_step(&d, t, dir, R[r], ne, e, 1); ne = 0; } } f_n += f != 0; }
    n++; if (m == 2 && f_n) bad++;   /* 자석 하나 + 잡음은 고장 두 개가 겹친 것 */ if (f_n) printf("정상 + 가끔 잡음 %.0f rpm 자석 %d: 거짓 %d/40\n", R[r], m, f_n); }
  // 4) 끊김에서 판정까지 최악
  for (int r = 0; r < 5; r++) for (int m = 1; m <= 2; m++) { uint32_t mx = 0; int miss = 0; for (uint32_t tb = 200000; tb < 276000; tb += 137) { DrumHall d; drum_hall_init(&d); float w = 0, th = (float)(tb%7)/7.f; uint32_t e = 0, t = 0; uint8_t ne = 0, f = 0;
      for (; t < 500000u && !f; t += 20) { uint8_t dir = dir_at(t % 276000u); float tg = dir && t < tb ? R[r]*.95f : 0, o = th; w += (tg-w)*.1f; th += w/60.f*.02f*(float)m; if (floorf(o) != floorf(th)) { e = t; ne = 1; } if (t % 100u == 0) { f = drum_hall_step(&d, t, dir, R[r], ne, e, 1); ne = 0; } } if (!f) miss++; else if (t-tb > mx) mx = t-tb; }
    n++; if (miss || mx > 20000u) bad++; printf("끊김 %2.0f rpm 자석 %d: 최악 %.1f s, 놓침 %d\n", R[r], m, mx/1000.f, miss); }
  printf("잡음 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
