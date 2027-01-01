// RX26T: 압축기 보호를 한 줄로 잇는 자리 (전장 12-27, QA R45). 전류·추정 속도·전압·차단 핀을 받아 PWM 을 낼지와 RL78 에 보낼 까닭을 정한다. 1 ms 마다 한 번
// 구동 코드와 시험이 이 함수를 똑같이 부른다. 시험이 까닭이나 고장 비트를 손으로 넣지 않게 하려는 것
#ifndef COMP_SUP_H
#define COMP_SUP_H
#include "rx_status.h"
#include "comp_guard.h"
#include "comp_prot.h"
#include "sd_sense.h"
#define CSUP_V15_MIN 11.0f     // 압축기 IPM 의 15 V 가 이 아래면 상실
#define CSUP_BUS_MIN 200.0f    // 버스가 이 아래면 모터 정지
typedef struct {
  float cmd_hz;                    // RL78 지령. 통신이 끊기면 부르는 쪽이 0
  float rpm_est, emf_v;            // 추정기의 회전수, 역기전력 상 꼭지 V
  float rms[3], inst_sum, i_peak;  // 앞 전기각 한 바퀴의 상전류 실효, 세 상 순간 합, 앞 1 ms 의 꼭지
  float v_in, v15_comp, v_bus;     // 입력 반주기 실효, 압축기 15 V, 버스
  float t_hs;                      // 압축기 IPM 안 NTC, °C (NaN = 모름)
  uint8_t oc, sd_pin, dc;          // oc: PWM 의 과전류 입력이 걸림, sd_pin: 차단 핀 (1 높음), dc: 권선 예열 중
} CompIn;
typedef struct { AxisMon mon; CompProt prot; CompGuard g; CompSnap snap; SdSense sd; uint8_t pwm, hold; IpmHot hot; } CompSup;   // 칩이 켜질 때 0
uint8_t comp_sup_1ms(CompSup* s, const AxisCfg* ax, const CompIn* in);      // 1 = PWM 을 내도 됨
uint8_t comp_sup_flag(const CompSup* s, float cmd_hz);                      // rx_status_make_sd 의 comp_stop
uint8_t comp_sup_stop_frame(CompSup* s, uint8_t f[LINK_LEN]);               // 1 = 멈춤 기록 묶음을 만들었음 (상태 묶음과 번갈아 보냄)
#endif
