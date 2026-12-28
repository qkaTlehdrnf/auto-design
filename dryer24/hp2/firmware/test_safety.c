// 안전 회로 모형 + hp_safety.c + hp_ctrl.c 를 이어 고장을 하나씩 넣음. gcc -Wall -fsanitize=address,undefined test_safety.c hp_safety.c hp_ctrl.c -lm
#include "hp_safety.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#ifndef DT
#define DT 10   // ms
#endif
enum { OK, PF1, PF2, LQ1, LQ0, CLRN, CMP0, CMP1, FCLR, TSTF, TSTH, DA, DB, HPO, HPC, V1HI, V1LO, NTCO, NTCS, COMM, NF };
static const char* N[] = {"고장 없음", "P-FET 1 단락 (모두 안 꺼짐)", "P-FET 2 단락 (압축기 안 꺼짐)", "래치 1 고착", "래치 0 고착", "/CLR 끊김", "화재 비교기 안 넘어감", "화재 비교기 항상 넘어감", "화재 -> 래치 지움 선 끊김", "화재 시험 저항 끊김", "고압 시험 트랜지스터 끊김", "문 A 닫힘 고착", "문 B 닫힘 고착", "고압 스위치 열림", "고압 스위치 닫힘 고착", "15 V 읽기 항상 높음", "15 V 읽기 항상 0", "화재 NTC 단선", "화재 NTC 20 K 낮게 읽음", "두 MCU 통신 끊김"};
static HpCtrl c; static HpIn in, w; static HpOut o; static SafeIn s; static SafeOut so; static uint32_t t; static int F, vlo, noise, moved, bad;
static float vf, vc, tf, tw = 40; static int wl, wF, tcoF; enum { W_OK, W_NOTRIP, W_NOLATCH, W_NORST, W_OPEN, W_SHORT };   /* 권선 비교기 고장 */
 static uint8_t dr, btn, q, pb; static uint32_t tfire, wake;
static void step(void) {   
  t += DT; float dec = expf(-(float)DT / 60.0f);
  uint8_t A = F == DA ? 1 : dr, B = F == DB ? 1 : dr, D = A && B;
  uint8_t fire = F == CMP1 ? 1 : F == CMP0 ? 0 : ((so.tst_fire && F != TSTF) || (F == NTCO ? 0 : (F == NTCS ? tf - 20 : tf)) > 97);
  s.cmp_fire = fire;
  tfire = fire ? tfire + DT : 0;
  if ((!D && F != CLRN) || so.latch_clr || (tfire >= 1200 && F != FCLR)) q = 0; else if (D && ((btn && !pb) || noise)) q = 1;
  pb = btn; noise = 0; uint8_t Q = F == LQ1 ? 1 : F == LQ0 ? 0 : q;
  wake = so.standby ? 0 : wake + DT; uint8_t led = !so.standby;
  if (s.wind_fit) { int hot = wF == W_NOTRIP ? 0 : so.tst_wind || tw > 140 || wF == W_OPEN || wF == W_SHORT; if (hot) wl = 1; else if (wF == W_NOLATCH || (wF != W_NORST && (so.wind_rst || so.standby))) wl = 0; s.t_wind = wF == W_OPEN || wF == W_SHORT ? NAN : tw; s.wind_open = wF == W_OPEN; } else wl = 0;
  s.tco = !led || so.wind_rst ? 0 : tcoF ? 2 : 1;
  uint8_t e1 = F == PF1 ? 1 : D && Q && !fire && led && !wl && !tcoF && !so.wind_rst, hs = F == HPO ? 0 : 1, e2 = e1 && (F == PF2 ? 1 : hs && !(so.tst_hps && F != TSTH));
  vf = e1 ? 15 : vf * dec; vc = e2 ? 15 : vc * dec;
  s.v15_fan = F == COMM ? NAN : F == V1HI ? 15 : F == V1LO || vlo ? 0 : vf; s.v15_comp = F == COMM ? NAN : vc; if (wake < 300) s.v15_fan = s.v15_comp = NAN; /* RX26T 가 자는 중 */ s.t_fire = F == NTCO ? NAN : F == NTCS ? tf - 20 : tf; s.latch_q = Q;
  in.door_closed = A; in.door2 = B; in.hp_switch_ok = hs; in.start_pressed = btn; in.t_ms = t; w = in; safe_step(&c, &w, &s, &so); hp_step(&c, &w, &o);
  if ((o.fan_pct || o.drum_dir) && vf > 10) moved = 1;
}
static void go(float sec) { for (int i = 0; i < sec * 1000 / DT; i++) step(); }
static void ck(const char* n, int ok) { if (!ok) bad++; printf("  %s %s\n", ok ? "합격" : "불합격", n); }
static void boot(int f) { F = f; memset(&safe_log, 0, sizeof safe_log); hp_log = (HpLog){0}; vf = vc = 0; q = pb = 0; tfire = 0; wake = 1000; s.hold = s.go = 0; memset(&so, 0, sizeof so); hp_param = HP_PARAM_7CC_PTS; hp_init(&c, 0); safe_init();
  in.filter_in = 1; in.tank_full = 0; in.moist_pct = 60; in.t_drum_in = 40; in.t_cond = 45; in.t_dis = 60; in.t_drum_out = tf = 30; in.t_hs = 50; in.t_amb = 23; in.v_in = 230; dr = 1; btn = 0; moved = 0; go(1); }
static void door(float sec) { dr = 0; go(sec); dr = 1; go(2); }
static void press(void) { btn = 1; go(.2f); btn = 0; go(3); }
int main(void) {
  // 기대: 1 = 시작 거부, 0 = 시작함
  static const int refuse[NF] = {0, 1, 1, 1, 1, 0 /* 둘째 누름 전에 찾음 */, 1, 1, 0 /* 운전 끝에 찾음 */, 1, 1, 1, 1, 1, 0 /* 숨은 고장 */, 1, 1, 1, 0 /* 운전 중 찾음 */, 1};
  for (int f = 0; f < NF; f++) {
    boot(f); door(2); press(); int run = c.state == ST_RUN; printf("%s: %s, 표시 %d, 이유 %d\n", N[f], run ? "시작" : "거부", o.err_detail, safe_log.last);
    ck("기대대로 시작·거부", run == !refuse[f]); if (refuse[f]) ck("거부 때 드럼·송풍 안 움직임", !moved);
    if (f >= PF1 && f <= TSTH && refuse[f]) { if (f == CMP1) ck("E50 (화재 쪽 증거: 비교기)", c.error == ERR_FIRE && hp_log.fire_lock && safe_log.fire_why == FW_CMP); else ck(f == CMP0 || f == TSTF ? "E45" : "E44", o.err_detail == (f == CMP0 || f == TSTF ? 45 : 44) && c.state == ST_FAULT); }
    if (f == CLRN) { door(2); ck("문 여닫으면 다음 시작 전에 E44", c.state == ST_FAULT && o.err_detail == 44); }
    if (f == NTCS) { go(100); ck("첫 10분: 100 s 까지는 기다림", c.state == ST_RUN); go(30); ck("130 s 안에 E12", c.state == ST_FAULT && o.err_detail == 12); }
    if (f == FCLR) { go(400); in.moist_pct = 0; for (int i = 0; i < 9000 && c.state != ST_DONE; i++) go(1); ck("운전 끝", c.state == ST_DONE); go(4); ck("고장 기록", safe_log.fire_latch_bad); hp_init(&c, 0); door(2); press(); ck("다음 시작 거부 E45", c.state == ST_FAULT && o.err_detail == 45); }
    if (f == HPO) ck("E36 (E44 아님)", o.err_detail == 36);
  }
  puts("송풍기 권선 온도 차단"); s.wind_fit = 1;
#define WB(x) wF = W_OK; tw = 40; tcoF = 0; wl = 0; boot(OK); wF = x; door(2); press();
#define E25 (c.state == ST_FAULT && c.error == ERR_SENSOR && o.err_detail == 25)
  WB(W_OK) ck("정상: 시험 통과하고 시작", c.state == ST_RUN && !safe_log.wind_n); { boot(OK); door(2); btn = 1; go(.2f); btn = 0; int k2 = 20; for (; k2 < 500 && c.state != ST_RUN; k2++) step(); printf("  누름에서 운전까지 %.2f s\n", k2 * DT / 1000.0); ck("  2 s 안", k2 * DT < 2000); }
  WB(W_NOTRIP) ck("비교기가 안 넘어감: 거부", c.state == ST_FAULT && o.err_detail == 45 && !moved); WB(W_NOLATCH) ck("붙들지 않음 (스스로 돌아옴): 거부", c.state == ST_FAULT && o.err_detail == 45 && !moved); WB(W_NORST) ck("붙듦이 안 풀림: 거부", c.state == ST_FAULT && !moved);
  WB(W_OPEN) ck("센서 끊김: 시작 거부 E25, 까닭 끊김", E25 && !moved && vf < 5 && safe_log.wind_why == WW_OPEN); WB(W_SHORT) ck("센서 단락: 시작 거부 E25, 까닭 단락", E25 && !moved && vf < 5 && safe_log.wind_why == WW_SHORT);
  for (int k3 = W_OPEN; k3 <= W_SHORT; k3++) { WB(W_OK) go(60); wF = k3; go(1); ck("운전 중 센서 끊김·단락: 15 V 꺼짐, E25", E25 && vf < 5 && safe_log.wind_n == 1); }
  WB(W_OK) go(60); tw = 131; go(3); ck("131 C: 펌웨어가 먼저 멈춤 E25, 까닭 과열", E25 && !wl && safe_log.wind_why == WW_HOT && safe_log.wind_max == 131);
  WB(W_OK) go(60); tw = 125; go(1); tw = 141; go(.2f); ck("갑자기 141 C: 비교기가 끊음", wl && vf < 5); go(1); ck("  E25 (E46·E50 아님)", E25 && !hp_log.fire_lock); tw = 30; go(60); ck("  식어도 15 V 안 돌아옴", wl && vf < 5); hp_init(&c, 0); door(2); press(); ck("  새 누름이면 점검 뒤 시작", c.state == ST_RUN);
  go(60); tw = 131; go(3); ck("131 도로 멈춤 E25", E25); hp_init(&c, 0); tw = 125; door(2); moved = 0; press();
#define H65 (c.state == ST_IDLE && c.error == ERR_NONE && o.err_detail == ERRD_WIND_COOL)
  /* 인증 12-27: 80~110 구간, 식는 경우와 안 식는 경우 */
  ck("125 도에서 시작: 고장 아님, 식는 중 H65", H65 && !moved); tw = 108; go(5); ck("  108 도: 표시 그대로", H65); tw = 104; go(5); ck("  105 아래: 표시 사라짐", c.state == ST_IDLE && !o.err_detail); door(2); press(); ck("  다시 누르면 시작", c.state == ST_RUN);
  for (int T0 = 78; T0 < 110; T0 += 3) { WB(W_OK) hp_init(&c, 0); tw = T0; door(2); press(); char m[60]; sprintf(m, "%d 도: 시작함", T0); ck(m, c.state == ST_RUN); go(60); ck("  돌아도 E25 없음", c.state == ST_RUN && !safe_log.wind_n); }
  for (int T0 = 110; T0 < 150; T0 += 5) { WB(W_OK) hp_init(&c, 0); tw = T0; moved = 0; door(2); press(); ck("110 도 이상: 시작 안 함, 고장도 아님", H65 && !moved); }
  WB(W_OK) go(60); hp_init(&c, 0); tw = 100; door(2); press(); for (int k = 0; k < 900; k++) { if (tw > 60) tw -= .1f; go(1); } ck("100 도에서 시작해 식음: 계속 운전", c.state == ST_RUN && tw < 61);
  WB(W_OK) hp_init(&c, 0); tw = 100; door(2); press(); { int k = 0; for (; k < 900 && c.state == ST_RUN; k++) { tw += .1f; go(1); } ck("100 도에서 시작해 안 식고 오름: 130 도에서 멈춤 E25", E25 && tw < 132 && k < 330); }
  WB(W_OK) hp_init(&c, 0); tw = 115; door(2); press(); go(1700); ck("115 도에서 안 식음: 28분까지 H65", H65); go(120); ck("  30분 넘으면 E25", E25);
  WB(W_OK) hp_init(&c, 0); tw = 115; door(2); press(); wF = W_OPEN; go(2); ck("식는 중에 센서가 끊기면 E25", E25);
  WB(W_OK) tw = 40; s.hold = 0;
  puts("온도 퓨즈");
  for (int fit = 0; fit < 2; fit++) { s.wind_fit = fit; WB(W_OK) go(60); tcoF = 1; go(1); ck("운전 중 끊김: E50, c05, 15 V 꺼짐", c.error == ERR_FIRE && hp_log.fire_lock && safe_log.fire_why == FW_TCO && vf < 5);
    WB(W_OK) dr = 1; boot(OK); tcoF = 1; go(1); ck("대기 중 끊김: 누르기 전에 E50 c05", c.error == ERR_FIRE && safe_log.fire_why == FW_TCO && o.err_detail != 44); boot(OK); dr = 0; go(2); ck("문이 열려 있어도 E50", c.error == ERR_FIRE); boot(OK); door(2); press(); ck("끊긴 채 전원 켜고 시작: E50, E44 아님", c.error == ERR_FIRE && !moved && o.err_detail != 44 && o.err_detail != 60);
    hp_service_clear_fire(); hp_init(&c, 0); safe_init(); go(2); ck("퓨즈를 안 갈고 풀면 다시 잠김", c.error == ERR_FIRE && hp_log.fire_lock); tcoF = 0; hp_service_clear_fire(); hp_init(&c, 0); safe_init(); door(2); press(); ck("갈고 풀면 시작", c.state == ST_RUN); }
  { int e = 0; s.wind_fit = 1; for (int f = 1; f < NF; f++) { tcoF = 0; wF = W_OK; tw = 40; wl = 0; boot(f); tcoF = 1; door(2); press(); e += c.error != ERR_FIRE; } ck("다른 고장과 겹쳐도 늘 E50", !e); }
  tcoF = 0; wF = W_OK; tw = 40; wl = 0; s.wind_fit = 0; s.tco = 1;
  puts("정상 흐름"); boot(OK); door(2); btn = 1; go(.2f); btn = 0; int k = 200 / DT; for (; k < 5000 / DT && c.state != ST_RUN; k++) step(); printf("  누름에서 운전까지 %.2f s\n", k * DT / 1000.0); ck("2 s 안", k * DT < 2000);
  go(300); in.tank_full = 1; go(5); in.tank_full = 0; go(2); ck("물통 정지", c.state == ST_PAUSE_TANK); press(); ck("새 누름이면 이어서", c.state == ST_RUN);
  dr = 0; go(3); dr = 1; go(3); ck("문 닫기만 하면 정지 유지", c.state == ST_PAUSE_DOOR && vf < 5); press(); ck("새 누름이면 점검 뒤 이어서", c.state == ST_RUN);
  in.moist_pct = 0; for (int i = 0; i < 9000 && c.state != ST_DONE; i++) go(1); go(4); ck("끝나면 15 V 꺼지고 래치 지워짐", c.state == ST_DONE && !q && vf < 5 && !safe_log.fire_latch_bad);
  in.moist_pct = 60; hp_init(&c, 0) /* 코스 선택 */; press(); ck("문 안 열고 누르면 거부 (H60)", c.state == ST_IDLE && o.err_detail == 60 && vf < 5); door(2); press(); ck("다음 운전 시작", c.state == ST_RUN);
  puts("노이즈"); boot(OK); door(2); noise = 1; go(1); ck("거짓 누름: 움직임 없음, 지워짐, 기록", !moved && !q && safe_log.latch_noise_n == 1 && c.state == ST_IDLE); press(); ck("  그 뒤 정상 시작", c.state == ST_RUN);
  puts("짧은 문 열림"); boot(OK); door(2); press(); dr = 0; go(.05f); dr = 1; go(1); ck("0.05 s 튐: 정지 뒤 저절로 안 돎", c.state != ST_RUN || vf < 5); printf("  상태 %d 표시 %d\n", c.state, o.err_detail);
  puts("화재"); boot(OK); door(2); press(); go(60); tf = 98; go(3); ck("화재 NTC 만 98 C: 즉시 화재 정지", c.state == ST_FAULT && c.error == ERR_FIRE && vf < 5); tf = 30; go(10); ck("  식어도 15 V 안 돌아옴", vf < 5 && !q);
  puts("운전 중 전원 잃음"); boot(OK); door(2); press(); go(300); F = V1LO; go(1); ck("30 C: E46, 멈춤, 횟수에 넣음", c.state == ST_FAULT && o.err_detail == 46 && !o.comp && (safe_log.hist & 1));
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 70; go(5); F = COMM; go(1); ck("70 C 통신 끊김: E46", c.state == ST_FAULT && o.err_detail == 46);
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 88; go(5); F = CMP1; go(1); ck("88 C 에서 비교기가 먼저 끊음: 화재 E50 잠금", c.state == ST_FAULT && c.error == ERR_FIRE && hp_log.fire_lock && vf < 5);
  ck("  이유 1 (비교기)", safe_log.fire_why == FW_CMP);
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 50; go(5); F = CMP1; go(1); ck("50 C 라도 비교기가 넘어가면 E50", c.error == ERR_FIRE && safe_log.fire_why == FW_CMP);
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 50; go(5); F = V1LO; go(1); ck("50 C 에서 15 V 만 잃음: E46", c.error != ERR_FIRE && o.err_detail == 46 && !safe_log.fire_why);
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 86; go(3); in.t_drum_out = tf = 80; go(6); F = V1LO; go(1); ck("6 s 전 86 C 뒤 상실: E50", c.error == ERR_FIRE && safe_log.fire_why == FW_LOST_HOT);
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 86; go(3); in.t_drum_out = tf = 80; go(15); F = V1LO; go(1); ck("15 s 전 86 C 뒤 상실: E46", o.err_detail == 46);
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 86; go(3); F = COMM; go(1); ck("86 C 에서 통신 끊김: E50", c.error == ERR_FIRE && safe_log.fire_why == FW_LOST_HOT);
  boot(OK); door(2); press(); go(300); F = NTCO; vlo = 1; go(1); vlo = 0; ck("상실과 화재 센서 단선 함께: E50", c.error == ERR_FIRE && safe_log.fire_why == FW_NTC);
  boot(OK); door(2); press(); go(300); F = NTCO; go(1); ck("단선만: E12", c.error != ERR_FIRE && o.err_detail == 12); ck("  화재 잠금 없음", !hp_log.fire_lock);
  boot(OK); door(2); press(); go(700); in.t_drum_out = 45; go(50); ck("10분 뒤 차이 15 K 50 s: 운전", c.state == ST_RUN); go(15); ck("  65 s: E12", o.err_detail == 12); in.t_drum_out = 30;
  boot(OK); door(2); press(); go(300); in.t_drum_out = tf = 88; go(5); dr = 0; go(1); ck("88 C 에서 문 열림: 화재로 안 봄", c.state == ST_PAUSE_DOOR);
  puts("고압 정지 뒤 식힘"); boot(OK); door(2); press(); go(300); F = HPO; go(3); ck("압축기만 꺼지고 송풍 유지", vc < 5 && vf > 12 && o.fan_pct > 0 && o.err_detail == 35);
  puts("예약·원격 대기");
  #define HOLD(h) boot(OK); door(2); s.hold = 1; press(); go(h)
  #define GO() s.go = 1; s.hold = 0; step(); s.go = 0; go(3)
  HOLD(600); ck("누르면 점검만 하고 대기, 15 V 꺼짐, 래치 유지", c.state == ST_IDLE && so.standby && vf < 5 && q && !moved); GO(); ck("  예약 끝: 다시 점검하고 운전 (누름 없음)", c.state == ST_RUN && vf > 12);
  HOLD(60); dr = 0; step(); ck("대기 중 문 열림: 대기 풀림 알림", so.hold_lost); s.hold = 0; go(2); dr = 1; go(2); GO(); ck("  문 닫고 시간이 돼도 안 돎", c.state == ST_IDLE && vf < 5 && !moved);
  HOLD(60); q = 0; tfire = 0; hp_init(&c, 0); safe_init(); memset(&so, 0, sizeof so); go(1); GO(); ck("정전 뒤: 시간이 돼도 안 돎", c.state == ST_IDLE && vf < 5 && !moved);
  HOLD(60); q = 0; step(); ck("래치만 풀림: 알림", so.hold_lost || (step(), so.hold_lost)); GO(); ck("  안 돎", c.state == ST_IDLE && !moved);
  HOLD(60); F = PF2; GO(); ck("대기 중 P-FET 2 고장: 거부 E44", c.state == ST_FAULT && o.err_detail == 44 && !moved);
  HOLD(60); F = CMP0; GO(); ck("대기 중 비교기 고장: 거부 E45", c.state == ST_FAULT && o.err_detail == 45 && !moved); ck("  예약 지움 알림", so.hold_lost); GO(); hp_init(&c, 0); GO(); ck("  앱에서 다시 시작해도 안 돎", c.state != ST_RUN && !moved);
  HOLD(60); F = COMM; GO(); go(2); ck("RX26T 가 안 깸: 거부 E44", c.state == ST_FAULT && o.err_detail == 44 && !moved);
  HOLD(60); s.hold = 0; go(1); ck("취소·24시간 지남: 래치 지움", !q && c.state == ST_IDLE && !so.standby); GO(); ck("  그 뒤 원격 시작 거부", c.state == ST_IDLE && !moved);
  boot(OK); door(2); GO(); ck("누른 적 없이 원격 시작: 거부", c.state == ST_IDLE && !moved && vf < 5);
  boot(OK); t = 0xFFFFFFFFu - 60000u; door(2); s.hold = 1; press(); go(90); GO(); ck("시계가 넘어가도 (49.7일) 대기와 시작이 됨", c.state == ST_RUN); t = 1000;
  puts("간헐 실패 잠금"); int seq[] = {CMP0, OK, CMP0, OK, CMP0, OK}; boot(OK);
  for (int i = 0; i < 6; i++) { F = seq[i]; hp_init(&c, 0); safe_init(); /* 전원 껐다 켬, EEPROM 은 남음 */ tfire = 0; q = 0; memset(&so, 0, sizeof so); moved = 0; door(2); press(); printf("  %d번째 %s 잠금 %d\n", i + 1, c.state == ST_RUN ? "시작" : "거부", safe_log.lock); ck("기대대로", (c.state == ST_RUN) == (i == 1 || i == 3) && safe_log.lock == (i >= 4 ? 45 : 0)); }
  ck("잠긴 뒤 정상 기판도 안 움직임, E45", !moved && o.err_detail == 45); F = CMP0; safe_service_unlock(); hp_init(&c, 0); door(2); press(); ck("해제했는데 고장이 남았으면 바로 다시 잠김", safe_log.lock == 45); F = OK; safe_service_unlock(); hp_init(&c, 0); door(2); press(); ck("서비스 해제 뒤 시작", c.state == ST_RUN);
  boot(PF1); door(2); press(); ck("첫 실패는 안 잠김", !safe_log.lock); hp_init(&c, 0); safe_init(); go(1); ck("연속 2번이면 잠김 E44", safe_log.lock == 44);
  boot(OK); F = CMP0; door(2); press(); F = OK; for (int i = 0; i < 20; i++) { hp_init(&c, 0); door(2); press(); } F = CMP0; hp_init(&c, 0); door(2); press(); ck("20번 전 실패는 잊음", !safe_log.lock);
  printf("불합격 %d\n", bad); return bad != 0;
}
