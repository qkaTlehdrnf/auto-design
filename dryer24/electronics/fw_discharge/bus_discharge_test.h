// 능동 방전 회로 자체 시험 (전장 2026-12-26, 서비스 요청: 기록만, 오류 번호 없음). RX26T 용
// 운전이 끝나 PFC 와 모터를 끈 직후: 0.1 s 그대로 두고 내려간 전압, 이어서 방전을 켠 채 0.1 s 내려간 전압을 견줌
#pragma once
#include <stdint.h>
typedef struct { uint16_t fail_n, fail_run_n; float last_dv, dv_off, dv_on; } BusDisLog;   // EEPROM. dv_off/dv_on = 방전을 끈/켠 0.1 s 동안 내려간 전압, last_dv = 둘의 차 (정상 약 3.2 V). 시험 콘솔이 셋 다 읽음
enum { BD_SKIP = 0, BD_OK = 1, BD_FAIL = 2 };
// v0: 시작, v1: 0.1 s 뒤, v2: 방전을 켠 0.1 s 뒤, vac_pk: 입력 전압 꼭대기 (V)
uint8_t bus_discharge_eval(BusDisLog* g, float v0, float v1, float v2, float vac_pk);
uint8_t bus_discharge_show(const BusDisLog* g);   // 1 = 서비스 모드에 "방전 회로 확인, 기판 교체" (연속 3번)
