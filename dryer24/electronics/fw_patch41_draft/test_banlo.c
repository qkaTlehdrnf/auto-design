// 41판 초안 37: 더운 방에서 회전수를 끝까지 묶는 상한의 바닥 40 Hz (법률·인증 354절·QA). hp_step 을 바로 돌림 (1초)
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int n, bad; static void ck(const char* s, float v, int ok) { n++; bad += !ok; printf("%s %s (%.2f)\n", ok ? "합격" : "불합격", s, v); }
static HpCtrl c; static HpOut o; static uint32_t t; static float tc, Lo[400]; static int nl; static uint32_t Lt[400];
// 응축 온도 = 28.2 Hz 의 값 + 한 Hz 에 k K, 시간 상수 60초
static void run(float base, float k, float late_drop, int min) { nl = 0; for (int i = 0; i < min * 60; i++) { HpIn in; memset(&in, 0, sizeof in); t += 1000; in.t_ms = t; in.door_closed = 1; in.door2 = 1; in.hp_switch_ok = 1; in.start_pressed = i >= 6 && i < 9; if (i < 3) in.door_closed = in.door2 = 0;
    const float g = base + (o.comp ? (c.hz - 28.2f) * k : -18) - (i > 1500 ? late_drop : 0); tc += (g - tc) / 60.f; in.t_cond = tc; in.t_drum_in = o.comp ? 52 : 43; in.t_drum_out = 44; in.t_dis = 75; in.t_hs = 60; in.v_in = 230; in.t_amb = 43; in.moist_pct = 50; in.fan_rpm = 2750; in.filter_in = 255;
    const float h0 = c.hz; hp_aux_running(1); hp_step(&c, &in, &o); if (c.hz != h0 && nl < 400) { Lo[nl] = c.hz; Lt[nl++] = (uint32_t)i; } } }
int main(void) {
  // 43 °C: 40 Hz 에서 처음에만 62 °C 를 넘음
  memset(&hp_log, 0, sizeof hp_log); hp_init(&c, PRG_COTTON); tc = 43; run(55.5f, .62f, 2.2f, 120); int j = -1, up = -1, jump = 0; float mn = 99; for (int i = 0; i < nl; i++) { printf("  %5.1f분 %.1f Hz\n", Lt[i] / 60.f, Lo[i]); if (i && Lo[i] < Lo[i - 1] && Lt[i] > 600) j = i; }
  for (int i = 1; i < nl; i++) { const float d = Lo[i] - Lo[i - 1]; if (d > 0 && Lt[i] - Lt[i - 1] < 60 && Lt[i] > 600) jump++; if (j >= 0 && i > j && d > 0 && up < 0) up = (int)(Lt[i] - Lt[j]); if (Lt[i] > 600 && Lo[i] < mn) mn = Lo[i]; }
  ck("62 °C 에서 바로 줄이기는 바닥과 상관없이 32.6 까지", mn, j >= 0 && mn < 33); ck("묶인 뒤 바로 올리지 않음: 내려간 뒤 오르기까지 초", (float)up, up >= 300); ck("1분 안에 도로 오른 일", (float)jump, !jump); ck("끝에는 40 Hz", c.hz, fabsf(c.hz - 40) < .2f);
  // 40 Hz 에서 늘 62 °C 를 조금 넘음: 끝없이 오르내리지 않음
  memset(&hp_log, 0, sizeof hp_log); hp_init(&c, PRG_COTTON); tc = 43; o.comp = 0; run(55.5f, .62f, 0, 240); { int m = 0, late = 0; for (int i = 0; i < nl; i++) { int k = 0; for (int q = i; q < nl && Lt[q] < Lt[i] + 3600; q++) k++; if (Lt[i] > 600 && k > m) m = k; if (Lt[i] > 3600) late++; printf("  %5.1f분 %.1f Hz\n", Lt[i] / 60.f, Lo[i]); } ck("기동 10분 뒤 한 시간에 회전수 바뀜", (float)m, m <= 6); ck("한 시간 뒤로는 안 바뀜, 32.6 Hz", (float)late, !late && fabsf(c.hz - 32.6f) < .2f); }
  // 64 °C 잠금에는 안 걸림
  memset(&hp_log, 0, sizeof hp_log); hp_init(&c, PRG_COTTON); tc = 43; o.comp = 0; run(62.5f, .9f, 0, 120); ck("28.2 Hz 에서도 62.5 °C: 40 으로 안 올라감", c.hz, c.hz < 33);
  printf("묶는 상한의 바닥 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
