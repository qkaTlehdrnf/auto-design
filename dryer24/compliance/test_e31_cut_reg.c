// 인증 재시험 (12-28, 36판): E31 → 푸는 길 → 전원을 아무 때나 끊기. 모형은 전장 test_svcmenu.c 에서 빌림. 아래는 원본 머리말
// 서비스 메뉴 → 압축기·냉매 점검 (전장 35판). 전원, 모터, 안전 회로 모형은 test_trip.c 와 같음. 온도는 서비스 sig_d5.json (계산) 의 값
// 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "svc_menu.h"
#include "rl78_boot.h"
#include <unistd.h>
#include <sys/wait.h>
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
static uint8_t F[NV_SIZE]; static void frd(uint16_t a0, void* p, uint16_t k) { memcpy(p, F + a0, k); } static long left = -1, ops; static int tick(void) { ops++; if (left < 0) return 1; if (!left) return 0; left--; return 1; }
static uint8_t fwr(uint16_t a0, const void* p, uint16_t k) { for (int i = 0; i < k; i++) { if (!tick()) return 0; F[a0 + i] &= ((const uint8_t*)p)[i]; } return 1; } static uint8_t fer(uint16_t a0) { for (unsigned i = 0; i < NV_BLOCK; i += 8) { if (!tick()) return 0; memset(F + a0 + i, 0xFF, 8); } return 1; }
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

static AppNv nv;
static void reboot(void) {   // 전원 끊김: RAM 은 모두 사라지고 플래시만 남음
  memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); memset(&M, 0, sizeof M); memset(&PL, 0, sizeof PL); hp_service_refc_pause(0);
  w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; rx_reset(); phys = 0; left = -1; svc = combo = leave = stopb = 0; T = N23; E = 47;
  rl78_boot(&a, &nv, &IO, 5, PRG_COTTON, RG_KR); svm_init(&M, &IO, &PL); if (!(hp_log.fan_ref_still > 500)) hp_factory_ref(2000, 2800); }
static int tries(void) { int mv = 0; mv |= go(3000, 1, 0); mv |= go(3000, 0, 0); mv |= go(1500, 1, 0); mv |= go(300, 1, 1); mv |= go(30000, 1, 0); aarm = 1; mv |= go(500, 1, 0); arem = 1; adel = 1; mv |= go(90000, 1, 0); return mv; }   // 본체 시작, 예약, 원격
static void fresh_board(void) { memset(F, 0xFF, sizeof F); left = -1; NvLock L; memset(&L, 0, sizeof L); L.prov = 1; nv_save2(&IO, NV_LOCK, LK_VER, &L, sizeof L); IOP = &IO; reboot(); go(200000, 1, 0); go(3000, 0, 0); go(3000, 1, 0); }
static void sick(void) { menu(1); item(SI_REFRIG_TEST); open_close(); T = L23; test(); T = N23; }
static void confirm(void) { menu(1); go(2000, 0, 0); go(5500, 0, 1); go(500, 0, 0); go(3000, 1, 0); }
static uint8_t K[NV_SIZE];
int main(void) { rxfirst = loose = 0; t = 1000;
#ifdef HP_PRODUCT
#error "개발 빌드로 돌릴 것"
#endif
  fresh_board(); go(300, 1, 1); go(200000, 1, 0); ck("정상 기판은 보통 건조가 돎", 0, o.hp.comp);
  fresh_board(); sick(); ck("E31", 0, app_code(&o) == 31 && o.hp.aux_fan == 2 && !o.hp.comp); go(3000, 1, 0);
  reboot(); int mv = tries(); ck("E31 에서 끊김: 다시 켜도 E31, 환기, 시작·예약·원격 안 됨", 0, !mv && app_code(&o) == 31 && o.hp.aux_fan == 2 && S.blocked && !PL.free);
  leave = 1; go(500, 1, 0); confirm(); ck("확인 누름 뒤 점검 대기, 환기 이어짐", 0, S.next == SI_REFRIG_TEST && !S.refc_wait && o.hp.aux_fan == 2);
  reboot(); mv = tries(); ck("확인 뒤에 끊김: 확인은 사라지고 E31, 시작 안 됨", 0, !mv && app_code(&o) == 31 && o.hp.aux_fan == 2);
  confirm(); go(300, 1, 1); go(300000, 1, 0); ck("  점검 도는 중", 0, o.hp.comp && S.busy); reboot(); mv = tries(); ck("점검 도중에 끊김: E31, 시작 안 됨", 0, !mv && app_code(&o) == 31 && o.hp.aux_fan == 2);
  confirm(); go(300, 1, 1); go(300000, 1, 0); hp_refc_fail(&a.m.c); go(200, 1, 0); ck("점검 도중 다시 누설: 0.2초 안에 압축기 섬, 환기", 0, !o.hp.comp && !o.hp.fan_pct && o.hp.aux_fan == 2); go(2000, 1, 0); mv = go(60000, 1, 0); ck("  저절로 이어지지 않음, E31", 0, !mv && app_code(&o) == 31);
  // 합격한 뒤 플래시 쓰기 한가운데 (한 바이트씩) 끊김: 어느 때든 예열 금지는 남고, 화면과 막음이 어긋나지 않음
  reboot(); go(1000, 1, 0); confirm(); go(300, 1, 1); { int i = 0; for (; i < 2400 && !(M.judged && M.saving); i++) go(50 * 20 > 0 && !M.judged && M.hz_ms && t - M.hz_ms > SVM_HOLD_MS - 5000u ? 50 : 1000, 1, 0); }
  ck("합격 판정 직후를 잡음", 0, M.judged && !hp_log.refc && M.saving); { const uint32_t t2 = t; int pp = fork(); if (!pp) { go(5000, 1, 0); reboot(); const int m2 = tries(); _exit(!m2 && app_code(&o) == 31); } int q1; waitpid(pp, &q1, 0); ck("합격 뒤 식히는 동안 끊김: 안전 쪽 (다시 E31, 점검을 다시)", 0, WEXITSTATUS(q1)); while (a.m.o.fan_pct || a.m.o.comp) go(50, 1, 0); printf("  합격에서 저장까지 식힘 %u 초\n", (unsigned)((t - t2) / 1000)); }
  fflush(stdout);
  ops = 0; int pfd = fork(); if (!pfd) { go(20000, 1, 0); const long x = ops; int fl = 0; reboot(); go(2000, 1, 0); fl = S.blocked || hp_log.refc; printf("  합격 뒤 20초에 껐다 켬: 막힘 %d, E31 기록 %d, 화면 %d, 예열 금지 %d, 플래시 동작 %ld\n", S.blocked, hp_log.refc, app_code(&o), !PL.free, x); fflush(stdout); _exit(fl); } int st0; waitpid(pfd, &st0, 0); ck("합격한 뒤 껐다 켜도 풀린 채", 0, !WEXITSTATUS(st0));
  int cnt[4] = {0}; long N = 0; for (long k = 0;; k++) { int pp = fork(); if (!pp) { left = k; for (int i = 0; i < 400 && left != 0; i++) step(1, 1, 0); const int all_ = left != 0; reboot(); go(2000, 1, 0); const int code = app_code(&o), b = S.blocked || hp_log.refc || (code == 53 || code == 50); int r = b ? 1 : 2; if (PL.free) r |= 4; if (b && !code) r |= 8; if (b && (k % 5 == 0) && tries()) r |= 16; if (all_) r |= 32; _exit(r); }
    int q1; waitpid(pp, &q1, 0); const int r = WEXITSTATUS(q1); N = k; cnt[0] += r & 1; cnt[1] += (r & 2) != 0; cnt[2] += (r & 12) != 0; cnt[3] += (r & 16) != 0; if (r & 32) break; }
  printf("  합격 기록: 끊긴 자리 %ld 곳, 막힘 %d, 풀림 %d, 예열 금지 사라짐·까닭 없는 막힘 %d, 막혔는데 돎 %d\n", N + 1, cnt[0], cnt[1], cnt[2], cnt[3]); ck("합격 기록 도중 끊김: 예열 금지 유지, 까닭이 보임, 막힌 채 안 돎", 0, !cnt[2] && !cnt[3]);
  // E31 이 처음 나는 순간의 기록 도중 끊김
  fresh_board(); menu(1); item(SI_REFRIG_TEST); open_close(); T = L23; go(300, 1, 1); { int i = 0; for (; i < 24000 && !(M.hz_ms && t - M.hz_ms > SVM_HOLD_MS - 200u); i++) go(50, 1, 0); }
  fflush(stdout); int shown = 0, lost = 0, first = 0, ran2 = 0; long N1 = 0; for (long k = 0;; k++) { int pp = fork(); if (!pp) { left = k; int saw = 0; for (int i = 0; i < 400 && left != 0; i++) { step(1, 1, 0); if (left != 0) saw |= app_code(&o) == 31; } const int all_ = left != 0; const int leaked = hp_log.refc != 0; reboot(); go(2000, 1, 0); const int code = app_code(&o), b = S.blocked || code == 31 || (code == 53 || code == 50); int r = (saw ? 1 : 0) | (b ? 2 : 0) | (leaked ? 4 : 0) | (all_ ? 8 : 0); if (b && k % 5 == 0 && tries()) r |= 16; _exit(r); }
    int q1; waitpid(pp, &q1, 0); const int r = WEXITSTATUS(q1); N1 = k; shown += r & 1; if (!(r & 2)) { if (r & 1) lost++; else first++; } ran2 += (r & 16) != 0; if (r & 8) { ck("  끝까지 가면 E31 이 남", 0, (r & 7) == 7); break; } }
  printf("  E31 기록: 끊긴 자리 %ld 곳, 화면에 E31 을 본 뒤 %d (잃은 것 %d), 화면 전이라 풀린 채 %d, 막혔는데 돎 %d\n", N1 + 1, shown, lost, first, ran2); ck("화면에 E31 이 나온 뒤에는 어느 때 끊겨도 막힘", 0, !lost && !ran2);
  // 방열팬 (65절)
  fresh_board(); istuck = 1; ths = 70; go(300, 1, 1); go(300000, 1, 0); ck("방열팬 멈춤: E26, 건조는 이어 돎", 0, app_code(&o) == C_IPM_FAN && o.hp.comp && o.ipm_fault); istuck = 0; go(20000, 1, 0); ck("  다시 돌면 지워짐", 0, !o.ipm_fault);
  ths = NAN; go(3000, 1, 0); ck("IPM 온도 모름: 전속", 0, o.hp.ipm_fan_pct == 100 || !o.hp.comp); printf("  온도 모를 때 팬 %d %%, 압축기 %d, 번호 %d\n", o.hp.ipm_fan_pct, o.hp.comp, app_code(&o));
  ths = 55; go(200000, 1, 0); IpmHot h; memset(&h, 0, sizeof h); int ms = 0; while (!ipm_hot_1ms(&h, 105.5f) && ms < 5000) ms++; ck("105 °C 0.5초에 끊음", 0, ms >= 498 && ms <= 501); ck("  온도를 모르게 돼도 켜진 정지는 유지", 0, ipm_hot_1ms(&h, NAN));
  printf("E31 전원 끊기·방열팬 (인증) %d, 불합격 %d\n", n, bad); return bad != 0; }
