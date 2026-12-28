// H63 화면 시험 (설계 12-26, 전장 test_outage 의 전원 모형을 빌림). 원본 머리말: 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "rl78_app.h"
#include "ntc_plant.h"
#include "ntc_conv.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static float tamb = 23; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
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
  in.moist_pct = 60; in.r_drum_in = inv(o.hp.comp ? 58 : 30, 0); in.r_fire = inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  app_step(&a, &in, &o); if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; app_init(&a, PRG_COTTON); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(600000, 1, 1, 0); }

static int show(void) { return code_show(o.hp.error, o.hp.err_detail, o.hp.state == ST_FAULT, 0, 0, o.hp.warn_hot, o.hp.warn_lint, o.hp.blow_only, o.hp.warn_filter, o.hp.warn_sponge); }
int main(void) {
  rxfirst = loose = 0; t = 1000;
  begin(); tdo = 55; go(1000, 1, 1, 0); go(60000, 0, 1, 0); go(3000, 1, 1, 0);
  ck("긴 정전 뒤 55 °C: 화면 H63", 0, show() == C_POWER_HOT && o.hp.state == ST_IDLE);
  tdo = 30; go(60000, 1, 1, 0); ck("식어도 문 열 때까지 H63", 0, show() == C_POWER_HOT);
  go(2000, 1, 0, 0); ck("문 열면 H63 지움", 0, show() != C_POWER_HOT && !o.safe.hot_load);
  begin(); tdo = 45; go(1000, 1, 1, 0); go(60000, 0, 1, 0); go(3000, 1, 1, 0); ck("45 °C 면 H63 없음", 0, show() != C_POWER_HOT);
  begin(); tdo = 55; go(1000, 1, 1, 0); go(1000, 0, 1, 0); go(3000, 1, 1, 0); ck("짧은 정전 (1 s) 55 °C 도 H63", 0, show() == C_POWER_HOT);
  // 인증: 전원 복귀 직후 E50 조건이면 E50 이 먼저, H63 아님
  begin(); tdo = 55; go(1000, 1, 1, 0); go(60000, 0, 1, 0); tdo = 95; go(3000, 1, 1, 0);
  ck("복귀 직후 화재 조건: E50 먼저", 0, show() == C_FIRE && o.hp.alarm_fire && o.hp.err_detail != C_POWER_HOT);
  begin(); tdo = 95; go(1000, 1, 1, 0); go(60000, 0, 1, 0); go(3000, 1, 1, 0); ck("정전 순간부터 화재 온도: E50", 0, show() == C_FIRE);
  // 서비스 17:40: 추운 방 (H61) 에서 정전돼도 H63 이 먼저, 문을 열면 H61 로 돌아감
  begin(); tdo = 55; go(1000, 1, 1, 0); go(60000, 0, 1, 0); tamb = 3; go(3000, 1, 1, 0); go(200, 1, 1, 1); go(3000, 1, 1, 0);
  ck("추운 방 정전: H63 이 H61 보다 먼저", 0, show() == C_POWER_HOT);
  go(2000, 1, 0, 0); go(2000, 1, 1, 0); go(200, 1, 1, 1); go(2000, 1, 1, 0); ck("문 연 뒤 H61", 0, show() == C_COLD_ROOM); tamb = 23;
  printf("H63 화면 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
