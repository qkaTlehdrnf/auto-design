// 서비스 메뉴 → 압축기·냉매 점검 (전장 35판). 전원, 모터, 안전 회로 모형은 test_trip.c 와 같음. 온도는 서비스 sig_d5.json (계산) 의 값
// 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "svc_menu.h"
#include "panel_cmd.h"
#include "hp_region.h"
#include "ntc_plant.h"
#include "ntc_conv.h"
#include "codes.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static float invs(float T) { float lo = 0.03f, hi = 0.998f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if (ntc_shell_c(m) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static float tw = 40; static int tcox, wfit = 1; static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static float tsh = 70; static int slow, slowq, dry, shf, shc, shbad, cmpdead, pf2, o2on, o2off, sdcut, sdfit, tdisr, aarm, adel, arem; static int rxfirst, loose, moved, resets; static int sdpin = 1; static float vsag = 230; static float ths = 55; static float tdis0 = 40; static int sump, pre, dlag, hps = 1, phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? vsag : 0.f, vc, sqrtf(2 * E / 660e-6f), sdpin);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
static float tv1 = .63f, tv2 = .65f;   // 물통 홀 둘 (제품 빌드에서는 늘 봄): 빈 물통
static uint8_t F[NV_SIZE]; static void frd(uint16_t a0, void* p, uint16_t k) { memcpy(p, F + a0, k); } static uint8_t fwr(uint16_t a0, const void* p, uint16_t k) { for (int i = 0; i < k; i++) F[a0 + i] &= ((const uint8_t*)p)[i]; return 1; } static uint8_t fer(uint16_t a0) { memset(F + a0, 0xFF, NV_BLOCK); return 1; }
static const NvIo IO = {frd, fer, fwr}; static const NvIo* IOP;
static int istuck; static SvcMenu M; static SvmOut S; static PLock PL; static int combo, svc, stopb, leave, cut, fit2 = 1, saves, auxon; static float fk = 1, hzmax; static const float* T; static float tamb = 23;
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; in.tank_v1 = tv1; in.tank_v2 = tv2; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); static int d1 = 1, d2 = 1; in.door_a = in.door_b = (uint8_t)(dlag ? d2 : door); d2 = d1; d1 = door;   // dlag: MCU 가 문 신호를 100 ms 늦게 읽음 (15 V 는 하드웨어가 바로 끊음)
  in.start_btn = (uint8_t)btn; in.shell_fit = (uint8_t)shf; in.sd_fit = (uint8_t)sdfit; in.r_shell = shbad == 1 ? 1.f : shbad == 2 ? 0.f : invs(tsh); if (shf) { if (shbad || tsh < -9 || (tsh > 115 && !cmpdead)) shc = 1; else if (tsh < 95) shc = 0; } else shc = 0; if (aarm) in.arm_remote_btn = in.arm_sched_btn = 1; if (adel) { in.delay_min = (uint16_t)adel; in.delay_local = 1; } in.remote_req = (uint8_t)arem; aarm = adel = arem = 0; in.hp_switch_ok = (uint8_t)hps; in.sump_hi = (uint8_t)sump; in.preheat_ok = (uint8_t)pre; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); const int O2 = o2on || (!o2off && hps && !shc && !o.safe.tst_hps); static uint8_t wl; if (o.safe.tst_wind || tw > 140 || tw < -8.9f) wl = 1; else if (o.safe.wind_rst || o.safe.standby) wl = 0; if (!wfit) wl = 0;
  in.wind_fit = in.tco_fit = (uint8_t)wfit; in.tco_a = !o.safe.standby && !o.safe.wind_rst; in.tco_b = in.tco_a && !tcox; in.r_wind = tw < -200 ? 1.f : pl_seat(NS_WIND, tw);
  uint8_t e1 = !wl && !tcox && !o.safe.wind_rst && sup && door && q && !in.cmp_fire, e2; if (!e1) slowq = 0; else if (slow) slowq = 1; slow = 0; e2 = e1 && ((!slowq && O2) || pf2); vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  sdpin = !(e1 && !sdcut && (slowq || !O2));
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * fk * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? 28.f * fk * o.hp.fan_pct : 0, fan, mains ? vsag : 0.f, vf, vc, ths) && !(rxfirst && noff > 500)) in.frame = f;
  in.moist_pct = dry ? 0.3f : 60; const int hot = o.hp.comp; const float am = tamb;
  in.r_amb = inv(am, 0); in.r_drum_in = pl_seat(NS_IN, hot ? T[0] : am); in.r_drum_out = pl_seat(NS_OUT, hot ? T[1] : am); in.r_fire = inv(hot ? T[2] : am, 0); in.r_evap_in = cut ? 1.0f : inv(hot ? T[3] : am, 0); in.r_suction = inv(hot ? T[4] : am, 0); in.r_cond = inv(hot ? T[5] : am, 0); in.r_dis = inv(hot ? T[6] : am, 1);
  if (!hot) in.r_wind = pl_seat(NS_WIND, am); in.r_shell = invs(hot ? T[6] - 5 : am);
  in.ntc2_fit = fit2; SvmIn k; memset(&k, 0, sizeof k); k.combo = (uint8_t)combo; k.svc_btn = (uint8_t)svc; k.stop = (uint8_t)stopb; k.leave = (uint8_t)leave; combo = stopb = leave = 0; svm_pre(&M, &a, &in, &k, 0);
  in.ipm_fit = in.aux_fit = 1; { static float p, q2; p += o.hp.ipm_fan_pct * 60.f * AUX_PPR / 60.f * .05f * !istuck; in.ipm_pulses = (uint16_t)p; p -= in.ipm_pulses; q2 += (o.hp.aux_fan ? 1300 : 0) * AUX_PPR / 60.f * .05f; in.aux_pulses = (uint16_t)q2; q2 -= in.aux_pulses; }
  app_step(&a, &in, &o); svm_post(&M, &a, &in, &o, &S); saves += S.need_save; if (o.hp.comp && o.hp.comp_hz > hzmax) hzmax = o.hp.comp_hz; if (o.hp.comp && o.hp.aux_fan) auxon++; if (trip == 1) ocp = 1; else if (trip) mf = M_V15; comp(!(rxfirst && noff > 500), mains); trip = 0; moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(1, d, b); mv |= moved; } return mv; }
static const float N23[7] = {34.9f, 31, 31, 12.5f, 16, 40.8f, 54.7f}, L23[7] = {34.8f, 31, 31, 12.3f, 21.5f, 40.6f, 59.7f}, A23[7] = {34.8f, 31, 31, 12.5f, 19.1f, 40.7f, 57.2f}, H35[7] = {45.7f, 41, 41, 20.5f, 26, 52.3f, 67.2f}, W23[7] = {41, 31, 31, 11.2f, 13.5f, 43.3f, 57};
static void begin(int region) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; tamb = 23; T = N23; fk = 1; cut = 0; fit2 = 1; svc = 0;
  app_init(&a, PRG_COTTON); if (region >= 0) app_set_region(&a, (uint8_t)region); hp_factory_ref(2000, 2800); svm_init(&M, IOP, &PL); PL.free = 1; go(200000, 1, 0); go(3000, 0, 0); go(3000, 1, 0); }
static void menu(int refrig) { combo = 1; go(500, 1, 0); if (refrig) { svc = 1; go(1500, 1, 0); svc = 0; go(500, 1, 0); } }
static void item(int want) { for (int i = 0; i < 20 && S.next != want; i++) { go(200, 1, 1); go(200, 1, 0); go(200, 1, 1); go(200, 1, 0); } }   // 시작 버튼으로 켜고, 다시 눌러 다음 차례로
static int test(void) { uint32_t t1 = t; saves = 0; hzmax = 0; auxon = 0; go(300, 1, 1); go(200, 1, 0); int i = 0; for (; i < 2400 && S.busy; i++) go(1000, 1, 0); return (int)((t - t1) / 1000); }
static void open_close(void) { go(3000, 0, 0); go(3000, 1, 0); }
static void all(int region, const float* x) { begin(region); T = x; menu(1); item(SI_REFRIG_TEST); open_close(); }
int main(void) {
  rxfirst = loose = 0; t = 1000;
#ifdef HP_PRODUCT
  hp_heat_block(0); T = N23; tk_boot(0); begin(RG_KR); tk_step(t, .5f, .5f, 0); { const int z = tk_cal('Z'); tk_step(t, .5f, .5f - .186f, 0); ck("물통 맞춤", 0, !z && !tk_cal('S')); } go(3000, 1, 0);
#endif
  begin(RG_KR); ck("한 적 없으면 r40 은 ---", 0, svm_r40() == SVR_NONE); menu(0); item(SI_REFRIG_TEST); ck("조합만으로는 냉매 점검이 차례에 없음", 0, S.next != SI_REFRIG_TEST);
  begin(RG_KR); menu(1); ck("점검 중 시작 버튼: 팬 차례에서는 건조가 시작되지 않음", 0, (go(300, 1, 1), go(5000, 1, 0), S.item == SI_TEST_FAN && a.m.c.state == ST_IDLE && !o.hp.comp && !o.hp.drum_dir));
  begin(RG_KR); hp_log.aux_bad = 1; menu(0); item(SI_AUX_FAN); go(300, 1, 1); go(5000, 1, 0); { const int k = S.item == SI_AUX_FAN && o.hp.aux_fan == 2; go(37000, 1, 0); ck("보조 팬 차례 (16): 40초 돌고 스스로 끝나 합격, E27 지움, 다음은 펌프", (uint32_t)o.aux_test, k && o.aux_test == ATR_PASS && !hp_log.aux_bad && !o.hp.aux_fan && !S.item && S.next == SI_TEST_PUMP && a.m.c.state == ST_IDLE); }
  hp_log.aux_bad = 1; item(SI_AUX_FAN); go(300, 1, 1); go(5000, 1, 0); go(500, 0, 0); ck("  도는 중 문을 열면 5, E27 남음", (uint32_t)o.aux_test, o.aux_test == ATR_STOP && hp_log.aux_bad && !o.hp.aux_fan);
  go(500, 0, 0); go(300, 0, 1); go(500, 0, 0); ck("  문이 열린 채 시작을 누르면 6, 팬 안 돎", (uint32_t)o.aux_test, o.aux_test == ATR_BLOCK && hp_log.aux_bad && !o.hp.aux_fan); go(500, 1, 0); go(300, 1, 1); go(41000, 1, 0); ck("  문을 닫고 다시 누르면 돌고 합격", (uint32_t)o.aux_test, o.aux_test == ATR_PASS && !hp_log.aux_bad);
  all(RG_KR, N23); ck("차례가 냉매 점검", 0, S.next == SI_REFRIG_TEST);
  int s = test(); printf("  140 g 정상, 23 °C: %d 초, 최고 %.1f Hz, 번호 %d개, r40 %d\n", s, hzmax, S.n, S.r40); ck("정상 140 g: 번호 없음, r40 0, 45 Hz 를 안 넘음, 6분 넘게", 0, !S.n && S.r40 == 0 && hzmax > 44.9f && hzmax < 45.1f && s > 480 && s < 1500); ck("  끝난 뒤 압축기 섬, 대기로", 0, !o.hp.comp && a.m.c.state == ST_IDLE && !early);
  ck("  보통 건조로 이어지지 않음", 0, (go(60000, 1, 0), !moved && a.m.c.state == ST_IDLE));
  all(RG_KR, L23); test(); ck("냉매 -30 %: E31, r40 0, 환기, 시작 막음, 예열 금지, 저장 알림", 0, S.n == 1 && S.code[0] == 31 && S.r40 == 0 && hp_log.refc == REFC_SERVICE && o.hp.aux_fan == 2 && !o.hp.comp && !stg_start_ok(&M.g) && !PL.free && saves >= 1);
  all(RG_AU, N23); test(); ck("호주 140 g 정상", 0, o.charge_g == 140 && !S.n && S.r40 == 0);
  all(RG_NA, A23); test(); ck("북미 114 g 정상", 0, o.charge_g == 114 && !S.n && S.r40 == 0);
  all(-1, N23); test(); ck("지역 값 없음: r40 1, E31 없음", 0, !S.n && S.r40 == 1);
  all(RG_KR, H35); tamb = 35; go(3700000, 1, 0); open_close(); if (S.next != SI_REFRIG_TEST) { menu(1); item(SI_REFRIG_TEST); open_close(); } s = test(); printf("  35 °C: %d 초, 번호 %d개, r40 %d, 보조 팬 %d\n", s, S.n, S.r40, auxon); ck("35 °C 방 정상, 방 온도 보조 팬은 쉼", 0, !S.n && S.r40 == 0 && !auxon);
  all(RG_KR, W23); test(); ck("온도 차만 큼: 번호 없이 r40 2", 0, !S.n && S.r40 == 2 && S.why == SVW_FLOW_DT);
  all(RG_KR, N23); fk = 1.2f; s = test(); ck("송풍 회전수 +20 %: H01, r40 2, 압축기를 켜기 전에 끝", 0, S.n == 1 && S.code[0] == C_FILTER && S.r40 == 2 && hzmax == 0);
  all(RG_KR, N23); fk = 0.7f; test(); ck("송풍 회전수 -30 %: E25, r40 2", 0, S.n == 1 && S.code[0] == C_BLOWER && S.r40 == 2 && hzmax == 0);
  all(RG_KR, N23); hp_log.fan_ref_still = 0; test(); ck("공장 기준 회전수 없음: r40 2", 0, !S.n && S.r40 == 2 && S.why == SVW_REF);
  all(RG_KR, L23); cut = 1; test(); ck("증발기 입구 센서 끊김: 그 센서의 번호, E31 없음, r40 2", 0, S.n == 1 && S.code[0] == C_NTC + NTC_EVAP_IN && S.r40 == 2 && !hp_log.refc);
#ifndef HP_PRODUCT
  all(RG_KR, L23); fit2 = 0; test(); ck("센서 두 개가 없는 판: r40 2", 0, !S.n && S.r40 == 2 && S.why == SVW_SENSOR);
#endif
  all(RG_KR, N23); tamb = 40; go(3700000, 1, 0); open_close(); if (S.next != SI_REFRIG_TEST) { menu(1); item(SI_REFRIG_TEST); open_close(); } test(); ck("40 °C 방: r40 2, 압축기 안 켬", 0, S.r40 == 2 && S.why == SVW_ROOM && hzmax == 0);
  all(RG_KR, L23); go(300, 1, 1); go(300000, 1, 0); ck("  도는 중", 0, S.busy && o.hp.comp); go(3000, 0, 0); ck("도중에 문을 엶: r40 2, 멈춤", 0, S.r40 == 2 && S.why == SVW_STOP && !o.hp.comp && !S.busy); go(60000, 1, 0); ck("  닫아도 저절로 안 돎", 0, !moved && a.m.c.state == ST_IDLE); test(); ck("  다시 누르면 처음부터 판정 (E31), 압축기 3분 지킴", 0, S.n == 1 && S.code[0] == 31 && !early);
  all(RG_KR, L23); go(300, 1, 1); go(300000, 1, 0); stopb = 1; go(5000, 1, 0); ck("정지: r40 2, 압축기 섬", 0, S.r40 == 2 && !o.hp.comp);
  all(RG_KR, L23); go(300, 1, 1); go(300000, 1, 0); go(300, 1, 1); go(5000, 1, 0); ck("도는 중 누름: 멈추고 다음 차례", 0, S.r40 == 2 && !o.hp.comp && S.next == SI_TEST_FAN);
  all(RG_KR, N23); M.g.need_refrig = 1; test(); ck("모듈 교체 뒤 합격: 시작이 풀림, 저장 알림", 0, stg_start_ok(&M.g) && saves == 1);
  // E31 뒤에 푸는 길 (36판)
  all(RG_KR, L23); test(); T = N23; ck("E31: r41 은 없음", 0, svm_r40() == 0 && svm_r41() == SVR_NONE);
  leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); go(300, 1, 1); go(60000, 1, 0); ck("E31 뒤 메뉴 밖: 시작 안 됨, 환기, 막음 알림", 0, S.blocked && o.hp.aux_fan == 2 && !moved);
  menu(0); go(3000, 0, 0); go(6000, 0, 1); go(500, 0, 0); ck("  서비스 버튼 없이는 확인이 안 됨", 0, hp_refc_on() && !S.refc_wait); leave = 1; go(500, 1, 0);
  menu(1); ck("  서비스 버튼까지: 확인을 기다림, 계속 환기", 0, S.refc_wait && o.hp.aux_fan == 2 && S.item == 0); go(300, 1, 1); go(5000, 1, 0); ck("  확인 전 시작 누름: 아무것도 안 돎", 0, !S.item && !moved); go(7000, 1, 1); go(500, 1, 0); ck("  문을 닫은 채 7초는 안 됨", 0, S.refc_wait);
  go(2000, 0, 0); go(4000, 0, 1); go(500, 0, 0); ck("  4초는 안 됨", 0, S.refc_wait); go(5500, 0, 1); go(500, 0, 0); ck("  문 열고 5초: 확인됨, 다음은 냉매 점검, 기록은 남음, 환기는 계속", 0, !S.refc_wait && S.next == SI_REFRIG_TEST && hp_log.refc && o.hp.aux_fan == 2 && !o.hp.comp && !o.alarm_refc);
  { const SvcMenu m0 = M; const HpLog h0 = hp_log; (void)h0; leave = 1; go(500, 1, 0); go(2000, 1, 0); ck("  점검하지 않고 나가면 다시 E31", 0, hp_refc_on() && o.hp.err_detail == ERRD_REFC && o.hp.aux_fan == 2); (void)m0; }
  #define CONFIRM do { menu(1); go(2000, 0, 0); go(5500, 0, 1); go(500, 0, 0); go(3000, 1, 0); } while (0)
  CONFIRM; T = L23; test(); ck("  또 부족하면 다시 E31, 환기", 0, S.n == 1 && S.code[0] == 31 && hp_refc_on() && S.blocked && o.hp.aux_fan == 2 && !early);
  leave = 1; go(500, 1, 0); CONFIRM; fk = 1.2f; test(); fk = 1; ck("  판정하지 못하면 (r40 2, r41 5) 풀리지 않음", 0, S.r40 == 2 && svm_r41() == 5 && hp_log.refc && S.blocked); leave = 1; go(500, 1, 0); go(2000, 1, 0); ck("  나가면 다시 E31", 0, hp_refc_on() && o.hp.aux_fan == 2);
  menu(1); go(2000, 0, 0); go(5500, 0, 1); go(500, 0, 0); go(590000, 1, 0); { const int k = !S.refc_wait && S.next == SI_REFRIG_TEST; go(20000, 1, 0); ck("  확인 뒤 10분 안에 시작하지 않으면 거둠, 다시 E31 과 환기", 0, k && S.refc_wait && hp_refc_on() && o.hp.aux_fan == 2); } T = N23; go(300, 1, 1); go(60000, 1, 0); ck("  거둔 뒤에는 눌러도 안 돎", 0, !moved && !S.item); leave = 1; go(500, 1, 0);
  CONFIRM; fk = 1.2f; test(); fk = 1; go(2000, 0, 0); go(3000, 1, 0); go(300, 1, 1); go(60000, 1, 0); ck("  확인 한 번으로 점검 한 번: 판정 못 한 뒤 바로 누르면 안 돎, 다시 기다림", 0, S.refc_wait && !moved && hp_refc_on() && o.hp.aux_fan == 2); leave = 1; go(500, 1, 0);
  CONFIRM; T = N23; saves = 0; test(); ck("  합격: E31 과 시작 막음이 풀림, 예열 금지는 남음, 저장 알림", 0, !hp_log.refc && !S.blocked && !PL.free && saves >= 1 && !S.n && S.r40 == 0 && !early);
  ck("  예열 금지는 누설 확인 (plock_leak_ok) 으로만", 0, !plock_allow(&PL, 1, 0) && !plock_leak_ok(&PL, 0, 7, 7) && plock_leak_ok(&PL, 1, 7, 7) && plock_allow(&PL, 1, 0));
  leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); go(300, 1, 1); go(200000, 1, 0); ck("  그 뒤 보통 건조가 돎", 0, o.hp.comp && a.m.c.state == ST_RUN);
  all(RG_KR, N23); M.g.need_refrig = 1; leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); go(300, 1, 1); go(60000, 1, 0); ck("모듈 교체 뒤 점검 전: 보통 시작이 막힘", 0, S.blocked && !moved && a.m.c.state == ST_IDLE); ck("  화면은 E56", 0, app_code(&o) == C_REPAIR_CHECK && !o.hp.error); hp_refc_fail(&a.m.c); go(100, 1, 0); ck("  E31 이 있으면 E31 이 먼저", 0, app_code(&o) == 31);
  all(RG_KR, W23); test(); ck("온도 차 (8) 는 r41 에서 9", 0, S.why == SVW_FLOW_DT && svm_r41() == 9);
  all(RG_KR, N23); leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); go(300, 1, 1); go(200000, 1, 0); ck("메뉴를 나가면 보통 건조", 0, o.hp.comp && a.m.c.state == ST_RUN);
  hp_log.refc = 0; begin(RG_KR); T = N23; menu(1); item(SI_REFRIG_TEST); open_close(); istuck = 1; test(); { int k = 0; for (int i = 0; i < S.n; i++) k |= S.code[i] == C_IPM_FAN; ck("방열팬이 멈춘 채 냉매 점검: E26 이 결과에 나옴", 0, k); } istuck = 0;
  // E34 두 번 (40판): 본체 시작이 막히고 E34 5초, 기사가 냉매 점검에 합격해야 풀림
  begin(RG_KR); hp_log.prot_lock = 1; hp_log.prot_run = 2; go(1000, 1, 0); ck("E34 막힘: 가만히 있으면 번호 없음", (uint32_t)app_code(&o), app_code(&o) != C_DIS_OVERHEAT); go(300, 1, 1); go(3000, 1, 0); { const int k = app_code(&o) == C_DIS_OVERHEAT && a.m.c.state == ST_IDLE && !o.hp.comp && !o.hp.fan_pct && !o.hp.aux_fan; go(3000, 1, 0); ck("  시작을 누르면 안 돌고 E34 5초", (uint32_t)app_code(&o), k && app_code(&o) != C_DIS_OVERHEAT); }
  T = N23; menu(1); item(SI_REFRIG_TEST); open_close(); go(300, 1, 1); go(20000, 1, 0); go(300, 1, 1); go(1000, 1, 0); ck("  점검을 도중에 그만두면 그대로", 0, hp_log.prot_lock); menu(1); item(SI_REFRIG_TEST); open_close(); test(); ck("  냉매 점검 합격: 풀림", (uint32_t)S.r40, S.r40 == 0 && !S.n && !hp_log.prot_lock && !hp_log.prot_run); leave = 1; go(500, 1, 0); go(3000, 0, 0); go(3000, 1, 0); go(300, 1, 1); go(200000, 1, 0); ck("  보통 건조가 다시 됨", 0, o.hp.comp && a.m.c.state == ST_RUN);
  // 저장: 전원을 꺼도 남음
  memset(F, 0xFF, sizeof F); IOP = &IO; begin(RG_KR); ck("저장: 빈 기판은 막지 않고 예열은 금지", 0, (svm_init(&M, IOP, &PL), stg_start_ok(&M.g) && !PL.free));
  T = L23; menu(1); item(SI_REFRIG_TEST); open_close(); test(); ck("  E31 뒤: 점검 남음이 저장됨", 0, anv_need(&IO)); hp_log.refc = 0; app_init(&a, PRG_COTTON); app_set_region(&a, RG_KR); svm_init(&M, IOP, &PL); go(5000, 1, 0); ck("  껐다 켜도 (E31 기록을 잃어도) 막힘, E56", 0, S.blocked && app_code(&o) == C_REPAIR_CHECK && !PL.free);
  hp_log.refc = 2; svm_init(&M, IOP, &PL); go(1000, 1, 0); T = N23; CONFIRM; test(); go(1000, 1, 0); ck("  합격하면 저장도 지워짐", 0, !anv_need(&IO) && !S.blocked && !hp_log.refc); { PLock q; SvcMenu z; svm_init(&z, IOP, &q); ck("  다시 켜도 풀린 채, 예열 금지는 남음", 0, stg_start_ok(&z.g) && !q.free); }
  printf("서비스 메뉴 냉매 점검 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
