// 압축기 전류 보호 시험 (전장 12-26). 고장 넣기: 구속, 결상, 10 % 씩 과부하, 전류 읽기 고장, 칩 재시작
#include "comp_prot.h"
#include "comp_guard.h"
#include <stdio.h>
#include <math.h>
#include <string.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static CompProt p; static float last;
static float run(float a, float b, float c, float sum, int on, int dc, float s) { const float r[3] = {a, b, c}; for (int k = 0; k < (int)(s * 1000); k++) if (comp_prot_1ms(&p, r, sum, (uint8_t)on, (uint8_t)dc)) return last = k * 0.001f; return last = -1; }
static void cool(float s) { const float r[3] = {0, 0, 0}; for (int k = 0; k < (int)(s * 1000); k++) comp_prot_1ms(&p, r, 0, 0, 0); }   // 끊긴 채 식힘
#define Z memset(&p, 0, sizeof p)
int main(void) {
  Z; ck("정상 최대 2.7 A 8시간", run(2.7f, 2.6f, 2.65f, 0, 1, 0, 28800) < 0);
  Z; ck("기동 4.5 A 8초 뒤 정상", run(4.5f, 4.5f, 4.5f, 0, 1, 0, 8) < 0 && run(2.7f, 2.7f, 2.7f, 0, 1, 0, 3600) < 0);
  Z; run(2.7f, 2.7f, 2.7f, 0, 1, 0, 1800); run(0, 0, 0, 0, 0, 0, 180); ck("3분 쉬고 다시 기동", run(4.5f, 4.5f, 4.5f, 0, 1, 0, 8) < 0);
  Z; ck("구속 4.5 A: 60초 안", run(4.5f, 4.5f, 4.5f, 0, 1, 0, 300) > 8 && last < 60 && p.trip == CP_OVERLOAD);
  Z; ck("구속 6 A: 약 2초", run(6, 6, 6, 0, 1, 0, 300) > 1.9f && last < 2.1f);
  Z; run(2.7f, 2.7f, 2.7f, 0, 1, 0, 1800); { float t = 0, a = 2.7f; for (int k = 0; k < 12; k++) { a *= 1.1f; const float d = run(a, a, a, 0, 1, 0, 600); if (d >= 0) { t = a; break; } } ck("10 % 씩 올림: 3.6 A 안에서 끊음", t > 3.2f && t <= 3.6f); }
  Z; ck("운전 중 한 상 빠짐 2초 안", run(3.0f, 3.0f, 0.02f, 0, 1, 0, 60) >= 0 && last < 2 && p.trip == CP_PHASE); ck("예열은 결상으로 안 봄", (memset(&p, 0, sizeof p), run(2.6f, 2.6f, 0, 0, 1, 1, 60) < 0));
  Z; ck("커넥터 빠짐", run(0.02f, 0.01f, 0.03f, 0, 1, 0, 60) >= 0 && last < 3 && p.trip == CP_OPEN);
  Z; ck("정상 최소 0.47 A, 차이 15 %", run(0.47f, 0.40f, 0.45f, 0, 1, 0, 3600) < 0);
  Z; ck("한 상 읽기가 치우침 (합이 0 이 아님)", run(2, 2, 2, 1.2f, 1, 0, 5) >= 0 && last < 0.2f && p.trip == CP_SENSOR); Z; ck("반대쪽 치우침", run(2, 2, 2, -1.2f, 1, 0, 5) >= 0 && last < 0.2f); Z; ck("NaN", run(NAN, 1, 1, 0, 1, 0, 5) >= 0 && p.trip == CP_SENSOR); Z; ck("합이 NaN", run(1, 1, 1, NAN, 1, 0, 5) >= 0);
  Z; ck("끈 동안 전류", run(1, 1, 1, 0, 0, 0, 5) >= 0 && p.trip == CP_SENSOR);
  Z; run(4.5f, 4.5f, 4.5f, 0, 1, 0, 300); comp_prot_ack(&p); ck("뜨거우면 안 풀림", p.trip == CP_OVERLOAD); cool(180); comp_prot_ack(&p); ck("3분 식으면 풀림", !p.trip);
  { float s = 0; int k = 0; for (; k < 5; k++) { const float d = run(4.5f, 4.5f, 4.5f, 0, 1, 0, 300); if (d < 8) break; s += d; cool(180); comp_prot_ack(&p); } ck("구속인 채 다섯 번 되풀이: 매번 끊음", k == 5 && s < 5 * 60); }
  { CompGuard g = {0}; Z; const float r[3] = {4.5f, 4.5f, 4.5f}; int on = 0, k = 0; for (; k < 300; k++) comp_guard_1ms(&g, 0, 0, 0); for (; k < 200000; k++) { const uint8_t t = comp_prot_1ms(&p, r, 0, (uint8_t)on, 0); on = comp_guard_1ms(&g, 45, 1, t ? CG_F_FAULT : 0); if (k > 400 && !on) break; if (k == 300) on = 1; } ck("구속인데 돈다고 잘못 봐도 전류로 끊고 알림", !on && k < 60000 && comp_guard_flag(&g, 45) == 1); }
  CurStat a = {7, {3, 4, 5}, 88, {2.71f, 0.42f, 0.06f}}, b; uint8_t f[CUR_LEN]; cur_pack(f, &a); ck("묶음", cur_unpack(f, &b) && b.seq == 7 && fabsf(b.a[0] - 2.71f) < .006f && fabsf(b.a[2] - .06f) < .006f && b.imb[2] == 5 && b.heat == 88);
  { int m = 0; for (int i = 0; i < 128; i++) { f[i / 8] ^= (uint8_t)(1 << i % 8); m += cur_unpack(f, &b); f[i / 8] ^= (uint8_t)(1 << i % 8); } ck("한 비트 틀림", !m); } a.a[1] = NAN; cur_pack(f, &a); ck("NaN 전류는 아주 큰 값", cur_unpack(f, &b) && b.a[1] > 600); { const float q[3] = {1, 1, 0.85f}; ck("상 차이 15 %", cp_imbalance(q) == 14 || cp_imbalance(q) == 15); }
  // 과열 정지는 이 칩이 혼자 (팬·RL78·통신과 상관없이)
  { IpmHot h = {0}; int k = 0; for (int i = 0; i < 100000; i++) ipm_hot_1ms(&h, 104.5f); ck("104.5 °C 는 안 끊음", !h.hot); for (; k < 5000 && !ipm_hot_1ms(&h, 105.5f); k++) {} ck("105 °C 넘으면 0.5초에 끊음", k >= 490 && k <= 510); for (int i = 0; i < 1000; i++) ipm_hot_1ms(&h, 90); ck("90 °C 에서 그대로", h.hot); ipm_hot_1ms(&h, NAN); ck("모르면 그대로", h.hot); ipm_hot_1ms(&h, 84); ck("85 °C 아래에서 풂", !h.hot); }
  printf("압축기 전류 보호 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
