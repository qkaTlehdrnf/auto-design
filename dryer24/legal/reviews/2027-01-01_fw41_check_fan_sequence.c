// 41판: 저압 스위치 (E31 까닭 3·4, E58, "- - -", 기록), "모듈 뗌", LPS?·VERS?·SND, 스피커와 부저. 전원·모터 모형은 test_svcmenu.c 와 같음. 인증 155·159·161·163·165·166절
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
static int istuck; static SvcMenu M; static SvmOut S; static PLock PL; static int combo, svc, stopb, leave, cut, fit2 = 1, saves, auxon; static float fk = 1, hzmax; static const float* T; static float tamb = 23; static float rl = 2200; static int gone, mout, wipe, wgot, usenv, chkmax, chkon, heatv, buzon, spkon; static AppNv NV;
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
  if (gone) { in.r_cond = in.r_dis = in.r_shell = in.r_evap_in = in.r_suction = 1; in.hp_switch_ok = 0; } if (gone == 2) in.r_suction = inv(am, 0); in.lps_fit = 1; { const float R = gone ? 1e9f : rl; in.r_lps = R / (R + 4700.f); } in.ver_comm = 12; in.wipe = (uint8_t)wipe; wipe = 0;
  in.ntc2_fit = fit2; SvmIn k; memset(&k, 0, sizeof k); k.combo = (uint8_t)combo; k.svc_btn = (uint8_t)svc; k.stop = (uint8_t)stopb; k.leave = (uint8_t)leave; k.module_out = (uint8_t)mout; mout = 0; combo = stopb = leave = 0; svm_pre(&M, &a, &in, &k, 0);
  in.ipm_fit = in.aux_fit = 1; { static float p, q2; p += o.hp.ipm_fan_pct * 60.f * AUX_PPR / 60.f * .05f * !istuck; in.ipm_pulses = (uint16_t)p; p -= in.ipm_pulses; q2 += (o.hp.aux_fan ? 1300 : 0) * AUX_PPR / 60.f * .05f; in.aux_pulses = (uint16_t)q2; q2 -= in.aux_pulses; }
  app_step(&a, &in, &o); svm_post(&M, &a, &in, &o, &S); saves += S.need_save; if (o.wiped) wgot = o.wiped; chkon = o.lps_chk ? chkon + 50 : 0; if (chkon > chkmax) chkmax = chkon; buzon += o.buz; spkon += o.spk; if (o.lps_chk && (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir || o.hp.pump || o.hp.preheat || o.buz || o.spk || o.hp.buzzer || o.left.show || app_code(&o))) heatv++; if (o.hp.comp && o.hp.comp_hz > hzmax) hzmax = o.hp.comp_hz; if (o.hp.comp && o.hp.aux_fan) auxon++; if (trip == 1) ocp = 1; else if (trip) mf = M_V15; comp(!(rxfirst && noff > 500), mains); trip = 0; moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(1, d, b); mv |= moved; } return mv; }
static const float N23[7] = {34.9f, 31, 31, 12.5f, 16, 40.8f, 54.7f}, L23[7] = {34.8f, 31, 31, 12.3f, 21.5f, 40.6f, 59.7f}, A23[7] = {34.8f, 31, 31, 12.5f, 19.1f, 40.7f, 57.2f}, H35[7] = {45.7f, 41, 41, 20.5f, 26, 52.3f, 67.2f}, W23[7] = {41, 31, 31, 11.2f, 13.5f, 43.3f, 57};
static void begin(int region) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; tamb = 23; T = N23; fk = 1; cut = 0; fit2 = 1; svc = 0;
  app_init(&a, PRG_COTTON); if (region >= 0) app_set_region(&a, (uint8_t)region); hp_factory_ref(2000, 2800); svm_init(&M, IOP, &PL); PL.free = 1; go(200000, 1, 0); go(3000, 0, 0); go(3000, 1, 0); }
static void menu(int refrig) { combo = 1; go(500, 1, 0); if (refrig) { svc = 1; go(1500, 1, 0); svc = 0; go(500, 1, 0); } }
static void item(int want) { for (int i = 0; i < 20 && S.next != want; i++) { go(200, 1, 1); go(200, 1, 0); go(200, 1, 1); go(200, 1, 0); } }   // 시작 버튼으로 켜고, 다시 눌러 다음 차례로
static int test(void) { uint32_t t1 = t; saves = 0; hzmax = 0; auxon = 0; go(300, 1, 1); go(200, 1, 0); int i = 0; for (; i < 2400 && S.busy; i++) go(1000, 1, 0); return (int)((t - t1) / 1000); }
static void open_close(void) { go(3000, 0, 0); go(3000, 1, 0); }
static void all(int region, const float* x) { begin(region); T = x; menu(1); item(SI_REFRIG_TEST); open_close(); }
#include "app_view.h"
#include "panel_cmd.h"
#define CODE app_code(&o)
#define WHY anv_cause(&NV, 31)
static void boot(void) { anv_boot(&NV, &IO, 7); app_init(&a, PRG_COTTON); app_set_nv(&NV); app_set_region(&a, RG_KR); hp_factory_ref(2000, 2800); svm_init(&M, &IO, &PL); memset(&o, 0, sizeof o); w = fan = vf = vc = 0; q = pb = 0; rx_reset(); phys = 0; E = 47; }
static void fresh(void) { memset(F, 0xFF, sizeof F); NvLock z = {0}; z.prov = 1; nv_save2(&IO, NV_LOCK, LK_VER, &z, sizeof z); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); rl = 2200; gone = 0; tamb = 23; T = N23; svc = 0; dry = 0; tdo = 35; begin(RG_KR); boot(); PL.free = 1; hp_log.ntc_ok = 1; go(200000, 1, 0); go(3000, 0, 0); go(3000, 1, 0); chkmax = heatv = 0; }
static void reboot(void) { const uint32_t t1 = t; (void)t1; memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); boot(); go(6000, 1, 0); go(3000, 0, 0); go(3000, 1, 0); }
static int start(void) { go(300, 1, 1); for (int i = 0; i < 120 && !o.hp.comp; i++) go(1000, 1, 0); return o.hp.comp; }
static void halt(void) { go(3000, 0, 0); app_new_program(&a, PRG_COTTON); go(3000, 0, 0); go(190000, 1, 0); }   // 취소하고 3분 넘게 쉼
static int run_open(void) { int i = 0; if (!start()) return -1; rl = 12200; for (; i < 400 && !o.lps_chk && CODE != 31; i++) go(500, 1, 0); return i / 2; }
static const char* say(const char* c) { static char out[64]; out[0] = 0; for (; *c; c++) anv_serial(&NV, t, 1, *c, 1, out); anv_serial(&NV, t, 1, '\r', 1, out); return out; }
static int is(const char* c, const char* w0) { const char* r = say(c); const int ok = !strncmp(r, w0, strlen(w0)) && !strcmp(r + strlen(w0), "\r\n"); if (!ok) printf("  %s -> %s", c, r); return ok; }
// 기록 네 가지 (인증 163절): 0 켜기 전 열림, 1 운전 중 열림, 2 10번을 지나 횟수만 0, 3 전원을 껐다 켠 뒤
static void record(int k) { fresh(); LpRec r0 = a.lp.r; (void)r0;
  if (k == 0) { rl = 12200; go(12000, 1, 0); rl = 2200; go(1000, 1, 0); menu(1); item(SI_REFRIG_TEST); go(6000, 0, 1); go(1000, 0, 0); go(1000, 1, 0); }   // 검지기 확인으로 E31 을 잠깐 쉬는 동안 선이 끊김
  else { run_open(); rl = 2200; go(190000, 1, 0); halt(); if (k == 2) for (int i = 0; i < 11; i++) { start(); halt(); } if (k == 3) reboot(); } }
int main(void) {
  fresh(); run_open(); printf("확인 시작: 팬 %d 압축기 %d\n",o.hp.aux_fan,o.hp.comp); rl=2200; int f=o.hp.aux_fan,c0=o.hp.comp; for(int k=0;k<3000;k++){ go(100,1,0); if(o.hp.aux_fan!=f||o.hp.comp!=c0){ printf("  %.1f초: 보조 팬 %d, 압축기 %d, 송풍 %d, 확인 %d\n",(k+1)*.1,o.hp.aux_fan,o.hp.comp,(int)o.hp.fan_pct,o.lps_chk); f=o.hp.aux_fan;c0=o.hp.comp; } }
  return 0; }
