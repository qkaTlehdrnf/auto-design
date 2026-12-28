// RL78 주 루프 연결 (설계 12-26). 100 ms 마다 hp_tick 하나만 부르면 드럼 홀 -> mot_fault -> hp_step 이 이어진다.
// QA 12-26: 시제품에 전원을 넣기 전 필수 (드럼이 멈추면 20 s 안에 압축기 끔 (QA 12-26, 20 rpm 17.8 s), 정상 운전 거짓 0).
// 법률 12-26 허용 범위만: 드럼 회전이 안 보이면 압축기 끄고 식힘 뒤 멈춤, 송풍기 고장이면 모두 끔.
// 홀 신호 절반 알림, 가속 전류 비교, 필터 판정, 점검 기록은 법률 확인 뒤 (QA-41) 넣는다.
#ifndef HP_MAIN_H
#define HP_MAIN_H
#include "hp_ctrl.h"
#include "drum_hall.h"
#define HM_DRUM_RPM   46.0f     // 드럼 지령 rpm (RX26T 정속 지령과 같은 값)
#define HM_FAN_DEAD_MS 3000u    // 송풍 지령 중 회전수 0 이 이만큼 이어지면 송풍기 고장 (25)
typedef struct { HpCtrl c; HpOut o; DrumHall d; uint32_t t_fan0; uint8_t fan_dead, fan_seen; uint8_t last_err;
 } HpMain;
typedef struct {
  uint8_t new_edge;     // 지난 tick 뒤 드럼 홀 신호가 새로 있었는지 (인터럽트가 세움)
  uint32_t edge_ms;     // 마지막 홀 신호 시각
  uint8_t motor_ok;     // RX26T: 드럼 모터 회전 확인 1/0, 255 = 통신 없음
  uint8_t chip_fault;   // RX26T 가 확정해 보낸 모터 고장 (0, 22~25). 통신 없으면 0
  uint8_t drive_15v;    // 하드웨어 차단 뒤 구동 15 V 가 살아 있는지 (0 이면 드럼 판정 안 함)
  float drum_rpm;       // QA 12-26: RX26T 에 보낸 실제 드럼 지령 rpm (코스별). 0 이면 hm_course_rpm (프로그램 표)
} HpMainIn;
// 코스별 드럼 지령 rpm 표 (성능이 코스별 값을 정하면 여기와 RX26T 지령을 같이 바꿈). 지금 건조 제어 코스 3개는 모두 46
float hm_course_rpm(uint8_t program);
void hp_main_init(HpMain* m, uint8_t prog);
// in 의 mot_fault 는 여기서 채운다 (호출자가 넣은 값은 무시). 결과는 m->o
void hp_tick(HpMain* m, HpIn* in, const HpMainIn* mi);
#endif
