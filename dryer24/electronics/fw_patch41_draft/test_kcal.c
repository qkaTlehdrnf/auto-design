// 드럼 모터 상수 맞춤 (초안 35 후보, 빌드 값 DI_KCAL 1). 진짜 상수를 바꾼 모형에 drum_drive 를 그대로 붙임. 모형 값은 가정
#include "drum_drive.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int n, bad; static void ck(const char* s, float v, int ok) { n++; bad += !ok; printf("%s %s (%.3f)\n", ok ? "합격" : "불합격", s, (double)v); }
static DrumDrive d; static float w, integ, k, err, load, pk; static int jam;   // k: 진짜 상수 / 1.47, err: 역기전력 재기 오차
static void ms(float cmd) {
  drum_drive_1ms(&d, cmd, w, fabsf(w) * DM_KE * k * err, 120, 1);
  const float e = d.ref - w; integ += e * .0005f; const float iq = drum_drive_pi(&d, e * .02f, &integ); if (fabsf(iq) > pk) pk = fabsf(iq);
  const float tq = iq * 1.47f / 1.41421f * k; float a = tq; if (fabsf(w) > 1) a -= w > 0 ? load : -load; else a = fabsf(tq) > load ? tq - (tq > 0 ? load : -load) : 0;
  const float o = w; if (jam) w = 0; else { w += a / 1.1e-3f * 9.549f * .001f; if (o * w < 0 && fabsf(tq) < load) w = 0; if (fabsf(w) <= 1 && fabsf(tq) < load) w = 0; } }
static void go(uint32_t t, float c) { while (t--) ms(c); }
static void boot(float kk, float e) { memset(&d, 0, sizeof d); w = integ = pk = 0; k = kk; err = e; load = .79f; jam = 0; }
static float stall(float c) { jam = 1; pk = 0; go(3000, c); const float t = pk * 1.47f / 1.41421f * k; jam = 0; go(3000, 0); return t; }   // 걸린 채 내는 가장 큰 토크
int main(void) {
  boot(.861f, 1); load = 1.60f; go(3500, 46); ck("(확인) 안 잰 뜨거운 약한 페라이트 모터: 1.60 을 못 돌림", w, !d.mon.turning && pk <= 1.7001f);
  const float K[] = {.861f, .93f, 1, 1.05f, 1.129f}, E[] = {.96f, 1, 1.04f};
  for (int i = 0; i < 5; i++) for (int j = 0; j < 3; j++) { boot(K[i], E[j]); go(10000, 46); go(3000, 0); const float q = stall(-46); char s[99]; snprintf(s, 99, "상수 %.3f, 오차 %+.0f %%: 다음 기동 1.63~1.87 N·m, 1.85 A 안", K[i], (E[j] - 1) * 100); ck(s, q, q >= 1.63f && q <= 1.87f && pk <= 1.8501f); }
  boot(.861f, 1); go(10000, 46); go(3000, 0); load = 1.60f; go(3500, -46); ck("잰 뒤에는 1.60 을 돌림 (거꾸로)", w, d.mon.turning); load = .9f; go(1000, -46); ck("  정속에 닿으면 상한은 1.7 A 아래", d.i_max, d.i_max <= 1.7001f);
  boot(.861f, 1); go(10000, 46); pk = 0; load = 3; go(3000, 46); ck("도는 중 짐이 늘어도 1.7 A 까지만", pk, pk <= 1.7001f);
  boot(.78f, 1); go(10000, 46); ck("범위 밖 (0.78) 은 안 믿음", d.k, d.k == 0); go(3000, 0); stall(46); ck("  1.7 A", pk, pk <= 1.7001f);
  boot(1, NAN); go(10000, 46); ck("역기전력을 모르면 안 믿음", d.k, d.k == 0);
  boot(1.129f, 1); go(10000, 46); go(3000, 0); stall(46); ck("센 모터: 첫 시도는 낮춘 전류", pk, pk < 1.6f); stall(46); ck("  못 돌면 재시도는 1.7 A", pk, fabsf(pk - 1.7f) < .001f);
  boot(.861f, 1); go(10000, 46); go(1790000, 0); ck("29분 쉼: 아직 씀", d.k, d.k > 0); go(20000, 0); ck("  30분 넘으면 버림", d.k, d.k == 0);
  boot(.861f, 1); go(6000, 46); ck("정속 5초가 안 되면 아직 모름", d.k, d.k == 0);
  boot(1.129f, .81f / 1.129f); go(10000, 46); go(3000, 0); { const float q = stall(46); printf("  참고: 센 모터를 0.81 로 잘못 재면 %.2f N·m, 줄 힘 차 %.0f N\n", q, q / .01f); ck("잘못 재도 1.85 A 를 안 넘음", pk, pk <= 1.8501f); }
  printf("%d개 중 불합격 %d\n", n, bad); return bad != 0;
}
