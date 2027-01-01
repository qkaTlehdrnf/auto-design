// 서비스 자가 점검 (제안, 서비스 부서 2026-12-25). 하드웨어와 분리된 순수 C. hp_ctrl.c 는 바꾸지 않는다.
// 서비스 모드에서만 실행: 빈 드럼, 문 닫음, 약 8분. 단계 값(전류·전력·회전수·온도)을 모아 넘기면 부품 단위 코드를 돌려준다.
// 문턱값 중 전류·전력은 부품 공급사 사양이 없어 어림값이다 (DIAG_TH, 시제품에서 다시 정함).
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { NTC_AIR_IN, NTC_AIR_OUT, NTC_FIRE, NTC_EVAP_IN, NTC_SUCTION, NTC_COND_OUT, NTC_DISCHARGE, NTC_AMB, NTC_IPM, NTC_N };
#include "../codes/codes.h"   // 코드 번호·화면 문자·조치의 단일 표 (codes.csv). 여기서 번호를 정하지 않음
typedef struct {
  float t0[NTC_N];         // 시작 전 (4시간 넘게 꺼져 있었을 때만 비교). NaN = 단선·단락
  uint8_t cold;            // 4시간 넘게 꺼져 있었음
  float v_in; uint8_t ipm_fault;
  uint8_t door_closed, tank_full, float_moved, hp_switch_ok;
  uint8_t hp_tripped;      // EEPROM 기록: 압축기가 도는 중에 고압 스위치가 열린 적 있음 (복귀 확인 전까지 유지)
  float pump_mA;           // 24 V 펌프 10 s 평균
  float drum_rpm_pct, drum_W, drum_accel_pct; uint8_t drum_hall_ok;   // 1 = 드럼 한 바퀴에 펄스 2개 (자석 2개, 180도). 하나라도 빠지면 0   // 지령 대비 회전수 %, 전력, 정역 기동 가속 전류 (공장에서 잰 빈 드럼 = 100 %)
  float blow_rpm_pct, blow_W;      // 지령 회전수 고정에서 전력 (전곡형 팬: 바람이 줄면 전력이 준다)
  float ipm_fan_pct, aux_fan_mA;
  float comp_rpm_pct, comp_W;
  float t[NTC_N];          // 압축기 45 Hz 고정 6분 뒤
  float charge_g;          // 이 제품의 냉매량 (지역 설정). 0 이나 범위 밖이면 누설 판정을 하지 않고 leak_skipped = 1. 바람이 적거나 온도 차가 커서 냉매 판정을 안 하면 2
  float moist_ohm_open, moist_ohm_short;   // 전극 열림, 젖은 천으로 이음
} DiagIn;
typedef struct { uint8_t code[8]; uint8_t n; float sh, x_liq, dt_air, s_leak; uint8_t leak_skipped; } DiagOut;
void hp_diag(const DiagIn* in, DiagOut* o);
#ifdef __cplusplus
}
#endif
