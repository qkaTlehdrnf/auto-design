// 예약·원격·15분 자동 끔 연결 시험 (설계 12-26, 인증·QA 필수 2번). 전원 모형은 전장 test_outage 에서 빌림 ( 전장 test_outage 의 전원 모형을 빌림). 원본 머리말: 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "rl78_app.h"
#include "ntc_plant.h"
#include "ntc_conv.h"
#include "codes.h"
#include "hp_region.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static float tamb = 23; static uint16_t g_delay; static uint8_t g_st, g_rem, g_arm, g_wifi, g_dloc, g_sarm; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), 1);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; in.delay_min = g_delay; in.st_level = g_st; in.remote_req = g_rem; in.arm_remote_btn = g_arm; in.wifi_set = g_wifi; in.delay_local = g_dloc; in.arm_sched_btn = g_sarm; g_sarm = 0; g_delay = 0; g_rem = 0; g_arm = 0; g_wifi = 0; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.hp_switch_ok = 1; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? 28.f * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, 55) && !(rxfirst && noff > 500)) in.frame = f;
  in.moist_pct = 60; in.r_drum_in = inv(o.hp.comp ? 58 : 30, 0); in.r_fire = inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  app_step(&a, &in, &o); if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; app_init(&a, PRG_COTTON); }   /* 이 시험은 시작 누름 없이 대기에서 시작 */

int main(void) {
  rxfirst = loose = 0; t = 1000; int m;
  // 1) 조작 없으면 15분 뒤 끔, 14분은 켜짐 (EU)
  g_dloc = 0; begin(); app_set_region(&a, RG_EU); go(1000, 1, 1, 0); go(14u * 60000u, 1, 1, 0); ck("14분 켜짐", 0, o.powered);
  go(2u * 60000u, 1, 1, 0); ck("조작 없이 16분이면 끔", 0, !o.powered);
  go(200, 1, 0, 0); ck("문을 열면 다시 켬", 0, o.powered);
  // 2) 운전 끝부터 15분
  g_dloc = 0; begin(); app_set_region(&a, RG_EU); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(60000, 1, 1, 0); ck("운전 시작", 0, o.hp.state == ST_RUN);
  go(20u * 60000u, 1, 1, 0); ck("운전 중에는 안 끔", 0, o.powered && o.hp.state == ST_RUN);
  // 3) 예약: 누른 뒤 대기, 60분 뒤 운전. 대기 중 드럼·압축기 없음
  begin(); app_set_region(&a, RG_KR); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); g_dloc = 1; g_delay = 60; go(50, 1, 1, 0); go(200, 1, 1, 1);
  m = go(59u * 60000u, 1, 1, 0); ck("예약 대기 중 움직임 없음, 켜짐 유지", 0, !m && o.delay_on && o.powered && o.hp.state != ST_RUN);
  go(3u * 60000u, 1, 1, 0); ck("예약 끝에 운전", 0, o.hp.state == ST_RUN && !o.delay_on);
  // 4) 예약 중 문 열면 취소, 닫아도 안 돎
  begin(); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); g_dloc = 1; g_delay = 30; go(50, 1, 1, 0); go(200, 1, 1, 1); go(60000, 1, 1, 0);
  go(2000, 1, 0, 0); go(2000, 1, 1, 0); m = go(40u * 60000u, 1, 1, 0); ck("예약 중 문 열면 취소", 0, !m && !o.delay_on && o.hp.state != ST_RUN);
  // 5) 자가 점검 중: 예약·원격 허용 거절, Wi-Fi 끔
  begin(); go(1000, 1, 1, 0); g_wifi = 1; go(50, 1, 1, 0); ck("Wi-Fi 켬", 0, o.wifi_on);
  g_st = 1; g_delay = 30; go(50, 1, 1, 0); g_arm = 1; go(50, 1, 1, 0); ck("점검 중 예약·원격 거절, Wi-Fi 끔", 0, !o.delay_on && !o.remote_armed && !o.wifi_on); g_st = 0; go(50, 1, 1, 0);
  // 6) 원격 시작: 기계 앞 허용 + Wi-Fi + 누름 대기 뒤 앱 요청으로 운전
  begin(); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); g_wifi = 1; go(50, 1, 1, 0); g_arm = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); m = go(10u * 60000u, 1, 1, 0);
  ck("원격 허용 대기: 움직임 없음, 켜짐", 0, !m && o.remote_armed && o.powered);
  g_rem = 1; go(50, 1, 1, 0); go(60000, 1, 1, 0); ck("원격 요청으로 운전", 0, o.hp.state == ST_RUN);
  //    허용 없이 원격 요청: 안 돎
  begin(); go(1000, 1, 1, 0); g_wifi = 1; go(50, 1, 1, 0); g_rem = 1; m = go(60000, 1, 1, 0); ck("허용 없는 원격 요청 거절", 0, !m && o.hp.state != ST_RUN);
  // 6b) 전장 12-27: 예약 + 원격 허용을 함께 걸고, 어느 쪽으로 시작해도 앱 전체에서 한 번만 돎. 문은 열지 않음
  for (int k = 0; k < 2; k++) { g_dloc = 1; begin(); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); g_wifi = 1; go(50, 1, 1, 0); g_arm = 1; go(50, 1, 1, 0); g_delay = 30; go(50, 1, 1, 0); go(200, 1, 1, 1); go(60000, 1, 1, 0);
    ck("둘 다 걸고 대기", 0, o.safe.standby && o.delay_on && o.remote_armed); if (k) { g_rem = 1; go(50, 1, 1, 0); } go(k ? 60000u : 31u * 60000u, 1, 1, 0); ck("시작", 0, o.hp.state == ST_RUN); ck("둘 다 지워짐", 0, !o.delay_on && !o.remote_armed);
    int r = 0; uint8_t ps = 1; for (uint32_t i = 0; i < 9u * 3600u * 20u; i++) { if (i % 1200u == 0) g_rem = 1; step(1, 1, 0); uint8_t s = o.hp.state != ST_IDLE && o.hp.state != ST_DONE && o.hp.state != ST_FAULT; r += s && !ps; ps = s; } ck("끝난 뒤 문을 안 열면 다시 안 돎 (원격 요청 되풀이)", 0, r == 0 && !ps); }
  // 6c) 걸린 예약은 점검을 열면 지워지고 닫아도 안 살아남
  g_dloc = 1; begin(); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); g_delay = 5; go(50, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); g_st = 1; go(500, 1, 1, 0); ck("점검을 열면 걸린 예약 지움", 0, !o.delay_on); g_st = 0; m = go(10u * 60000u, 1, 1, 0); ck("점검 뒤 예약이 안 살아남", 0, !m);
  g_dloc = 0;
  // 7) 고장 정지 (뜨거움) 중에는 자동 끔 안 함
  begin(); go(1000, 1, 1, 0); hp_log.fire_lock = 1; app_new_program(&a, PRG_COTTON); tdo = 70; go(20u * 60000u, 1, 1, 0); ck("E50 잠금 중 자동 끔 안 함", 0, o.powered); hp_log.fire_lock = 0; tdo = 30;
  // 9) 인증 12-27: 예약 끝으로 시작하면 원격 허용도 지움
  g_dloc = 1; begin(); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); g_wifi = 1; go(50, 1, 1, 0); g_arm = 1; go(50, 1, 1, 0); g_delay = 5; go(50, 1, 1, 0); go(200, 1, 1, 1);
  go(7u * 60000u, 1, 1, 0); ck("예약 끝 시작 뒤 원격 허용 지워짐", 0, o.hp.state == ST_RUN && !o.remote_armed && !o.delay_on);
  // 10) 예약 중 원격 시작: 예약 지움, 문 열어 멈춘 뒤 예약 끝 시각이 지나도 다시 안 돎 (시작 래치까지)
  begin(); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); g_wifi = 1; go(50, 1, 1, 0); g_arm = 1; go(50, 1, 1, 0); g_delay = 60; go(50, 1, 1, 0); go(200, 1, 1, 1); go(10u * 60000u, 1, 1, 0);
  g_rem = 1; go(50, 1, 1, 0); go(60000, 1, 1, 0); ck("예약 중 원격 시작: 운전, 예약 지움", 0, o.hp.state == ST_RUN && !o.delay_on && !o.remote_armed);
  go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(60u * 60000u, 1, 1, 0); ck("멈춘 뒤 옛 예약으로 다시 안 돎", 0, o.hp.state != ST_RUN);
  // 11) 앱 예약은 예약 허용이 있어야, 원격 허용만으로는 안 됨, 0분은 거절
  g_dloc = 0; begin(); go(1000, 1, 1, 0); g_wifi = 1; go(50, 1, 1, 0); g_arm = 1; go(50, 1, 1, 0); g_delay = 30; go(50, 1, 1, 0); ck("원격 허용만으로 앱 예약 안 됨", 0, !o.delay_on);
  g_sarm = 1; go(50, 1, 1, 0); ck("예약 허용 켜짐", 0, o.sched_armed); g_delay = 0; go(50, 1, 1, 0); ck("0분 예약 없음", 0, !o.delay_on);
  g_delay = 30; go(50, 1, 1, 0); ck("예약 허용으로 앱 예약, 허용은 한 번", 0, o.delay_on && !o.sched_armed);
  { HpPower q; hp_power_init(&q, RG_KR); q.wifi_on = 1; hp_power_arm_remote(&q, 0, 1); hp_power_set_delay(&q, RG_KR, 0, 3600000u); int r1 = hp_power_remote_start(&q, 600000u, 1, 0); int f = 0; for (uint32_t k = 600000u; k < 7200000u; k += 1000u) f |= hp_power_step(&q, RG_KR, k, k < 1200000u) == 1;
    ck("원격 시작 뒤 예약 끝 시각에 두 번째 시작 신호 없음", 0, r1 == 1 && !f); }
  ck("hp_power 0분 예약 거절", 0, !hp_power_set_delay(&a.pw, RG_KR, t, 0) && !hp_power_set_delay(&a.pw, RG_KR, t, 59999u));
  // 8) 지역 코스 이름
  ck("북미 기본 코스 Normal", 0, !strcmp(region_spec[RG_NA].name[0], "Normal"));
  ck("EU 이름 규칙", 0, hp_region_name_ok(RG_EU, region_spec[RG_EU].name[0], 1));
  for (int r = 0; r < RG_N; r++) ck("시간 건조 이름 있음·EU 이름 규칙", 0, region_spec[r].timed && hp_region_name_ok(r, region_spec[r].timed, 0));
  printf("예약·원격·자동 끔 연결 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
