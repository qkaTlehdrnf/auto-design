// RX26T: 권선 직류 예열의 전류 지령과 차단 (전장 2026-12-26). 1 ms 마다. 전류 제어기와 PWM 은 여기 없음
// 법률 조건 12-26 (dryer24_legal_preheat): 스위칭 주파수를 평소보다 낮추지 않음 (US8,011,198) / 온도 변화 속도로 전류를 정하지 않음
//   / 날짜·시각을 조건에 넣지 않음 / 고주파 전압 가열로 바꾸지 않음. 그래서 이 파일은 온도와 시각을 입력으로 받지 않는다
// 끝내는 때 (토출관 온도 값, 120분) 는 RL78 이 정하고 preheat_allow 로 허가를 준다
#ifndef PREHEAT_DRIVE_H
#define PREHEAT_DRIVE_H
#include <stdint.h>
#define PWM_COMP_RUN_HZ      6000u              // 압축기 운전 (2상 변조, chip_calc.py 의 손실 계산과 같은 값)
#define PWM_COMP_PREHEAT_HZ  PWM_COMP_RUN_HZ    // 예열 (3상 변조). 운전보다 낮으면 아래에서 빌드가 멈춘다
#if PWM_COMP_PREHEAT_HZ < PWM_COMP_RUN_HZ
#error "예열 스위칭 주파수는 평소 운전보다 낮추지 않는다 (법률 12-26)"
#endif
#define PRE_I_MAX_A   4.0f      // 느린 하드웨어 차단 (4.41~5.39 A) 보다 10 % 아래 (전장 12-27, QA 한도 4.22). 압축기 사양의 정지 직류 한도는 4.5 A 그대로
#define PRE_RAMP_MS   2000u
#define PRE_TRIP_A    5.0f
#define PRE_TRIP_W    50.0f
#define PRE_TRIP_MS   1000u
#define PRE_OPEN_MS   300u
enum { PRE_OFF, PRE_RAMP, PRE_HOLD, PRE_TRIP_OVER, PRE_TRIP_OPEN };
typedef struct { uint8_t st; uint16_t t, over, open; float i_cmd; } Preheat;
// 압축기 품번마다 정해 두는 상수. 공급사 상저항 (20 °C) 으로 40 W 와 4.5 A 중 작은 쪽. 제품이 스스로 재서 바꾸지 않는다
float preheat_i_fixed(float r_phase_20c);
void  preheat_drive_1ms(Preheat* p, uint8_t preheat_allow, float i_fixed, float r_phase, const float i_abc[3]);   // 차단 뒤에는 허가가 꺼졌다 켜져야 다시 시작
#endif
