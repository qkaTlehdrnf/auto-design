#include <stdio.h>
#include <string.h>
#include <math.h>
#include "relay_hold.h"
static int n, bad; static void ck(const char* m, int x) { n++; if (!x) bad++; printf("%s %s\n", x ? "합격" : "불합격", m); }
static RelayHold r; static uint32_t t = 100; static uint8_t p; static float v24 = 24, vb = 0, pk = 325; static uint8_t ac = 1, want = 1;
static void go(int ms) { while (ms--) { t++; p = rh_step(&r, t, want, ac, v24, vb, pk); } }
int main(void) {
  go(1000); ck("버스가 비었으면 안 붙임", !p); vb = 320; go(200); ck("  다 차도 0.3초 기다림", !p); go(150); ck("  붙일 때 전전압", p == 100); go(300); ck("  그 뒤 50 %", p == RH_HOLD_PCT);
  v24 = 21; go(1); ck("24 V 가 21 V 로: 바로 전전압", p == 100); go(500); ck("  계속 전전압", p == 100); v24 = 24; go(100); ck("  돌아와도 0.2초는 전전압", p == 100); go(200); ck("  다시 50 %", p == RH_HOLD_PCT);
  ac = 0; go(30); ck("30 ms 깜박임: 안 놓음", p); ac = 1; go(10); ac = 0; go(45); ck("40 ms 넘게 끊기면 놓음", !p); vb = 150; ac = 1; go(2000); ck("  전기가 돌아와도 버스가 비어 있으면 안 붙임 (돌입 전류)", !p); vb = 320; go(310); ck("  다 찬 뒤 다시 전전압부터", p == 100);
  go(500); v24 = 17; go(1); ck("24 V 가 17 V: 바로 놓음", !p); v24 = 19.5f; go(1000); ck("  19.5 V 에서는 다시 안 붙임", !p); v24 = NAN; go(5); ck("값을 못 읽으면 놓음", !p);
  { int e = 0; memset(&r, 0, sizeof r); want = 1; for (int d = 1; d < 400; d += 7) { v24 = 24; vb = 320; ac = 1; go(1000); ac = 0; for (int k = 0; k < d; k++) { vb -= 1.5f; if (vb < 0) vb = 0; go(1); } ac = 1; for (int k = 0; k < 3; k++) { go(1); if (p && vb < 325 * .75f) e++; } } ck("끊긴 시간 1~400 ms: 버스가 25 % 넘게 빠진 채 붙어 있지 않음", !e); }
  t = 0xFFFFFFFFu - 300u; memset(&r, 0, sizeof r); v24 = 24; vb = 320; go(1200); ck("시계가 넘어가도 같음", p == RH_HOLD_PCT);
  want = 0; go(1); ck("끄라면 바로 놓음", !p); printf("릴레이 유지 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
