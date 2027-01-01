// 자가 점검 시작 문지기 (RL78, 50 ms 마다). 서비스·QA·인증 합의 12-26
// 버튼 조합만: 팬, 펌프, 센서, 히터, 드럼, 필터, 문, 물통. 앞판 T20 마개 안 서비스 버튼까지: 냉매 판정 (E31) 추가
#ifndef SELFTEST_GATE_H
#define SELFTEST_GATE_H
#include <stdint.h>
#define ST_ARM_MS   60000u    // 조합으로 점검을 연 뒤 이 안에 서비스 버튼을 눌러야 함
#define ST_HOLD_MS  1000u     // 이만큼 누르고 있어야 인정
enum { STL_NONE = 0, STL_GENERAL = 1, STL_REFRIG = 2 };
typedef struct { uint32_t t_open, t_press; uint8_t level, up_seen, pressing, need_refrig, opened, btn_up, cur, run_item, comp_ban, heater_fit; } StGate;   // need_refrig: 모듈 교체 뒤 (EEPROM 에 저장)
void stg_init(StGate* g, uint8_t need_refrig_saved);
// idle: 운전·식힘·고장 잠금이 아님, combo: 버튼 조합이 막 인식됨 (1회), svc: 서비스 버튼 눌림, done: 점검 끝 또는 나가기. 반환: 지금 허용 단계
uint8_t stg_step(StGate* g, uint32_t t, uint8_t idle, uint8_t combo, uint8_t svc, uint8_t done);
uint8_t stg_code(const StGate* g, uint8_t code);                 // 냉매 단계가 아니면 E31 을 0 으로. 화면·기록 앞에서 꼭 거칠 것
void stg_module_replaced(StGate* g);                             // 기사가 냉매 단계에서 '모듈 교체' 를 고름. 기판이 스스로 알 방법은 없음
void stg_refrig_passed(StGate* g);
// 움직이거나 뜨거워지는 시험은 조작 기판이 고르지도 시작하지도 못함 (QA 12-26). RL78 이 순서를 갖고, 본체 시작 버튼을 누를 때마다 하나씩 돌림:
// comp_ban: 부르는 쪽이 매번 넣음, 1 = E70 (예열 금지) 켜짐. 압축기가 도는 두 시험 (압축기, 냉매) 을 건너뛰고, 도는 중이면 멈춤 (QA 12-26). E37 잠금은 막지 않음
// heater_fit: 부르는 쪽이 매번 넣음, 1 = 히터를 단 판. 기본 판은 히터 릴레이가 없어 0 이고 히터 시험을 건너뜀 (전장·QA 12-26)
// 팬 → 보조 팬 (40판) → 펌프 → 드럼 → 히터 → 압축기 → (냉매 단계만) 기준 회전수 → 냉매. 도는 중에 누르면 멈추고 다음 차례로. 화면은 stg_motion_next 를 받아 "시작을 누르면 드럼" 처럼 보여 줌
#define STG_REFRIG_POS 7u   // ORDER 에서 냉매 점검의 자리
uint8_t stg_moves(uint8_t item);
uint8_t stg_motion_next(const StGate* g);                        // 다음에 돌 항목. 0 = 점검 아님
// start: RL78 에 바로 오는 시작 버튼, door_closed: 두 채널 모두 닫힘, end: 그 시험이 끝남, stop: PC_STOP. 반환: 지금 돌려도 되는 항목 (0 = 없음). stg_step 뒤에 부름
uint8_t stg_motion_step(StGate* g, uint8_t start, uint8_t door_closed, uint8_t end, uint8_t stop);
uint8_t stg_start_ok(const StGate* g);                           // 0 = 모듈을 바꾸고 냉매 점검을 아직 안 함. 다른 수리는 늘 1
#endif
