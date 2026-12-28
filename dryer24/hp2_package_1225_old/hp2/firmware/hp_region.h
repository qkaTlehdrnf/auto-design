// 12-25 인증·규제 부서 요청: 지역별 코스 이름·출고 기본 코스, 대기 전력 규칙, 원격 시작 조건. 하드웨어와 분리된 순수 C.
// 근거 (부서 의견, 원문 일부 미확인): 한국 효율 시험은 출고 기본 코스로 하고 이름이 "표준" 계열, EU 는 standard·normal·daily·regular 이름 금지,
// EU·영국 전원 끔 0.30 W (2027-05-09~), 네트워크 대기 2 W, 조작 없으면 15분 안에 끔/대기, 예약 대기 24시간 이하,
// 원격 시작은 사용자가 기계 앞에서 허용한 경우만 (IEC 60335-2-11:2024, 본문 미확인).
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { RG_KR = 0, RG_EU = 1, RG_UK = 2, RG_NA = 3, RG_N };
typedef struct {
  const char* name[3];        // PRG_COTTON, PRG_IRON, PRG_DELICATE 화면 이름
  uint8_t default_program;    // 출고 기본 코스 (효율 시험 코스, 에코 제어)
  uint8_t wifi_default_on;    // 출고 Wi-Fi (전 지역 0)
  uint32_t auto_off_ms;       // 조작 없을 때 전원 끔까지
  uint32_t delay_max_ms;      // 예약 시작 최대
} RegionSpec;
extern const RegionSpec region_spec[RG_N];
int hp_region_name_ok(uint8_t region, const char* name, uint8_t is_eco);   // EU·UK: 금지 단어 없음, "eco" 는 에코 코스에만 (덧붙임은 cotton 만)

typedef struct {
  uint32_t t_last_input;      // 마지막 버튼·노브·문 조작
  uint8_t wifi_on, remote_armed, powered, was_running;
  uint32_t t_delay_end;       // 예약 끝 시각 (0 = 없음)
  uint32_t t_armed;           // 원격 허용 시각 (24시간 뒤 해제)
} HpPower;
void hp_power_init(HpPower* p, uint8_t region);
void hp_power_input(HpPower* p, uint32_t t);                              // 조작이 있을 때
void hp_power_arm_remote(HpPower* p, uint32_t t, uint8_t door_closed);    // 기계 앞에서 "원격 시작 허용" 버튼 (문 닫힘 상태만)
// 앱의 시작 요청: 허용됐고 (24시간 안) 그 뒤 문이 안 열렸고 문이 걸쇠에 걸려 있을 때만 1.
// blocked = 제어가 고장 상태 (ST_FAULT) 이거나 화재 잠금 (hp_log.fire_lock): -1 을 돌려주고 허용도 해제 (앱에 바로 알림)
int  hp_power_remote_start(HpPower* p, uint32_t t, uint8_t door_latched, uint8_t blocked);
int  hp_power_set_delay(HpPower* p, uint8_t region, uint32_t t, uint32_t delay_ms);   // 상한 넘으면 0
void hp_power_door(HpPower* p, uint8_t door_closed);                      // 문이 열리면 원격 허용·예약 해제
// 운전·예약 중이 아니면 auto_off 뒤 끔. 운전 끝·예약 끝 시각부터 다시 셈 (UK SI 2026/318 Sch.2 6(e): 켠 뒤 또는 프로그램 끝난 뒤 15분).
// 반환 1 = 예약이 지금 끝남 (호출 쪽이 건조 시작)
int hp_power_step(HpPower* p, uint8_t region, uint32_t t, uint8_t running);
#ifdef __cplusplus
}
#endif
