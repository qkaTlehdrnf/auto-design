// RX26T: 드럼 모터 지령을 한 줄로 잇는 자리 (41판 초안 10, 전장 2027-01-01, 인증 227-4). 구동 코드가 1 ms 마다 부름
// 순서: drum_drive_1ms -> 속도 제어 (speed_ref) 가 낸 q축 전류를 drum_drive_pi 로 더하고 자름 -> 전류 제어. **drum_drive_pi 나 drum_drive_iq 를 거치지 않은 전류 지령을 쓰지 말 것** (1.7 A 와 축 시험 힘 900 N 의 근거)
// 다루는 것은 드럼뿐. 짐, 온도, 함수율, 미끄럼, 지난 기동은 입력이 아님 (법률 52절)
#ifndef DRUM_DRIVE_H
#define DRUM_DRIVE_H
#include "rx_status.h"
#include "drum_ilim.h"
#define DD_RAMP_RPM_S  450.0f   // 속도 지령 오름: 정속까지 약 3.1초 (돈다는 확인은 약 1.9초, 본체 칩 한도 3초). **360~450 안에서만** (인증 229-5: 230 아래면 정상 모터가 3초 재시도에 걸림) (법률 61절: LG US10793996B2·EP3492648B1·KR102603457B1, 2038 까지. 500~1,500 rpm/s 오름 + 모터 전류로 빨래 양 재기. time_left.c 의 TL_LOAD 가 켜져 있음)
#if defined(__GNUC__)
_Static_assert(DD_RAMP_RPM_S >= 360.0f && DD_RAMP_RPM_S <= 450.0f, "DD_RAMP_RPM_S 360..450 (legal 61, compliance 229-5)");
#endif
#define DD_LAG_RPM     60.0f    // 지령이 축보다 이만큼까지만 앞섬. 그래야 실제 축의 오름도 450 안팎
#define DD_STOP_RPM    60.0f    // 전류는 축이 이 아래로 느려진 뒤에만 새로 줌. 반대 방향도 같음 (힘을 끊고 저절로 느려짐)
#define DD_STALL_MS    4000u    // 축이 안 도는데 이만큼 전류를 흘렸으면 끊음 (본체 칩의 3초 시도가 늘 먼저. 통신·본체 칩이 잘못된 때의 마지막 한도)
#define DD_REST_MS     2500u    // 지령이 이만큼 0 이어야 흘린 시간을 지움 (본체 칩의 쉼은 3초)
typedef struct { AxisMon mon; uint32_t on, flow, rest; float ref, i_max; int8_t dir; uint8_t pwm, cut; } DrumDrive;   // 칩이 켜질 때 0
uint8_t drum_drive_1ms(DrumDrive* d, float drum_rpm_dir, float rpm_est, float emf_v, float v_in, uint8_t ok);   // 1 = PWM 을 내도 됨. drum_rpm_dir: 본체 칩의 지령 (음수 = 거꾸로). ok: 15 V·버스·과전류 이상 없음
float drum_drive_iq(const DrumDrive* d, float iq);   // 꼭지 A. 멈춤이거나 모르는 값이면 0
// 속도 제어의 비례 몫 p 와 적분 *integ (둘 다 꼭지 A) 를 더해 상한으로 자름. 적분을 상한 안에 묶고, 전류를 안 줄 때는 0 으로 지움
// (초안 14, 법률 64-1: 안 묶으면 마찰이 풀리는 순간 모형에서 지령보다 278 rpm 튐, 묶으면 12). 속도 제어는 drum_drive_iq 대신 이것을 부를 것
float drum_drive_pi(const DrumDrive* d, float p, float* integ);
// 지령이 축을 기다린 시간이나 횟수를 재거나 저장하지 말 것. 그것으로 빨래 양이나 미끄럼을 어림하지 말 것 (법률 64-1: 밀레 EP3960922B1, 월풀 US8914930)
#endif
