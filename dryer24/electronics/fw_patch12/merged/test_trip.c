// 하드웨어 느린 과전류 차단 (E39) 과 재시도 2번 시험 (전장 12-27). 앞부분은 test_outage.c 의 전원·모터 모형
// 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "rl78_app.h"
#include "ntc_conv.h"
#include "comp_guard.h"
#include "codes.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static float tsh = 70; static int slow, slowq, dry, shf, shc, shbad, cmpdead, aarm, adel, arem; static int rxfirst, loose, moved, resets; static CompGuard cg; static CompSnap sn; static float ths = 55; static float tdis0 = 40; static int sump, pre, dlag, hps = 1, phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int fault) { int r = 0; if (!alive) { memset(&cg, 0, sizeof cg); memset(&sn, 0, sizeof sn); } else for (int k = 0; k < 50; k++) { r = comp_guard_1ms(&cg, o.hp.comp ? o.hp.comp_hz : 0, phys && t - t_run > 2000, (uint8_t)fault); comp_snap_1ms(&sn, &cg, o.hp.comp_hz, fault & CG_F_OC ? 21.f : 6.f, sqrtf(2 * E / 660e-6f)); }
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 1); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); static int d1 = 1, d2 = 1; in.door_a = in.door_b = (uint8_t)(dlag ? d2 : door); d2 = d1; d1 = door;   // dlag: MCU 가 문 신호를 100 ms 늦게 읽음 (15 V 는 하드웨어가 바로 끊음)
  in.start_btn = (uint8_t)btn; in.shell_fit = (uint8_t)shf; in.r_shell = shbad == 1 ? 1.f : shbad == 2 ? 0.f : inv(tsh, 1); if (shf) { if (shbad || (tsh > 115 && !cmpdead)) shc = 1; else if (tsh < 105) shc = 0; } else shc = 0; if (aarm) in.arm_remote_btn = in.arm_sched_btn = 1; if (adel) { in.delay_min = (uint16_t)adel; in.delay_local = 1; } in.remote_req = (uint8_t)arem; aarm = adel = arem = 0; in.hp_switch_ok = (uint8_t)hps; in.sump_hi = (uint8_t)sump; in.preheat_ok = (uint8_t)pre; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2; if (!e1) slowq = 0; else if (slow) slowq = 1; slow = 0; e2 = e1 && !o.safe.tst_hps && !slowq && hps && !shc; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * o.hp.fan_pct : 0) - fan) * .03f; if (t % 100u < 50u) { RxStat r = {++sq, (uint8_t)((tg > 0 ? RXF_DRUM_TURN : 0) | (uint8_t[]){0, RXF_COMP_STOP, RXF_COMP_STOP | RXF_COMP_PWR}[comp_guard_flag(&cg, o.hp.comp ? o.hp.comp_hz : 0)]), mains ? 230.f : 0.f, vf, vc, ths, fan}; link_pack(f, &r); in.frame = rxfirst && noff > 500 ? NULL : f; } else if (sn.left && !(rxfirst && noff > 500)) { sn.left--; stop_pack(f, sn.id, sn.why, sn.r_hz, sn.r_amp, sn.r_vbus); in.frame = f; }
  in.moist_pct = dry ? 1 : 60; in.r_drum_in = inv(o.hp.comp ? 58 : 30, 0); in.r_drum_out = in.r_fire = inv(tdo, 0); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : tdis0, 1); in.r_amb = inv(23, 0);
  app_step(&a, &in, &o); comp(!(rxfirst && noff > 500), (vc < 10 || E <= Em ? CG_F_FAULT : 0) | (trip == 1 ? CG_F_OC : trip ? CG_F_FAULT : 0) | (mains ? 0 : CG_F_IN_LOW)); trip = 0; moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; memset(&cg, 0, sizeof cg); phys = early = stops = 0; t_off = 0; tdo = 35; app_init(&a, PRG_COTTON); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(600000, 1, 1, 0); }
#define SHOW code_show(o.hp.error, o.hp.err_detail, o.hp.state == ST_FAULT, o.hp.state == ST_PAUSE_TANK, o.hp.state == ST_PAUSE_DOOR, o.hp.warn_hot, o.hp.warn_lint, o.hp.blow_only, o.hp.warn_filter, o.hp.warn_sponge)
#define PRESS(ms) do { go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(ms, 1, 1, 0); } while (0)
static int why_in; 
#define TRIP(ms) do { slow = 1; go(ms, 1, 1, 0); } while (0)
static void stall(int w) { trip = 1; go(50, 1, 1, 0); ++why_in; for (int k = 0; k < 18; k++) { sn.left = 0; hp_comp_rec((uint8_t)(200 + why_in % 50), (uint8_t)w, 45, 6, 380); go(50, 1, 1, 0); } }   // 멈춤 기록의 까닭을 바꿔 넣음
int main(void) {
  t = 1000; begin(); TRIP(400); ck("0.4초: 아직 E39 아님", 0, SHOW != 39); go(1000, 1, 1, 0); ck("느린 차단: 바로 끝냄, 식힘", 0, o.hp.state == ST_COOL && SHOW == 39 && !phys && o.hp.fan_pct == 60 && hp_log.comp_trip && hp_log.comp_trip_n == 1 && !hp_log.comp_lost_n && !hp_log.comp_lock);
  go(600000, 1, 1, 0); ck("다시 안 돎, 끝난 뒤에도 E39", 0, o.hp.state == ST_DONE && !phys && SHOW == 39 && hp_log.comp_trip);
  a.pw.sched_armed = a.pw.remote_armed = 1; a.pw.delay_on = 1; a.pw.t_delay_end = t + 500; go(3000, 1, 0, 0); go(5000, 1, 1, 0); ck("예약·원격 허용이 지워짐, 안 돎", 0, !phys && !a.pw.sched_armed && !a.pw.remote_armed && !a.pw.delay_on && hp_log.comp_trip);
  { SafeLog z = safe_log; app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; go(3000, 1, 0, 0); go(3000, 1, 1, 0); safe_log = z; } ck("전원을 껐다 켜도 E39 가 남음", 0, SHOW == 39 && hp_log.comp_trip && !phys);
  go(3000, 1, 0, 0); go(3000, 1, 1, 0); adel = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); go(200000, 1, 1, 0); ck("E39 뒤 예약 + 시작 누름: 예약도 운전도 안 됨", 0, o.hp.state != ST_RUN && !phys && !a.pw.delay_on && hp_log.comp_trip);
  go(3000, 1, 0, 0); go(3000, 1, 1, 0); a.pw.wifi_on = 1; aarm = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); arem = 1; go(50, 1, 1, 0); go(60000, 1, 1, 0); ck("E39 뒤 원격: 안 됨", 0, o.hp.state != ST_RUN && !phys && !a.pw.remote_armed && hp_log.comp_trip);
  PRESS(300000); if (getenv("DBG")) printf("st %d phys %d err %d/%d trip %d run %d early %d lock %d last %d\n", o.hp.state, phys, o.hp.error, o.hp.err_detail, hp_log.comp_trip, hp_log.comp_trip_run, early, safe_log.lock, safe_log.last); ck("본체 누름: 다시 운전, 풀림", 0, o.hp.state == ST_RUN && phys && !o.hp.error && !hp_log.comp_trip && hp_log.comp_trip_run == 1 && !early);
  TRIP(1500); ck("E39 2번 연속: 잠금", 0, hp_log.comp_lock && hp_log.comp_trip_run == 2); go(600000, 1, 1, 0); app_new_program(&a, PRG_COTTON); PRESS(300000); ck("잠금 중 시작: 송풍만", 0, o.hp.state == ST_RUN && !phys && o.hp.fan_pct == 100 && hp_log.comp_lock); hp_service_clear_comp(); ck("서비스 해제", 0, !hp_log.comp_lock && !hp_log.comp_trip && !hp_log.comp_trip_run);
  begin(); app_new_program(&a, PRG_COTTON); go(3000, 1, 0, 0); go(3000, 1, 1, 0); adel = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); const int h0 = !phys && a.pw.delay_on; go(200000, 1, 1, 0); ck("견줌: E39 가 없으면 예약은 됨", 0, h0 && o.hp.state == ST_RUN);
  begin(); hp_log.comp_end_run = 2; TRIP(1500); ck("E37 2번 뒤 E39: 섞여 3번이면 잠금", 0, hp_log.comp_lock && hp_log.comp_trip_run == 1);
  begin(); hp_log.comp_end_run = 1; hp_log.comp_trip_run = 1; for (int k = 0; k < 2; k++) { stall(CS_STALL); if (!k) go(230000, 1, 1, 0); } ck("E39 뒤 E37 하나: 둘이라 아직 안 잠금", 0, SHOW == 37 && !hp_log.comp_lock && hp_log.comp_end_run == 2);
  static const uint8_t W[] = {CS_STALL, CS_START, 7, CS_STALL | CS_OC_BIT, CS_OC | CS_OC_BIT, CS_SUPPLY | CS_OC_BIT}; for (int i = 0; i < 6; i++) { begin(); stall(W[i]); ck("한 번: 이어서 운전", W[i], o.hp.state == ST_RUN && !o.hp.error); go(230000, 1, 1, 0); ck("3분 뒤 다시 돎", W[i], phys && !early); stall(W[i]); ck("두 번째: E37", W[i], o.hp.state == ST_COOL && SHOW == 37 && hp_log.comp_lost_n == 2 && hp_log.comp_end_run == 1); }
  for (int r = 1; r <= 3; r++) { if (r == 1) begin(); else { app_new_program(&a, PRG_COTTON); PRESS(300000); } trip = 1; go(230000, 1, 1, 0); trip = 1; go(1000, 1, 1, 0); ck("순간 과전류 (모터 칩이 보낸 기록 그대로): 2번이면 E37, 3번 운전이면 잠금", (uint32_t)r, SHOW == 37 && hp_log.comp_end_run == r && hp_log.comp_lock == (r == 3)); go(600000, 1, 1, 0); }
  static const uint8_t V[] = {0, CS_RESTART, CS_SUPPLY, 8, 9, 10}; for (int i = 0; i < 6; i++) { begin(); for (int k = 0; k < 4; k++) { stall(V[i]); go(230000, 1, 1, 0); } ck("다른 까닭 4번: 전처럼 이어서", V[i], o.hp.state == ST_RUN && phys && !o.hp.error); stall(V[i]); ck("5번째: E37", V[i], SHOW == 37); }
  // 불필요한 E39 가 나지 않아야 하는 때
  begin(); for (int k = 0; k < 20; k++) { go(100u + 50u * (uint32_t)(k % 7), 0, 1, 0); go(1000, 1, 1, 0); } go(5000, 1, 1, 0); ck("짧은 정전 20번: E39 아님", 0, !hp_log.comp_trip_n);
  for (int L = 0; L < 2; L++) { dlag = L; begin(); go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(300000, 1, 1, 0); go(50, 1, 0, 0); go(3000, 1, 1, 0); ck("문 여닫기: E39 아님", (uint32_t)L, !hp_log.comp_trip_n); } dlag = 0;
  begin(); hps = 0; go(3000, 1, 1, 0); ck("고압 스위치: E35, E39 아님", 0, !hp_log.comp_trip_n && hp_log.hps_lock); hps = 1;
  begin(); go(900000, 1, 1, 0); ck("정상 운전 15분 더: E39 아님", 0, !hp_log.comp_trip_n && phys);
  begin(); app_new_program(&a, PRG_COTTON); pre = 1; tdis0 = 12; PRESS(60000); const int was = o.hp.state == ST_PREHEAT; TRIP(1500); ck("예열 중 느린 차단: E39 로 끝", 0, was && o.hp.state == ST_DONE && SHOW == 39 && hp_log.comp_trip); tdis0 = 40; pre = 0;
  begin(); hp_log.comp_end_run = 1; hp_log.comp_trip_run = 1; tdo = 35; int k = 0; for (; k < 400 && o.hp.state != ST_DONE; k++) { dry = 1; go(60000, 1, 1, 0); } ck("정상으로 끝난 운전은 연속 셈을 지움", (uint32_t)k, o.hp.state == ST_DONE && !hp_log.comp_end_run && !hp_log.comp_trip_run);
  // 몸통 온도 (E49, E51)
  shf = 1; tsh = 95; dry = 0; begin(); go(900000, 1, 1, 0); ck("몸통 95: 정상", 0, phys && !o.hp.error && fabsf(hp_log.shell_max - 95) < 1.5f);
  tsh = 107; go(300000, 1, 1, 0); ck("몸통 107: 아직 정상", 0, phys && !o.hp.error); tsh = 117; go(1500, 1, 1, 0); if (getenv("DBG")) printf("%d show %d phys %d hot %d trip %d sh %.1f dis %.1f amb %.1f\n", o.hp.state, SHOW, phys, hp_log.shell_hot, hp_log.comp_trip, hp_log.trip_shell, hp_log.trip_dis, hp_log.trip_amb); ck("117: E49, 식힘, E39 아님", 0, o.hp.state == ST_COOL && SHOW == 49 && !phys && hp_log.shell_hot && !hp_log.comp_trip && fabsf(hp_log.trip_shell - 117) < 1.5f && fabsf(hp_log.trip_dis - 40) < 2 /* 모형은 압축기가 꺼지면 바로 40 */ && fabsf(hp_log.trip_amb - 23) < 2);
  tsh = 100; go(600000, 1, 1, 0); ck("끝, 다시 안 돎", 0, o.hp.state == ST_DONE && !phys && SHOW == 49);
  app_new_program(&a, PRG_COTTON); PRESS(60000); ck("몸통 100: 누름 거부, E44 아님", 0, o.hp.state != ST_RUN && SHOW == 49 && hp_log.shell_hot && !safe_log.lock && !safe_log.hist); tsh = 82; PRESS(5000); ck("82: 아직 거부", 0, o.hp.state != ST_RUN && hp_log.shell_hot);
  tsh = 75; a.pw.wifi_on = 1; go(3000, 1, 0, 0); go(3000, 1, 1, 0); aarm = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); arem = 1; go(60000, 1, 1, 0); ck("식은 뒤에도 원격은 안 됨", 0, o.hp.state != ST_RUN && hp_log.shell_hot && !a.pw.remote_armed); PRESS(300000); ck("75: 본체 누름으로 운전", 0, o.hp.state == ST_RUN && phys && !o.hp.error && !hp_log.shell_hot && hp_log.shell_hot_run == 1);
  tsh = 117; go(1500, 1, 1, 0); ck("E49 2번 연속: 잠금", 0, hp_log.comp_lock && hp_log.shell_hot_run == 2); tsh = 70; go(600000, 1, 1, 0); app_new_program(&a, PRG_COTTON); PRESS(300000); ck("잠금 중: 송풍만", 0, o.hp.state == ST_RUN && !phys && hp_log.comp_lock); hp_service_clear_comp();
  begin(); hp_log.comp_end_run = 2; hp_log.comp_trip_run = 1; tsh = 117; go(1500, 1, 1, 0); ck("E37·E39·E49 섞여 3번: 잠금", 0, hp_log.comp_lock && hp_log.shell_hot_run == 1); tsh = 70;
  begin(); TRIP(1500); ck("몸통이 찬데 15 V 만 끊김: E39", 0, SHOW == 39 && !hp_log.shell_hot);
  begin(); cmpdead = 1; tsh = 124; go(1500, 1, 1, 0); ck("비교기가 죽어도 소프트웨어가 끊음: E49", 0, SHOW == 49 && !phys); cmpdead = 0; tsh = 70;
  for (int b = 1; b <= 2; b++) { shbad = 0; begin(); shbad = b; go(2500, 1, 1, 0); ck("운전 중 센서 끊김·단락: E51, 식힘", (uint32_t)b, !phys && SHOW == 51 && o.hp.state == ST_COOL && o.hp.fan_pct == 60 && !hp_log.comp_trip && !hp_log.shell_hot && !hp_log.comp_end_run);
    go(600000, 1, 1, 0); app_new_program(&a, PRG_COTTON); PRESS(30000); ck("시작 거부: E51, E44 아님", (uint32_t)b, o.hp.state != ST_RUN && SHOW == 51 && !safe_log.lock && !safe_log.hist); shbad = 0; PRESS(300000); ck("고치면 운전", (uint32_t)b, o.hp.state == ST_RUN && phys && !o.hp.error); }
  begin(); go(1000, 1, 0, 0); shbad = 1; go(3000, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); ck("문 열어 멈춘 사이 센서 끊김: E51, E44 아님", 0, SHOW == 51 && !phys && !safe_log.hist); shbad = 0;
  begin(); go(1000, 1, 0, 0); tsh = 112; go(3000, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); ck("멈춘 사이 몸통이 뜨거움: 끝냄, 점검 고장 아님", 0, SHOW == 49 && !phys && !safe_log.hist); tsh = 70;
  begin(); hps = 0; go(3000, 1, 1, 0); ck("고압 스위치는 여전히 E35", 0, hp_log.hps_lock && !hp_log.shell_hot); hps = 1; hp_service_clear_hps(1);
  begin(); app_new_program(&a, PRG_COTTON); pre = 1; tdis0 = 12; tsh = 12; PRESS(60000); { const int w = o.hp.state == ST_PREHEAT; shbad = 1; go(3000, 1, 1, 0); ck("예열 중 센서 끊김: E51", 0, w && SHOW == 51 && !phys); } shbad = 0; tdis0 = 40; pre = 0; tsh = 70;
  begin(); hp_log.shell_hot_run = 1; for (k = 0; k < 400 && o.hp.state != ST_DONE; k++) { dry = 1; go(60000, 1, 1, 0); } ck("정상으로 끝나면 E49 셈도 지움", 0, o.hp.state == ST_DONE && !hp_log.shell_hot_run); dry = 0;
  shf = 0; shbad = 1; begin(); go(60000, 1, 1, 0); ck("몸통 NTC 없는 판: 영향 없음", 0, phys && !o.hp.error);
  printf("압축기 보호 E39·E49·E51 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
