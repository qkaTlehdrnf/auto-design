// 냉매 누설 의심 (E31) 때 멈춤과 환기, 보조 팬 고장 (E27) 표시 (전장 12-27). 전원·모터 모형은 test_h63.c 에서 빌림. 원본 머리말: 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "rl78_app.h"
#include "ntc_plant.h"
#include "ntc_conv.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static int sch, fit = 1, stuck, stl, svx, s57, lowstop, histop; static float tamb = 23; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), 1);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.hp_switch_ok = 1; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? 28.f * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, 55) && !(rxfirst && noff > 500)) in.frame = f;
  in.moist_pct = 60; if (sch) { in.arm_remote_btn = in.arm_sched_btn = 1; in.delay_min = 30; in.delay_local = 1; } in.st_level = (uint8_t)stl; in.svc_aux = (uint8_t)svx; in.svc_h57_clr = (uint8_t)s57; in.aux_fit = fit; { static float ph; ph += (o.hp.aux_fan == 2 ? 2400 * !histop : o.hp.aux_fan && !lowstop ? 1300 : 0) * AUX_PPR / 60.f * .05f * !stuck; in.aux_pulses = (uint16_t)ph; ph -= in.aux_pulses; } in.r_drum_in = inv(o.hp.comp ? 58 : 30, 0); in.r_fire = inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  app_step(&a, &in, &o); if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; app_init(&a, PRG_COTTON); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(600000, 1, 1, 0); }

static int show(void) { return code_show(o.hp.error, o.hp.err_detail, o.hp.state == ST_FAULT, 0, 0, o.hp.warn_hot, o.hp.warn_lint, o.hp.blow_only, o.hp.warn_filter, o.hp.warn_sponge); }
int main(void) {
  rxfirst = loose = 0; t = 1000; int e;
#define START go(3000, 1, 0, 0); go(1000, 1, 1, 0); go(300, 1, 1, 1); go(200000, 1, 1, 0)
  begin(); START; ck("운전 중", 0, o.hp.comp && o.hp.fan_pct && o.hp.drum_dir + 1 && !hp_log.refc);
  hp_refc_fail(&a.m.c); go(100, 1, 1, 0); ck("E31 이면 한 주기 안에 모두 섬", 0, !o.hp.comp && !o.hp.fan_pct && !o.hp.drum_dir && !o.hp.pump && !o.hp.preheat); ck("  보조 팬 최대", 0, o.hp.aux_fan == 2); ck("  화면 번호 31", 0, o.hp.error == ERR_SENSOR && o.hp.err_detail == ERRD_REFC);
  { int up = 0, on = 0, was = o.alarm_refc; for (int k = 0; k < 240; k++) { go(100, 1, 1, 0); up += o.alarm_refc && !was; on += o.alarm_refc; was = o.alarm_refc; } ck("  소리: 24초에 짧게 30번 (세 번씩 열 묶음), 일반 부저와 안 겹침", 0, up == 30 && on > 40 && on < 80 && !o.hp.buzzer); }
  ck("  횟수 1", 0, hp_log.refc_n == 1);
  go(2000, 1, 0, 0); ck("문을 열어도 환기 계속", 0, o.hp.aux_fan == 2); go(1000, 1, 1, 0); go(1000, 1, 1, 1); go(5000, 1, 1, 0); ck("다시 눌러도 안 돎", 0, !moved && !o.hp.comp && o.hp.aux_fan == 2);
  e = 0; for (int k = 0; k < 40; k++) { go(60000, 1, 1, 0); e += o.hp.aux_fan != 2 || !o.powered || o.safe.standby; } ck("40분 뒤에도 자동 끔 없이 환기", 0, !e);
  resets = 0; go(60000, 0, 1, 0); ck("정전으로 꺼짐", 0, resets > 0); go(1000, 1, 1, 0); ck("전기가 돌아오면 다시 환기, 나머지는 섬", 0, o.hp.aux_fan == 2 && !moved && o.hp.err_detail == ERRD_REFC);
  app_new_program(&a, PRG_COTTON); go(200, 1, 1, 0); ck("코스를 바꿔도 안 풀림", 0, o.hp.aux_fan == 2 && hp_log.refc);
  ck("냉매 점검이 합격하지 않으면 안 풀림", 0, !hp_service_clear_refc(0) && hp_log.refc);
  tdo = 95; go(3000, 1, 1, 0); ck("환기 중 화재면 E50 이 먼저, 팬 끔", 0, o.hp.error == ERR_FIRE && o.hp.alarm_fire && o.alarm_lv == 2 && o.hp.aux_fan == 0 && hp_log.fire_lock && !o.alarm_refc); tdo = 30;
  app_new_program(&a, PRG_COTTON); go(1000, 1, 1, 0); ck("  코스를 바꿔도 E50 이고 팬 끔", 0, o.hp.aux_fan == 0 && o.hp.error == ERR_FIRE);
  begin(); START; hp_refc_fail(&a.m.c); go(1000, 1, 1, 0); hp_service_clear_refc(1); app_new_program(&a, PRG_COTTON); START; ck("점검 합격 뒤 정상 운전", 0, o.hp.comp && o.hp.error == ERR_NONE);
  // E27
  begin(); hp_aux_min(1); START; ck("팬이 돌면 표시 없음", 0, !o.aux_fault);
  stuck = 1; go(20000, 1, 1, 0); ck("팬이 멎으면 E27 표시, 운전은 계속", 0, o.aux_fault && o.hp.comp && o.hp.error == ERR_NONE); ck("  더운 방이 아니면 H05 와 함께 안 띄움", 0, !o.aux_note);
  resets = 0; go(60000, 0, 1, 0); go(500, 1, 1, 0); ck("정전 뒤에도 남음", 0, o.aux_fault); 
  tamb = 38; go(3700000, 1, 0, 0); START; ck("35 C 넘는 방에서 시작하면 H05 와 함께 E27", 0, o.hp.warn_hot == 5 && o.aux_note && o.hp.comp);
  // E27 인 채 끝남 (LCD_REQ, 디자인·법률·서비스 12-31): 상태를 직접 끝으로 옮겨 화면만 봄
#define FIN(E, D) a.m.c.state = ST_COOL; a.m.c.t_cool = t; go(200, 1, 1, 0); a.m.c.error = E; a.m.c.err_detail = D; a.m.c.comp = 0; a.m.c.state = ST_DONE; go(50, 1, 1, 0)
#define OFFON a.pw.powered = 0; go(1000, 1, 1, 0); hp_power_input(&a.pw, t); go(50, 1, 1, 0)
  tamb = 25;
  { begin(); hp_log.aux_bad = 1; go(1000, 1, 1, 0); ck("팬 고장이어도 운전 중 화면은 그대로", 0, app_code(&o) != C_AUX_FAN && !o.aux_end && !o.aux_alt); FIN(ERR_NONE, ERRD_NONE); int e27 = 0, z0 = 0, bp = 0, first = -1; for (int i = 0; i < 400; i++) { go(50, 1, 1, 0); const int k = app_code(&o); e27 += k == C_AUX_FAN; z0 += k != C_AUX_FAN && o.aux_alt == 1; bp += o.aux_beep; if (k == C_AUX_FAN && first < 0) first = i; }
    ck("  다 마르고 끝: 5초 뒤부터 E27 과 0:00 을 3초씩, 추가 소리 없음", (uint32_t)first, first >= 97 && first <= 101 && e27 >= 175 && e27 <= 185 && z0 >= 210 && !bp && !o.aux_end && !o.hot_slow); go(500, 1, 0, 0); go(10000, 1, 1, 0); ck("  문을 열면 사라지고 다시 안 보임", 0, !o.aux_alt && app_code(&o) != C_AUX_FAN); }
  for (int q3 = 0; q3 < 3; q3++) { begin(); hp_log.aux_bad = 1; go(1000, 1, 1, 0); int bp = 0, k1 = 1; FIN(ERR_TIMEOUT, (q3 == 0 ? ERRD_NONE : q3 == 1 ? C_SHORT_CYCLE : ERRD_SOFT_HP_END)); bp += o.aux_beep; for (int i = 0; i < 200; i++) { go(50, 1, 1, 0); bp += o.aux_beep; k1 &= app_code(&o) == C_AUX_FAN && !o.left.show && !o.hot_slow && !o.hp.warn_filter && !o.hot_end; }
    ck("  덜 마르고 끝: E27 만, 0:00·온도계·필터 없음, 짧은 소리 한 번", (uint32_t)(q3 * 10 + bp), k1 && bp == 1);
    if (q3 == 1) { OFFON; int k2 = 1; for (int i = 0; i < 90; i++) { k2 &= app_code(&o) == C_AUX_FAN; go(50, 1, 1, 0); } go(1000, 1, 1, 0); ck("  껐다 켜면 5초 한 번만", (uint32_t)app_code(&o), k2 && app_code(&o) != C_AUX_FAN && !o.aux_on && !o.aux_end); }
    else { go(500, 1, 0, 0); go(5000, 1, 1, 0); ck("  문을 열면 사라지고 0:00 도 안 나옴", (uint32_t)app_code(&o), app_code(&o) != C_AUX_FAN && !o.aux_end && !o.left.show); } }
  { stuck = 0; begin(); FIN(ERR_TIMEOUT, C_SHORT_CYCLE); go(500, 1, 1, 0); ck("  팬이 멀쩡하면 다른 번호 그대로", (uint32_t)app_code(&o), app_code(&o) != C_AUX_FAN && app_code(&o) != 0); }
  // H57 화면 (LCD_REQ 51·52줄): 끝에는 H57 만, 껐다 켜면 5초, E27 보다 먼저, E34 막기보다 뒤, 서비스 항목 17 로 지움
  for (int v = 0; v < 3; v++) { stuck = 1; begin(); hp_log.aux_bad = v == 1; hp_log.h07_run = 1; hp_log.h07_all = 1; go(1000, 1, 1, 0); FIN(ERR_TIMEOUT, ERRD_NONE); hp_log.h07_run = 2; hp_log.h07_all = 2; go(100, 1, 1, 0); int k1 = 1; for (int i = 0; i < 100; i++) { a.m.c.warn_filter = v == 2; go(50, 1, 1, 0); k1 &= app_code(&o) == C_NOT_DRY && !o.left.show && !o.hp.warn_filter && !o.end_filter && !o.hot_slow; }
    a.m.c.warn_filter = 0; OFFON; const int k2 = app_code(&o) == C_NOT_DRY; go(5500, 1, 1, 0); const int k3 = app_code(&o); ck("H57: 끝에 H57 만, 켤 때 5초", (uint32_t)(v * 1000 + k1 * 100 + k2 * 10) + k3, k1 && k2 && k3 != C_NOT_DRY && k3 != C_AUX_FAN);
    hp_log.prot_lock = 1; OFFON; const int k4 = app_code(&o) == C_DIS_OVERHEAT && o.prot_lock && !o.prot_beep; go(5500, 1, 1, 0); const int k5 = app_code(&o); go(200, 1, 1, 1); const int k6 = app_code(&o) == C_DIS_OVERHEAT && !o.hp.comp && a.m.c.state != ST_RUN; ck("  E34 막기가 먼저, 시작을 누르면 E34", (uint32_t)(k4 * 100 + k6 * 10) + k5, k4 && k5 != C_DIS_OVERHEAT && k6); hp_log.prot_lock = 0; go(6000, 1, 1, 0);
    s57 = 1; go(200, 1, 1, 0); const int n1 = hp_log.h07_all; s57 = 0; stl = 2; go(200, 1, 1, 0); s57 = 1; go(200, 1, 1, 0); ck("  지우기는 T20 단계에서만, 지운 횟수 남음", (uint32_t)n1, n1 == 2 && !hp_log.h07_all && hp_log.h57_clr_n == 1); s57 = stl = 0; go(200, 1, 1, 0); }
  // 법률 12-31 (LG EP4159911): E31 이 풀리면 환기를 끄고 섬. 누르기 전에는 아무것도 안 돎. 새로 누르면 보통 순서 (보조 팬이 압축기보다 먼저 안 돎)
  { stuck = 0; begin(); hp_refc_fail(&a.m.c); go(5000, 1, 1, 0); const int v0 = o.hp.aux_fan; hp_service_clear_refc(1); go(500, 1, 1, 0); int e = 0; for (int i = 0; i < 6000; i++) { go(50, 1, 1, 0); e += o.hp.aux_fan || o.hp.comp; } const int s0 = a.m.c.state; app_new_program(&a, PRG_COTTON); go(3000, 1, 0, 0); go(1000, 1, 1, 0); go(200, 1, 1, 1); int on = 0, f = 0; for (int i = 0; i < 12000 && !on; i++) { go(50, 1, 1, 0); on = o.hp.comp; if (!on) f += o.hp.aux_fan != 0; }
    if (v0 != 2 || e || s0 == ST_RUN || !on || f) printf("  v0 %d e %d s0 %d on %d f %d st %d err %d %d\n", v0, e, s0, on, f, a.m.c.state, o.hp.error, o.hp.err_detail); ck("E31 이 풀려도 저절로 안 이어지고, 새 시작은 보통 순서", (uint32_t)(e * 10 + f), v0 == 2 && !e && s0 != ST_RUN && on && !f); }
  // (예약은 정한 뒤 시작을 눌러야 대기에 들어감)
  // 예약·원격·정전 복귀로도 환기에서 저절로 안 이어짐: 0 환기 중 예약, 1 환기 앞에 건 예약, 2 운전 중 E31 뒤 정전, 3 예약만 (견줌: 시작해야 함)
  for (int v = 0; v < 4; v++) { stuck = 0; begin(); if (v != 2) { FIN(ERR_NONE, ERRD_NONE); app_new_program(&a, PRG_COTTON); go(3000, 1, 0, 0); go(3000, 1, 1, 0); } if (v == 1 || v == 3) { sch = 1; go(200, 1, 1, 0); sch = 0; go(1000, 1, 1, 0); go(200, 1, 1, 1); go(60000, 1, 1, 0); } if (v != 3) hp_refc_fail(&a.m.c); go(5000, 1, 1, 0); const int vent = o.hp.aux_fan; if (v == 0) { sch = 1; go(200, 1, 1, 0); sch = 0; go(1000, 1, 1, 0); go(200, 1, 1, 1); } if (v == 2) { go(60000, 0, 1, 0); go(5000, 1, 1, 0); }
    if (v != 3) hp_service_clear_refc(1); go(500, 1, 1, 0); int e = 0, ran = 0; for (int i = 0; i < 40 * 60; i++) { go(1000, 1, 1, 0); e += o.hp.aux_fan != 0; ran |= o.hp.comp || o.hp.fan_pct || o.hp.drum_dir; }
    ck((const char*[]){"환기 중 건 예약: 풀린 뒤 저절로 안 돎", "환기 앞에 건 예약: 풀린 뒤 저절로 안 돎", "운전 중 E31, 정전 뒤 풀려도 저절로 안 돎", "  (견줌) E31 이 없으면 예약은 시작함"}[v], (uint32_t)(e * 10 + ran), v == 3 ? ran : vent == 2 && !e && !ran); }
  // E50 소리 시간표 (인증 141절)
  { FireSound f = {0}; uint32_t x = 5; int l[8]; fire_sound(&f, x, 1, 0, 95, 80); l[0] = fire_sound(&f, x + 599000, 1, 0, 50, 45); fire_sound(&f, x += 600000, 1, 0, 50, 45); int on = 0; for (int i = 0; i < 600; i++) on += fire_sound(&f, x += 1000, 1, 0, 50, 45) == 1; l[1] = fire_sound(&f, x += 1000, 1, 0, 59, 45) != 2; l[2] = fire_sound(&f, x += 1000, 1, 0, 60.5f, 45);
    FireSound g = {0}; x = 5; fire_sound(&g, x, 1, 0, NAN, 30); l[3] = fire_sound(&g, x + 1799000, 1, 0, NAN, 30); l[4] = fire_sound(&g, x + 1801000, 1, 0, NAN, 30); l[5] = fire_sound(&g, x + 1810000, 1, 1, NAN, 75); l[6] = fire_sound(&g, x + 1811000, 1, 0, NAN, 40); l[7] = fire_sound(&g, x + 1812000, 1, 0, NAN, 71);
    ck("E50 소리: 10분 80, 그 뒤 1분에 5초 65, 10 K 오르면 80", (uint32_t)on, l[0] == 2 && on >= 49 && on <= 51 && l[1] && l[2] == 2); ck("E50 소리: 센서를 못 읽으면 30분까지 80, 서비스 모드 0, 나오면 65, 70 °C 넘으면 80", 0, l[3] == 2 && l[4] == 1 && !l[5] && l[6] == 1 && l[7] == 2); }
  // 번호 차례 (디자인·인증): E50, E31, E37·E34 막기, H57, E27
  { int e = 0, got[5]; for (int v = 0; v < 5; v++) { stuck = 0; begin(); hp_log.aux_bad = 1; hp_log.h07_run = hp_log.h07_all = v < 4 ? 2 : 0; hp_log.prot_lock = v < 4 && v != 3; if (v < 3 ) hp_log.comp_lock = v == 2 ? 1 : 0; if (v < 2) hp_refc_fail(&a.m.c); if (v == 0) { tdo = 95; go(3000, 1, 1, 0); tdo = 30; } if (v > 2) { FIN(ERR_NONE, ERRD_NONE); go(8000, 1, 1, 0); a.m.c.warn_filter = 0; hp_log.aux_bad = 1; hp_log.h07_run = hp_log.h07_all = v < 4 ? 2 : 0; } OFFON; got[v] = app_code(&o); e += got[v] != (int[]){50, 31, 37, C_NOT_DRY, C_AUX_FAN}[v]; } hp_log.fire_lock = hp_log.comp_lock = hp_log.refc = hp_log.prot_lock = hp_log.aux_bad = 0; hp_log.h07_run = hp_log.h07_all = 0;
    if (e) printf("  차례 %d %d %d %d %d\n", got[0], got[1], got[2], got[3], got[4]); ck("켤 때 번호 차례 E50, E31, E37, H57, E27", (uint32_t)e, !e); }
  { stuck = 0; begin(); go(1000, 1, 1, 0); FIN(ERR_NONE, ERRD_NONE); a.m.c.program = PRG_DELICATE; go(500, 1, 1, 0); ck("정상 끝: 필터 그림, 온도계 끔", 0, o.end_filter && !o.hot_slow && !o.hp.warn_hot); }
  // 서비스 항목 16 "보조 팬": 0 정상, 1 멈춤, 2 느린 단만 멈춤, 3 중간에 나감, 4 E31, 5 메뉴 밖, 6 중간에 시작 누름
  for (int s1 = 0; s1 < 8; s1++) { memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); app_init(&a, PRG_COTTON); hp_power_input(&a.pw, t); hp_log.aux_bad = 1; stuck = s1 == 1 || s1 == 4; histop = s1 == 7; lowstop = s1 == 2; go(2000, 1, 1, 0); if (s1 == 4) hp_refc_fail(&a.m.c); stl = s1 != 5; go(20000, 1, 1, 0); int idle = s1 == 4 || !o.hp.aux_fan; svx = 1; go(10000, 1, 1, 0); const int f1 = o.hp.aux_fan, r1 = o.aux_test, l1 = o.aux_left; if (s1 == 3) svx = 0; go(9900, 1, 1, s1 == 6); go(10000, 1, 1, 0); const int f2 = o.hp.aux_fan, r2 = o.aux_test; go(10200, 1, 1, 0); const int r3 = o.aux_test, f3 = o.hp.aux_fan, b3 = hp_log.aux_bad, c3 = o.hp.comp || o.hp.drum_dir;
    static const char* const nm[8] = {"보조 팬 항목: 40초 뒤 합격, E27 지움", "  팬이 멈춰 있으면 불합격, E27 남음", "  느린 단만 안 돌아도 불합격", "  중간에 나가면 E27 남음", "  E31 이면 막힘", "  서비스 메뉴 밖에서는 안 돎", "  도는 동안 시작을 눌러도 압축기·드럼 안 돎", "  최대 단만 안 맞으면 2, 느린 단까지 돌아 봄"};
    const int ok = s1 == 0 || s1 == 6 ? f1 == 2 && r1 == ATR_HIGH && l1 >= 30 && l1 <= 31 && !o.aux_left && f2 == 1 && r2 == ATR_LOW && r3 == ATR_PASS && !f3 && !b3 && !c3 : s1 == 7 ? f2 == 1 && r3 == ATR_BAD_HIGH && b3 && !f3 : s1 == 1 ? r3 == ATR_BAD_BOTH && b3 && !f3 : s1 == 2 ? f2 == 1 && r3 == ATR_BAD_LOW && b3 && !f3 : s1 == 3 ? f1 == 2 && !f2 && b3 && r3 == ATR_STOP : s1 == 4 ? r1 == ATR_BLOCK && b3 : !f1 && b3 && r3 == ATR_NONE;
    ck(nm[s1], (uint32_t)(r1 * 100 + r2 * 10 + r3), idle && ok); stl = svx = stuck = lowstop = histop = 0; go(1000, 1, 1, 0); }
  hp_log.refc = 0;
  { int e = 0; for (int k = -120; k <= 600; k++) { tamb = k / 10.0f; step(1, 1, 0); const int w0 = k < -99 ? -99 : k; if (abs(o.r04_x10 - w0) > 1) { if (e++ < 3) printf("  r04 %d -> %d\n", k, o.r04_x10); } } tamb = 25; ck("r04 방 온도 0.1 °C 단위, -9.9~60.0 °C 에서 0.1 안", (uint32_t)e, !e); }
  { static const struct { int v; const char* w; } R[] = {{253, "253"}, {85, "085"}, {0, "000"}, {-5, "-05"}, {-99, "-99"}, {-300, "-99"}, {999, "999"}, {1200, "999"}, {R04_NONE, "---"}}; int e = 0; char b[4]; for (int k = 0; k < 9; k++) { svc_r04_text((int16_t)R[k].v, b); e += strcmp(b, R[k].w) != 0; } ck("r04 글자 (LCD_REQ)", (uint32_t)e, !e); }
  // 켤 때마다 한 번 (인증 82절)
  for (int k9 = 0; k9 < 3; k9++) { memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); app_init(&a, PRG_COTTON); hp_power_input(&a.pw, t); hp_log.aux_bad = 1; go(100, 1, 1, 0); const int k1 = app_code(&o) == C_AUX_FAN && o.aux_on; go(4500, 1, 1, 0); const int k2 = app_code(&o) == C_AUX_FAN; go(700, 1, 1, 0); const int k3 = !o.aux_on && app_code(&o) != C_AUX_FAN; ck("켤 때 E27 5초", (uint32_t)(k1 + 2 * k2 + 4 * k3), k1 && k2 && k3);
    OFFON; const int k4 = app_code(&o) == C_AUX_FAN; if (k9 == 0) { app_touch(&a); go(50, 1, 1, 0); ck("  다시 켜도 보이고 다이얼을 만지면 바로 사라짐", 0, k4 && !o.aux_on && app_code(&o) != C_AUX_FAN); }
    if (k9 == 1) { go(4000, 1, 0, 0); a.pw.powered = 0; go(200, 1, 0, 0); hp_power_input(&a.pw, t); go(500, 1, 1, 0); const int e = o.aux_on; go(200, 1, 1, 1); go(3000, 1, 1, 0); ck("  5초 안에 시작을 눌러도 첫 누름에 운전", (uint32_t)o.hp.state, e && (o.hp.state == ST_RUN || o.hp.state == ST_PREHEAT) && !o.aux_on && app_code(&o) != C_AUX_FAN); }
    if (k9 == 2) { AppOut z = o; z.hp.state = ST_FAULT; z.hp.error = ERR_SENSOR; z.hp.err_detail = C_REFC; ck("  E31 이 있으면 E31 만", (uint32_t)app_code(&z), app_code(&z) == C_REFC); z.hp.err_detail = C_DELICATE_HOT; z.hp.error = 0; z.hp.state = ST_IDLE; ck("  시작 거절 번호가 먼저", (uint32_t)app_code(&z), app_code(&z) == C_DELICATE_HOT); } }
  go(4000, 1, 0, 0); { const HpLog L0 = hp_log; hp_init(&a.m.c, PRG_DELICATE); hp_log.hot_note = 2 | (5 << 4); hp_log.aux_bad = 1; go(500, 1, 0, 0); const int k1 = app_code(&o), h1 = o.hot_end; hp_log.aux_bad = 0; go(500, 1, 0, 0); ck("  더운 방 끝 (H05) 도 팬 고장이 있으면 E27, 없으면 그대로", (float)k1, k1 == C_AUX_FAN && !h1 && o.hot_end == 2 && app_code(&o) != C_AUX_FAN && app_code(&o)); hp_log = L0; hp_hot_ack(); hp_init(&a.m.c, PRG_COTTON); START; }
  stuck = 0; go(30000, 1, 1, 0); ck("다시 돌면 지워짐", 0, !o.aux_fault && !o.aux_note); tamb = 23;
#ifndef HP_PRODUCT
  begin(); fit = 0; stuck = 1; START; ck("신호 선 없는 판은 판정 안 함", 0, !o.aux_fault); fit = 1; stuck = 0;
#endif
  hp_aux_min(0); printf("E31·E27 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
