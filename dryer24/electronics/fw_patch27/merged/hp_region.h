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
  const char* timed;          // 설계 12-26: 시간 건조 코스 이름 (전장 PC_TIMED 로 분을 고름). 캐나다 프랑스어는 REGION_TIMED_FR_CA
  float eco_hz_max;           // 인증·QA 12-27: 기본 (에코) 코스의 압축기 회전수 상한 Hz, 0 = 없음. 값은 이 표에만. 사용자·앱·부하·방 온도·횟수로 바뀌지 않음. 보호 감속은 그 아래로 그대로 됨
} RegionSpec;
#ifndef ECO_HZ_MAX_EU
#define ECO_HZ_MAX_EU 0.0f    // 성능 재계산 뒤 49.0f 로 (인증 조건). 판 뒤에 바꿀 때는 표시한 등급·시간·전력량이 나빠지지 않는지 먼저 확인
#endif
extern const RegionSpec region_spec[RG_N];
#define REGION_TIMED_FR_CA "Séchage minuté"   /* 캐나다 (퀘벡 프랑스어 표시). 문구는 서비스·인증 확인 */
int hp_region_name_ok(uint8_t region, const char* name, uint8_t is_eco);   // EU·UK: 금지 단어 없음, "eco" 는 에코 코스에만 (덧붙임은 cotton 만)

typedef struct {
  uint32_t t_last_input;      // 마지막 버튼·노브·문 조작
  uint8_t wifi_on, remote_armed, powered, was_running;
  uint32_t t_delay_end;       // 예약 끝 시각 (0 = 없음)
  uint32_t t_armed;           // 원격 허용 시각 (24시간 뒤 해제)
  uint8_t delay_on;           // 인증 12-26: 예약 여부는 따로 표시 (끝 시각 0 으로 판단하지 않음, 49.7일 시계 넘침)
  uint8_t fault_hold;         // 인증 12-26: 고장 정지 중 자동 끔 막음 (화재는 늘, 그 밖은 드럼 출구 55 °C 아래까지)
  uint8_t sched_armed;        // 인증 12-27: 앱 예약 허용 (원격 시작 허용과 따로). 기계 앞에서 켜고 문 닫힘, 24시간 또는 한 번 쓰면 해제
  uint32_t t_sched_armed;
  uint8_t was_started;        // rl78_app 이 씀: 직전 주기에 운전 중이었음
} HpPower;
void hp_power_init(HpPower* p, uint8_t region);
void hp_power_input(HpPower* p, uint32_t t);                              // 조작이 있을 때
void hp_power_arm_remote(HpPower* p, uint32_t t, uint8_t door_closed);    // 기계 앞에서 "원격 시작 허용" 버튼 (문 닫힘 상태만)
// 앱의 시작 요청: 허용됐고 (24시간 안) 그 뒤 문이 안 열렸고 문이 걸쇠에 걸려 있을 때만 1.
// blocked = 제어가 고장 상태 (ST_FAULT) 이거나 화재 잠금 (hp_log.fire_lock): -1 을 돌려주고 허용도 해제 (앱에 바로 알림)
int  hp_power_remote_start(HpPower* p, uint32_t t, uint8_t door_latched, uint8_t blocked);
int  hp_power_set_delay(HpPower* p, uint8_t region, uint32_t t, uint32_t delay_ms);   // 1분 미만 (인증 12-27: 0분은 원격 시작 검사를 건너뜀) 이나 상한 넘으면 0
void hp_power_arm_sched(HpPower* p, uint32_t t, uint8_t door_closed);     // 인증 12-27: 기계 앞 "앱 예약 허용" (원격 시작 허용과 따로)
void hp_power_started(HpPower* p);                                        // 인증 12-27: 시작 신호가 나갈 때 (예약 끝·원격·본체 버튼) 예약과 두 허용을 모두 지움
void hp_power_door(HpPower* p, uint8_t door_closed);                      // 문이 열리면 원격 허용·예약 해제
// 운전·예약 중이 아니면 auto_off 뒤 끔. 운전 끝·예약 끝 시각부터 다시 셈 (UK SI 2026/318 Sch.2 6(e): 켠 뒤 또는 프로그램 끝난 뒤 15분).
// 반환 1 = 예약이 지금 끝남 (호출 쪽이 건조 시작)
int hp_power_step(HpPower* p, uint8_t region, uint32_t t, uint8_t running);
// 인증 12-26: 매 주기 hp_power_step 앞에서 부름. fault = ST_FAULT 이거나 잠금 (fire_lock·hps_lock·safe_log.lock), fire = E50, t_drum_out = 드럼 출구 °C (NaN = 고장).
// 고장·잠금이면 예약과 원격 허용을 모두 지우고, 화재거나 아직 뜨거우면 자동 끔을 하지 않음
void hp_power_fault(HpPower* p, uint8_t fault, uint8_t fire, float t_drum_out);
#ifdef __cplusplus
}
#endif
