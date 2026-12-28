// RX26T: 압축기 IPM 의 차단 핀 (SD, 낮으면 정지) 을 읽는다 (전장 12-27, 인증·QA: 시제품 전 필수). 1 ms 마다
// 쓰임 둘: 시작 점검의 "고압 줄 끊기" 때 SD 가 정말 낮아졌는지 RL78 에 알림 (RXF_SD_LOW), 운전 중 길게 눌린 것을 하드웨어 느린 차단 (까닭 11) 으로 가름
// 순간 과전류 때 IPM 이 스스로 누르는 것은 1 ms 안에 풀리므로 (10 kohm x 3.3 nF) 걸러진다. 그 정지는 PWM 의 과전류 입력이 맡음
#ifndef SD_SENSE_H
#define SD_SENSE_H
#include "comp_guard.h"
#define SD_DEB_MS   5u      // 이만큼 이어져야 바뀜
#define SD_SLOW_MS  100u    // 돌던 중 이만큼 눌려 있으면 까닭 11
#define SD_WHY_SLOW 11u     // hp_ctrl.c 의 WHY_SLOWCUT 과 같아야 함
typedef struct { uint8_t low, was_on, cnt; uint16_t held; } SdSense;   // 0 으로 지운 상태 = 높음. 그래서 핀이 높은 쪽으로 고착되면 시작 점검이 거부함
// pin: SD 핀을 직접 읽은 값 (1 높음), on: 압축기 PWM 을 내는 중. 반환 = comp_guard 에 더할 비트. comp_guard_1ms 앞에 부름
uint8_t sd_sense_1ms(SdSense* s, uint8_t pin, uint8_t on);
// comp_snap_1ms 바로 뒤에 부름. 까닭을 11 로 바꿈. 반환 1 = 멈춤 기록을 아직 보내지 말 것 (까닭을 정하는 중, 최대 0.1 초)
uint8_t sd_snap_1ms(const SdSense* s, CompSnap* r);
#endif
