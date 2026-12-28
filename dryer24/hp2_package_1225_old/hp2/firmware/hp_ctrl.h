// hp2 (12-23 인버터 1종): 압축기 회전수 35~90 Hz, 57~64 Hz 금지 대역, 응축 64 C 이하 유지 (감속 먼저, 다음 보조 팬).
// hp2 (12-23): 확인 회전 5분, SW 고압 24 bar(응축 67 °C) 자동 재기동, 드럼 출구 90 °C 화재 정지 잠금, 압축기-드럼 기동 3 s 분리
// 히트펌프 건조기 제어 로직 (하드웨어와 분리된 순수 C). 펌웨어(.ino)와 HIL 시험이 같은 코드를 쓴다.
// 하드와이어 보호 (이 코드와 무관하게 동작): 고압 스위치 26 bar 개방 -> 압축기 전원 차단,
// 압축기 내부 OLP(과부하 보호기), 도어 스위치 -> 모터·압축기 전원 차단, 전원 퓨즈.
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

enum { PRG_COTTON = 0, PRG_IRON = 1, PRG_DELICATE = 2 };
enum { ST_IDLE = 0, ST_RUN, ST_COOL, ST_PAUSE_TANK, ST_PAUSE_DOOR, ST_DONE, ST_FAULT, ST_CONFIRM };
enum { ERR_NONE = 0, ERR_SENSOR = 1, ERR_HP = 2, ERR_TIMEOUT = 3, ERR_FIRE = 4, ERR_IPM = 5 };
// 12-25 서비스: 세부 코드 (화면 번호 = 서비스 hp_diag.h 의 C 코드와 같게). ERR_SENSOR: 10 + 센서 번호, ERR_HP: 아래
enum { ERRD_NONE = 0, ERRD_NTC_DRUM_IN = 10, ERRD_NTC_DRUM_OUT = 12, ERRD_NTC_COND = 15, ERRD_NTC_DIS = 16,
       ERRD_DIS_OVERHEAT = 34,   // 토출 과열 반복 (냉매 부족·모세관 막힘·필터 막힘 의심, 서비스 C31/C32 로 가려냄)
       ERRD_HPS_REPEAT = 33,     // 고압 스위치 열림 반복 (응축 쪽 공기 막힘·보조 팬)
       ERRD_HPS_STUCK = 35 };    // 압축기 정지 중에도 10 분 넘게 열림 (스위치·배선 고장)

typedef struct {
  uint32_t t_ms;
  float t_drum_in, t_cond, t_dis;   // C, NaN = 센서 고장
  float t_hs;                       // IPM 내장 NTC (케이스) C
  float v_in;                       // 입력 전압 실효값 V (PFC 측정)
  float t_amb;                      // 실내 (보조 팬 흡입 NTC) C
  float t_drum_out;                 // 드럼 출구 (린트 필터 앞) C, 화재 감시
  float moist_pct;                  // 전극 추정 수분율 (표준 상태 무게 기준 %)
  uint8_t door_closed, tank_full, hp_switch_ok, start_pressed;
  float fan_rpm;                    // 12-25 성능·QA: 송풍기 실제 회전수 (RX26T 가 300 m³/h 정풍량 제어, 0 = 모름)
  uint8_t filter_in;                // 12-25 QA (나): 린트 필터 리드 스위치 1 = 꽂힘, 0 = 빠짐, 255 = 센서 없음.
                                    //   B접점 (자석 있으면 열림): 선 끊김·접점 열림 고장은 "꽂힘 (뺀 적 없음)" 으로 읽혀 경고·제한 쪽으로 고장
} HpIn;

typedef struct {
  uint8_t comp, aux_fan, pump, drum_dir;   // aux_fan: 0 끔, 1 보통, 2 고속   // drum_dir: 0 정지, 1 정회전, 2 역회전
  float comp_hz;
  uint8_t ipm_fan;                         // 방열판 팬 켬/끔
  uint8_t ipm_fan_pct;                     // 칩 12-24: 속도 (RX26T 에 전달). 198 V 이상·케이스 75 C 미만이면 감속 (1.5 CFM 아래로는 안 내림), 아니면 전속                           // 인버터 지령 (0 = 정지)
  uint8_t fan_pct, buzzer, state, error, warn_filter;
  uint8_t err_detail;                      // 12-25 서비스: 세부 코드 (ERRD_*)
  uint8_t warn_lint, blow_only;            // 12-25 QA: warn_lint 1 = "린트 필터 청소" (운전 끝마다 + 안 뺀 채 2회), 2 = "필터를 넣어 주세요" (없이 기동 안 함)
                                           //   blow_only: 4회 안 뺌 -> 송풍만, 화면 "필터를 비우면 건조가 다시 됩니다". reed_fault 면 매 기동 warn_lint 1
  uint8_t warn_sponge;                     // 12-25 성능: 기동 3~5분 회전수가 기준 +15 % 넘는 운전이 3회 이어짐 (린트 필터를 비워도 안 내려감) -> "바닥 스펀지 청소"
} HpOut;

// 공장·서비스 설정값 (EEPROM). 시제품 스윕 실측으로 금지 대역을 다시 정함 (QA 12-23)
typedef struct {
  float hz_min, hz_warm, hz_run, tc_warm_end;      // 성능 12-23 에코: 응축이 tc_warm_end 를 처음 넘을 때까지 hz_warm, 그 뒤 hz_run 상한
  float skip_lo, skip_hi;                           // 금지 대역 (1배 57~64 + 2배 120~138 Hz 피하기 60~69 -> 57~69)
  float amb_hi;                                     // 실내가 이 위면 보조 팬 고속
} HpParam;
extern HpParam hp_param;
// QA 12-23: 반품 분석용 EEPROM 기록 (펌웨어 쪽에서 변하면 저장)
typedef struct { uint32_t soft_hp_trips, hp_switch_trips, ipm_derate, ipm_trips, fire_trips; uint8_t fire_lock; float fan_rpm_ref, fan_rpm_last, ref_drift_pct, fan_rpm_first, first_sum; uint16_t runs_since_clean, first_n; uint8_t hi_start_runs, runs_since_filter_out, reed_seen_out, reed_fault; } HpLog;   // 12-25 QA: 팬 기준은 아래로만, 청소 감지 때만 위로   // 12-25 서비스: fire_lock 은 EEPROM 에 남아 전원을 다시 넣어도 풀리지 않음
void hp_service_clear_fire(void);   // 서비스 모드 (점검 후) 에서만 부름
extern HpLog hp_log;

typedef struct {
  uint8_t program, state, error, comp, aux, warn_filter;
  float hz;
  uint32_t t_start, t_comp_change, t_dry_ok, t_cool, t_pause_comp, t_drum_phase;
  uint8_t drum_dir, dis_trips;
  float t_in_limit;
  uint32_t t_confirm, t_resume; uint8_t confirm_n, soft_hp, warm_done, ipm_fan;
  uint8_t err_detail;
  uint32_t t_rpm_hi; uint8_t rpm_cap, rpm_booked, warn_sponge, warn_lint, blow_only; float rpm_run_min; uint32_t t_rpm_max;   // 12-25: 필터 막힘 (팬 +15 % 60 s -> 청소 표시, 3,400 rpm 넘으면 압축기 45 Hz 상한)
} HpCtrl;

void hp_init(HpCtrl* c, uint8_t program);
void hp_step(HpCtrl* c, const HpIn* in, HpOut* out);

#ifdef __cplusplus
}
#endif
