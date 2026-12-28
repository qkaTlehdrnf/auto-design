// 돌입 저항을 건너뛰는 릴레이 (24 V 코일) 의 유지 전류 줄이기 (전장 32판). 붙일 때 전전압, 그 뒤 50 % PWM (20 kHz 이상, 코일에 환류 다이오드 필요)
// 정전·낮은 전압: 24 V 가 떨어지면 먼저 전전압으로 버티고, 더 떨어지거나 입력이 끊기면 바로 놓음. 다시 붙이는 것은 버스가 돌입 저항으로 다 찬 뒤에만 (붙은 채 전기가 돌아오면 돌입 전류가 그대로 흐름)
// 50 % 에서 유지되는지는 릴레이 자료 (유지 전압) 와 뜨거운 코일·진동 시험으로 정할 것. 아래 값은 모두 전장 가정
#ifndef RELAY_HOLD_H
#define RELAY_HOLD_H
#include <stdint.h>
#define RH_PULL_MS   200u      // 붙이는 동안 전전압
#define RH_HOLD_PCT  50u
#define RH_V_FULL    21.6f     // 이 아래면 전전압으로 유지
#define RH_V_OFF     18.0f     // 이 아래면 놓음
#define RH_AC_MS     40u       // 입력이 이만큼 끊기면 놓음 (50 Hz 두 주기)
#define RH_VBUS_K    0.95f     // 버스가 입력 꼭지의 이만큼 차야 붙임
#define RH_READY_MS  300u
typedef struct { uint32_t t_on, t_ac, t_rdy; uint8_t on, no_ac, rdy; } RelayHold;
uint8_t rh_step(RelayHold* r, uint32_t t, uint8_t want, uint8_t ac_ok, float v24, float vbus, float vpk);   // 1 ms 마다. 반환: 코일 PWM %, 0 = 놓음
#endif
