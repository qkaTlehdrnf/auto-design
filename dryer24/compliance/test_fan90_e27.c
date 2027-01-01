// 인증 215절: 90분 돈 보조 팬이 멈추면 회전 신호만으로 (응축 온도 없이) 고장이 잡히는지. gcc -std=gnu99 -I. test_fan90_e27.c aux_mon.c -lm
// rl78_app.c 223줄이 ax.fault 를 hp_log.aux_bad (E27) 로 옮김. 입력에 온도가 없음
#include "aux_mon.h"
#include <stdio.h>
#include <string.h>
int main(void) { int bad = 0; for (int st = 1; st <= 2; st++) { AuxMon a; memset(&a, 0, sizeof a); uint32_t t = 1000, t0;
    for (; t < 5401000u; t += 100) aux_mon_step(&a, t, st, 5);
    const int f0 = a.fault; t0 = t; while (!a.fault && t - t0 < 300000u) { t += 100; aux_mon_step(&a, t, st, 0); }
    const int ok = !f0 && a.fault && t - t0 <= 60000u; bad += !ok; printf("%s 단 %d: 90분 고장 %d, 멈춘 뒤 %.1f초에 고장\n", ok ? "합격" : "불합격", st, f0, (t - t0) / 1000.0); }
  return bad; }
