// 대기 중 홀 전원 끄기 시험 (설계 12-26, 인증·QA 조건). hp_tick 만 부름
#include "hp_main.h"
#include <stdio.h>
#include <string.h>
static int bad = 0, n = 0;
#define CHECK(c, ...) do { n++; if (!(c)) { bad++; printf("틀림: " __VA_ARGS__); printf("\n"); } } while (0)
// a_seq/b_seq: 시각 -> 실제 문 상태. b_stuck: B 가 닫힘에 붙음. 반환: 시작 누름 뒤 RUN 으로 갔는지, 대기 중 홀 전원 최소값
static int scen2(int open_door, int b_stuck, int a_stuck, int press_ms, int press2_ms, uint8_t* pwr_min, uint8_t* pwr_at_open);
static int scen(int open_door, int b_stuck, int a_stuck, int press_ms, uint8_t* pwr_min, uint8_t* pwr_at_open) { return scen2(open_door, b_stuck, a_stuck, press_ms, -1, pwr_min, pwr_at_open); }
static int scen2(int open_door, int b_stuck, int a_stuck, int press_ms, int press2_ms, uint8_t* pwr_min, uint8_t* pwr_at_open) {
  static HpMain m; HpIn in; HpMainIn mi; memset(&hp_log, 0, sizeof hp_log); hp_main_init(&m, PRG_COTTON);
  *pwr_min = 1; *pwr_at_open = 0; int ran = 0;
  for (uint32_t t = 0; t < (uint32_t)press_ms + 20000u; t += 100) {
    memset(&in, 0, sizeof in); memset(&mi, 0, sizeof mi);
    in.t_ms = t; in.t_drum_in = 25; in.t_cond = 25; in.t_dis = 25; in.t_hs = 25; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 25; in.filter_in = 1; in.hp_switch_ok = 1; in.moist_pct = 40; in.fan_rpm = 2800;
    int door_open = open_door && t >= 60000u && t < 63000u;         // 대기 60 s 뒤 문을 3 s 열었다 닫음
    in.door_closed = a_stuck ? 1 : !door_open;
    uint8_t b = b_stuck ? 1 : !door_open;
    in.door2 = b;                                                    // hp_tick 이 전원 상태에 따라 254 로 바꿈
    in.start_pressed = (t >= (uint32_t)press_ms && t < (uint32_t)press_ms + 1000u) || (press2_ms > 0 && t >= (uint32_t)press2_ms && t < (uint32_t)press2_ms + 1000u);
    mi.motor_ok = 1; mi.drive_15v = 1;
    hp_tick(&m, &in, &mi);
    if (t > 31000u && t < 60000u && m.hall_pwr < *pwr_min) *pwr_min = m.hall_pwr;
    if (t == 60100u) *pwr_at_open = m.hall_pwr;
    if (m.o.state == ST_RUN) ran = 1;
  }
  return ran;
}
int main(void) {
  uint8_t pmin, pop; int r;
  r = scen(1, 0, 0, 64000, &pmin, &pop);
  CHECK(pmin == 0, "대기 30 s 뒤 홀 전원이 안 꺼짐"); CHECK(pop == 1, "문을 열 때 (걸쇠 변화) 홀이 바로 안 켜짐");
  CHECK(r, "대기 중 문 여닫기 뒤 바로 시작이 거부됨 (정상 제품 H60)");
  r = scen(1, 1, 0, 64000, &pmin, &pop); CHECK(!r, "홀 꺼진 채 B 닫힘 붙음 -> 깨어나 여닫기 -> 시작이 허용됨");
  r = scen(1, 0, 1, 64000, &pmin, &pop); CHECK(!r, "A 붙음 -> 시작이 허용됨");
  r = scen(0, 0, 0, 64000, &pmin, &pop); CHECK(!r, "문을 안 열고 버튼만 -> 시작이 허용됨");
  r = scen(1, 0, 0, 120000, &pmin, &pop); CHECK(!r, "홀 꺼진 뒤 깨우는 누름 하나로 시작함 (인증: 깨어도 따로 눌러야)");
  r = scen2(1, 0, 0, 120000, 123000, &pmin, &pop); CHECK(r, "깨운 뒤 다시 누름 -> 거부됨");
  printf("홀 전원 시험 %d, 불합격 %d\n", n, bad); return bad != 0;
}
