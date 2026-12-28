#include <stdio.h>
#include <math.h>
#include "svc_unlock.h"
static SvcUnlock u; static UlIn i; static uint32_t t; static int n, bad, oks, fails, cmp_mode; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static void go(uint32_t ms) { static uint8_t tst; for (uint32_t k = 0; k < ms; k += 50, t += 50) { i.cmp_fire = cmp_mode == 1 ? 0 : cmp_mode == 2 ? 1 : tst; uint8_t r = ul_step(&u, t, &i, &tst); oks += r == UL_OK; fails += r == UL_FAIL; } }
static void set(void) { ul_init(&u); oks = fails = cmp_mode = 0; i = (UlIn){1, 0, 0, 1, 0, 25, 25, 1, 0}; }
static void full(void) { go(500); i.hall = 1; go(5200); i.hall = 0; go(500); i.start_btn = 1; go(300); i.start_btn = 0; go(3000); }
int main(void) {
  set(); full(); ck("정한 순서면 한 번 풀림", oks == 1 && !fails); go(60000); ck("  저절로 다시 안 풀림", oks == 1);
  set(); go(500); i.hall = 1; go(5200); i.start_btn = 1; go(300); i.start_btn = 0; go(2000); ck("자석을 댄 채 시작을 눌러도 됨", oks == 1);
  set(); go(500); i.hall = 1; go(4800); i.hall = 0; go(100); i.start_btn = 1; go(3000); ck("4.8초는 안 됨", !oks);
  set(); i.hall = 1; go(20000); i.start_btn = 1; go(3000); ck("처음부터 붙은 자석은 안 됨", !oks);
  set(); i.start_btn = 1; go(500); i.hall = 1; go(8000); ck("눌린 채 붙은 시작 버튼은 안 됨", !oks);
  set(); go(500); i.hall = 1; go(60000); ck("자석만으로는 안 됨", !oks); 
  set(); i.level_open = 0; full(); ck("점검 단계가 안 열렸으면 안 됨", !oks);
  set(); i.door_open = 0; full(); ck("문이 닫혀 있으면 안 됨", !oks);
  set(); i.t_fire = 60; full(); ck("뜨거우면 안 됨", !oks); set(); i.t_out = NAN; full(); ck("센서가 끊겼으면 안 됨", !oks); set(); i.t_fire = NAN; full(); ck("화재 NTC 가 끊겼으면 안 됨", !oks);
  set(); cmp_mode = 1; full(); ck("비교기가 안 넘어가면 실패", !oks && fails == 1); set(); cmp_mode = 2; full(); ck("비교기가 넘어간 채면 실패", !oks && fails == 1);
  set(); go(500); i.hall = 1; go(5200); i.hall = 0; go(31000); i.start_btn = 1; go(3000); ck("30초가 지나면 처음부터", !oks);
  set(); go(500); for (int k = 0; k < 30; k++) { i.hall = 1; go(2000); i.hall = 0; go(200); } i.start_btn = 1; go(3000); ck("끊어 누른 것은 더하지 않음", !oks);
  for (int w = 0; w < 2; w++) { set(); i.why = w ? 7 : 0; full(); ck("c07 이나 까닭 모름: 검지기 답 전에는 안 풀림", !oks && ul_step(&u, t, &i, &(uint8_t){0}) == UL_NEED_DET); i.hall = 1; go(6000); i.det_ok = 1; go(100); i.start_btn = 1; go(3000); ck("  답 전부터 대고 있던 자석은 안 셈", !oks); i.start_btn = 0; i.hall = 0; full(); ck("  답 뒤에 처음부터 하면 풀림", oks == 1); }
  set(); t = 0xFFFFF000u; full(); ck("시계가 넘쳐도 됨", oks == 1);
  printf("E50 해제 순서 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
