// H62 필터 확인 (41판 초안 18): 판정이 쉬는 동안 첫 운전과 그 뒤 10번마다. E59 를 푼 첫 시작 (인증 262-1). 전원·모터 모형은 test_radio_off.c 의 것
#include "rl78_app.h"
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
static float ths = 55, g_m = 60, g_kpa = 101.3f; static int32_t g_raw; static uint8_t g_ack = 1; static uint8_t g_pf = 1, g_pn = 1; static float tamb = 23; static uint16_t g_delay; static uint8_t g_st, g_rem, g_arm, g_wifi, g_dloc, g_sarm; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), 1);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
#include "cal_store.h"
static uint8_t EE[0x2000], g_hps; static void er(uint16_t x, void* p, uint16_t n) { memcpy(p, EE + x, n); } static uint8_t ee(uint16_t x) { memset(EE + (x & 0xFF00), 0xFF, 256); return 1; } static uint8_t ew(uint16_t x, const void* p, uint16_t n) { memcpy(EE + x, p, n); return 1; } const NvIo CIO = { er, ee, ew };
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; in.delay_min = g_delay; in.panel_fit = g_pf; in.panel_new = g_pn; in.st_level = g_st; in.remote_req = g_rem; in.arm_remote_btn = g_arm; in.wifi_set = g_wifi; in.delay_local = g_dloc; in.arm_sched_btn = g_sarm; g_sarm = 0; g_delay = 0; g_rem = 0; g_arm = 0; g_wifi = 0; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.hp_switch_ok = !g_hps; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps && !g_hps; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? (clog ? 28.3f : 25.f) * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? (clog ? 28.3f : 25.f) * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, ths) && !(rxfirst && noff > 500)) in.frame = f;
  ctin += .05f * ((o.hp.comp ? cmax : 45.f) - ctin) / 70.f;
  in.moist_pct = g_m; in.press_ack = g_ack; in.press_raw = ++g_raw; in.press_kpa = g_kpa; in.r_drum_in = inv(clog ? ctin : o.hp.comp ? 58 : 30, 0); in.r_fire = inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  app_step(&a, &in, &o); if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; app_init(&a, PRG_COTTON); }   /* 이 시험은 시작 누름 없이 대기에서 시작 */

static void ready(void) { begin(); app_set_region(&a, RG_KR); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); }
static int saw, sawon, alt0;   // 끝 화면에서 H62 가 보인 주기, 켠 뒤 보인 주기
static void watch(uint32_t ms, int d, int b) { for (uint32_t k = 0; k < ms; k += 50) { step(1, d, b); const int c = app_code(&o) == C_FILTER_COUNT; if (c && o.fc_alt == 2) saw++; if (c && o.fc_on) sawon++; if (o.fc_alt == 1) alt0++; } }
static int onerun(int quit) { saw = sawon = alt0 = 0; g_m = 60; watch(1000, 0, 0); if (o.hp.state == ST_DONE) app_new_program(&a, PRG_COTTON); watch(3000, 1, 0); watch(200, 1, 1); watch(60000, 1, 0); if (o.hp.state != ST_RUN) return -1;
  if (quit) { hp_init(&a.m.c, PRG_COTTON); watch(2000, 1, 0); return saw; }
  for (int k = 0; k < 5 * 3600 && o.hp.state != ST_DONE; k++) { if (g_m > 0) g_m -= .1f; watch(1000, 1, 0); } if (o.hp.state != ST_DONE) return -2; const int s0 = saw; watch(20000, 1, 0); return s0 ? -3 : saw; }
static int cyc(void) { g_m = 60; watch(1000, 0, 0); if (o.hp.state == ST_DONE) app_new_program(&a, PRG_COTTON); watch(3000, 1, 0); watch(200, 1, 1); watch(60000, 1, 0); int m = 1; for (; m < 90 && o.hp.state != ST_DONE; m++) watch(60000, 1, 0); watch(20000, 1, 0); return m < 45 ? app_code(&o) : -m; }   // 끝 번호. 45분 안에 끝나야 함
static void refs(float v) { hp_log.fan_ref_cool = v * .8f; hp_log.fan_ref_still = v; }
int main(void) {
  rxfirst = loose = 0; t = 1000; int r[24], okk = 1;
  // E72: 기준이 없음
  ready(); for (int k = 1; k <= 21; k++) { r[k] = onerun(0); okk &= (k % 10 == 1) ? r[k] > 60 : r[k] == 0; } ck("기준 없음: 1, 11, 21번째 운전에만", 0, okk); if (!okk) for (int k = 1; k <= 21; k++) printf("%d ", r[k]); ck("횟수 3", 0, hp_log.h62_n == 3 && hp_log.blind_run == 21);
  ck("5초 뒤부터 3초씩", 0, r[1] >= 110 && r[1] <= 190 && alt0 > 90);
  watch(1000, 0, 0); ck("문을 열면 사라짐", 0, app_code(&o) != C_FILTER_COUNT && !o.fc_alt); watch(5000, 1, 0); ck("다시 안 나옴", 0, !o.fc_alt);
  // 판정이 돌아옴
  ready(); ck("첫 운전", 0, onerun(0) > 60); refs(2900); watch(200, 1, 0); ck("고치면 바로 사라짐", 0, !o.fc_alt && app_code(&o) != C_FILTER_COUNT); ck("판정이 살면 안 나옴", 0, onerun(0) == 0 && hp_log.blind_run == 0); refs(0); ck("다시 쉬면 처음부터", 0, onerun(0) > 60);
  // E48: 기준은 있으나 대기압 센서 고장
  ready(); refs(2900); g_ack = 0; watch(20000, 1, 0); ck("대기압 센서 고장: 첫 운전", 0, onerun(0) > 60 && hp_log.press_flt == 1 && onerun(0) == 0); g_ack = 1; watch(30000, 1, 0); ck("나으면 기록도 0", 0, hp_log.press_flt == 0 && onerun(0) == 0 && hp_log.blind_run == 0);
  // 대기압 센서가 고장이어도 저장된 기압으로 판정이 도는 동안은 안 켬 (인증 268절, 법률 80-1절)
  ready(); refs(2900); watch(20000, 1, 0); a.pr.saved = 101.3f; a.pr.saved_ok = 1; g_ack = 0; watch(20000, 1, 0); ck("저장된 기압으로 판정이 돎: H62 없음", 0, onerun(0) == 0 && hp_log.press_flt == 1 && hp_log.blind_run == 0 && !hp_filter_blind()); g_ack = 1; watch(30000, 1, 0);
  // 까닭인 E48·E71·E72 는 고객 화면의 번호로 나오지 않으므로 H62 를 미루지 않음
  ready(); g_ack = 0; watch(20000, 1, 0); { const int c = app_code(&o); ck("까닭 번호가 H62 를 미루지 않음", 0, c == 0 && onerun(0) > 60 && hp_log.h62_due == 0); } g_ack = 1; watch(30000, 1, 0);
  // 15분 꺼짐 뒤 한 번 더
  ready(); ck("첫 운전 2", 0, onerun(0) > 60); watch(16u * 60000u, 1, 0); ck("꺼짐", 0, !o.powered); sawon = 0; watch(200, 0, 0); watch(10000, 0, 0); ck("켤 때 5초 한 번", 0, sawon >= 80 && sawon <= 102); watch(16u * 60000u, 1, 0); sawon = 0; watch(10000, 0, 0); ck("그다음 켤 때는 없음", 0, !sawon);
  // 다른 번호가 남아 있으면 미룸: E47 은 기사가 지울 때까지 남음
  ready(); hp_log.aux_bad = 0; hp_log.hall_bad = hp_log.hall_todo = 1; { int c = 0; for (int k = 0; k < 3; k++) { a.ae_on = 0; r[k] = onerun(1); c += r[k] != 0; } ck("그만둔 운전도 세고, 밀림", 0, !c && hp_log.blind_run == 3 && hp_log.h62_due == 2); }
  watch(20u * 60000u, 1, 0); ck("꺼짐 2", 0, !o.powered); sawon = 0; { int e47 = 0; for (int k = 0; k < 15 * 20; k++) { const int s = sawon; watch(50, 0, 0); if (app_code(&o) == C_DRUM_HALL) { e47++; if (sawon > 0) e47 = -9999; } (void)s; } ck("켤 때 E47 5초 먼저, 그 뒤 H62 5초", 0, e47 > 80 && sawon >= 80 && sawon <= 102 && hp_log.h62_due == 0); if (!(e47 > 80 && sawon >= 80)) printf("e47 %d h62 %d due %d\n", e47, sawon, hp_log.h62_due); }
  // 인증 274절: 막힌 필터로 입구가 한도를 자꾸 넘음 → H67 로 끝남. 판정이 쉬면 (기준 없음) 그 번호에 밀린 H62 가 두 번째 뒤 켤 때 보임
  clog = 1; ready(); { const int c = cyc(); ck("막힌 필터, 기준 없음: H67, 상한에 붙었으므로 다음 시작 재확인은 삶", 0, c == C_HEAT_CYCLING && hp_log.h09_pend == 1); }
  ready(); refs(2468); g_ack = 0; watch(20000, 1, 0); { int c[2] = {0}; for (int k = 0; k < 2; k++) { c[k] = cyc(); watch(200000, 1, 0); } ck("막힌 필터, 대기압 센서 고장: H67, 다음에도 같으면 E55", 0, c[0] == C_HEAT_CYCLING && c[1] == C_SHORT_CYCLE && hp_log.h62_due == 2);
    watch(20u * 60000u, 1, 0); ck("꺼짐 3", 0, !o.powered); sawon = 0; int seg[6] = {0}, sn = 0, was = -1, seq[6] = {0}; for (int k = 0; k < 20 * 30; k++) { watch(50, 0, 0); const int c = o.code_blank ? 0 : app_code(&o); if (c != was && sn < 6) { seq[sn++] = c; was = c; } if (sn) seg[sn - 1]++; }
    ck("켤 때: 남은 번호 5초, 빈 0.5초, H62 5초, 빈 0.5초, 다시 그 번호", 0, sn == 5 && seq[0] == C_SHORT_CYCLE && !seq[1] && seq[2] == C_FILTER_COUNT && !seq[3] && seq[4] == C_SHORT_CYCLE && abs(seg[0] - 100) <= 2 && abs(seg[1] - 10) <= 1 && abs(seg[2] - 100) <= 2 && abs(seg[3] - 10) <= 1 && hp_log.h62_due == 0);
    watch(20u * 60000u, 1, 0); hp_log.h62_due = 2; watch(7000, 0, 0); { const int on = app_code(&o) == C_FILTER_COUNT; app_touch(&a); watch(50, 0, 0); ck("다른 버튼을 누르면 사라짐", 0, on && !o.fc_on && !o.code_blank && app_code(&o) == C_SHORT_CYCLE); }
    // 조작 기판이 켤 때 기본 코스를 고르면 (대기) 남은 번호가 없어 H62 가 바로 나오고, 시작을 누르면 사라지고 그대로 돎
    watch(20u * 60000u, 1, 0); hp_log.h62_due = 2; watch(50, 0, 0); app_new_program(&a, PRG_COTTON); watch(1000, 0, 0); watch(1000, 1, 0); { const int on = app_code(&o) == C_FILTER_COUNT; watch(200, 1, 1); ck("H62 중에 시작을 누르면 사라짐", 0, on && !o.fc_on && !o.code_blank); watch(60000, 1, 0); ck("그 누름으로 돎", 0, o.hp.state == ST_RUN && app_code(&o) == 0); }
    // 더운 방의 덜 마른 끝 (H06) 은 기본 코스를 골라도 남음: 같은 차례
    hp_init(&a.m.c, PRG_COTTON); watch(20u * 60000u, 1, 0); hp_log.h62_due = 2; hp_log.hot_note = 2 | 6 << 4; watch(50, 0, 0); app_new_program(&a, PRG_COTTON); sawon = 0; watch(4000, 0, 0); { const int c0 = app_code(&o), s0 = sawon; watch(4000, 0, 0); const int c1 = app_code(&o); watch(6000, 0, 0); ck("남은 H06 뒤에도 H62", 0, c0 == C_VENT && !s0 && c1 == C_FILTER_COUNT && app_code(&o) == C_VENT); if (!(c0 == C_VENT && c1 == C_FILTER_COUNT)) printf("c0 %d c1 %d 끝 %d st %d\n", c0, c1, app_code(&o), o.hp.state); } hp_hot_ack();
    hp_init(&a.m.c, PRG_COTTON); watch(2000, 1, 0);
    watch(20u * 60000u, 1, 0); sawon = 0; watch(30000, 0, 0); ck("한 번만", 0, !sawon); } g_ack = 1; watch(30000, 1, 0);
  // QA 조건: 안전 번호 (E31, E50, E53) 가 있으면 H62 를 끼우지 않음. 이름으로 고르지 않고 "지금 멈춘 고장이 먼저" 로 됨
  for (int w = 0; w < 6; w++) { const int kind = w % 3, want = kind == 0 ? C_REFC : kind == 1 ? C_FIRE : C_LOCK_BLANK; clog = 0; ready(); hp_log.h62_due = 2; hp_log.blind_run = 3; if (w >= 3) hp_log.hot_note = 2 | 6 << 4;   // w 3~5: 앞 운전의 끝 번호 (H06) 도 남은 채
    if (kind == 0) hp_log.refc = 1; else if (kind == 1) hp_log.fire_lock = 1; else hp_heat_block(1); app_new_program(&a, PRG_COTTON); a.pw_prev = a.pw_seen = 0; a.fc_pw = 0; a.fc_p = 0; sawon = 0; int wrong = 0, blank = 0; for (int k = 0; k < 20 * 30; k++) { watch(50, 1, 0); if (k > 40) { wrong += app_code(&o) != want; blank += o.code_blank; } }
    ck("안전 번호가 있으면 그 번호만", (uint32_t)(w * 100 + want), !wrong && !blank && !sawon && hp_log.h62_due == 2); if (wrong || sawon) printf("w %d 번호 %d 바람 %d 틀림 %d H62 %d\n", w, app_code(&o), want, wrong, sawon); hp_log.refc = hp_log.fire_lock = 0; hp_log.hot_note = 0; hp_heat_block(0); } clog = 1;
  // 판정이 살아 있으면 그 운전에서 H01 이 켜지고 다음 시작은 H09 (가열 없이 송풍만)
  ready(); refs(2468); { const int c = cyc(); ck("막힌 필터: H67 로 끝나고 H01 과 재확인 표시", 0, c == C_HEAT_CYCLING && a.m.c.warn_filter && hp_log.h09_pend == 1 && !hp_log.blind_run); watch(1000, 0, 0); app_new_program(&a, PRG_COTTON); watch(3000, 1, 0); watch(200, 1, 1); int cm = 0; for (int k = 0; k < 200; k++) { watch(1000, 1, 0); cm |= o.hp.comp; } ck("다음 시작: H09, 가열 없음", 0, !cm && o.hp.blow_only && app_code(&o) == C_BLOW_ONLY); } clog = 0;
  // 서비스 단계에서는 안 보임
  ready(); onerun(0); g_st = 1; watch(5000, 1, 0); ck("서비스 단계", 0, !o.fc_alt && !o.fc_on); g_st = 0;
  // E59: 소식이 돌아온 뒤 문을 한 번만 여닫고 시작하면 돎
  ready(); refs(2900); g_m = 60; watch(200, 1, 1); watch(60000, 1, 0); ck("운전", 0, o.hp.state == ST_RUN); g_pn = 0; watch(40u * 60000u, 1, 0); ck("E59", 0, o.hp.state == ST_FAULT); watch(3000, 0, 0); watch(3000, 1, 0); g_pn = 1; watch(3000, 1, 0); ck("끊긴 채 여닫은 것으로는 안 풀림", 0, o.hp.state == ST_FAULT); watch(300, 1, 1); watch(3000, 1, 0); ck("시작만으로 안 풀림", 0, o.hp.state == ST_FAULT);
  { int mv = 0; watch(2000, 0, 1); for (int k = 0; k < 100; k++) { watch(50, 1, 1); mv |= moved; } ck("누른 채 여닫으면 안 돎", 0, !mv); watch(1000, 1, 0); ck("대기", 0, o.hp.state == ST_IDLE && app_code(&o) == 0); }
  watch(200, 1, 1); watch(60000, 1, 0); ck("문을 한 번만 여닫고 시작하면 돎", 0, o.hp.state == ST_RUN); if (o.hp.state != ST_RUN) printf("code %d\n", app_code(&o));
  // ---- 초안 23. H62 미루기 한 번 (인증 280-1, 법률 80-3절)
#define OFF() do { watch(16u * 60000u, 1, 0); } while (0)
#define CUT() do { const HpLog k_ = hp_log; for (int z = 0; z < 20 * 300 && !resets; z++) step(0, 1, 0); hp_log = k_; resets = 0; app_set_region(&a, RG_KR); hp_heat_block(0); } while (0)
#define FRESH() do { ready(); t += 5u * 3600000u; ready(); } while (0)   // 기계가 식고 방 온도를 새로 봄
  clog = 1; cmax = 63.5f; FRESH(); refs(2468); g_ack = 0; watch(20000, 1, 0); { const int c = cyc(); ck("첫 운전이 H67: H62 한 번 밀림", 0, c == C_HEAT_CYCLING && hp_log.h62_due == 2); if (c != C_HEAT_CYCLING) printf("c %d due %d\n", c, hp_log.h62_due); OFF(); ck("꺼짐 4", 0, !o.powered); sawon = 0; watch(3000, 0, 0); const int c0 = app_code(&o); watch(12000, 0, 0); ck("바로 다음에 켤 때 H67 뒤 H62 5초", 0, c0 == C_HEAT_CYCLING && sawon >= 98 && sawon <= 102 && !hp_log.h62_due && hp_log.h62_n == 1); OFF(); sawon = 0; watch(15000, 0, 0); ck("그다음에는 없음", 0, !sawon); } g_ack = 1; clog = 0;
  // 5초를 다 보이기 전에 꺼짐·정전·시작: 다음에 켤 때 다시
  FRESH(); hp_log.h62_due = 2; hp_log.blind_run = 1; OFF(); sawon = 0; watch(2500, 0, 0); ck("2.5초만 보임: 안 지움", 0, sawon > 30 && hp_log.h62_due == 2); { resets = 0; CUT(); watch(200, 1, 0); sawon = 0; watch(9000, 0, 0); ck("정전 뒤 켤 때 다시 5초", 0, sawon >= 98 && sawon <= 102 && !hp_log.h62_due); if (sawon < 98) printf("sawon %d due %d pw %d code %d\n", sawon, hp_log.h62_due, o.powered, app_code(&o)); }
  FRESH(); hp_log.h62_due = 2; hp_log.blind_run = 1; OFF(); watch(1000, 0, 0); watch(1500, 1, 0); { const int on = app_code(&o) == C_FILTER_COUNT; g_m = 60; watch(200, 1, 1); watch(3000, 1, 0); ck("보이는 중 시작: 사라지고 안 지움", 0, on && app_code(&o) != C_FILTER_COUNT && hp_log.h62_due == 2); }
  // 끝 화면에서 5초를 다 보이기 전에 문을 엶: 다음에 켤 때
  FRESH(); g_m = 60; watch(200, 1, 1); watch(60000, 1, 0); for (int k = 0; k < 5 * 3600 && o.hp.state != ST_DONE; k++) { if (g_m > 0) g_m -= .1f; watch(1000, 1, 0); } watch(2000, 1, 0); watch(2000, 0, 0); ck("끝나자마자 문을 엶: 남음", 0, o.hp.state == ST_DONE && hp_log.h62_due && hp_log.h62_n == 0); if (hp_log.h62_n || !hp_log.h62_due) printf("st %d due %d n %d run %d\n", o.hp.state, hp_log.h62_due, hp_log.h62_n, hp_log.blind_run); watch(1000, 1, 0); OFF(); sawon = 0; watch(12000, 0, 0); ck("다음에 켤 때 5초", 0, sawon >= 98 && sawon <= 102 && !hp_log.h62_due);
  // ---- 초안 23. 차례 H01 > H05·H06 > H07 (인증 280절 시험 셋, 법률 84절, 디자인 LCD_REQ)
#define THERM (o.hp.warn_hot || o.hot_slow)
  tamb = 36; clog = 1; cmax = 55; FRESH(); refs(2468); g_m = 60; watch(200, 1, 1); watch(300000, 1, 0); { const int c0 = app_code(&o); watch(7u * 60000u, 1, 0); ck("36 °C + 막힘: 처음 H05, 12분 전에 H01, 온도계 끔", 0, c0 == C_HOT_ROOM && app_code(&o) == C_FILTER && o.hp.warn_filter && !THERM); if (app_code(&o) != C_FILTER) printf("c0 %d c %d st %d\n", c0, app_code(&o), o.hp.state);
    watch(5000, 0, 0); watch(2000, 1, 0); watch(200, 1, 1); watch(5u * 60000u, 1, 0); ck("안 비우고 이어 돌림: H01 그대로", 0, o.hp.state == ST_RUN && app_code(&o) == C_FILTER && !THERM);
    watch(5000, 0, 0); clog = 0; watch(2000, 1, 0); watch(200, 1, 1); int bl = 0, last = 0, bad5 = 0; for (int k = 0; k < 20 * 240; k++) { watch(50, 1, 0); bl += o.code_blank; const int c = app_code(&o); if (last == C_HOT_ROOM && c != C_HOT_ROOM) bad5++; last = c; } ck("비우고 이어 돌림: 0.5초 빈 뒤 H05 + 온도계", 0, o.hp.state == ST_RUN && last == C_HOT_ROOM && o.hp.warn_hot && !o.hp.warn_filter && bl >= 9 && bl <= 11 && !bad5); if (last != C_HOT_ROOM) printf("st %d c %d bl %d\n", o.hp.state, last, bl); }
  FRESH(); refs(2900); g_m = 60; watch(200, 1, 1); { int h1 = 0, h5 = 0; for (int k = 0; k < 90 * 60; k++) { watch(1000, 1, 0); h1 += app_code(&o) == C_FILTER || o.hp.warn_filter; h5 += app_code(&o) == C_HOT_ROOM; } ck("36 °C + 깨끗: H05 만, H01 0", 0, !h1 && h5 > 5300); if (h1 || h5 <= 5300) printf("h1 %d h5 %d\n", h1, h5); }
  // 덜 마른 끝 (최대 시간): H01 → 문을 여닫으면 H05 (23 °C 에서는 H07), 코스를 골라도 안 잃음, 15분은 그때부터
  for (int w = 0; w < 4; w++) { const int cold = w & 1, dial = w >> 1, next = cold ? C_TIMEOUT : C_HOT_ROOM; tamb = cold ? 23 : 36; clog = 1; FRESH(); refs(2468); g_m = 60; watch(200, 1, 1); for (int k = 0; k < 9 * 3600 && o.hp.state != ST_DONE; k++) watch(1000, 1, 0); watch(3000, 1, 0);
    ck("덜 마른 끝: H01, 온도계 끔, 0:00 없음", (uint32_t)w, o.hp.state == ST_DONE && app_code(&o) == C_FILTER && o.hp.warn_filter && !THERM && !o.end_filter && !o.left.show); if (app_code(&o) != C_FILTER) printf("w %d st %d c %d\n", w, o.hp.state, app_code(&o));
    if (dial) { if (cold) continue; app_touch(&a); app_new_program(&a, PRG_COTTON); watch(50, 1, 0); ck("코스를 골라도 안 보인 H05 는 남음, 0.5초 빈 뒤", (uint32_t)w, o.code_blank && app_code(&o) == next); watch(1000, 1, 0); ck("H05", (uint32_t)w, !o.code_blank && app_code(&o) == next && !o.hp.warn_filter && o.hp.warn_hot); watch(3000, 1, 0); watch(1000, 0, 0); ck("보인 뒤에는 문으로 사라짐", (uint32_t)w, app_code(&o) == 0); continue; }
    watch(10u * 60000u, 1, 0); watch(3000, 0, 0); ck("문을 연 동안 H01 그대로", (uint32_t)w, app_code(&o) == C_FILTER); watch(50, 1, 0); ck("닫으면 0.5초 빔", (uint32_t)w, o.code_blank); watch(1000, 1, 0); ck("그 뒤 기다린 번호", (uint32_t)w, !o.code_blank && app_code(&o) == next && !o.hp.warn_filter && (cold || o.hp.warn_hot)); if (app_code(&o) != next) printf("w %d c %d\n", w, app_code(&o));
    watch(14u * 60000u, 1, 0); ck("14분 뒤에도 보임", (uint32_t)w, o.powered && app_code(&o) == next); watch(2u * 60000u, 1, 0); ck("15분 뒤 꺼짐", (uint32_t)w, !o.powered); }
  tamb = 23; clog = 0; cmax = 63.5f;
  // QA 조건 (초안 23): 안전 번호는 H01·H05·H07 차례보다 늘 위. H01 + 더운 방 + 덜 마른 끝을 함께 세워 둠
  for (int w = 0; w < 6; w++) { const int kind = w % 3, want = kind == 0 ? C_REFC : kind == 1 ? C_FIRE : C_LOCK_BLANK; FRESH(); if (w >= 3) hp_log.hot_note = 2 | 5 << 4; if (kind == 0) hp_log.refc = 1; else if (kind == 1) hp_log.fire_lock = 1; else hp_heat_block(1); app_new_program(&a, PRG_COTTON); a.pw_prev = a.pw_seen = 0; int wrong = 0;
    for (int k = 0; k < 20 * 20; k++) { a.m.c.warn_filter = 1; watch(50, 1, 0); if (k > 40) wrong += app_code(&o) != want; } ck("안전 번호가 H01 차례보다 위", (uint32_t)(w * 100 + want), !wrong); hp_log.refc = hp_log.fire_lock = 0; hp_log.hot_note = 0; hp_heat_block(0); }
  // ---- 초안 24. 추운 방의 처음 시간 (법률 83-1절). 모두 대기 화면의 분
  { static const float T[] = { 23, 18.6f, 17.4f, 13.6f, 12.4f, 5 }; static const int ADD[] = { 0, 0, 10, 10, 20, 20 }, PG[] = { PRG_COTTON, PRG_IRON, PRG_DELICATE, PRG_SHIRT, PRG_TOWEL, PRG_DUVET, PRG_QUICK }; int wrong = 0;
    for (int k = 0; k < 6; k++) { tamb = T[k]; FRESH(); for (int p = 0; p < 7; p++) { app_new_program(&a, (uint8_t)PG[p]); watch(500, 1, 0); const int pg = PG[p], ad = pg == PRG_QUICK ? 0 : pg == PRG_DELICATE ? (ADD[k] == 20 ? 10 : 0) : ADD[k]; if (o.start_min != hp_course[pg].full_min + ad) { wrong++; printf("%.1f °C 코스 %d: %d\n", T[k], pg, o.start_min); } } } ck("온도 여섯 x 코스 일곱", 0, !wrong);
    tamb = 17.4f; FRESH(); app_new_program(&a, PRG_COTTON); watch(500, 1, 0); int m0 = o.start_min, flip = 0; for (int k = 0; k < 600; k++) { tamb = k & 8 ? 12 : 25; watch(100, 1, 0); flip += o.start_min != m0; } ck("고른 뒤에는 방이 바뀌어도 그대로", 0, m0 == 270 && !flip); tamb = 25; g_m = 60; watch(200, 1, 1); watch(2000, 1, 0); ck("시작해도 같은 값 4:30, 최대 시간은 그대로", 0, o.hp.state == ST_RUN && o.left.show && o.left.min == 270 && hp_course[PRG_COTTON].max_min == 420); if (o.left.min != 270) printf("%d\n", o.left.min);
    FRESH(); tamb = 10; watch(500, 1, 0); app_new_program(&a, PRG_COTTON); watch(500, 1, 0); app_set_timed(&a, 60); watch(500, 1, 0); ck("시간 건조는 안 더함", 0, o.start_min == 60); tamb = 23;
    { int dif = 0; uint8_t c[2][6]; for (int k = 0; k < 2; k++) { tamb = k ? 12 : 23; FRESH(); app_new_program(&a, PRG_COTTON); int bz = 0, al = 0; for (int q = 0; q < 200; q++) { watch(50, 1, 0); bz += o.hp.buzzer != 0; al += o.spk || o.buz; } const uint8_t v[6] = { app_code(&o), (uint8_t)(o.hp.warn_hot | o.hot_slow << 4), (uint8_t)(bz | al), o.left_blink, o.code_blank, o.hp.state }; memcpy(c[k], v, 6); } dif = memcmp(c[0], c[1], 6); ck("숫자 말고는 같음 (번호·온도계·소리·깜박임)", 0, !dif && !c[1][0]); }
    // 예약: 기다리는 동안 방이 바뀌어도 같은 값, 시작한 뒤의 첫 시간도 같음
    tamb = 17.4f; FRESH(); app_new_program(&a, PRG_COTTON); watch(500, 1, 0); g_m = 60; g_dloc = 1; g_delay = 60; watch(50, 1, 0); g_dloc = 0; watch(200, 1, 1); { const int on = o.delay_on, m = o.start_min; int fl = 0, k = 0, off = 0; for (; k < 90 * 60 && o.hp.state != ST_RUN; k++) { tamb = k % 40 < 20 ? 11 : 24; watch(1000, 1, 0); if (o.hp.state == ST_IDLE) { fl += o.start_min != m; off += !o.powered; } } watch(1000, 1, 0); ck("예약하는 동안과 시작 뒤 모두 4:30", 0, on && m == 270 && !fl && o.hp.state == ST_RUN && o.left.min == 270); if (!on || fl || o.left.min != 270 || o.hp.state != ST_RUN) printf("예약 %d m %d fl %d st %d left %d k %d 꺼짐 %d\n", on, m, fl, o.hp.state, o.left.min, k, off); }
    FRESH(); watch(16u * 60000u, 1, 0); tamb = 10; watch(1000, 1, 0); watch(2000, 0, 0); ck("꺼졌다 켜면 새로 정함", 0, o.powered && o.start_min == 280); if (o.start_min != 280) printf("%d\n", o.start_min); tamb = 23; }
  // ---- 초안 25. 북미판만 0 % 뒤 더 말림. t0 셋 x (지역 다섯) x (기본, 더 마름)
  { static const int T0[] = { 37, 100, 240 }; int wrong = 0; for (int g = 0; g < RG_N; g++) for (int v = 0; v < 2; v++) for (int k = 0; k < 3; k++) { if (g != RG_NA && g != RG_EU && g != RG_KR && k) continue; tamb = 23; FRESH(); app_set_region(&a, (uint8_t)g); app_new_program(&a, PRG_COTTON); app_more_dry(&a, (uint8_t)v); g_m = 60; watch(500, 1, 0); const int st = o.start_min, want0 = g == RG_NA ? (v ? 285 : 275) : v ? 295 : 260; watch(200, 1, 1); int q = 0; for (; q < 420 * 60 && (o.hp.state == ST_RUN || o.hp.state == ST_CONFIRM || o.hp.state == ST_IDLE); q++) { const float m = q / 60.0f; g_m = m < T0[k] ? 60.0f * (1 - m / T0[k]) + .6f : 0; watch(1000, 1, 0); }
      /* 확인 1분 + 확인 회전 (짧은 운전 2분, 그 밖 5분) 은 따로 */ const float got = q / 60.0f - T0[k] - (k ? 6.0f : 3.0f), w = g == RG_NA ? (v ? 22 : 13) : v ? 5 + .12f * T0[k] : 0; if (fabsf(got - w) > 1.0f || st != want0 || o.hp.error) { wrong++; printf("지역 %d 정도 %d t0 %d: 더 말림 %.1f (바람 %.1f) 시작값 %d err %d\n", g, v, T0[k], got, w, st, o.hp.error); } }
    ck("북미만 13·22분, 다른 지역은 그대로", 0, !wrong); wrong = 0;
    for (int p = 0; p < PRG_N; p++) { FRESH(); app_set_region(&a, RG_NA); const float x = hp_more_min((uint8_t)p, 100); app_set_region(&a, RG_EU); wrong += p != PRG_COTTON && hp_more_min((uint8_t)p, 100) != x; } ck("북미의 다른 코스는 그대로", 0, !wrong);
    // 마케팅 조건: 처음부터 4:35, 도중에 늘지 않음 (10 kg, 0 % 에 186분)
    tamb = 23; FRESH(); app_set_region(&a, RG_NA); app_new_program(&a, PRG_COTTON); g_m = 60; watch(500, 1, 0); watch(200, 1, 1); { int up = 0, last = 999, first = 0, mx = 0; for (int q = 0; q < 420 * 60 && o.hp.state != ST_DONE; q++) { const float m = q / 60.0f; g_m = m < 186 ? 60.0f * (1 - m / 186) + .6f : 0; watch(1000, 1, 0); if (o.left.show) { if (!first) first = o.left.min; if (last < 999 && o.left.min > last) up++; last = o.left.min; if (last > mx) mx = last; } } ck("북미 기본: 4:35 로 시작, 도중에 안 늘어남", 0, first == 275 && !up && mx <= 280); if (up || first != 275) printf("first %d up %d max %d\n", first, up, mx); }
    /* 인증 292-1절: 마름 정도는 꺼지면 보통으로 (조작 기판이 코스를 다시 보내지 않아도) */
    for (int g = 0; g < 2; g++) { const uint8_t rg = g ? RG_EU : RG_NA; tamb = 23; g_m = 60; FRESH(); app_set_region(&a, rg); watch(1000, 0, 0); watch(1000, 1, 0); app_new_program(&a, PRG_COTTON); app_more_dry(&a, 1); watch(1000, 1, 0); const int v0 = o.dry_lv;
      watch(600000, 1, 0); const int v1 = o.dry_lv, p1 = o.powered; for (int q = 0; q < 3600 && o.powered; q++) watch(1000, 1, 0); watch(60000, 1, 0); const int p2 = o.powered; watch(1000, 0, 0); watch(2000, 1, 0); const int v2 = o.dry_lv, p3 = o.powered;
      ck(g ? "유럽: 꺼졌다 켜면 보통, 켜진 동안은 그대로" : "북미: 꺼졌다 켜면 보통, 켜진 동안은 그대로", 0, v0 == 3 && v1 == 3 && p1 && !p2 && p3 && v2 == 2);
      app_more_dry(&a, 1); watch(1000, 1, 0); watch(200, 1, 1); watch(60000, 1, 0); const int r0 = o.hp.state, r1 = o.dry_lv; g_m = 0; for (int q = 0; q < 200 * 60 && o.hp.state != ST_DONE; q++) watch(1000, 1, 0); const int r2 = o.dry_lv; g_m = 60;
      for (int q = 0; q < 7200 && o.powered; q++) watch(1000, 1, 0); watch(60000, 1, 0); const int r3 = o.powered; watch(1000, 0, 0); watch(3000, 1, 0); const int r4 = o.dry_lv; watch(200, 1, 1); watch(5000, 1, 0);
      if (r4 != 2) printf("끝난 뒤: 도는 중 %d 정도 %d, 끝 %d, 꺼짐 %d, 다시 켬 정도 %d, 시작 누름 뒤 상태 %d 정도 %d\n", r0, r1, r2, !r3, r4, o.hp.state, o.dry_lv);
      ck("가장 바짝으로 끝낸 뒤 꺼졌다 켜면 보통", 0, r0 == ST_RUN && r1 == 3 && r2 == 3 && !r3 && r4 == 2); }
    { g_m = 60; FRESH(); app_set_region(&a, RG_NA); watch(1000, 0, 0); watch(1000, 1, 0); app_new_program(&a, PRG_COTTON); app_more_dry(&a, 1); watch(1000, 1, 0); g_dloc = 1; g_delay = 120; watch(50, 1, 0); g_dloc = 0; watch(200, 1, 1); int lo = 0; for (int q = 0; q < 200 * 60 && o.hp.state != ST_RUN; q++) { watch(1000, 1, 0); if (o.dry_lv != 3) lo++; } ck("예약을 기다리는 동안은 고른 값 그대로", 0, o.hp.state == ST_RUN && !lo && o.dry_lv == 3); }
    /* 인증 292-2절: 시간 건조도 꺼지면 풀림. 켜진 동안·예약 중은 그대로 */
    { g_m = 60; FRESH(); app_set_region(&a, RG_NA); watch(1000, 0, 0); watch(1000, 1, 0); app_new_program(&a, PRG_COTTON); const int m = app_set_timed(&a, 30); watch(600000, 1, 0); const int s0 = o.start_min, l0 = o.dry_lv, p0 = o.powered; for (int q = 0; q < 3600 && o.powered; q++) watch(1000, 1, 0); watch(60000, 1, 0); const int p1 = o.powered; watch(1000, 0, 0); watch(2000, 1, 0);
      ck("시간 건조를 고른 채 꺼졌다 켜면 풀림", 0, m == 30 && s0 == 30 && l0 == 0 && p0 && !p1 && o.powered && !hp_is_timed() && o.start_min == 275 && o.dry_lv == 2);
      app_set_timed(&a, 30); watch(1000, 1, 0); watch(200, 1, 1); watch(60000, 1, 0); const int r0 = o.hp.state, r1 = hp_is_timed(); int q = 0; for (; q < 200 * 60 && o.hp.state != ST_DONE; q++) watch(1000, 1, 0); const int e = o.hp.error; for (int k = 0; k < 7200 && o.powered; k++) watch(1000, 1, 0); watch(60000, 1, 0); const int r3 = o.powered; watch(1000, 0, 0); watch(3000, 1, 0);
      ck("시간 건조를 끝낸 뒤 꺼졌다 켜도 풀림", 0, r0 == ST_RUN && r1 && q > 20 * 60 && q < 60 * 60 && !e && !r3 && !hp_is_timed() && o.dry_lv == 2); }
    { g_m = 60; FRESH(); app_set_region(&a, RG_NA); watch(1000, 0, 0); watch(1000, 1, 0); app_new_program(&a, PRG_COTTON); app_set_timed(&a, 30); watch(1000, 1, 0); g_dloc = 1; g_delay = 120; watch(50, 1, 0); g_dloc = 0; watch(200, 1, 1); int lo = 0; for (int q = 0; q < 200 * 60 && o.hp.state != ST_RUN; q++) { watch(1000, 1, 0); if (!hp_is_timed()) lo++; } ck("예약을 기다리는 동안은 시간 건조 그대로", 0, o.hp.state == ST_RUN && !lo && hp_is_timed()); }
    FRESH(); app_set_region(&a, RG_NA); app_init(&a, PRG_COTTON); ck("지역을 다시 받기 전에는 북미 식 아님", 0, !hp_is_na()); }
  printf("H62·E59·H01 차례 시험 %d, 불합격 %d\n", n, bad); return bad != 0;
}
