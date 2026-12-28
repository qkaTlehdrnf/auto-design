// 풍량 보정 기록을 두 기판에 둠: 주 기판 EEPROM (RL78) + 조작 기판 ESP32 플래시. QA·법률 12-26. 켤 때 한 번 맞춰 봄
// 법률 조건: 완성품에서 잰 풍량 계수와 토크 상수 자체 보정은 다른 칸에 두고 섞지 않음. 모터 라벨·QR 값은 쓰지 않음
#ifndef CAL_STORE_H
#define CAL_STORE_H
#include <stdint.h>
#define CAL_LEN 32u
// 쓰는 순서 (QA 12-26): 주 기판 EEPROM → 다시 읽어 확인 → 조작 기판 사본
// 계수 범위: 토크 상수 ±5 % 가 풍량 5~8 %, 임펠러·하우징 ±3 % → 정상품이 가질 수 있는 최대 약 ±11 %. 더 좁히면 정상품을 버림
#define CAL_FLOW_LO 0.89f
#define CAL_FLOW_HI 1.11f
enum { CAL_FACTORY = 1, CAL_FIELD = 2, CAL_FIELD_BLOWER = 3, CAL_PENDING = 4 };   // 공장 지그로 잼 / 현장 자체 보정 ("공장 계수 없음") / 같음, 송풍기 교체 때문 / 송풍기를 바꾸고 아직 안 잼 (값 없음)
// 법률 12-26: 둘 다 없을 때 기본값을 써 넣지 않음. 공장 계수가 있으면 늘 그것을 씀. 자체 보정 값은 공장 칸에 넣지 않음. 번호가 다른 중고 기판도 운전은 막지 않음.
// 이 기록에는 풍량 계수, 기준 회전수, 제품 번호, 현장 값만 둔다. 예열 금지, E31, E50 같은 안전 표시는 절대 넣거나 복사하지 않는다
// 토크 상수 기록이 공장 때보다 10 % 넘게 달라지면 서비스 모드에만 '송풍기 교체 확인' (QA, 법률 진행 가능 12-26). 문구는 이것만. 정지·고객 알림·제어에 쓰지 않음, 재려고 전원을 끊지 않음, 감속 빠르기를 쓰지 않음
#ifndef CAL_KE_JUMP_CHECK
#define CAL_KE_JUMP_CHECK 1
#endif
typedef struct { uint8_t kind; uint16_t seq; uint32_t unit; float flow_gain, ke_gain, ref_cool, ref_still, rho_cool, rho_still; } CalRec;   // unit: 공장에서 넣는 제품 번호, flow_gain 은 FACTORY 에만 (나머지는 0), ke_gain 은 FIELD 에만 (FACTORY 는 0, 공장 때 토크 상수 기록은 HpLog 에)
enum { CAL_OK = 0, CAL_COPY_TO_MAIN, CAL_COPY_TO_PANEL, CAL_NONE, CAL_CONFLICT };   // NONE·CONFLICT: 현장 측정 전까지 H01·H09 판정을 쉬고 기사 안내
void    cal_pack(uint8_t f[CAL_LEN], const CalRec* r);
uint8_t cal_unpack(const uint8_t f[CAL_LEN], CalRec* r);                        // 0 = 비었음, 깨짐, 범위 밖
uint8_t cal_sync(const uint8_t* main_f, const uint8_t* panel_f, CalRec* use);   // panel_f: 조작 기판과 통신이 안 되면 NULL (그때는 아무것도 쓰지 않음)
uint8_t cal_field(CalRec* r, uint32_t unit, uint16_t seq_prev, float ke_gain, uint8_t ke_runs, float ref_cool, float rho_cool, float ref_still, float rho_still, uint8_t blower_changed);   // 기사가 청소 뒤 다시 잰 값. 0 = 거절
float   cal_flow_gain(const CalRec* r);      // blow_cmd 에
float   cal_ke_gain(const CalRec* r);        // RX26T 토크 상수 배율. FACTORY 면 늘 1
// 이번 운전에 쓸 토크 상수 배율. 시작할 때 한 번 정하고 운전 중에는 안 바꿈. 공장 계수가 있으면 1, 현장 값이면 고정 값, 없거나 두 사본이 다르면 자체 측정값 (한 번도 안 쟀으면 1)
float   cal_run_ke(const CalRec* r, float ke_measured, uint8_t ke_runs);
// 서비스 메뉴 (T20 안 서비스 버튼 단계): 다를 때 한쪽 고르기 (1 주 기판, 2 조작 기판) -> 고른 32 바이트를 양쪽에 씀. 0 = 고른 쪽이 비었거나 깨짐
uint8_t cal_choose(uint8_t which, const uint8_t* main_f, const uint8_t* panel_f, uint8_t out[CAL_LEN]);
uint8_t cal_blower_changed(CalRec* r, uint32_t unit, uint16_t seq_prev);   // '송풍기 교체': 값 없는 PENDING 기록을 양쪽에 씀. 지우기만 하면 한쪽만 지우고 전원이 끊겼을 때 옛 송풍기 값이 되살아남. RX26T 의 자체 측정 기록도 지울 것
uint8_t cal_ke_jump(const CalRec* r, float ke_factory_log, float ke_measured, uint8_t ke_runs);   // 1 = 서비스 모드에 표시
// 둘째 겹 검사 (QA 12-26): 풍량 센서가 없어 계수를 넣은 뒤의 어림 풍량은 늘 목표와 같다. 그래서 따로 잰 토크 상수로 계수가 맞는지 본다
// 조작 기판에서 되살린 계수에만, 운전이 정상으로 끝나 토크 상수를 3번 넘게 잰 뒤에. 1 = 의심: 서비스 모드 E72 + 기준 재측정 요구. 계수는 기사가 다시 잴 때까지 그대로 씀 (법률: 공장 계수가 있으면 늘 공장 계수)
// 법률 12-26 진행 가능. 조건: 운전이 원래 끝날 때 잰 기록만, 이 어림으로 계수를 고치거나 덮어쓰지 않음, H01·H09 에 쓰지 않음. 안내 문구는 "풍량 기준을 다시 재세요"
float   cal_flow_guess(const CalRec* r, float ke_measured, float q_set);          // m³/h
uint8_t cal_flow_suspect(const CalRec* r, uint8_t restored, float ke_measured, uint8_t ke_runs, float q_set);
#endif
