// 히트펌프 건조기 제어 로직 (하드웨어와 분리된 순수 C). 펌웨어(.ino)와 HIL 시험이 같은 코드를 쓴다.
// 하드와이어 보호 (이 코드와 무관하게 동작): 고압 스위치 26 bar 개방 -> 압축기 전원 차단,
// 압축기 내부 OLP(과부하 보호기), 도어 스위치 -> 모터·압축기 전원 차단, 전원 퓨즈.
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

enum { PRG_COTTON = 0, PRG_IRON = 1, PRG_DELICATE = 2 };
enum { ST_IDLE = 0, ST_RUN, ST_COOL, ST_PAUSE_TANK, ST_PAUSE_DOOR, ST_DONE, ST_FAULT };
enum { ERR_NONE = 0, ERR_SENSOR = 1, ERR_HP = 2, ERR_TIMEOUT = 3 };

typedef struct {
  uint32_t t_ms;
  float t_drum_in, t_cond, t_dis;   // C, NaN = 센서 고장
  float moist_pct;                  // 전극 추정 수분율 (표준 상태 무게 기준 %)
  uint8_t door_closed, tank_full, hp_switch_ok, start_pressed;
} HpIn;

typedef struct {
  uint8_t comp, aux_fan, pump, drum_dir;   // drum_dir: 0 정지, 1 정회전, 2 역회전
  uint8_t fan_pct, buzzer, state, error, warn_filter;
} HpOut;

typedef struct {
  uint8_t program, state, error, comp, aux, warn_filter;
  uint32_t t_start, t_comp_change, t_dry_ok, t_cool, t_pause_comp, t_drum_phase;
  uint8_t drum_dir, dis_trips;
  float t_in_limit;
} HpCtrl;

void hp_init(HpCtrl* c, uint8_t program);
void hp_step(HpCtrl* c, const HpIn* in, HpOut* out);

#ifdef __cplusplus
}
#endif
