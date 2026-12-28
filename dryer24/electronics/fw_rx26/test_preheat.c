#include "preheat_drive.h"
#include <stdio.h>
#include <math.h>
static int n, bad; static void ck(const char* s, int ok){ n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
// lost: 0 정상, 1~3 그 상 단선. gain: 전류 제어 고장 배율
static int run(Preheat* p, float ic, float r, int lost, float gain, int ms){
  for (int t = 0; t < ms; t++) { float x = p->i_cmd * gain, i[3] = { x, -x / 2, -x / 2 };
    if (lost == 1) i[0] = i[1] = i[2] = 0; if (lost == 2) { i[1] = 0; i[2] = -x; } if (lost == 3) { i[2] = 0; i[1] = -x; }
    preheat_drive_1ms(p, 1, ic, r, i); if (p->st >= PRE_TRIP_OVER) return t; } return -1; }
int main(void){
  ck("주파수", PWM_COMP_PREHEAT_HZ >= PWM_COMP_RUN_HZ);
  // 사양 2.0~3.0 Ω 선간 = 상 1.0~1.5. 구리 저항 +25 % (약 +64 K), 전류 오차 +5 % 까지 정상 동작에서 잘못 끊지 않는지
  for (float r = 1.0f; r <= 1.501f; r += .1f) { float ic = preheat_i_fixed(r), w = 1.5f * ic * ic * r;
    ck("한도", ic <= 4.0f && w <= 40.01f && w >= 23.9f); printf("상저항 %.1f: %.2f A %.0f W\n", r, ic, w);
    Preheat p = { 0 }; ck("정상 유지", run(&p, ic, r * 1.10f, 0, 1.05f, 20000) < 0 && p.st == PRE_HOLD);
    for (int l = 1; l <= 3; l++) { Preheat q = { 0 }; int t = run(&q, ic, r, l, 1, 5000); ck("단선", q.st == PRE_TRIP_OPEN && t < 1500 && q.i_cmd == 0); }
    Preheat q = { 0 }; int t = run(&q, ic, r, 0, 1.6f, 8000); ck("과전류", q.st == PRE_TRIP_OVER && t < 3100); }
  Preheat p = { 0 }; float z[3] = { 0 }, nn[3] = { NAN, NAN, NAN }; run(&p, 4, 1.2f, 0, 1.6f, 8000);
  float iz = 0; for (int t = 0; t < 5000; t++) { preheat_drive_1ms(&p, 1, 4, 1.2f, z); iz += p.i_cmd; } ck("차단 뒤 스스로 다시 안 켬", iz == 0);
  preheat_drive_1ms(&p, 0, 4, 1.2f, z); ck("허가 끄면 즉시 0", p.st == PRE_OFF && p.i_cmd == 0);
  Preheat q = { 0 }; run(&q, 4, 1.2f, 0, 1, 3000); for (int t = 0; t < 1100; t++) preheat_drive_1ms(&q, 1, 4, 1.2f, nn); ck("NaN 차단", q.st >= PRE_TRIP_OVER);
  Preheat s = { 0 }; run(&s, 4, 1.2f, 0, 1, 500); float mx = s.i_cmd; ck("2초 경사", fabsf(mx - 1.0f) < .01f);
  Preheat u = { 0 }; run(&u, 9, 1.0f, 0, 1, 2500); ck("상한 4.0", u.i_cmd == 4.0f);
  Preheat v = { 0 }; run(&v, 0, 1.2f, 0, 1, 2500); ck("상수 없으면 예열 안 함", v.i_cmd == 0 && preheat_i_fixed(0) == 0 && preheat_i_fixed(NAN) == 0);
  printf("예열 전류 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
