// 끔 상태 + 문 두 채널: 설계 hp_ctrl 까지 이어서 (QA·인증 12-26)
#include "door_power.h"
#include "hp_ctrl.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static HpCtrl c; static HpOut o; static DoorPower p; static uint32_t t; static int a_stuck, b_stuck, off_seen, started; static uint32_t hall_t; static uint8_t hall, shorted, low;
static void go(uint32_t ms, uint8_t closed, uint8_t start, uint8_t sleep_ok) { for (uint32_t k = 0; k < ms; k++, t++) {
    uint8_t A = a_stuck ? 1 : closed; DoorPowerOut d = door_power_step(&p, t, A, 0, start, sleep_ok && (c.state == ST_IDLE || c.state == ST_DONE), (uint8_t)((hall ? HL_FILTER | HL_FLOAT : 0) | shorted)); low = d.low;
    if (d.hall_on && !hall) hall_t = t;
    hall = d.hall_on; off_seen |= !hall;
    uint8_t B = hall && t - hall_t >= 2 ? (b_stuck ? 1 : closed) : 0;   // 꺼지거나 켜지는 중이면 '열림'
    if (d.run && t % 50u == 0) { HpIn in; memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 25; in.t_cond = 25; in.t_dis = 25; in.t_hs = 25; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 25; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40; in.door_closed = A; in.door2 = B; in.start_pressed = d.start; hp_step(&c, &in, &o); if (o.fan_pct || o.drum_dir) started = 1; } } }
static void reset(int as, int bs) { memset(&hp_log, 0, sizeof hp_log); memset(&o, 0, sizeof o); hp_init(&c, PRG_COTTON); door_power_init(&p); t = 1000; a_stuck = as; b_stuck = bs; hall = 0; started = 0; off_seen = 0; }
int main(void) {
  reset(0, 0); go(60000, 1, 0, 1); ck("30 s 뒤 꺼짐", !hall && off_seen); go(3000, 0, 0, 1); ck("문 열면 켜짐", hall); go(2000, 1, 0, 1); ck("닫는 것만으로 안 돎", !started); go(500, 1, 1, 1); go(200, 1, 0, 1); ck("여닫고 바로 시작", started);
  reset(0, 0); go(60000, 1, 0, 1); go(3000, 0, 0, 1); go(120000, 0, 0, 1); ck("열어 둔 채 다시 꺼짐", !hall); go(1000, 1, 0, 1); ck("닫으면 켜짐, 안 돎", hall && !started); go(500, 1, 1, 1); go(200, 1, 0, 1); ck("열어 둔 뒤 시작", started);
  reset(0, 0); go(3000, 0, 0, 1); go(90000, 1, 0, 1); ck("빨래 넣고 90 s 뒤 꺼짐", !hall); go(2000, 1, 1, 1); ck("깨운 누름은 시작 아님", !started && hall); go(300, 1, 0, 1); go(500, 1, 1, 1); go(200, 1, 0, 1); ck("뗐다 다시 누르면 시작", started);
  reset(1, 0); go(60000, 1, 0, 1); go(5000, 0, 0, 1); ck("A 붙음: 안 깨어남", !hall); go(3000, 1, 0, 1); for (int k = 0; k < 3; k++) { go(500, 1, 1, 1); go(500, 1, 0, 1); } ck("A 붙음: 시작 거부", !started && (o.err_detail == ERRD_DOOR_NO_OPEN));
  reset(0, 1); go(60000, 1, 0, 1); go(1500, 0, 0, 1); go(1000, 1, 0, 1); for (int k = 0; k < 3; k++) { go(500, 1, 1, 1); go(500, 1, 0, 1); } ck("B 닫힘 붙음: 시작 거부", !started && (o.err_detail == ERRD_DOOR_NO_OPEN || o.err_detail == ERRD_DOOR_MISMATCH));
  reset(0, 0); go(120000, 1, 0, 0); ck("끄면 안 되는 상태에서는 켜 둠", hall && !off_seen);
  ck("뜨거움", !dp_can_sleep(1, 0, 0, 0, 0, 55, 30)); ck("센서 고장", !dp_can_sleep(1, 0, 0, 0, 0, 30, NAN)); ck("화재 잠금", !dp_can_sleep(1, 1, 0, 0, 0, 30, 30)); ck("예열", !dp_can_sleep(1, 0, 0, 1, 0, 30, 30)); ck("정상", dp_can_sleep(1, 0, 0, 0, 0, 30, 30));
  /* 신호선 단락: 문을 닫을 때마다, 그리고 30 s 뒤 꺼진 동안 */
  reset(0, 0); shorted = 0; go(3000, 0, 0, 1); go(100, 1, 0, 1); ck("정상: 단락 없음", !low && hall && off_seen);
  for (int b = 1; b <= 8; b <<= 1) { reset(0, 0); shorted = 0; go(3000, 0, 0, 1); shorted = (uint8_t)b; go(100, 1, 0, 1); ck("닫으면 붙은 선 찾음", low == b && hall); shorted = 0; go(1000, 0, 0, 1); go(100, 1, 0, 1); ck("  고치면 지워짐", !low); }
  reset(0, 0); go(3000, 1, 0, 1); shorted = HL_FLOAT; go(40000, 1, 0, 1); ck("대기 중 꺼진 동안에도 찾음", low == HL_FLOAT && !hall); shorted = 0;
  reset(0, 0); go(3000, 0, 0, 1); go(100, 1, 0, 1); go(300, 1, 1, 1); go(200, 1, 0, 1); ck("확인 뒤 0.1 s 에 눌러도 시작", started);
  reset(0, 0); go(3000, 0, 0, 0); off_seen = 0; go(100, 1, 0, 0); ck("뜨겁거나 화재 잠금이면 끄지 않음", !off_seen);
  printf("끔 상태 문 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
