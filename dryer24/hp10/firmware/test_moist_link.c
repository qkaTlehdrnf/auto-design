// 수분 전극 끊김 (E19) 과 시간 건조 시험 (전장 12-26, QA 조건). 앱 전체 (rl78_app) 에 전극 회로·빨래 모형을 붙임. 회로 값은 moist_link.h 머리말. 빨래 전도도와 드럼 닿음은 가정
#include "rl78_app.h"
#include "ntc_plant.h"
#include "ntc_conv.h"
#include "codes.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
#ifdef HP_10KG
#define MAXMIN 420
#else
#define MAXMIN 240
#endif
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static int cmpx, nofire; static float dnm; static float tamb = 23; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), 1);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
static float m0 = 60, rate = 1; static int njunk, brk, wet, lump, prg, fit = 1, ntest; static uint32_t t_brk;   // brk: 1 = A 선, 2 = B 선 끊김. wet: 전극 회로가 늘 젖음으로 읽힘. lump: 멈춘 드럼에서 젖은 덩어리 자리 (0 없음, 1 A-드럼, 2 B-드럼, 3 A-B-드럼)
static float g1(void) { return (float)rand() / RAND_MAX; }
// 전극 회로 (nF, MOhm, ms). gab·gad·gbd: 빨래 전도도 uS. 반환: 올린 0.4 ms 뒤 A 전압 비율, 전하 nC
static void circ(int b, double gab, double gad, double gbd, double tol, double ccab, float* v, float* q) {
  double C = 1.0 * tol, Vs = 5, va = 0, vb = 0, Q[2] = {0, 0}; const double h = 0.002; if (b == 1) { gab = gad = 0; C = 0; }
  for (int ph = 0; ph < 2; ph++) for (int k = 0; k < 10000; k++) {
    const double ia = ((ph ? 0 : Vs) - va) / 0.94 - gad * va - gab * (va - vb), ib = gab * (va - vb) - gbd * vb - (b == 2 ? 0 : vb / 0.2);   // uA
    const double a11 = ccab + C, a12 = -C, a22 = ccab + C, det = a11 * a22 - a12 * a12;   // 식: a11 va' + a12 vb' = ia
    // 뻣뻣한 젖은 경우: 전도도가 크면 암시적으로
    const double G11 = 1 / 0.94 + gad + gab, G12 = -gab, G22 = gab + gbd + (b == 2 ? 0 : 5.0), m11 = a11 + h * G11, m12 = a12 + h * G12, m22 = a22 + h * G22, dt = m11 * m22 - m12 * m12, r1 = h * ia, r2 = h * ib; (void)det;
    const double da = (m22 * r1 - m12 * r2) / dt, db = (m11 * r2 - m12 * r1) / dt; va += da; vb += db; Q[ph] += b == 0 ? vb / 0.2 * h : 0;
    if (!ph && k == 200) *v = (float)(va / Vs); }
  *q = (float)((Q[0] - Q[1]) / 2); }
static void probe(AppIn* in) {   // 빨래, 전극, 연결 시험
  static int pend; if (t_brk && t >= t_brk && !brk) brk = 1; const int mv = o.hp.drum_dir && vf > 10; if (o.hp.comp && vc > 10 && m0 > -4) m0 -= rate * .05f / 60;
  in->moist_pct = wet ? 60 : brk ? -6.5f : m0; in->moist_fit = (uint8_t)fit; if (!fit) return;
  static uint32_t junk; if (o.moist_test || pend) junk = t + 150; if (t < junk) in->moist_pct = -77;   // 펄스 동안과 직후에는 엉뚱한 값
  if (pend) { const double g = m0 > 10 ? 1000 : m0 > 0 ? 1 : 0.001; int l = mv ? (g1() < .5f ? (int)(g1() * 4) : 0) : lump; const double x = mv ? g1() * g : g; float v, q;
    circ(brk, l == 3 ? x : 0, l == 1 || l == 3 ? x * 5 : 0, l >= 2 ? x * 5 : 0, 0.95 + 0.1 * g1(), 0.1, &v, &q); in->moist_new = 1; in->moist_node = v; in->moist_q = q; pend = 0; ntest++; }
  if (o.moist_test) pend = 1; }
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.hp_switch_ok = 1; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire || cmpx; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? 28.f * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, 55) && !(rxfirst && noff > 500)) in.frame = f;
  in.drum_nm = dnm; probe(&in); in.r_drum_in = inv(o.hp.comp ? prg == PRG_DELICATE ? 42 : 58 : 30, 0); in.r_fire = nofire ? 1.0f : inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  app_step(&a, &in, &o); if (a.moist_use < -50) njunk++; if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static int tmin, got; static void rnd(void) { srand(3); ntest = 0; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; rnd(); app_init(&a, (uint8_t)prg); if (tmin) got = app_set_timed(&a, (uint16_t)tmin); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(20000, 1, 1, 0); }

static int show(void) { return code_show(o.hp.error, o.hp.err_detail, o.hp.state == ST_FAULT, 0, 0, o.hp.warn_hot, o.hp.warn_lint, o.hp.blow_only, o.hp.warn_filter, o.hp.warn_sponge); }

static int show_err(void) { return o.hp.error || o.hp.err_detail; }
static float run_out(void) { const uint32_t t0 = t; while (o.hp.state != ST_DONE && o.hp.state != ST_FAULT && o.hp.state != ST_IDLE && t - t0 < 9u * 3600000u) step(1, 1, 0); return (t - t0) / 60000.f; }
static void rst(int b, float m, int tm, int p) { brk = b; m0 = m; tmin = tm; prg = p; wet = lump = 0; t_brk = 0; rate = 1; tamb = 23; got = 0; begin(); }
int main(void) { setvbuf(stdout, 0, _IOLBF, 0);
  t = 1000; float x;
  { HpCtrl c; HpIn i; HpOut u; memset(&hp_log, 0, sizeof hp_log); hp_moist_link(1); hp_init(&c, 0); hp_service_comp_test(&c, 1); uint32_t on = 0; for (uint32_t s = 0; s < 3600000u; s += 500) { memset(&i, 0, sizeof i); i.t_ms = s; i.t_drum_in = i.t_cond = i.t_hs = 40; i.t_dis = 55; i.t_drum_out = i.t_amb = 25; i.v_in = 230; i.moist_pct = -6.5f; i.hp_switch_ok = 1; i.filter_in = 1; i.door_closed = i.door2 = s > 2000; i.start_pressed = s > 5000 && s < 6000; if (s == 4000) hp_service_comp_test(&c, 1); hp_step(&c, &i, &u); if (u.comp) on += 500; } ck("서비스 압축기 시험: 빈 드럼·전극 끊김이어도 약 30 분", on / 60000u, on > 28u * 60000u && on <= 30u * 60000u); hp_moist_link(0); }
  for (int b = 1; b <= 2; b++) { rst(b, 60, 0, 0); ck("시작 전 끊김: 자동 코스 거부 + E19", b, o.hp.state == ST_IDLE && !moved && show() == C_MOIST && o.hp.error == 0); }
  rst(1, 60, 200, 0); ck("끊긴 채 시간 건조 받음", 0, o.hp.state == ST_RUN && show() == C_MOIST); app_new_program(&a, 0); got = app_set_timed(&a, 200); ck("상한 150 분으로 자름", got, got == 150); app_new_program(&a, PRG_DELICATE); got = app_set_timed(&a, 200); ck("섬세 60 분", got, got == 60);
  rst(1, 60, 200, 0); x = run_out(); ck("150 분 뒤 식힘까지 하고 끝 + 확인 안내", (uint32_t)x, o.hp.state == ST_DONE && x > 150 && x < 175 && o.timed_check && show() == C_MOIST && !o.hp.error);
  rst(1, 60, 200, PRG_DELICATE); x = run_out(); ck("섬세 60 분 뒤 끝", (uint32_t)x, o.hp.state == ST_DONE && x > 60 && x < 85 && o.timed_check);
  rst(1, 60, 40, 0); x = run_out(); ck("40 분 골랐으면 40 분, 안내 없음", (uint32_t)x, o.hp.state == ST_DONE && x > 40 && x < 65 && !o.timed_check);
  rst(0, 60, 90, 0); x = run_out(); ck("정상 시간 건조 90 분, E19 없음", (uint32_t)x, o.hp.state == ST_DONE && x > 90 && x < 115 && show() != C_MOIST && !o.hp.error && !o.timed_check);
  rst(0, 60, 420, 0); ck("시간 건조 420 분을 고르면 240 분", got, got == 240); rate = 0; x = run_out(); ck("240 분을 다 쓰고 젖음: H07, 식힘까지 하고 끝", (uint32_t)x, o.hp.state == ST_DONE && x > 240 && x < 265 && show() == C_TIMEOUT && o.hp.warn_damp && !o.timed_check);
  rst(0, 2, 240, 0); x = run_out(); ck("240 분, 마름: H07 없음", (uint32_t)x, o.hp.state == ST_DONE && x > 240 && show() != C_TIMEOUT && !o.hp.error);
  for (int b = 1; b <= 2; b++) { rst(0, 60, 0, 0); go(37u * 60000u, 1, 1, 0); ck("정상 운전 중 E19 없음", b, o.hp.state == ST_RUN && show() != C_MOIST); brk = b; uint32_t t0 = t; while (o.hp.state == ST_RUN || o.hp.state == ST_CONFIRM) step(1, 1, 0); x = (t - t0) / 60000.f;
    ck("운전 중 끊김: 11 분 안에 식힘", (uint32_t)(x * 60), x < 11 && o.hp.state == ST_COOL && o.hp.error == ERR_TIMEOUT && o.hp.fan_pct); run_out(); ck("식힘 뒤 끝 + E19 + 젖은 채 기록", b, o.hp.state == ST_DONE && show() == C_MOIST && o.hp.warn_damp);
    app_new_program(&a, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(3000, 1, 1, 0); ck("다음 자동 코스 거부", b, o.hp.state == ST_IDLE && show() == C_MOIST);
    brk = 0; go(5000, 1, 0, 0); ck("고치면 풀림", b, show() != C_MOIST); go(2000, 1, 1, 0); go(200, 1, 1, 1); go(3000, 1, 1, 0); ck("고친 뒤 시작", b, o.hp.state == ST_RUN); }
  rst(0, 60, 0, 0); go(37u * 60000u, 1, 1, 0); brk = 1; while (o.hp.state != ST_COOL) step(1, 1, 0); go(5000, 1, 0, 0); ck("E19 식힘 중 문을 열면 끝", 0, o.hp.state == ST_DONE); go(2000, 1, 1, 0); go(200, 1, 1, 1); go(3000, 1, 1, 0); ck("이어서 가열하지 않음", 0, !o.hp.comp && o.hp.state == ST_DONE);
  int worst = 0, early19 = 0; for (int k = 0; k < 12; k++) { rst(0, 60, 0, 0); go(30u * 60000u + (uint32_t)k * 50000u, 1, 1, 0); brk = 1; run_out(); if (show() != C_MOIST) worst++; early19++; } ck("10 분 사이 어느 때 끊겨도 '다 마름' 으로 끝나지 않음", (uint32_t)worst, !worst);
  rst(0, 60, 180, 0); go(100u * 60000u, 1, 1, 0); brk = 1; go(12u * 60000u, 1, 1, 0); ck("시간 건조 중 끊김: 계속, 표시만", 0, o.hp.state == ST_RUN && o.hp.comp && show() == C_MOIST); run_out(); ck("150 분에서 끝", 0, o.hp.state == ST_DONE && o.timed_check);
  rst(0, 60, 240, 0); go(200u * 60000u, 1, 1, 0); brk = 1; x = run_out(); ck("150 분을 이미 넘겼으면 바로 식힘", (uint32_t)x, x < 35 && o.timed_check);
  const float dry[3] = {0, -2, -4}; for (int k = 0; k < 3; k++) { rst(0, dry[k], 0, 0); x = run_out(); ck("마른 빨래: E19 없이 짧게 끝", (uint32_t)x, o.hp.state == ST_DONE && show() != C_MOIST && !o.hp.error && x < 40 && ntest > 0); }
  rst(0, 60, 0, 0); wet = 1; x = run_out(); ck("늘 젖음 고장: 최대 시간에 끝, H07", (uint32_t)x, o.hp.state == ST_DONE && show() == C_TIMEOUT && x <= MAXMIN + 30 && x >= MAXMIN - 1);
  for (int l = 0; l < 4; l++) { rst(0, 60, 0, 0); lump = l; app_init(&a, 0); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(120000, 1, 1, 0); ck("멈춘 드럼에서 젖은 덩어리가 어디 있든 정상이면 시작", l, o.hp.state == ST_RUN && show() != C_MOIST); }
  rst(2, 60, 0, 0); lump = 2; app_init(&a, 0); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(60000, 1, 1, 0); ck("덩어리가 끊긴 B 를 가려도 1 분 안에 E19", 0, show() == C_MOIST && !o.hp.comp);
  // 구김 방지 (12-27): 실제 신호 길로. 켠 채 정상으로 끝낸 뒤 2시간
#define CREASE rst(0, 1, 0, 0); for (int k_ = 0; k_ < 200000 && o.hp.state != ST_CREASE && o.hp.state != ST_DONE && o.hp.state != ST_FAULT; k_++) step(1, 1, 0); if (o.hp.state != ST_CREASE) { bad++; printf("불합격 준비: 구김 방지에 못 들어감 (상태 %d, %d)\n", o.hp.state, o.hp.err_detail); }
  hp_crease(1); CREASE; { ck("끝나면 구김 방지로", o.hp.state, o.hp.state == ST_CREASE && o.hp.buzzer); int d = 0; for (int k = 0; k < 125 * 1200; k++) { step(1, 1, 0); d += w > 40; if (k == 100 * 1200) ck("  100 분: 켜져 있음, 자동 끔 없음", 0, o.powered && o.hp.state == ST_CREASE); } ck("  120 분 뒤 끝, 드럼이 정말 돎, 오류 없음", (uint32_t)d, o.hp.state == ST_DONE && d > 15 * 20 * 6 && !o.hp.error && !show_err()); go(16u * 60000u, 1, 1, 0); ck("  그 뒤 15 분에 자동 꺼짐", 0, !o.powered); }
  CREASE; for (int k_ = 0; k_ < 8000 && !o.hp.drum_dir; k_++) step(1, 1, 0); if (!o.hp.drum_dir) { bad++; puts("불합격 준비: 드럼이 안 돎"); } go(3000, 1, 1, 0); go(100, 1, 0, 0); ck("  도는 중 문 열림: 15 V 하드웨어로 끊기고 끝", 0, vf < 5 && o.hp.state == ST_DONE); go(2000, 1, 0, 0); ck("  닫아도 안 돎", 0, !go(1200000, 1, 1, 0) && o.hp.state == ST_DONE && !show_err());
  CREASE; go(60000, 1, 1, 0); cmpx = 1; go(1500, 1, 1, 0); cmpx = 0; ck("  화재 비교기: E50 잠금", 0, o.hp.error == ERR_FIRE && hp_log.fire_lock);
  CREASE; for (int k_ = 0; k_ < 8000 && !o.hp.drum_dir; k_++) step(1, 1, 0); if (!o.hp.drum_dir) { bad++; puts("불합격 준비: 드럼이 안 돎"); } tdo = 91; go(3000, 1, 1, 0); tdo = 35; ck("  드럼 출구 91 C: E50", 0, o.hp.error == ERR_FIRE && hp_log.fire_lock);
  CREASE; go(60000, 1, 1, 0); nofire = 1; go(3000, 1, 1, 0); nofire = 0; ck("  화재 센서 끊김: 멈추고 고장 표시", 0, o.hp.state == ST_FAULT);
  CREASE; go(60000, 1, 1, 0); { const uint16_t n0 = safe_log.outage_n; go(3000, 0, 1, 0); go(2000, 1, 1, 0); ck("  정전: 조용히 끝, 정전 안내·기록 없음", (uint32_t)o.hp.state, !go(1200000, 1, 1, 0) && (o.hp.state == ST_DONE || o.hp.state == ST_IDLE) && safe_log.outage_n == n0 && !show_err()); }
  hp_crease(0);
  // 남은 시간은 화면에만: 양 어림 토크를 다르게 넣어도 나머지 출력은 한 주기도 안 다름 (QA·법률 12-27)
  { static uint32_t hs[2]; int fin[2], shown[2]; for (int j = 0; j < 2; j++) { srand(7); t = 100000; hp_crease(0); dnm = j ? 16.f : 0; rst(0, 30, 0, 0); hs[j] = 5381; fin[j] = 0; shown[j] = 0; for (int k_ = 0; k_ < 200000 && o.hp.state != ST_DONE && o.hp.state != ST_FAULT; k_++) { step(1, 1, 0); const uint8_t v[10] = { o.hp.comp, (uint8_t)o.hp.comp_hz, o.hp.fan_pct, o.hp.drum_dir, o.hp.pump, o.hp.aux_fan, o.hp.state, o.hp.error, o.hp.err_detail, o.hp.warn_filter }; for (int z = 0; z < 10; z++) hs[j] = hs[j] * 33u + v[z]; fin[j]++; if (o.left.show && !o.left.min && o.hp.state != ST_DONE) shown[j] = -9999; shown[j] += o.left.show; } if (o.hp.state != ST_DONE || !o.left.show || o.left.min) shown[j] = -1; }
    dnm = 0; printf("  %d, %d 주기\n", fin[0], fin[1]); ck("남은 시간 표시가 제어를 안 바꿈", 0, hs[0] == hs[1] && fin[0] == fin[1] && fin[0] > 10000); ck("  운전 내내 보이고 끝에만 0분", 0, shown[0] > 10000 && shown[1] > 10000); }
  // eco 글자 (인증 12-27)
  { hp_crease(0); rst(0, 60, 0, 0); app_new_program(&a, PRG_COTTON); go(500, 1, 1, 0); ck("eco: 한국은 꺼짐", 0, !o.eco); app_set_region(&a, RG_EU); go(500, 1, 0, 0); go(500, 1, 1, 0); ck("  EU 기본 코스를 고르면 켜짐", 0, o.eco); app_set_region(&a, RG_NA); go(500, 1, 0, 0); go(500, 1, 1, 0); ck("  북미는 꺼짐", 0, !o.eco);
    app_set_region(&a, RG_UK); go(500, 1, 0, 0); app_set_timed(&a, 30); go(500, 1, 1, 0); ck("  영국 시간 건조는 꺼짐", 0, !o.eco); app_new_program(&a, PRG_IRON); go(500, 1, 1, 0); ck("  영국 다른 코스는 꺼짐", 0, !o.eco); app_new_program(&a, PRG_COTTON); go(500, 1, 1, 0); ck("  영국 기본 코스는 켜짐, 정도 2", 0, o.eco && o.dry_lv == 2);
    app_more_dry(&a, 1); go(500, 1, 1, 0); ck("  더 마름을 고르면 바로 꺼짐, 정도 3", 0, !o.eco && o.dry_lv == 3); app_more_dry(&a, 0); go(500, 1, 1, 0); ck("  기본 정도로 돌아오면 다시 켜짐", 0, o.eco && o.dry_lv == 2);
    for (int r = 0; r < RG_N; r++) { app_set_region(&a, (uint8_t)r); go(500, 1, 0, 0); app_more_dry(&a, 1); app_new_program(&a, PRG_COTTON); go(500, 1, 1, 0); ck("  어느 시장이든 기본 코스를 다시 고르면 정도 2", (uint32_t)r, o.dry_lv == 2 && o.eco == (r == RG_EU || r == RG_UK)); } app_more_dry(&a, 1); app_init(&a, PRG_COTTON); ck("  전원을 켜면 정도 2 (기억 안 함)", 0, !hp_is_more_dry()); app_new_program(&a, PRG_TOWEL); ck("  수건에는 더 마름이 안 걸림", 0, !app_more_dry(&a, 1)); app_set_region(&a, RG_KR); }
  rst(1, 60, 0, 0); app_new_program(&a, 0); tamb = 3; go(3000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(1000, 1, 1, 0); ck("추운 방: H61 이 먼저", 0, show() == C_COLD_ROOM); tamb = 23;
  int e1 = 0, e2 = 0, e3 = 0; srand(5); const double gs[6] = {0, .01, .1, 1, 30, 1000}; for (int i = 0; i < 6; i++) for (int j = 0; j < 6; j++) for (int k = 0; k < 6; k++) for (int s = 0; s < 4; s++) { float v, q; const double tol = s & 1 ? 1.1 : .9, cc = s & 2 ? .2 : .05;
    circ(0, gs[i], gs[j], gs[k], tol, cc, &v, &q); uint8_t r = ml_classify(v, q); e1 += r == ML_OPEN; if (!gs[j] && !gs[k]) e3 += r != ML_OK; circ(1, gs[i], gs[j], gs[k], tol, cc, &v, &q); e2 += ml_classify(v, q) != ML_OPEN; circ(2, gs[i], gs[j], gs[k], tol, cc, &v, &q); e2 += ml_classify(v, q) == ML_OK; }
  ck("회로 864 가지: 정상을 끊김으로 안 봄", (uint32_t)e1, !e1); ck("끊김을 정상으로 안 봄", (uint32_t)e2, !e2); ck("빨래가 드럼에 안 닿으면 늘 확인됨", (uint32_t)e3, !e3);
  ck("펄스 동안의 수분 값은 쓰지 않음", (uint32_t)njunk, !njunk);
  printf("전극 끊김 (E19)·시간 건조 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
