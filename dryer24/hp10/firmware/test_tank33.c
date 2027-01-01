// 33판 물통: 아날로그 홀 둘의 판정 (센서 고장, 공차), H68·H69, 배수 호스 맞춤, 저장과 정전, 공장 맞춤. 자석 모형은 electronics/sensor/two_hall.py 와 같은 면 자극 적분
#ifndef YB
#define YB 5.0   // 홀 둘을 5 mm 뒤로 (CAD 는 설계가 확정할 것)
#endif
#include "rl78_app.h"
#include "codes.h"
#include "ntc_conv.h"
#include "panel_cmd.h"
#include "selftest_gate.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int n, bad; static void ck(const char* s, int ok) { n++; if (!ok) bad++; printf("%s %s\n", ok ? "합격" : "불합격", s); }
// ---- 자석: 10x8x5, 위아래 자화, 강판 z849.2 거울상
static double yb = YB * .001;   // 홀 둘을 뒤로 옮긴 거리 + 통이 덜 들어간 거리
static double Bx(double Br, double x, double dz) { double B = 0; for (int i = 0; i < 12; i++) for (int j = 0; j < 12; j++) { const double X = ((i + .5) / 12 - .5) * .010, Y = ((j + .5) / 12 - .5) * .008; for (int k = -1; k <= 1; k += 2) { const double rx = x + .005 - X, ry = yb - Y, rz = dz - k * .0025; B += k * Br * .8e-4 / 144 / 12.566370614 * rx / pow(rx * rx + ry * ry + rz * rz, 1.5); } } return B * 1e3; }
static double Fz(double Br, double gap, double zm, double zs) { return Bx(Br, gap * 1e-3, (zs - zm) * 1e-3) + Bx(Br, gap * 1e-3, (zs - (2 * 849.2 - zm)) * 1e-3); }
static double br = 1.176, gap = 9.5, off1, off2, drift1, drift2; static int out_, f1, f2;   // f: 1 단락 0 V, 2 끊김 (당김 저항으로 5 V), 3 가운데에 멈춤
static float volt(double B, double off, double dr, int f) { return f == 1 ? 0.0f : f == 2 ? 1.0f : f == 3 ? 0.5f : (float)(0.5 + (B + off + dr) / 50.0); }
static float V1(double z) { return volt(out_ ? 0 : Fz(br, gap, z, 825.2), off1, drift1, f1); }
static float V2(double z) { return volt(out_ ? 0 : Fz(br, gap, z, 817.2), off2, drift2, f2); }
// ---- 플래시
static uint8_t F[NV_SIZE]; static int writes, erases;
static void rd(uint16_t a, void* p, uint16_t m) { memcpy(p, F + a, m); }
static uint8_t er(uint16_t a) { erases++; memset(F + a, 0xFF, NV_BLOCK); return 1; }
static uint8_t wr(uint16_t a, const void* p, uint16_t m) { writes++; for (uint16_t i = 0; i < m; i++) F[a + i] &= ((const uint8_t*)p)[i]; return 1; }
static const NvIo IO = {rd, er, wr};
static uint32_t T = 1000, P;
static uint8_t sec(double z, double s) { uint8_t r = 0; for (int k = 0; k < s * 20; k++) { T += 50; r = tk_step(T, V1(z), V2(z), P); tk_nv(0); } return r; }
static int cal(double z) { int e; tk_boot(&IO); out_ = 1; sec(0, .1); e = tk_cal('Z'); out_ = 0; sec(z, .1); return e ? e : tk_cal('S'); }
static void part1(void) {
  memset(F, 0xFF, sizeof F); tk_boot(&IO); ck("공장 값이 없으면 어디서든 가득으로 멈춤", sec(812, 3) == TK_BAD && sec(820, 3) == TK_BAD);
  off1 = .6; off2 = -.6; out_ = 0; sec(825.2, .1); ck("0 점: 물통이 있으면 거절", tk_cal('Z') == 3); ck("  기준 통: 0 점 없이는 거절", tk_cal('S') == 4);
  out_ = 1; sec(0, .1); ck("  물통을 빼면 0 점 저장", !tk_cal('Z')); ck("  문턱을 맞추기 전에는 아직 고장", sec(0, 2) == TK_BAD); out_ = 0; sec(812, .1); ck("  보통 통 (자석이 낮음) 은 거절", tk_cal('S') == 5); br = -br; sec(825.2, .1); ck("  자석이 뒤집힌 통은 거절", tk_cal('S') == 5); br = -br;
  sec(825.2, .1); ck("  기준 통이면 저장", !tk_cal('S')); tk_boot(&IO); ck("  전원을 껐다 켜도 남음", sec(812, 1) == TK_OK);
  // 플로트 전 행정 x 공차: 뺌으로 읽히는 자리 없음, 가득은 한 자리에서
  double lo = 1e9, hi = -1e9; int e = 0; const double B[] = {1.0, 1.176, 1.3}, G[] = {9.0, 9.5, 10.0}, D[] = {-.5, 0, .5};
  for (int b = 0; b < 3; b++) for (int g = 0; g < 3; g++) for (int d = 0; d < 9; d++) { br = 1.176; gap = 9.5; drift1 = drift2 = 0; cal(825.2); br = B[b]; gap = G[g]; drift1 = D[d % 3]; drift2 = D[d / 3]; sec(810, 1); double at = 0;
    for (double z = 809.0; z < 828; z += .05) { P += fmod(z, 1.0) < .05; const uint8_t r = sec(z, 1.1); if (r == TK_FULL && at == 0) at = z; if (r == TK_OUT || r == TK_BAD || (at > 0 && r != TK_FULL) || (r == TK_FULL && z < 824)) e++; }
    if (at < lo) lo = at; if (at > hi) hi = at; out_ = 1; if (sec(0, 2) != TK_OUT) e++; out_ = 0; }
  printf("  공차 81 조합: 가득이 되는 자석 자리 %.2f~%.2f (맞춘 자리 825.2)\n", lo, hi); ck("공차 81 조합: 뺌·고장으로 잘못 읽는 자리 없음, 뺌은 늘 뺌", !e); ck("  가득 자리의 폭 ±0.4 mm 안", hi - 825.2 < .4 && 825.2 - lo < .4);
  br = 1.176; gap = 9.5; drift1 = drift2 = 0; cal(825.2);
  // 덜 끼움
  { static const double E[] = {0, .5, 1, 1.5, 3, 5, 6, 7, 8, 10, 14, 20}; for (int k = 0; k < 10; k++) { int in_ = 0, tot = 0; for (int b = 0; b < 4; b++) for (int g = 0; g < 4; g++) for (int d = 0; d < 9; d++) { yb = (YB + (E[k] == 1.5 ? .6 : 0)) * .001; br = 1.176; drift1 = drift2 = 0; gap = g & 1 ? 10 : 9; cal(825.2); /* 1.5 = 하우징·센서 0.6 (맞출 때도 있음) + 통 수축 0.5 + 플로트 0.4 */ br = b < 1 ? 1.0 : b < 2 ? 1.1 : b < 3 ? 1.2 : 1.29; gap += g & 2 ? .3 : -.3; drift1 = D[d % 3]; drift2 = D[d / 3]; yb = (YB + E[k]) * .001; for (double z = 810; z < 825; z += 2) { tk_boot(&IO); tot++; in_ += sec(z, .1) != TK_OUT; } }
      printf("  %.1f mm 덜 끼움: \"있음\" 으로 읽힘 %d / %d\n", E[k], in_, tot); if (E[k] <= 1.5) ck("    끝까지 끼움 (앞뒤 흩어짐 1.5 안) 이면 늘 있음", in_ == tot); if (E[k] >= 8) ck("    8 mm 넘게 덜 끼우면 늘 뺌", !in_); } yb = YB * .001; br = 1.176; gap = 9.5; drift1 = drift2 = 0; cal(825.2); }
  // 센서 고장: 어느 자리에서든, 고장이 난 뒤 차오르는 동안 "안 참" 으로 넘어가지 않을 것
  int miss = 0; for (int w = 0; w < 6; w++) for (double z0 = 810; z0 < 825.0; z0 += 1.5) { f1 = f2 = 0; out_ = 1; sec(0, 2); out_ = 0; for (double z = 810; z <= z0; z += .5) { sec(z, 1.1); P += fmod(z, 1) == 0; } if (w < 3) f1 = w + 1; else f2 = w - 2;
    int stop = 0; for (double z = z0; z < 836 && !stop; z += 1.0) { P++; stop = sec(z > 827 ? 827 : z, 2) != TK_OK; if (stop && z > 834.5) stop = 0; } if (!stop) { miss++; printf("  놓침: 센서 %d 고장 %d, z %.1f 부터\n", w / 3 + 1, w % 3 + 1, z0); } }
  f1 = f2 = 0; ck("센서 하나가 단락·끊김·가운데 멈춤, 11 자리: 모두 넘치기 전에 멈춤", !miss);
  { int c = 0; for (int w = 0; w < 6; w++) { if (w < 3) f1 = w + 1; else f2 = w - 2; if (w != 2 && w != 5) { sec(812, 2); c += sec(812, 2) == TK_BAD; } else { sec(812, 2); c += w == 2 ? sec(812, 2) == TK_BAD : 1; } f1 = f2 = 0; sec(812, 2); } ck("  빈 통에서 선 고장은 바로 고장", c == 6); }
  const double b0 = br; br = 0; ck("자석이 없는 물통은 뺌 (시작 안 함)", sec(812, 2) == TK_OUT); br = b0 * .35; { int g = 0; for (double z = 810; z < 827 && !g; z += .5) { P += fmod(z, 1) == 0; g = sec(z, 2) != TK_OK; } ck("자석이 약한 (35 %) 물통도 천장 전에 멈춤", g); } br = b0; sec(812, 2);
  ck("짧은 흔들림 0.5초는 무시", (sec(826.5, .5), sec(812, .2)) == TK_OK);
}
static App a; static AppIn in; static AppOut o; static AppNv nv; static double zm = 812; static uint8_t D = 1, st, hc, smp, lv; static int beeps, calr; static char cc;
static float inv(float T0) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if (ntc_c(m) > T0) lo = m; else hi = m; } return (lo + hi) / 2; }
static uint8_t FR[LINK_LEN], sq, q, pb; static float th, vf, vc; static uint32_t tf;   // 안전 래치와 15 V 두 줄 (test_appnv.c 의 회로 모형과 같은 규칙)
static void go(float s) { for (int k = 0; k < s * 20; k++) { T += 50; memset(&in, 0, sizeof in); in.t_ms = T; in.door_a = in.door_b = D; in.start_btn = st; in.hp_switch_ok = 1; in.filter_in = 255; in.r_drum_in = in.r_fire = in.r_drum_out = in.r_cond = in.r_amb = inv(25); in.r_dis = 0.5f; in.moist_pct = 40; in.sump_hi = smp; in.sump2 = 2; in.st_level = lv;
  in.tank_fit = 1; in.tank_v1 = V1(zm); in.tank_v2 = V2(zm); in.hose_cmd = hc; hc = 0; in.tank_cal = cc; cc = 0; const float w = o.hp.drum_dir ? 46.f : 0; const float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = T; }
  if (k % 2 == 0) { RxStat r = { ++sq, w > 0 ? RXF_DRUM_TURN : 0, 230, vf, vc, 45, o.hp.fan_pct ? 28.f * o.hp.fan_pct : 0 }; link_pack(FR, &r); in.frame = FR; }
  in.cmp_fire = o.safe.tst_fire; tf = in.cmp_fire ? tf + 50 : 0; if (!D || o.safe.latch_clr || tf >= 1200) q = 0; else if (st && !pb) q = 1; pb = st; in.latch_q = q;
  { const int e1 = D && q && !in.cmp_fire && !o.safe.tst_wind; vf = e1 ? 15 : vf * .43f; vc = e1 && !o.safe.tst_hps ? 15 : vc * .43f; }
  app_step(&a, &in, &o); beeps += o.hose_beep; if (o.tank_cal_r) calr = o.tank_cal_r; } }
static void press(void) { st = 1; go(.3f); st = 0; go(.3f); }
static void pumps(int k) { for (int i = 0; i < k; i++) { smp = 1; go(3); smp = 0; go(40); } }
static void power(void) { memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); tk_boot(&IO); hp_heat_block(0); hp_log.ntc_ok = 1; app_init(&a, PRG_COTTON); app_set_region(&a, RG_EU); app_new_program(&a, PRG_COTTON); D = 0; go(1); D = 1; go(2); }
static void begin(void) { memset(F, 0xFF, sizeof F); D = 1; zm = 812; out_ = f1 = f2 = 0; cal(825.2); power(); a.m.c.program = PRG_COTTON; press(); go(60); }
static int run_(void) { return o.hp.state == ST_RUN; }
static void part2(void) {
  begin(); printf("  상태 %d 오류 %d/%d 코드 %u\n", o.hp.state, o.hp.error, o.hp.err_detail, app_code(&o)); ck("시작하고 돎", run_() && !app_code(&o)); if (!run_()) return;
  out_ = 1; go(2); ck("운전 중 물통을 뺌: 멈춤, H69", o.hp.state == ST_PAUSE_TANK && app_code(&o) == C_TANK_OUT); smp = 1; go(30); ck("  물받이가 높아도 펌프 안 돎", !o.hp.pump); smp = 0; out_ = 0; go(3); ck("  끼워도 저절로는 안 돎", !run_()); press(); go(2); ck("  새로 누르면 이어 돎", run_());
  zm = 826.2; go(2); ck("가득: H02", o.hp.state == ST_PAUSE_TANK && app_code(&o) == C_TANK); zm = 812; go(2); press(); go(2); f1 = 1; go(2); ck("선 단락: H02 로 멈춤", o.hp.state == ST_PAUSE_TANK && app_code(&o) == C_TANK); f1 = 0; go(2); press(); go(2); ck("  고치면 이어 돎", run_());
  // 네 경우: 배수 호스 x 가득 센서
  begin(); pumps(TANK_CHK_N - 2); const uint16_t c0 = tk_view().n; ck("펌프 횟수를 셈, 129번까지 안내 없음", run_() && !o.tank_chk && c0 >= TANK_CHK_N - 3); pumps(4); printf("  횟수 %u, 상태 %d, 코드 %u\n", tk_view().n, o.hp.state, app_code(&o));
  ck("맞춤 없음 + 가득 신호가 안 나옴: H68", o.tank_chk && app_code(&o) == C_TANK_CHECK && (TANK_CHK_STOP ? o.hp.state == ST_PAUSE_TANK && !o.hp.comp && !o.hp.pump : run_()));
  if (TANK_CHK_STOP) { go(600); ck("  10분 뒤에도 보임, 저절로 안 돎", app_code(&o) == C_TANK_CHECK && !run_()); } press(); go(2); ck("  시작을 누르면 이어 돎", run_() && !app_code(&o)); pumps(20); ck("  같은 물통에서 다시 안 멈춤", run_() && !o.tank_chk);
  zm = 826.2; go(2); ck("  그 뒤에도 가득이면 멈춤 (H02)", o.hp.state == ST_PAUSE_TANK && app_code(&o) == C_TANK); out_ = 1; go(2); out_ = 0; zm = 812; go(2); ck("  물통을 비우면 0 부터", tk_view().n == 0);
  begin(); pumps(100); zm = 826.2; go(2); ck("맞춤 없음 + 정상: H68 보다 먼저 H02", app_code(&o) == C_TANK && !o.tank_chk);
  begin(); hc = 2; go(1); ck("운전 중에는 맞춤이 안 바뀜", !o.hose && !beeps && !o.hose_ok);
  power(); ck("대기: 바꿀 수 있음", o.hose_ok); beeps = 0; hc = 2; go(1); ck("  배수 호스로 바뀜, 알림 한 번", o.hose && beeps == 1); hc = 2; go(1); ck("  같은 값이면 알림 없음", beeps == 1); D = 0; go(1); hc = 1; go(1); ck("  문이 열려 있으면 안 됨", o.hose == 1); lv = STL_GENERAL; hc = 1; go(1); ck("  서비스 모드면 문이 열려도 됨", !o.hose); hc = 2; go(1); lv = 0; go(1); D = 1; go(1);
  power(); ck("  정전 뒤에도 남음", o.hose == 1); press(); go(60); pumps(TANK_CHK_N + 30); ck("배수 호스 + 가득 신호 없음: H68 안 나옴", run_() && !o.tank_chk && o.hose);
  smp = 1; go(80); ck("  맞춤 중에도 물이 안 빠지면 H02", o.hp.state == ST_PAUSE_TANK && app_code(&o) == C_TANK && !o.hp.comp); smp = 0;
  begin(); go(1); power(); hc = 2; go(1); press(); go(60); ck("배수 호스로 돎", run_() && o.hose); in.sump2 = 0; zm = 826.2; go(2); ck("배수 호스 + 가득 신호: 멈춤 (H02), 맞춤이 저절로 풀림", app_code(&o) == C_TANK && !o.hose && o.hp.state == ST_PAUSE_TANK); go(1); power(); ck("  풀린 것도 남음", !o.hose);
  begin(); power(); hc = 2; go(1); out_ = 1; go(2); out_ = 0; go(2); ck("물통을 뺐다 끼우기만 하면 맞춤은 그대로", o.hose);
  // 저장: 정전으로 적게 세는 양, 지우기는 대기에서만
  begin(); erases = writes = 0; pumps(57); const int e0 = erases; go(1); power(); ck("57번에서 정전: 50번부터 이어 셈 (10번보다 적게 잃음)", tk_view().n == 50 && !e0);
  { int e = 0; memset(F, 0xFF, sizeof F); cal(825.2); for (int k = 0; k < 3000; k++) { P += 10; sec(812, .1); if (tk_view().n >= 1000) { out_ = 1; sec(0, 1.2); out_ = 0; sec(812, 1.2); } tk_nv(k % 20 == 0); if (k % 97 == 0) { const uint16_t was = tk_view().n; const uint8_t h = tk_view().hose; tk_boot(&IO); e += tk_view().n != was / 10 * 10 || tk_view().hose != h; } } ck("3,000번 덧붙이며 아무 때나 껐다 켜도 값이 맞음", !e); }
  // 서비스에서 다시 맞추기 (기준 통 없음)
  begin(); memset(F, 0xFF, sizeof F); power(); ck("새 주 기판 (기준값 없음): H02 로 시작 안 함", app_code(&o) == C_TANK && !tk_view().cal); cc = 'Z'; go(1); ck("  서비스 모드가 아니면 안 받음", !calr); lv = STL_REFRIG; cc = 'Z'; go(1); ck("  물통이 끼워져 있으면 0 점 거절", calr == 3); out_ = 1; go(1); cc = 'Z'; go(1); ck("  물통을 빼고 0 점", calr == 1); cc = 'E'; go(1); ck("  물통 없이 빈 통 확인은 거절", calr == 5); out_ = 0; go(1); cc = 'E'; go(1); lv = 0; go(2); ck("  빈 물통을 끼우고 확인: 됨", calr == 1 && tk_view().cal && o.tank == 0);
  { double lo = 1e9, hi = 0; for (int b = 0; b < 3; b++) for (int g = 0; g < 3; g++) { br = 1.0 + .15 * b; gap = 9.0 + .5 * g; out_ = 1; sec(0, 2); out_ = 0; double z = 812; while (z < 828 && sec(z, 1.1) == TK_OK) { z += .05; P += fmod(z, 1) < .05; } if (z < lo) lo = z; if (z > hi) hi = z; } br = 1.176; gap = 9.5; printf("  서비스 맞춤: 가득 자석 자리 %.2f~%.2f\n", lo, hi); ck("  가득이 늦어지지 않음 (825.3 아래), 1 mm 넘게 이르지 않음", hi < 825.3 && lo > 824.2); }
  power(); ck("  정전 뒤에도 남음", tk_view().cal);
  // 두 맞춤의 건조 동작과 화면이 같은지
  { static uint32_t h[2]; for (int j = 0; j < 2; j++) { begin(); power(); if (j) { hc = 2; go(1); } else go(1); T = (T / 1000000u + 2u) * 1000000u; go(1); press(); uint32_t x = 5381; for (int k = 0; k < 3000; k++) { go(1); x = x * 33u ^ (uint32_t)(o.hp.comp_hz * 10) ^ (uint32_t)o.hp.fan_pct << 10 ^ (uint32_t)(o.hp.drum_dir & 3) << 18 ^ (uint32_t)o.hp.aux_fan << 20 ^ (uint32_t)o.hp.state << 24; } h[j] = x; } ck("맞춤 0·1 에서 회전수·송풍·드럼·상태가 50분 동안 같음 (인증)", h[0] == h[1]); }
  // 명령 문지기
  { uint8_t d1 = 1, d2 = 2; PanelCtx i = {1, 0, 0, STL_NONE, 8, 0, 0, 1}, r = i, h = i, s = i; r.idle = r.hose_ok = 0; h.held = 1; s.st_level = STL_GENERAL; s.hose_ok = 0; ck("PC_HOSE: 대기와 서비스 모드만, 운전 중·기다림 중·이상한 값은 거절", panel_cmd_ok(&i, PC_HOSE, &d1, 1) && panel_cmd_ok(&s, PC_HOSE, &d1, 1) && !panel_cmd_ok(&r, PC_HOSE, &d1, 1) && !panel_cmd_ok(&h, PC_HOSE, &d1, 1) && !panel_cmd_ok(&i, PC_HOSE, &d2, 1) && !panel_cmd_ok(&i, PC_HOSE, &d1, 2)); }
}
int main(void) { part1(); part2(); printf("물통 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
