#include "hz_guard.h"
#include <stdio.h>
#include <math.h>
static HzGuard g; static int n, bad; static float r;
static void go(float s, float cmd, float est, float rip) { for (int k = 0; k < (int)(s * 1000); k++) r = hz_guard_1ms(&g, cmd, est + rip * sinf(6.2832f * 55.7f * k / 1000.f)); }
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (%.2f Hz)\n", ok ? "합격" : "불합격", s, r); }
int main(void) {
  go(600, 55.7f, 55.9f, 1.0f); ck("정상: 제어 오차 +0.2, 한 바퀴 출렁임 ±1", r > 55.6f && !g.trips);
  go(3, 55.7f, 57.5f, 0); go(20, 55.7f, 55.7f, 0); ck("부하가 풀려 3 초 넘침: 그대로", r > 55.6f && !g.trips);
  go(9.5f, 55.7f, 57.0f, 0); ck("9.5 초까지는 그대로", r > 55.6f); go(2, 55.7f, 57.0f, 0); ck("10 초 이어지면 49 Hz", r == 49.0f && g.trips == 1);
  go(60, 55.7f, 49.0f, 0); ck("  내려간 뒤 다시 안 올림", r == 49.0f); go(5, 45, 45, 0); ck("  낮은 지령은 그대로 따름", r == 45.0f);
  go(1, 0, 0, 0); ck("멈춤", r == 0); go(5, 55.7f, 55.7f, 0); ck("  다시 기동하면 풀림, 횟수는 남음", r > 55.6f && g.trips == 1);
  go(5, 55.7f, NAN, 0); ck("추정값이 숫자가 아니어도 지령을 망치지 않음", r > 55.6f);
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
