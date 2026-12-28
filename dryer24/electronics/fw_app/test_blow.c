#include "blow_cmd.h"
#include <stdio.h>
#include <math.h>
static int bad, n; static void ck(const char* s, float a, float b) { n++; if (!(fabsf(a - b) < .002f * (1 + fabsf(b)))) { bad++; printf("불합격 %s %f %f\n", s, a, b); } }
int main(void) { ck("풍량", blow_cmd(100, 101.3f, 20, 1).q_m3h, BLOW_Q_SET); ck("식힘 60 %", blow_cmd(60, 101.3f, 20, 1).q_m3h, .6f * BLOW_Q_SET); ck("기준 밀도", blow_cmd(100, 101.3f, 20, 1).rho_ratio, 1); ck("2,000 m 45도", blow_cmd(100, 79.5f, 45, 1).rho_ratio, .7231f);
  ck("온도 고장", blow_cmd(100, 101.3f, NAN, 1).rho_ratio, blow_cmd(100, 101.3f, 45, 1).rho_ratio); ck("기압 고장", blow_cmd(100, NAN, 20, 1).rho_ratio, 1); ck("100 넘음", blow_cmd(150, 101.3f, 20, 1).q_m3h, BLOW_Q_SET); ck("음수", blow_cmd(-5, 101.3f, 20, 1).q_m3h, 0);
  ck("보정 0.95", blow_cmd(100, 101.3f, 20, .95f).q_m3h, BLOW_Q_SET / .95f); ck("보정 깨짐", blow_cmd(100, 101.3f, 20, NAN).q_m3h, BLOW_Q_SET);
  printf("송풍 지령 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
