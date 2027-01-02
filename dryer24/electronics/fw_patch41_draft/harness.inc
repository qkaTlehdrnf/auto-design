// 운전 끝내기 시험과 QA R57 시험 (ext/qa/qa_r57.c) 이 함께 쓰는 모형. 고치면 둘 다 돌릴 것
#include "rl78_app.h"
#ifdef QA_HOOK   // QA 가 센서 값을 바꿔 넣는 자리 (QA 파일이 이 함수를 줌)
void qa_hook(AppIn* p);
#else
#define qa_hook(p) ((void)0)
#endif
#include "ntc_plant.h"
#include "ntc_conv.h"
#include "codes.h"
#include "hp_region.h"
#include "panel_cmd.h"
#include "read_menu.h"
#include <stdlib.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
static int clog; static float ctin = 45, cmax = 63.5f;   // 막힌 필터: 입구가 압축기가 돌면 63.5 °C 로 감 (시정수 70초), 송풍 회전수는 상한에 붙음
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static uint8_t g_pwr, g_lock; static float ths = 55, g_m = 60, g_kpa = 101.3f; static int32_t g_raw; static uint8_t g_ack = 1; static uint8_t g_pf = 1, g_pn = 1; static float tamb = 23; static uint16_t g_delay; static uint8_t g_st, g_rem, g_arm, g_wifi, g_dloc, g_sarm; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), 1);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
#include "cal_store.h"
static uint8_t EE[0x2000], g_hps; static void er(uint16_t x, void* p, uint16_t n) { memcpy(p, EE + x, n); } static uint8_t ee(uint16_t x) { memset(EE + (x & 0xFF00), 0xFF, 256); return 1; } static uint8_t ew(uint16_t x, const void* p, uint16_t n) { memcpy(EE + x, p, n); return 1; } const NvIo CIO = { er, ee, ew };
static float g_tin = 58; static uint8_t g_fit = 1, g_svc, g_sump, g_s2, g_tank, g_mode; static uint32_t v_t; static uint8_t v_p;   // g_mode: 밸브 0 정상, 1 배수 자리에 붙음, 2 노즐 자리에 붙음 (켠 뒤), 3 홀 선 끊김, 4 노즐 자리에서 힘이 풀림, 5 두 번 만에 돌아옴
static int pulls; static uint8_t hall(void) { const uint8_t v = o.wash_valve; if (v != v_p) { v_p = v; v_t = t; pulls += v; } static uint8_t st2; const int ok = t - v_t >= 300u;
  if (g_mode == 1) return 1; if (g_mode == 3) return 0; if (g_mode == 2) { if (v) st2 = 1; return !st2; } st2 = 0; if (g_mode == 4) return !(v && ok && t - v_t < 30000u); if (g_mode == 5) return !(v || pulls < 2) || !pulls; return v ? !ok : ok; }
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; in.delay_min = g_delay; in.pwr_cmd = g_pwr; g_pwr = 0; in.lock_cmd = g_lock; g_lock = 0; in.panel_fit = g_pf; in.panel_new = g_pn; in.st_level = g_st; in.remote_req = g_rem; in.arm_remote_btn = g_arm; in.wifi_set = g_wifi; in.delay_local = g_dloc; in.arm_sched_btn = g_sarm; g_sarm = 0; g_delay = 0; g_rem = 0; g_arm = 0; g_wifi = 0; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.wash_fit = g_fit; in.wash_drain = hall(); in.svc_wash = g_svc; in.sump_hi = g_sump; in.sump2 = g_s2; in.tank_full = g_tank; in.hp_switch_ok = !g_hps; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps && !g_hps; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? (clog ? 28.3f : 25.f) * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? (clog ? 28.3f : 25.f) * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, ths) && !(rxfirst && noff > 500)) in.frame = f;
  ctin += .05f * ((o.hp.comp ? cmax : 45.f) - ctin) / 70.f;
  in.moist_pct = g_m; in.press_ack = g_ack; in.press_raw = ++g_raw; in.press_kpa = g_kpa; in.r_drum_in = inv(clog ? ctin : o.hp.comp ? g_tin : 30, 0); in.r_fire = inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  qa_hook(&in); app_step(&a, &in, &o); if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go_(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }

static float lv, g_kg = 5; static int stuck; static float rate(void) { const float v = .05f / g_kg; return (v > .05f ? .05f : v) * (g_m > 12 ? 1 : (g_m + 1) / 13); }   // %/s: 물 0.5 mL/s (1 kg 아래는 0.05 %/s), 끝 12 % 는 느려짐
static int g_lvl = 1;
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 30; app_init(&a, PRG_COTTON); g_sump = g_s2 = g_tank = g_svc = g_mode = g_st = 0; g_fit = 1; tamb = 23; clog = 0; pulls = 0; lv = 0; g_lvl = 1; t += 5 * 3600000u; }
typedef struct { int ms, pump, bad, fan_w, e80, tail, other, left0, up, drain; uint8_t st; } R; static R r; static int hook; static uint32_t hook_at;   // pump: 밸브가 노즐 쪽일 때 펌프 ms, bad: 세척 중 송풍·드럼·압축기·히터가 켜짐
static uint32_t wet_hi;   // 물받이: 0 = 펌프 멈춤 수위, 60 mL = 플로트 높음 (52 아래에서 내려감), 나오는 물은 마르는 속도에 비례
static void sump(void) { if (!g_lvl) return; if (o.hp.comp && g_m > 0 && !stuck) lv += rate() * g_kg * .5f; if (stuck && o.hp.comp) lv += .02f; if (o.hp.pump && !o.wash_valve) lv -= .9f; if (lv < 0) lv = 0; if (lv > 60) g_sump = 1; else if (lv < 52) g_sump = 0; if (g_sump) { wet_hi += 50; } }
static void one(int d, int b) { sump(); const int l0 = o.left.show ? o.left.min : -1; const uint8_t w0 = o.wash_on; step(1, d, b); if (o.wash_on) { r.ms += 50; if (o.hp.fan_pct || o.hp.drum_dir || o.hp.comp) r.bad++; if (o.wash_valve && o.hp.pump) r.pump += 50; if (!o.wash_valve && o.hp.pump) r.drain += 50; if (!w0) r.left0 = l0; if (w0 && l0 >= 0 && o.left.show && o.left.min > l0) r.up++; } else if (o.wash_valve) r.other++; if (app_code(&o) == 80) r.e80++; }
static int run_(int prg, int rg, int rate10) { app_set_region(&a, (uint8_t)rg); for (int k = 0; k < 20; k++) one(0, 0); app_new_program(&a, (uint8_t)prg); g_m = 60; memset(&r, 0, sizeof r); for (int k = 0; k < 60; k++) one(1, 0); for (int k = 0; k < 4; k++) one(1, 1);
  const uint32_t t0 = t; for (int k = 0; k < 8 * 72000 && o.hp.state != ST_DONE && o.hp.state != ST_FAULT; k++) { if (!(k % 20) && g_m > 0) { stuck = !rate10; if (!stuck) { g_kg = rate10 * .1f; g_m -= rate(); } } int d = 1;
    if (hook && (hook >= 10 ? o.hp.state == ST_COOL && !o.wash_on : r.ms >= (int)hook_at)) { if (hook == 1) d = 0; if (hook == 2) { g_sump = 1; g_lvl = 0; } if (hook == 3) g_tank = 1; if (hook == 4) hp_log.refc = 1; if (hook == 5) hp_log.fire_lock = 1; if (hook == 6) g_s2 = 1; if (hook == 7) { r.st = o.hp.state; return (int)((t - t0) / 60000); } if (hook == 13) g_tank = 1; if (hook == 14) g_mode = 3; }
    one(d, 0); if (hook && hook < 10 && r.ms > (int)hook_at + 1000 && hook != 1 && o.hp.pump && o.wash_valve) r.tail++; }
  r.st = o.hp.state; return (int)((t - t0) / 60000); }
#define RUN(p, g, rt) (begin(), run_(p, g, rt))
#define HOOK(h, at, g) do { hook = h; hook_at = at; RUN(PRG_COTTON, g, 30); hook = 0; } while (0)
static void show(const char* s) { if (getenv("V")) printf("%s: %d ms, 뿌림 %d, 비움 %d, 도는 것 %d, 상태 %d, 한 %u 못 %u 까닭 %u 밸브 %u 남음 %d 늘 %d 뒤 %d\n", s, r.ms, r.pump, r.drain, r.bad, r.st, hp_log.wash_ok_n, hp_log.wash_miss_n, hp_log.wash_why, hp_log.wash_bad, r.left0, r.up, r.tail); }
static int beeps, ans, maxl, offat, lastshow, buz, comp_ms, zero, dash, early_d;   // 끝내기를 누른 뒤
static uint32_t te;
static void fol(int k, int d, int b) { while (k--) { one(d, b); beeps += o.end_beep; if (o.end_ans) ans = o.end_ans; if (o.hp.comp) comp_ms = (int)(t - te);
  if (o.end_dash) { dash |= 1 << o.end_dash; if (o.left.show) zero++; if (t - te < 179000) early_d = 1; } if (o.left.show || o.end_dash) { if (o.left.show && !o.left.min) zero++; if (o.left.show && o.left.min > maxl) maxl = o.left.min; if (fan > 101 || w > 3) lastshow = 1; } else if (o.hp.state == ST_DONE && o.powered && (fan >= 101 || w > 3)) lastshow = -1; buz += o.hp.buzzer; if (!o.powered && !offat) offat = (int)(t - te); } }
static void start_(int rg, int mins, int rate10) { app_set_region(&a, (uint8_t)rg); for (int k = 0; k < 20; k++) one(0, 0); app_new_program(&a, PRG_COTTON); g_m = 60; memset(&r, 0, sizeof r); for (int k = 0; k < 60; k++) one(1, 0); for (int k = 0; k < 4; k++) one(1, 1); stuck = 0; g_kg = rate10 * .1f;
  for (int k = 0; k < mins * 1200; k++) { if (!(k % 20) && g_m > 0) g_m -= rate(); one(1, 0); } }
static void press(void) { beeps = ans = maxl = offat = buz = comp_ms = zero = dash = early_d = 0; lastshow = 0; te = t; g_pwr = 3; fol(1, 1, 0); }
