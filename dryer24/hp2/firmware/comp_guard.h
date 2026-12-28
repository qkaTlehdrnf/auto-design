// RX26T: 압축기가 지령 없이 멈추면 (순간 끊김, 버스 저전압, 과전류, 탈조, 칩 재시작) 스스로 다시 돌리지 않고 RL78 에 알린다 (전장·QA 2026-12-26). 1 ms 마다
// RL78 은 RXF_COMP_STOP 을 보면 압축기 지령을 0 으로 내리고 그때부터 3 분을 센다 (hp_comp_lost). 고저압이 남은 채 다시 돌리면 탈조·과전류
#ifndef COMP_GUARD_H
#define COMP_GUARD_H
#include <stdint.h>
#define CG_START_MS 8000u     // 기동 (정렬·가속) 이 이 안에 확인되지 않으면 멈춘 것으로 봄. 시제품에서 맞출 것
#define CG_CMD_OK_MS 200u     // 지령 0 이 이만큼 이어져야 풀림 (묶음 하나 깨진 것으로 안 풀림)
enum { CG_LOST = 0, CG_OFF, CG_START, CG_RUN };   // 0 으로 지운 상태 = LOST: 칩이 다시 켜졌을 때 지령이 이미 있으면 돌리지 않음
#define CG_IN_LOW_V 85.0f     // 입력 반주기 실효값이 이 아래면 전원 끊김 (정격 범위 아래 끝 90 V 밑)
#define CG_PWR_MS 500u        // 멈추기 앞 이 안에 전원 끊김을 봤으면 전원 때문
enum { CG_F_FAULT = 1, CG_F_IN_LOW = 2, CG_F_OC = 4 };   // OC: 과전류 차단 (기사가 압축기를 다시 돌려도 되는지 가름, QA 12-26). FAULT: 15 V 상실·버스 저전압.
//   // fault 비트. IN_LOW 는 입력으로만 정함: 입력이 멀쩡한데 버스만 낮으면 PFC·기판 고장이므로 FAULT
enum { CS_NONE = 0, CS_OC, CS_POWER, CS_STALL, CS_START, CS_RESTART, CS_SUPPLY, CS_OC_BIT = 0x80, CS_LOW_BIT = 0x40, CS_WHY_MASK = 0x3F };   // 멈춘 까닭: 과전류, 전원 끊김, 회전 잃음, 기동 실패, 칩 재시작, 15 V·버스 상실. OC_BIT 는 다른 까닭이라도 그 순간 과전류가 있었으면 기록에 더함. LOW_BIT: 전류 보호 (7~10) 가 멈췄는데 입력도 잠깐 낮았음 (기록용, QA 12-27)
typedef struct { uint8_t st, cause, oc; uint16_t t, off, low; } CompGuard;   // low: 전원 끊김을 본 뒤 남은 ms
// cmd_hz: RL78 지령 (통신이 끊기면 0), turning: axis_mon 이 확인한 압축기 회전, fault: CG_F_FAULT (전류 차단·15 V 상실·버스 저전압) | CG_F_IN_LOW (입력 끊김, 이것만으로는 안 멈춤). 반환 1 = PWM 을 내도 됨
uint8_t comp_guard_1ms(CompGuard* g, float cmd_hz, uint8_t turning, uint8_t fault);
uint8_t comp_guard_flag(const CompGuard* g, float cmd_hz);   // 0 없음, 1 까닭 모르게 멈춤 (칩 재시작 포함), 2 전원 끊김으로 멈춤. rx_status_make 의 comp_stop 으로
// 멈춘 순간의 값 (서비스·QA 12-26). comp_guard_1ms 바로 뒤에 부름. 추정기는 탈조하면 값이 흐트러지므로 회전수는 0.1~0.2 s 앞 값, 전류는 앞 0.2 s 의 가장 큰 값, 버스 전압은 가장 낮은 값
typedef struct { uint8_t why, id, left, seen, had; uint16_t n; float hz[2], amp[2], vbus[2]; float r_hz, r_amp, r_vbus; } CompSnap;   // left: 이 기록을 앞으로 보낼 횟수 (100 ms 마다 하나, 상태 묶음과 번갈아)
void comp_snap_1ms(CompSnap* s, const CompGuard* g, float hz, float i_peak, float v_bus);
#endif
