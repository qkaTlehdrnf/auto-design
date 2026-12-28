// 인증: 몸통 온도 비교기(겹 2b)와 고압 줄 공유의 단일 고장 확인. 펌웨어 폴더에서:
// gcc -I. test_shell_cut.c hp_safety.c hp_ctrl.c -lm   (test_safety.c 의 회로 모형을 빌려 씀)
#define main base_main
#include "test_safety.c"
#undef main
static int hot = 0;   // 1 = 몸통 비교기가 넘어감: 고압 스위치는 닫힘, 압축기 15 V 만 없음
static int hpo = 0;
static int clr = 0;
static void step2(void) { hp_shell(1, hot ? 118.0f : 60.0f, 0); clr |= so.latch_clr; if (hpo) { t += DT; in.t_ms = t; in.hp_switch_ok = 0; w = in; safe_step(&c, &w, &s, &so); hp_step(&c, &w, &o); return; }  /* 문 닫힘·래치 유지. P-FET 1 이 켜져 있는 한 두 15 V 그대로 */
  if (hot) so.tst_hps = 1;   /* 고압 줄이 끊긴 것과 같음 */ step(); hp_comp_supply(s.v15_fan > 10 && s.v15_comp < 5); }
static void go2(float sec) { for (int i = 0; i < sec * 1000 / DT; i++) step2(); }
static void press2(void) { hp_shell(1, hot ? 118.0f : 60.0f, 0); btn = !hp_start_refuse(&c);   // rl78_app.c 와 같은 거절
  go2(.2f); btn = 0; go2(3); }
static void door2(void) { dr = 0; go2(2); dr = 1; go2(2); }
int main(void) {
  puts("1) 몸통이 아직 뜨거운데 다시 시작 (E39 뒤 바로 누름)"); boot(OK); door2(); press2(); go2(400); printf("  운전 state %d comp %d\n", c.state, o.comp);
  hot = 1; go2(3); printf("  차단 뒤 state %d 표시 E%d\n", c.state, o.err_detail); go2(900);
  for (int i = 1; i <= 3; i++) { hp_init(&c, 0); door2(); press2(); printf("  누름 %d: state %d 표시 E%d, 이유 %d, 점검 잠금 %d\n", i, c.state, o.err_detail, safe_log.last, safe_log.lock); }
  hot = 0; hp_init(&c, 0); door2(); press2(); printf("  식은 뒤 누름: state %d 표시 E%d, 점검 잠금 %d\n", c.state, o.err_detail, safe_log.lock);
  puts("2) 운전 중 P-FET 2 단락, 그 뒤 고압 스위치 열림"); boot(OK); door2(); press2(); go2(400); F = PF2; go2(5);
  printf("  단락 뒤 state %d (모르고 계속 도나)\n", c.state); hpo = 1; clr = 0; go2(3);
  printf("  스위치 열림 3 s: state %d E%d comp 명령 %d, 래치 지움 %d (1 이어야 P-FET 1 로도 끊은 것)\n", c.state, o.err_detail, o.comp, clr);
  return 0; }
