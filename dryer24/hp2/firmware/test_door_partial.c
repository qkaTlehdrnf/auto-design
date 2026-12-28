// 문을 살짝만 연 경우 (걸쇠 A 열림, 홀 B 닫힘) 와 진짜 고장을 가르는 시험. 인증 12-26 권고, QA 판정 대기
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
static int n, bad; static HpCtrl c; static HpOut o; static uint32_t t;
static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (상태 %d 오류 %d 세부 %d)\n", s, c.state, c.error, c.err_detail); } }
static int go(float sec, int a, int b, int btn) { int mv = 0; for (uint32_t e = t + (uint32_t)(sec * 1000); (int32_t)(e - t) > 0; t += 50) { HpIn i; memset(&i, 0, sizeof i); i.t_ms = t;
  i.t_drum_in = i.t_cond = i.t_dis = i.t_hs = i.t_drum_out = i.t_amb = 25; i.v_in = 230; i.moist_pct = 60; i.hp_switch_ok = 1; i.filter_in = 1; i.door_closed = a; i.door2 = b; i.start_pressed = btn; hp_step(&c, &i, &o); mv |= o.drum_dir || o.comp || o.fan_pct; } return mv; }
static void press(void) { go(.5f, 1, 1, 1); go(.5f, 1, 1, 0); }
static void begin(void) { hp_init(&c, 0); go(3, 0, 0, 0); go(3, 1, 1, 0); press(); go(30, 1, 1, 0); }
int main(void) { for (int w = 0; w < 2; w++) { t = w ? 0xFFFFFFFFu - 45000u : 1000u;
  begin(); ck("시작", c.state == ST_RUN);
  go(.05f, 0, 1, 0); ck("살짝 엶: 그 걸음에 전부 0", !go(.05f, 0, 1, 0) && c.state == ST_PAUSE_DOOR); ck("10분 머묾: 고장 아님, 안 움직임", !go(600, 0, 1, 0) && c.state != ST_FAULT);
  ck("닫기만: 안 움직임", !go(60, 1, 1, 0)); press(); ck("활짝 안 열고 누름: 거부 + 안내", c.state == ST_PAUSE_DOOR && !go(5, 1, 1, 0) && (c.err_detail == ERRD_DOOR_MISMATCH || c.err_detail == ERRD_DOOR_NO_OPEN));
  go(2, 0, 0, 0); go(3, 1, 1, 0); press(); ck("활짝 열었다 닫고 누름: 이어서 운전", c.state == ST_RUN && c.err_detail == ERRD_NONE);
  for (int k = 0; k < 20; k++) { go(3, 0, 1, 0); go(3, 1, 1, 0); } ck("살짝 여닫기 20번 (누르지 않음): 고장 아님", c.state == ST_PAUSE_DOOR); go(2, 0, 0, 0); go(3, 1, 1, 0); press(); ck("그 뒤 정상 재개", c.state == ST_RUN);
  // 홀이 닫힘으로 붙음: 안내대로 활짝 열어도 B 는 늘 닫힘
  int k = 0, mv = 0; for (; k < 10 && c.state != ST_FAULT; k++) { mv |= go(5, 0, 1, 0); mv |= go(3, 1, 1, 0); go(.5f, 1, 1, 1); mv |= go(.5f, 1, 1, 0); } ck("홀 닫힘 붙음: 3번째 누름에 E29, 그동안 안 움직임", c.state == ST_FAULT && c.err_detail == ERRD_DOOR_MISMATCH && k == 3 && !mv);
  begin(); go(1, 1, 0, 0); ck("홀만 열림 1 s: 정지", c.state == ST_PAUSE_DOOR); go(2, 1, 0, 0); ck("홀만 열림 2 s 넘음: 전처럼 E29", c.state == ST_FAULT && c.err_detail == ERRD_DOOR_MISMATCH);
  begin(); for (k = 0; k < 10 && c.state != ST_FAULT; k++) { go(1, 1, 0, 0); go(1, 1, 1, 0); } ck("걸쇠 닫힘 붙음: 3번에 E29", c.state == ST_FAULT && k == 3);
  // 불일치가 2 s 안 된 짧은 살짝 엶
  begin(); go(1, 0, 1, 0); go(3, 1, 1, 0); press(); ck("짧게 살짝 엶: 거부", c.state == ST_PAUSE_DOOR); }
  printf("문 살짝 열림 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
