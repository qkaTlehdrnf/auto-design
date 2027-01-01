// 조작 기판 (ESP32, Wi-Fi 있음) → RL78 명령 목록. 여기 없는 것은 모두 거절 (QA 12-26, 인증 사이버보안 검토용)
// 안전 상태 (예열 금지, E31·E35·E50 잠금, 최대 시간, 한도 온도) 를 바꾸는 명령은 없다. 푸는 일은 RL78 에 바로 오는 문·시작 버튼·서비스 버튼 선으로만
#ifndef PANEL_CMD_H
#define PANEL_CMD_H
#include <stdint.h>
// 인증 12-26: 점검 중에는 예약·원격·코스를 받지 않는다. 점검을 열 때 stg_step 이 opened 를 내면 remote_armed 와 걸린 예약을 지우고 ESP32 에 Wi-Fi 끄기를 시킨다 (RL78 은 끄지 않아도 안전해야 함)
// 움직이거나 뜨거워지는 시험 (팬·펌프·드럼·히터·기준 회전수·냉매) 은 이 목록으로 고르지도 시작하지도 못한다: stg_motion_step (본체 시작 버튼)
enum { PC_STATUS = 1, PC_COURSE, PC_REMOTE_START, PC_STOP, PC_SCHEDULE, PC_LOG_READ, PC_CAL_COPY, PC_SERVICE_ITEM, PC_TIMED, PC_CREASE, PC_MORE_DRY, PC_HOSE, PC_END };   /* PC_CREASE (12-27): 구김 방지 0/1. 켜기는 대기에서만, 끄기는 언제나 */   // PC_TIMED: 시간 건조 분 (2 바이트). 대기에서만, 돌리지는 않음 (시작은 본체 버튼이나 허용된 원격)
enum { SI_TEST_FAN = 1, SI_TEST_PUMP, SI_TEST_DRUM, SI_TEST_HEATER, SI_TEST_SENSOR, SI_CAL_SHOW, SI_LAST_FREE = SI_CAL_SHOW, SI_BLOWER_CHANGED, SI_CAL_PICK_MAIN, SI_CAL_PICK_PANEL, SI_REF_MEASURE, SI_REFRIG_TEST, SI_MODULE_CHANGED, SI_TEST_COMP, SI_TANK_ZERO, SI_TANK_EMPTY, SI_AUX_FAN, SI_NOT_DRY_CLEAR, SI_END };   // SI_NOT_DRY_CLEAR 17: H57 횟수 지우기 (T20 서비스 버튼까지), 지운 횟수는 r46   // SI_AUX_FAN 16: 보조 팬 40초 (40판, E27 지우기)   // SI_TANK_*: 물통 센서나 주 기판을 바꾼 뒤 (물통 뺀 채, 빈 물통 끼운 채). 서비스 버튼까지 눌러야 됨
typedef struct { uint8_t idle, remote_armed, cal_waiting, st_level, courses, sched_armed, held, hose_ok; } PanelCtx;   /* hose_ok: AppOut.hose_ok */   /* held: AppOut.safe.standby */   /* sched_armed (인증 12-27): 기계 앞 앱 예약 허용 */   // remote_armed: 사람이 기계 앞에서 원격을 켜고 문을 안 연 상태. st_level: selftest_gate. cal_waiting: 켤 때 RL78 이 사본을 달라고 한 동안만
uint8_t panel_cmd_ok(const PanelCtx* x, uint8_t cmd, const uint8_t* data, uint8_t len);   // 1 = 받음
#endif
