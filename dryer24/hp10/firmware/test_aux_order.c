// 응축 온도로 켜는 보조 팬의 순서 (QA·법률 LAW-31 12-27): 고침: 64 °C 에 한 번 닿으면 28.2 Hz + 팬 고속을 끝까지, 다시 올림은 분당 1 Hz 이하, 상한 45 Hz
#include "hp_ctrl.c"   // 문턱 상수를 직접 읽어 견줌 (QA 시험 1)
#include <math.h>
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad; static uint32_t t_dn, t_hz; static int fast; static float tc = 45, room = 23;
static float hz0; static uint8_t f0; static uint32_t t_f; static int down, upfan, quick, chg, maxf, stops;   // down: 팬이 켜진 채 회전수가 내려감, upfan: 팬이 켜진 채 올라감
static void go(float sec, int door, int start) { for (int k = 0; k < (int)(sec * 2); k++) { t += 500; memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 45; in.t_cond = tc; in.t_dis = 70; in.t_hs = 50; in.v_in = 230; in.t_amb = room; in.t_drum_out = 40; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40;
    in.door_closed = in.door2 = door; in.start_pressed = start && k < 4; hp_step(&c, &in, &o); if (o.comp && hz0 > 0) { if (f0 && o.aux_fan && !s_oil_x && o.comp_hz < hz0 - .1f && tc < 64) down++; if (o.aux_fan && o.comp_hz > hz0 + .1f) upfan++; }
    if (o.aux_fan > f0 && room < 35 && o.comp_hz > 28.3f) down++;                               // 가장 낮은 점이 아닌데 켜지거나 세짐
    if (o.aux_fan != f0) { chg++; if (t_f && o.comp && o.aux_fan < f0 && t - t_f < 180000u) quick++; t_f = t; } if (hz0 > 0 && !o.comp) stops++; if (o.aux_fan > maxf) maxf = o.aux_fan; if (o.comp && hz0 > 0 && fabsf(o.comp_hz - hz0) > .1f) { if (o.aux_fan && s_drop && !hp_oil_run() && o.comp_hz > hz0 && (t - t_hz) < (uint32_t)((o.comp_hz - hz0) * 59000)) fast++; t_hz = t; } hz0 = o.comp ? o.comp_hz : 0; f0 = o.aux_fan; } }
static void run(float min) { tc = 45; go(5, 0, 0); hp_init(&c, PRG_COTTON); go(5, 0, 0); go(5, 1, 0); go(min * 60, 1, 1); fast = down = upfan = quick = chg = maxf = stops = 0; }
static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s (응축 %.1f, %.1f Hz, 팬 %d)\n", ok ? "합격" : "불합격", s, tc, o.comp_hz, o.aux_fan); }
int main(void) {
  ck("상수: 팬 문턱이 모든 응축 감속 문턱보다 낮지 않음", AUX_TC_HI >= TC_TARGET && AUX_TC_HI >= TC_TARGET - 2.0f && AUX_TC_HI >= hp_param.tc_warm_end && AUX_TC_HI < SOFT_HP_PT_C);
  for (int w = 0; w < 2; w++) for (int hold = 20; hold <= 600; hold += 290) {
    run(15); if (w) { tc = 61; go(120, 1, 0); tc = 55; go(1200, 1, 0); } ck(w ? "데우기 뒤 45 Hz 에서" : "데우기 55.7 Hz 에서", w ? fabsf(o.comp_hz - 45) < .1f : o.comp_hz > 55 && !o.aux_fan); fast = down = 0; float at = 0, h62 = 0; for (tc = 58; tc < 65.9f; tc += .5f) { go(hold, 1, 0); if (tc == 63.5f) h62 = o.comp_hz; if (!at && o.aux_fan) at = tc; }
    ck("  58 -> 65.5 C: 감속이 먼저, 64 C 에서 28.2 Hz 와 팬 고속이 함께", !down && at == 64 && o.aux_fan == 2 && o.comp_hz < 28.3f && h62 < 45); int off = 0; for (tc = 65.5f; tc > 50; tc -= .5f) { go(hold > 200 ? 200 : hold, 1, 0); off |= o.aux_fan != 2; } tc = 50; go(3600, 1, 0);
    ck("  내려가도 팬 고속 그대로, 회전수는 분당 1 Hz 이하로 45 Hz 까지만", !off && o.aux_fan == 2 && !fast && (hold < 300 ? fabsf(o.comp_hz - 45) < .1f : o.comp_hz < 45.1f)); }   // 62 C 위에 10분 넘게 머문 경우는 상한이 더 낮음
  run(15); tc = 64.1f; go(1, 1, 0); tc = 57; { float h[3] = {0}; const uint32_t a = t; for (int k = 0; k < 2400; k++) { const float b = o.comp_hz; go(1, 1, 0); if (o.comp_hz > b + .1f) for (int j = 0; j < 3; j++) if (!h[j]) { h[j] = (t - a) / 60000.f; break; } } printf("  강하 뒤 28.2 -> 32.6 -> 40 -> 45 Hz: %.1f, %.1f, %.1f 분\n", h[0], h[1], h[2]); ck("한 번 닿으면 바로 내리고 17분에 걸쳐 45 Hz", h[0] > 4.3f && h[1] > 11.5f && h[2] > 16.4f && !fast); }
  run(15); for (int k = 0; k < 600; k++) { tc = 58 + 4 * sinf(k * .05f); go(20, 1, 0); } ck("응축 최고 62 C: 팬이 한 번도 안 켜짐", !maxf && !stops);
  run(15); tc = 66.2f; go(1, 1, 0); ck("한 번에 66.2 C: 바로 정지", !o.comp); tc = 58; go(2000, 1, 0); ck("  다시 돎, 상한 45 Hz 와 팬 고속", o.comp && o.aux_fan == 2 && fabsf(o.comp_hz - 45) < .1f);
  // "끝까지" 잠금은 튐이 아닐 때만 (인증 12-27)
  run(5); tc = 64.5f; go(20, 1, 0); { const int d = s_drop; tc = 50; go(4500, 1, 0); ck("기동 튐 20초: 바로 28.2 Hz + 팬, 식으면 10분 뒤 팬 끄고 데우기 55.7 Hz 로 돌아감", d == 1 && !o.aux_fan && !s_drop && o.comp_hz > 55 && !c.warm_done); }
  run(5); tc = 64.5f; go(5, 1, 0); tc = 58; go(1500, 1, 0); { const int d = s_drop; tc = 64.2f; go(3, 1, 0); ck("  10분 뒤 두 번째로 닿음: 끝까지 잠금", d == 1 && s_drop == 2); tc = 45; go(3600, 1, 0); ck("  식어도 끝까지 팬 고속과 45 Hz", o.aux_fan == 2 && fabsf(o.comp_hz - 45) < .1f); }
  run(15); tc = 64.0f; go(.5f, 1, 0); ck("10분 뒤 64 C 에 닿음: 기다림 없이 끝까지 잠금", s_drop == 2 && o.comp_hz < 28.3f && o.aux_fan == 2);
  run(25); tc = 62.05f; go(DN_LOCK_N * 100, 1, 0); { const float a1 = o.comp_hz; tc = 57; go(1500, 1, 0); const float a2 = o.comp_hz; tc = 62.05f; go(5, 1, 0); tc = 50; go(5400, 1, 0); printf("  62.05 C 한 번 %.1f, 다시 %.1f, 두 번째 뒤 %.1f Hz\n", a1, a2, o.comp_hz); ck("62 C 감속 두 번째: 그때 점 바로 아래가 끝까지 상한, 팬은 안 켬", o.comp_hz < a2 - .1f && s_ban > 0 && !maxf); }
  // 62 °C 감속만 되풀이 (5 kg, 되돌아온 바람): 45 Hz 에서 63 °C 가 되는 기계
  run(15); { int ch = 0; float b = o.comp_hz; for (int k = 0; k < 14000; k++) { const float eq = 58 + (o.comp_hz - 40) * 1.1f; tc += (eq - tc) / 40; go(1, 1, 0); if (fabsf(o.comp_hz - b) > .1f) ch++; b = o.comp_hz; } printf("  4시간에 회전수 %d번 바뀜, 끝 %.1f Hz\n", ch, b); ck("62 C 감속만 있는 운전: 10번 이하, 다시 실패한 점은 안 씀", ch <= 10 && !maxf && s_ban > 0); }
  run(15); tc = 64.5f; go(5, 1, 0); hp_init(&c, PRG_COTTON); tc = 45; go(5, 0, 0); go(5, 1, 0); go(900, 1, 1); ck("다음 운전은 잠금 없이 시작", !o.aux_fan && o.comp_hz > 55);
  // 오일 회수: 실내 센서 고장이면 내내 28.2 Hz
  run(1); room = NAN; int oil = 0, was = 0, e = 0; uint32_t t1 = 0; const uint32_t ts = t; for (int k = 0; k < 5700; k++) { tc = 50; go(1, 1, 0); if (hp_oil_run() && !was) { oil++; if (!t1) t1 = t - ts; if (o.comp_hz > 45.1f) e++; } was = hp_oil_run(); } printf("  첫 회수 %.0f분 뒤\n", t1 / 60000.0); ck("28.2 Hz 가 90분 이어지고 60 C 아래면 오일 회수 한 번 (한도 120분, 가정)", oil == 1 && !e && t1 > 89 * 60000u && t1 < 93 * 60000u); go(300, 1, 0); ck("  2분 뒤 28.2 Hz 로", o.comp_hz < 28.3f);
  run(3); tc = 64.2f; go(3, 1, 0); oil = was = 0; for (int k = 0; k < 6000; k++) { tc = 57; go(1, 1, 0); if (hp_oil_run() && !was) oil++; was = hp_oil_run(); } ck("강하 뒤 팬이 도는 동안에도 60 C 아래면 회수", oil >= 1 && o.aux_fan == 2 && !hp_oil_stops());
  hp_log.soft_hp_trips = 0; c.soft_hp = 0; run(1); oil = 0; { const uint32_t tb = t; uint32_t ts2 = 0, tr = 0; for (int k = 0; k < 7600; k++) { tc = 62.8f; const int w0 = o.comp; go(1, 1, 0); if (w0 && !o.comp && !ts2) ts2 = t; if (!w0 && o.comp && ts2 && !tr) tr = t; oil += hp_oil_run(); } printf("  응축 62.8 C 가 이어짐: %.0f분에 멈춤, %.1f분 쉼\n", (ts2 - tb) / 60000.0, (tr - ts2) / 60000.0);
    ck("60 C 위로만 이어지면 회전수를 안 올리고 한도 전에 한 번 멈췄다 켬", !oil && ts2 && ts2 - tb < 119 * 60000u && tr - ts2 >= 179000u && hp_oil_stops() == 1); ck("  SW 고압 정지로 안 셈", !c.soft_hp && hp_log.soft_hp_trips == 0 && o.error == ERR_NONE); }
  run(1); oil = was = 0; for (int k = 0; k < 7600; k++) { tc = o.comp_hz > 40 ? 64.3f : 57; go(1, 1, 0); if (hp_oil_run() && !was) oil++; was = hp_oil_run(); } printf("  올리면 64 C 에 닿음: 시도 %d번, 멈춤 %d번\n", oil, hp_oil_stops()); ck("  64 C 에 닿으면 끊고, 그래도 안 되면 한 번 멈췄다 켬", oil >= 1 && oil < 12 && hp_oil_stops() == 1);
  // 느린 기동 (QA·법률): 켜기 직전 응축 35 °C 이상이면 45 Hz 까지 5분, 올리는 도중의 온도로는 안 바뀜
  for (int w = 0; w < 4; w++) { const float a0 = w == 1 || w == 2 ? 36 : 25, a1 = w == 2 ? 25 : w == 3 ? 50 : a0; float t0 = -1, t45 = -1; room = 23; tc = a0; go(5, 0, 0); hp_init(&c, PRG_COTTON); go(5, 0, 0); go(5, 1, 0); for (int k = 0; k < 900; k++) { tc = t0 < 0 ? a0 : a1; go(1, 1, k < 2); if (o.comp_hz > 0 && t0 < 0) t0 = t; if (o.comp_hz > 44.9f && t45 < 0) t45 = t; } const float m = (t45 - t0) / 60000;
    printf("  켤 때 응축 %.0f, 올리는 동안 %.0f C: 45 Hz 까지 %.1f분\n", a0, a1, m); ck("느린 기동 표는 켜기 직전에 한 번만 고름", w == 1 || w == 2 ? m > 4.9f && m < 5.1f : m > 1.4f && m < 1.6f); }
  room = 40; run(1); for (int k = 0; k < 300; k++) { tc = 57; go(20, 1, 0); } ck("40 C 방: 처음부터 팬 고속, 45 Hz 까지 (32판)", o.aux_fan == 2 && fabsf(o.comp_hz - 45.0f) < .1f && !hp_oil_run());
  printf("전체 %d, 불합격 %d\n", n, bad); return bad != 0; }
