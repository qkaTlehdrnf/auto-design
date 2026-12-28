// RX26T: 압축기가 진동 금지 대역 (57 Hz 부터) 에 머물지 않게 지켜봄 (전장 12-27, QA). 1 ms 마다
#ifndef HZ_GUARD_H
#define HZ_GUARD_H
#include <stdint.h>
#define HG_MAX_HZ   56.7f   // 1 초 평균이 이 위로
#define HG_HOLD_S   10u     // 이만큼 이어지면
#define HG_SAFE_HZ  49.0f   // 운전이 끝날 때까지 이 아래로
typedef struct { float sum; uint16_t ms; uint8_t over_s, limited; float mean, peak; uint16_t trips; } HzGuard;   // peak: 이번 기동의 가장 높은 1 초 평균 (시제품 기록용)
float hz_guard_1ms(HzGuard* g, float cmd_hz, float est_hz);   // 반환: 속도 제어에 줄 목표. cmd_hz 0 이면 멈춤이고 상한을 풂
#endif
