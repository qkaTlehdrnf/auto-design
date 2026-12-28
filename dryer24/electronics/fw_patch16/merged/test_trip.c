// 하드웨어 느린 과전류 차단 (E39) 과 재시도 2번 시험 (전장 12-27). 앞부분은 test_outage.c 의 전원·모터 모형
// 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "rl78_app.h"
#include "ntc_conv.h"
#include "codes.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static float invs(float T) { float lo = 0.03f, hi = 0.998f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if (ntc_shell_c(m) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static float tsh = 70; static int slow, slowq, dry, shf, shc, shbad, cmpdead, pf2, o2on, o2off, sdcut, sdfit, tdisr, aarm, adel, arem; static int rxfirst, loose, moved, resets; static int sdpin = 1; static float ths = 55; static float tdis0 = 40; static int sump, pre, dlag, hps = 1, phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), sdpin);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); static int d1 = 1, d2 = 1; in.door_a = in.door_b = (uint8_t)(dlag ? d2 : door); d2 = d1; d1 = door;   // dlag: MCU 가 문 신호를 100 ms 늦게 읽음 (15 V 는 하드웨어가 바로 끊음)
  in.start_btn = (uint8_t)btn; in.shell_fit = (uint8_t)shf; in.sd_fit = (uint8_t)sdfit; in.r_shell = shbad == 1 ? 1.f : shbad == 2 ? 0.f : invs(tsh); if (shf) { if (shbad || tsh < -9 || (tsh > 115 && !cmpdead)) shc = 1; else if (tsh < 95) shc = 0; } else shc = 0; if (aarm) in.arm_remote_btn = in.arm_sched_btn = 1; if (adel) { in.delay_min = (uint16_t)adel; in.delay_local = 1; } in.remote_req = (uint8_t)arem; aarm = adel = arem = 0; in.hp_switch_ok = (uint8_t)hps; in.sump_hi = (uint8_t)sump; in.preheat_ok = (uint8_t)pre; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); const int O2 = o2on || (!o2off && hps && !shc && !o.safe.tst_hps); uint8_t e1 = sup && door && q && !in.cmp_fire, e2; if (!e1) slowq = 0; else if (slow) slowq = 1; slow = 0; e2 = e1 && ((!slowq && O2) || pf2); vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  sdpin = !(e1 && !sdcut && (slowq || !O2));
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? 28.f * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, ths) && !(rxfirst && noff > 500)) in.frame = f;
  in.moist_pct = dry ? 1 : 60; in.r_drum_in = inv(o.hp.comp ? 58 : 30, 0); in.r_drum_out = in.r_fire = inv(tdo, 0); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? (tdisr ? tdisr : 70) : tdis0, 1); in.r_amb = inv(23, 0);
  app_step(&a, &in, &o); if (trip == 1) ocp = 1; else if (trip) mf = M_V15; comp(!(rxfirst && noff > 500), mains); trip = 0; moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; norec = 0; phys = early = stops = 0; t_off = 0; tdo = 35; app_init(&a, PRG_COTTON); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(600000, 1, 1, 0); }
#define SHOW code_show(o.hp.error, o.hp.err_detail, o.hp.state == ST_FAULT, o.hp.state == ST_PAUSE_TANK, o.hp.state == ST_PAUSE_DOOR, o.hp.warn_hot, o.hp.warn_lint, o.hp.blow_only, o.hp.warn_filter, o.hp.warn_sponge)
#define PRESS(ms) do { go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(ms, 1, 1, 0); } while (0)
#define TRIP(ms) do { slow = 1; go(ms, 1, 1, 0); } while (0)
// 모터 쪽 고장을 하나 넣고 멈출 때까지 기다림. 까닭은 모터 칩의 코드가 스스로 정함
static int stall(int m) { const int was = stops; mf = m == 1000 ? M_V15 : m == 1001 ? M_OK : m; if (m == 1000) norec = 1; if (m == 1001) ocp = 1; int k = 0; for (; k < 1800 && stops == was; k++) go(50, 1, 1, 0); mf = M_OK; go(900, 1, 1, 0); norec = 0; return stops != was; }
#define WHY (hp_log.comp_rec[(hp_log.comp_rec_i + 4u) % 5u].why)
int main(void) {
#ifdef HP_PRODUCT   // 인증: 설정이 0 이어도 점검을 건너뛰지 않아야 함
  shf = sdfit = 0; ck("제품 빌드 표시", 0, app_product_build() == 1); begin(); ck("정상 시작", 0, phys); app_new_program(&a, PRG_COTTON); sdcut = 1; PRESS(5000); ck("설정 0, SD 길 끊김: 그래도 거부", 0, !phys && safe_log.last == SF_SD); sdcut = 0; app_new_program(&a, PRG_COTTON); shbad = 1; PRESS(5000); ck("설정 0, 몸통 센서 끊김: 그래도 E51", 0, !phys && SHOW == 51); printf("제품 빌드 시험 %d, 불합격 %d\n", n, bad); return bad != 0;
#endif
  t = 1000; begin(); TRIP(100); ck("0.1초: 까닭을 아직 모름, E39 아님", 0, SHOW != 39); go(1000, 1, 1, 0); ck("느린 차단: 바로 끝냄, 식힘", 0, o.hp.state == ST_COOL && SHOW == 39 && !phys && o.hp.fan_pct == 60 && hp_log.comp_trip && hp_log.comp_trip_n == 1 && !hp_log.comp_lost_n && !hp_log.comp_lock);
  go(600000, 1, 1, 0); ck("다시 안 돎, 끝난 뒤에도 E39", 0, o.hp.state == ST_DONE && !phys && SHOW == 39 && hp_log.comp_trip);
  a.pw.sched_armed = a.pw.remote_armed = 1; a.pw.delay_on = 1; a.pw.t_delay_end = t + 500; go(3000, 1, 0, 0); go(5000, 1, 1, 0); ck("예약·원격 허용이 지워짐, 안 돎", 0, !phys && !a.pw.sched_armed && !a.pw.remote_armed && !a.pw.delay_on && hp_log.comp_trip);
  { SafeLog z = safe_log; app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; go(3000, 1, 0, 0); go(3000, 1, 1, 0); safe_log = z; } ck("전원을 껐다 켜도 E39 가 남음", 0, SHOW == 39 && hp_log.comp_trip && !phys);
  go(3000, 1, 0, 0); go(3000, 1, 1, 0); adel = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); go(200000, 1, 1, 0); ck("E39 뒤 예약 + 시작 누름: 예약도 운전도 안 됨", 0, o.hp.state != ST_RUN && !phys && !a.pw.delay_on && hp_log.comp_trip);
  go(3000, 1, 0, 0); go(3000, 1, 1, 0); a.pw.wifi_on = 1; aarm = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); arem = 1; go(50, 1, 1, 0); go(60000, 1, 1, 0); ck("E39 뒤 원격: 안 됨", 0, o.hp.state != ST_RUN && !phys && !a.pw.remote_armed && hp_log.comp_trip);
  PRESS(300000); if (getenv("DBG")) printf("st %d phys %d err %d/%d trip %d run %d early %d lock %d last %d\n", o.hp.state, phys, o.hp.error, o.hp.err_detail, hp_log.comp_trip, hp_log.comp_trip_run, early, safe_log.lock, safe_log.last); ck("본체 누름: 다시 운전, 풀림", 0, o.hp.state == ST_RUN && phys && !o.hp.error && !hp_log.comp_trip && hp_log.comp_trip_run == 1 && !early);
  TRIP(1500); ck("E39 2번 연속: 잠금", 0, hp_log.comp_lock && hp_log.comp_trip_run == 2); go(600000, 1, 1, 0); app_new_program(&a, PRG_COTTON); PRESS(300000); ck("잠금 중 시작: 송풍만", 0, o.hp.state == ST_RUN && !phys && o.hp.fan_pct == 100 && hp_log.comp_lock); hp_service_clear_comp(); ck("서비스 해제", 0, !hp_log.comp_lock && !hp_log.comp_trip && !hp_log.comp_trip_run);
  begin(); app_new_program(&a, PRG_COTTON); go(3000, 1, 0, 0); go(3000, 1, 1, 0); adel = 1; go(50, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); const int h0 = !phys && a.pw.delay_on; go(200000, 1, 1, 0); ck("견줌: E39 가 없으면 예약은 됨", 0, h0 && o.hp.state == ST_RUN);
  begin(); hp_log.comp_end_run = 2; TRIP(1500); ck("E37 2번 뒤 E39: 섞여 3번이면 잠금", 0, hp_log.comp_lock && hp_log.comp_trip_run == 1);
  begin(); hp_log.comp_end_run = 1; hp_log.comp_trip_run = 1; for (int k = 0; k < 2; k++) { stall(M_STALL); if (!k) go(230000, 1, 1, 0); } ck("E39 뒤 E37 하나: 둘이라 아직 안 잠금", 0, SHOW == 37 && !hp_log.comp_lock && hp_log.comp_end_run == 2);
  static const struct { int m; uint8_t why; } W[] = {{M_STALL, CS_STALL}, {M_OVER, 7}, {1001, CS_OC | CS_OC_BIT}}; for (int i = 0; i < 3; i++) { begin(); const uint32_t y = W[i].why; ck("멈춤", y, stall(W[i].m)); ck("모터 칩이 정한 까닭", y, WHY == y); ck("한 번: 이어서 운전", y, o.hp.state == ST_RUN && !o.hp.error); go(230000, 1, 1, 0); ck("3분 뒤 다시 돎", y, phys && !early); stall(W[i].m); ck("두 번째: E37", y, o.hp.state == ST_COOL && SHOW == 37 && hp_log.comp_lost_n == 2 && hp_log.comp_end_run == 1); }
  begin(); app_new_program(&a, PRG_COTTON); go(200000, 1, 1, 0); mf = M_NOSTART; PRESS(60000); ck("기동 실패 한 번", 0, WHY == CS_START && hp_log.comp_lost_n == 1 && !o.hp.error); go(230000, 1, 1, 0); ck("두 번째 기동 실패: E37", 0, SHOW == 37 && !early && hp_log.comp_end_run == 1); mf = M_OK;
  for (int r = 1; r <= 3; r++) { if (r == 1) begin(); else { app_new_program(&a, PRG_COTTON); PRESS(300000); } trip = 1; go(230000, 1, 1, 0); trip = 1; go(1000, 1, 1, 0); ck("순간 과전류 (모터 칩이 보낸 기록 그대로): 2번이면 E37, 3번 운전이면 잠금", (uint32_t)r, SHOW == 37 && hp_log.comp_end_run == r && hp_log.comp_lock == (r == 3)); go(600000, 1, 1, 0); }
  static const struct { int m; uint8_t why; } V[] = {{1000, 0}, {M_RESET, CS_RESTART}, {M_BUS, CS_SUPPLY}, {M_V15, CS_SUPPLY}, {M_PHASE, 8}, {M_AMP0, 9}, {M_AMPOFF, 10}}; for (int i = 0; i < 7; i++) { begin(); const uint32_t y = 10u * (uint32_t)i + V[i].why; for (int k = 0; k < 4; k++) { ck("멈춤", y, stall(V[i].m)); ck("모터 칩이 정한 까닭 (0 은 기록을 못 받음)", y, WHY == V[i].why); go(230000, 1, 1, 0); } ck("다른 까닭 4번: 전처럼 이어서", y, o.hp.state == ST_RUN && phys && !o.hp.error); stall(V[i].m); ck("5번째: E37", y, SHOW == 37); }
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
  begin(); cmpdead = 1; tsh = 124; go(1500, 1, 1, 0); ck("비교기가 죽음: 소프트웨어가 E49 로 멈추고 공통 전원까지 끊어 E52", 0, SHOW == 52 && !phys && hp_log.shell_hot && vf < 1 && vc < 1); cmpdead = 0; tsh = 70;
  for (int b = 1; b <= 2; b++) { shbad = 0; begin(); shbad = b; go(2500, 1, 1, 0); ck("운전 중 센서 끊김·단락: E51, 식힘", (uint32_t)b, !phys && SHOW == 51 && o.hp.state == ST_COOL && o.hp.fan_pct == 60 && !hp_log.comp_trip && !hp_log.shell_hot && !hp_log.comp_end_run);
    go(600000, 1, 1, 0); app_new_program(&a, PRG_COTTON); PRESS(30000); ck("시작 거부: E51, E44 아님", (uint32_t)b, o.hp.state != ST_RUN && SHOW == 51 && !safe_log.lock && !safe_log.hist); shbad = 0; PRESS(300000); ck("고치면 운전", (uint32_t)b, o.hp.state == ST_RUN && phys && !o.hp.error); }
  begin(); go(1000, 1, 0, 0); shbad = 1; go(3000, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); ck("문 열어 멈춘 사이 센서 끊김: E51, E44 아님", 0, SHOW == 51 && !phys && !safe_log.hist); shbad = 0;
  begin(); go(1000, 1, 0, 0); tsh = 112; go(3000, 1, 1, 0); go(200, 1, 1, 1); go(5000, 1, 1, 0); ck("멈춘 사이 몸통이 뜨거움: 끝냄, 점검 고장 아님", 0, SHOW == 49 && !phys && !safe_log.hist); tsh = 70;
  begin(); hps = 0; go(3000, 1, 1, 0); ck("고압 스위치는 여전히 E35", 0, hp_log.hps_lock && !hp_log.shell_hot); hps = 1; hp_service_clear_hps(1);
  begin(); app_new_program(&a, PRG_COTTON); pre = 1; tdis0 = 12; tsh = 12; PRESS(60000); { const int w = o.hp.state == ST_PREHEAT; shbad = 1; go(3000, 1, 1, 0); ck("예열 중 센서 끊김: E51", 0, w && SHOW == 51 && !phys); } shbad = 0; tdis0 = 40; pre = 0; tsh = 70;
  begin(); hp_log.shell_hot_run = 1; for (k = 0; k < 400 && o.hp.state != ST_DONE; k++) { dry = 1; go(60000, 1, 1, 0); } ck("정상으로 끝나면 E49 셈도 지움", 0, o.hp.state == ST_DONE && !hp_log.shell_hot_run); dry = 0;
  // P-FET 2 단락 (인증·QA): 세 보호 가운데 무엇이 끊어도 공통 15 V 까지
  for (int f = 0; f < 3; f++) { begin(); pf2 = 1; go(60000, 1, 1, 0); ck("단락만으로는 계속 돎 (숨은 고장)", (uint32_t)f, phys); uint32_t t0 = t;
    if (f == 0) hps = 0; else if (f == 1) tsh = 124; else slow = 1; int k2 = 0; for (; k2 < 40 && vf > 5; k2++) go(50, 1, 1, 0);
    if (getenv("DBG")) printf("P-FET 2 단락, %d: %u ms 에 공통 15 V 꺼짐\n", f, (unsigned)(t - t0)); ck("공통 15 V 를 끊음: 스위치·몸통 0.4초, 느린 차단 0.6초 (기록이 오는 시간 포함)", (uint32_t)f, vf < 5 && t - t0 <= (f == 2 ? 600u : 400u)); go(3000, 1, 1, 0); ck("E52, 전부 멈춤, 잠금", (uint32_t)f, SHOW == 52 && !phys && !moved && hp_log.comp_sw && hp_log.comp_lock && !safe_log.hist);
    hps = 1; if (f == 0) hp_service_clear_hps(1); tsh = 70; app_new_program(&a, PRG_COTTON); PRESS(600000); ck("다음 시작: 송풍만, E52", (uint32_t)f, o.hp.state == ST_RUN && !phys && o.hp.fan_pct == 100 && SHOW == 52); pf2 = 0; hp_service_clear_comp(); app_new_program(&a, PRG_COTTON); PRESS(300000); ck("기판을 고치고 풀면 정상", (uint32_t)f, phys && !o.hp.error); }
  begin(); pf2 = 1; app_new_program(&a, PRG_COTTON); PRESS(5000); if (getenv("DBG")) printf("st %d last %d show %d phys %d hist %u vc %.1f\n", o.hp.state, safe_log.last, SHOW, phys, (unsigned)safe_log.hist, vc); ck("켤 때 점검이 단락을 찾음", 0, o.hp.state != ST_RUN && safe_log.last == SF_HPS_CUT); pf2 = 0;
  tsh = 95; tdisr = 100; begin(); go(2400000, 1, 1, 0); ck("토출 100, 몸통 95: 정상", 0, phys && !o.hp.error); tsh = 55; go(100000, 1, 1, 0); ck("떨어짐 2분 전: 아직", 0, phys); go(60000, 1, 1, 0); ck("떨어짐 의심: E51, 까닭 3", 0, SHOW == 51 && !phys && hp_log.shell_why == 3);
  tdisr = 70; tsh = 60; begin(); go(2400000, 1, 1, 0); ck("에코: 토출 70, 몸통 60 정상", 0, phys && !o.hp.error); tsh = 50; go(300000, 1, 1, 0); ck("몸통 50 (오름 57 %): 정상", 0, phys); ck("비율 57 기록, 셈 없음", 0, hp_log.shell_ratio >= 55 && hp_log.shell_ratio <= 59 && !hp_log.shell_low_n); tsh = 44; go(600000, 1, 1, 0); ck("에코에서 44 (45 %): 계속 돎, 기록만 한 번", 0, phys && !o.hp.error && hp_log.shell_ratio >= 42 && hp_log.shell_ratio <= 47 && hp_log.shell_low_n == 1); tdisr = 100;
  tsh = 23; begin(); go(500000, 1, 1, 0); ck("시작 뒤 20분 안에는 판정 안 함", 0, phys && !o.hp.error); tsh = 70; tdisr = 0;
  begin(); tsh = 117; go(1500, 1, 1, 0); tsh = 110; go(400000, 1, 1, 0); app_new_program(&a, PRG_COTTON); go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); ck("식는 중: 3초 온도 표시", 0, o.shell_wait && o.shell_c >= 109 && o.shell_c <= 111); go(3500, 1, 1, 0); ck("그 뒤 E49", 0, !o.shell_wait && SHOW == 49); for (k = 0; k < 3; k++) PRESS(3000); ck("뜨거울 때 3번 눌러도 점검 고장 없음", 0, !safe_log.hist && !safe_log.lock); tsh = 70; PRESS(300000); ck("식은 뒤 정상", 0, phys && !o.hp.error);
  tdisr = 0; begin(); app_new_program(&a, PRG_COTTON); tsh = -20; PRESS(5000); ck("몸통만 -20: H61, E51·E44 아님", 0, o.hp.state != ST_RUN && SHOW == 61 && !safe_log.hist && !phys); shbad = 1; PRESS(3000); ck("추위에 끊긴 센서: E51", 0, SHOW == 51 && !safe_log.hist); shbad = 0; tsh = 12; pre = 1; /* 추위 뒤에는 예열이 없으면 4시간 기다림 */ app_new_program(&a, PRG_COTTON); go(1200000, 1, 1, 0); PRESS(300000); ck("풀리면 정상", 0, o.hp.state == ST_RUN && phys); tsh = 70;
  sdfit = 1; begin(); ck("SD 길 있음: 정상 시작", 0, phys && !safe_log.hist); app_new_program(&a, PRG_COTTON); sdcut = 1; PRESS(5000); ck("SD 길 끊김: 시작 거부", 0, o.hp.state != ST_RUN && !phys && safe_log.last == SF_SD); sdcut = 0; sdfit = 0;
  // 고장 넣기 (QA 12-27): 옵토 2 고착 켜짐·꺼짐, P-FET 2 단락을 갈라 찾는가. 셋 다 시작 거부, E44, 아무것도 안 움직임
  sdfit = 1; for (int f = 0; f < 3; f++) { begin(); app_new_program(&a, PRG_COTTON); moved = 0; go(3000, 1, 0, 0); go(3000, 1, 1, 0); moved = 0; if (f == 0) o2on = 1; else if (f == 1) o2off = 1; else pf2 = 1; go(200, 1, 1, 1); go(6000, 1, 1, 0);
    ck("옵토 2 켜짐·꺼짐·P-FET 2 단락: 거부, E44, 까닭 구분", (uint32_t)f, o.hp.state != ST_RUN && SHOW == 44 && !phys && !moved && safe_log.last == (f == 0 ? SF_OPTO2_ON : f == 1 ? SF_COMP_LINE : SF_FET2_ON) && safe_log.fail_n[safe_log.last] == 1); o2on = o2off = pf2 = 0; app_new_program(&a, PRG_COTTON); PRESS(300000); ck("고치면 정상", (uint32_t)f, phys && !o.hp.error); }
  for (int f = 0; f < 2; f++) { begin(); o2on = 1; go(60000, 1, 1, 0); const int ran = phys; if (f) tsh = 124; else hps = 0; uint32_t t0 = t; int k2 = 0; for (; k2 < 40 && vf > 5; k2++) go(50, 1, 1, 0); ck("운전 중 옵토 2 고착 켜짐 + 고압 스위치·몸통: 펌웨어가 공통 15 V 를 0.4초 안에 끊음", (uint32_t)f, ran && vf < 5 && t - t0 <= 400u); go(3000, 1, 1, 0); ck("그 뒤 전부 멈춤, 잠금", (uint32_t)f, !phys && hp_log.comp_lock); o2on = 0; hps = 1; tsh = 70; hp_service_clear_hps(1); }
  // 옵토 2 고착 + 구속 (인증): 1차 쪽 느린 차단은 옵토 2 와 무관
  shf = 1; begin(); o2on = 1; go(60000, 1, 1, 0); { const int ran = phys; TRIP(1500); ck("옵토 2 고착 켜짐 + 느린 과전류: 하드웨어가 끊고 E39", 0, ran && !phys && SHOW == 39 && hp_log.comp_trip); } o2on = 0;
  // 모터 칩이 SD 를 읽어 만든 기록 그대로 (sd_sense.c): 느린 차단이 까닭 11 로 오고, P-FET 2 단락이 겹쳐도 0.6초 안에 공통 15 V 를 끊음
  begin(); TRIP(3000); ck("느린 차단: 읽은 까닭 11, E39", 0, su.snap.why == 11 && SHOW == 39 && !phys);
  begin(); pf2 = 1; go(60000, 1, 1, 0); { uint32_t t0 = t; slow = 1; int k2 = 0; for (; k2 < 40 && vf > 5; k2++) go(50, 1, 1, 0); ck("P-FET 2 단락 + 느린 차단: 읽은 기록만으로 0.6초 안", t - t0, vf < 5 && t - t0 <= 600u); go(3000, 1, 1, 0); ck("E52", 0, SHOW == 52 && !phys); } pf2 = 0; hp_service_clear_comp();
  begin(); trip = 1; go(3000, 1, 1, 0); ck("순간 과전류는 11 이 아님", 0, (su.snap.why & 0x7F) == CS_OC && SHOW != 39);
  sdfit = 0;
  shf = 0; shbad = 1; begin(); go(60000, 1, 1, 0); ck("몸통 NTC 없는 판: 영향 없음", 0, phys && !o.hp.error);
  printf("압축기 보호 E39·E49·E51·E52 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
