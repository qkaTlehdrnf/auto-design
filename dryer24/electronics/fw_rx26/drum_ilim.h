// RX26T: 드럼 모터 전류 제한 (전장 2027-01-01). 1 ms 마다 불러 속도 제어의 전류 상한으로 씀
// 까닭: 120 W 급 모터는 전류만 2.2 A 로 막으면 정속 가까이에서 430 W 까지 먹는다. 98 V 에서 압축기가 가장 빠를 때 드럼이 기동하면 PFC 꼭지가 19.0 A 로 한도 17.3 A 를 넘는다.
// 드럼 입력을 264 W (구동 손실 빼고) 로 막으면 나쁜 모터 (토크 상수 +10 %, 뜨거운 권선) 도 321 W 아래라 17.3 A 안. 입력이 98 V 아래면 1 V 에 12 W 씩 더 줄인다 (90 V: 170 W).
// 드럼만 다룸: 압축기 지령, 온도, 방 온도, 함수율은 입력으로 받지 않는다 (받게 고치려면 법률에 먼저 물을 것)
#ifndef DRUM_ILIM_H
#define DRUM_ILIM_H
// 드럼 모터와 벨트의 값은 여기 한곳에만 (41판 초안 9: 풀리 Ø20, 토크 상수 1.47). 모터나 풀리를 바꾸면 이 묶음을 함께 고침. 하나라도 옛값이면 정상 제품이 E22·E24 로 섬 (인증 209-4)
#include <stdint.h>
#define DM_RATIO   27.9f     // 모터 / 드럼 회전 비 (드럼 벨트 자리 지름 / 풀리 유효 Ø20)
#define DM_KE      0.0727f   // 상 역기전력 꼭지 V/rpm. 모터가 정말 도는지 보는 AxisCfg 도 이 값
#define DM_RPM_MAX 1350.0f   // 모터 지령 상한 (드럼 48.4 rpm)
#define DM_AXIS    {DM_KE, 0.5f, 200, 300}   // rx_status.h 의 AxisCfg
#define DI_MAX_A  1.7f       // 꼭지. 토크 1.59~1.94 N·m (토크 상수 ±10 %): 뭉친 10 kg 기동 1.47 (풀리 Ø20) 을 채우고, 벨트 줄 힘을 195 N 안에. 잠긴 채 권선 약 67 W (식을 때)
#ifndef DI_REV_A
#define DI_REV_A  DI_MAX_A   // 거꾸로 돌 때의 제한. 설계·성능이 정하면 여기만 고침. 정속 0.79 N·m 은 약한 모터에서 0.85 A 가 있어야 하므로 그 아래면 거꾸로를 없애는 것이 맞음 (hp_ctrl 의 DRUM_REV)
#endif
#define DI_P_W    264.0f
#define DI_V_LOW  98.0f
#define DI_W_PER_V 12.0f
#define DI_P_MIN_W 170.0f
#define DI_R_OHM  15.4f      // 상 저항 (가정, 모터가 정해지면 고침)
#define DI_KE     DM_KE      // 상 역기전력 꼭지 V/rpm (토크 상수 1.47 N·m/A 실효)
float drum_ilim(float rpm_cmd_dir, float rpm, float v_in);   // rpm_cmd_dir: 지령의 부호만 봄 (음수 = 거꾸로)
//   // 꼭지 A. rpm 은 부호 상관없음. 값을 모르면 (NaN) 낮은 쪽
float drum_motor_cmd(float drum_rpm_dir);   // 드럼 rpm (음수 = 거꾸로) -> 모터 rpm. 상한 안, 모르면 0
// 기동과 방향 바꿈: 전류를 주기 시작한 뒤 0.3초는 약 0.3 N·m 로 벨트와 모터 판을 천천히 당기고, 0.5초까지 상한으로 올림. 정회전·역회전·재시도 모두 늘 같은 시간표 (법률 60절. 이 시간표로 빨래 무게를 재지 말 것; 짐, 전류, 미끄럼, 지난 기동으로 바꾸지 말 것: 법률 52절)
#define DI_SOFT_A   0.29f
#define DI_SOFT_MS  300u
#define DI_FULL_MS  500u
float drum_ilim_soft(float lim, uint32_t ms_on);   // lim: drum_ilim 의 값, ms_on: 멈춘 데서 전류를 주기 시작한 뒤의 시간
#endif
