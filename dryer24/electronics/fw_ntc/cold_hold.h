// 추위 뒤 시작 보류 (전장 2026-12-26, QA 조건: 실내·증발기 입구 관 모두 5 °C 이상 2 h). RL78 용, 실시간 시계 없음
// 대기 중에도 1 s ~ 60 s 마다 부름. 꽂혀 있는 동안만 셈. 전원이 끊기면 센 시간은 0 부터 다시 (안전 쪽)
#pragma once
#include <stdint.h>
typedef struct { uint8_t cold_flag; uint32_t warm_s; } ColdHold;   // cold_flag 만 EEPROM 에 저장, warm_s 는 RAM
// 돌려주는 값: 1 = 시작 거절 (H61). now_ms 는 32 비트 카운터 (넘쳐도 됨). 센서 단선(NAN)은 센 시간을 늘리지 않음: 추위 표시가 없으면 거절하지 않고 E17/E13 이 맡음
uint8_t cold_hold(ColdHold* c, float t_room, float t_evap, uint32_t now_ms, uint8_t* save);   // *save = 1 이면 EEPROM 에 cold_flag 기록
void cold_hold_init(ColdHold* c, uint8_t saved_flag, uint32_t now_ms);
