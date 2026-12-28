// 대기압 센서 값 고르기 (RL78, 1 s 마다). 서비스 E48 제안 12-26. 고장이어도 건조는 계속, 자가 점검에서만 E48
#ifndef PRESS_H
#define PRESS_H
#include <stdint.h>
#define PR_MIN_KPA 60.0f
#define PR_MAX_KPA 108.0f
#define PR_SEA_KPA 101.3f
#define PR_BAD_S   5u        // 응답 없음·범위 밖이 이만큼 이어지면 고장
#define PR_FROZEN_S 120u     // 날것 값이 한 자리도 안 바뀐 시간. 센서 잡음 때문에 정상이면 늘 바뀜 (실물로 확인할 것)
#define PR_SAVE_KPA 0.5f     // 저장값과 이만큼 다를 때만 EEPROM 에 씀 (수명), 전원을 켤 때마다 한 번
typedef struct { float kpa, saved; int32_t raw; uint16_t bad_s, same_s, good_s; uint8_t fault, any, saved_ok, done, save_req; } Press;
void press_init(Press* p, float saved_kpa, uint8_t saved_ok);            // EEPROM 값 (CRC 확인 뒤). 범위 밖이면 없는 것으로 봄
void press_step_1s(Press* p, uint8_t ack, int32_t raw, float kpa);      // save_req 가 1 이면 saved 를 EEPROM 에 쓰고 0 으로
float press_use(const Press* p);                                        // 풍량 보정에 쓸 값
uint8_t press_filter_ok(const Press* p);                                // 0 = 해수면 값을 쓰는 중: H01·H09 판정을 쉼 (화재 감시·온도 보호는 그대로)
#endif
