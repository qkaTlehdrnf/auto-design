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
enum { ERRD_NONE = 0, ERRD_SOFT_HP_END = 4,   /* 서비스·QA 12-26: SW 고압 5 회로 끝남 -> H04 (error 3 과 함께) */ ERRD_SAFE_CIRCUIT = 44, ERRD_FIRE_TEST = 45, ERRD_SAFE_LOST = 46,   /* 전장 12-26: 안전 차단 회로 자체 점검 (hp_safety.c) */ ERRD_DOOR_MISMATCH = 29, ERRD_DOOR_NO_OPEN = 60,   /* 12-26 서비스 단일 코드표 (service/codes/codes.csv, gen_codes.py --check) */ ERRD_NTC_DRUM_IN = 10, ERRD_NTC_DRUM_OUT = 12, ERRD_NTC_COND = 15, ERRD_NTC_DIS = 16, ERRD_NTC_AMB = 17,   // 17: 실내 NTC 고장 (멈추지 않고 가장 낮은 회전수로 계속)
      
       ERRD_DIS_OVERHEAT = 34,   // 토출 과열 반복 (냉매 부족·모세관 막힘·필터 막힘 의심, 서비스 C31/C32 로 가려냄)
       ERRD_HPS_WIRING = 36,     // 압축기가 돈 기록 없이 처음부터 (또는 정지 중) 고압 스위치 열림: 스위치·배선
       ERRD_HPS_STUCK = 35,
       ERRD_BELT = 22, ERRD_DRUM_JAM = 23, ERRD_DRUM_MOTOR = 24, ERRD_BLOWER = 25 };   // 전장 12-26: 드럼이나 바람이 멈추면 가열을 끔    // 운전 중 26 bar 고압 스위치 작동 (수동 복귀, 인증 12-26 확정). 첫 열림 0.5 s 에 잠금, EEPROM 유지, 스위치 복귀 + 서비스 모드 해제 둘 다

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
  uint8_t door2;                    // 12-26 QA·인증: 문 감지 둘째 채널 (걸쇠 마이크로스위치 또는 둘째 홀 센서) 1 닫힘 0 열림 255 없음. 두 채널은 하드웨어 차단에 직렬, MCU 는 교차 확인
  uint8_t filter_in;                // 12-25 QA (나): 린트 필터 리드 스위치 1 = 꽂힘, 0 = 빠짐, 255 = 센서 없음.
                                    //   B접점 (자석 있으면 열림): 선 끊김·접점 열림 고장은 "꽂힘 (뺀 적 없음)" 으로 읽혀 경고·제한 쪽으로 고장
  uint8_t mot_fault;                // 전장 12-26: RX26T 가 확정해 보낸 모터 고장. 0 없음, 22 벨트, 23 드럼 걸림, 24 드럼 모터, 25 송풍기 (codes.csv 번호). 켤 때 0 으로 둘 것
  uint8_t high_alt;                 // 전장 12-26: 1 = 기압 센서 (또는 저장값) 가 1,000 m 이상. 모르면 0
} HpIn;

typedef struct {
  uint8_t comp, aux_fan, pump, drum_dir;   // aux_fan: 0 끔, 1 보통, 2 고속   // drum_dir: 0 정지, 1 정회전, 2 역회전
  float comp_hz;
  uint8_t ipm_fan;                         // 방열판 팬 켬/끔
  uint8_t ipm_fan_pct;                     // 칩 12-24: 속도 (RX26T 에 전달). 198 V 이상·케이스 75 C 미만이면 감속 (1.5 CFM 아래로는 안 내림), 아니면 전속                           // 인버터 지령 (0 = 정지)
  uint8_t fan_pct, buzzer, state, error, warn_filter;
  uint8_t err_detail;                      // 12-25 서비스: 세부 코드 (ERRD_*)
  uint8_t warn_lint, blow_only;            // 12-26: warn_lint 1 = 필터 스위치 고장 (매 기동), 2 = "필터를 넣어 주세요" (없이 기동 안 함). 운전 끝 (DONE) 에는 매번 1 (필터 비우기 그림). blow_only = H09
                                           //   blow_only: 4회 안 뺌 -> 송풍만, 화면 "필터를 비우면 건조가 다시 됩니다". reed_fault 면 매 기동 warn_lint 1
  uint8_t warn_sponge;                     // 12-25 성능: 기동 3~5분 회전수가 기준 +15 % 넘는 운전이 3회 이어짐 (린트 필터를 비워도 안 내려감) -> "바닥 스펀지 청소"
  uint8_t warn_hot;                        // 12-26 서비스: 0 없음, 5 = 시작 때부터 실내 35 °C 초과 (H05), 6 = 운전 중 35 °C 넘음 (H06). 안내일 뿐 고장 아님
  uint8_t alarm_fire;                      // 12-26 QA: 1 = 화재 정지 (E50) 전용 부저 계속, 소리 끄기 설정과 무관
  uint8_t warn_damp;                       // 12-26 성능: 최대 시간에 닿았는데 전극이 아직 젖음. 기록·앱 전용 (서비스: 화면 문구는 code_show 결과 H07 만 씀)
} HpOut;

// 공장·서비스 설정값 (EEPROM). 시제품 스윕 실측으로 금지 대역을 다시 정함 (QA 12-23)
typedef struct {
  float hz_min, hz_warm, hz_run, tc_warm_end;      // 성능 12-23 에코: 응축이 tc_warm_end 를 처음 넘을 때까지 hz_warm, 그 뒤 hz_run 상한
  float skip_lo, skip_hi;                           // 금지 대역 (1배 57~64 + 2배 120~138 Hz 피하기 60~69 -> 57~69)
  float amb_hi;                                     // 실내가 이 위면 보조 팬 고속
  float hz_amb30, hz_amb35, hz_vlow;                // 12-26: 실내 30 C 초과 / 35 C 초과 / 입력 108 V 미만 회전수 상한 (0 = 안 씀)
  float hz_pts[6];                                  // 12-26 QA: 머무를 수 있는 회전수 (오름차순, 남는 칸 0, [0] = 0 이면 안 씀). 1배와 2배가 뒤 구조 모드에서 5 % 이상 떨어진 점만
} HpParam;
extern HpParam hp_param;
// 후보값: QA 전체 조립 모달과 시제품 가속도계 스윕 뒤 확정. 쓰려면 hp_param = HP_PARAM_7CC_PTS
extern const HpParam HP_PARAM_7CC_PTS;    // 10 kg, 7 cc (12-26 채택)
extern const HpParam HP_PARAM_10CC;
// 성능·마케팅 12-26: 유럽·영국 eco 를 뺀 지역은 tc_warm_end 62 °C (45 Hz 로 내리는 문턱, 시간 −3~5 %). hp_region 이 지역에 따라 hp_param.tc_warm_end 에 넣음
#define TC_WARM_END_NON_EU 62.0f       // 10 cc (채택 안 함, 기록용)
// QA 12-23: 반품 분석용 EEPROM 기록 (펌웨어 쪽에서 변하면 저장)
typedef struct { uint32_t soft_hp_trips, hp_switch_trips, ipm_derate, ipm_trips, fire_trips; uint8_t fire_lock; float fan_rpm_ref, fan_rpm_last, ref_drift_pct, fan_rpm_first, first_sum; uint16_t runs_since_clean, first_n; uint8_t hi_start_runs, runs_since_filter_out, reed_seen_out, reed_fault;  uint8_t comp_hot; uint8_t door_mis_n; uint8_t hps_lock, hps_aux; float hps_tc, hps_hz, amb_start, amb_max; uint16_t hot5_n, hot6_n; uint16_t timeout_n; uint16_t soft_end_n;
  float fan_ref_cool, fan_ref_still, fan_cool_last;   // 12-26 공장 기준 (식힘 송풍, 드럼 멈춤 송풍) 과 지난 식힘 끝 1분 값. 위 fan_rpm_ref·runs_since_filter_out 등은 안 씀
  uint16_t coil_n; uint8_t cool_hi_n, h09_pend, warned, after_n, h04, coil_check; } HpLog;   // soft_end_n: SW 고압 5 회로 끝난 횟수 (timeout_n 과 따로)   // timeout_n: 성능 12-26 최대 시간에 닿았는데 젖음 (H07) 횟수   // hps_*: 고압 스위치 작동 직전 응축·회전수·보조 팬 (서비스 E35). amb_*·hot*_n: 더운 방 기록 (서비스 H05/H06)   // door_mis_n: 대기 중 문 채널 불일치 횟수 (정상 운전 끝나면 0, 3 이면 서비스 고장)   // comp_hot: 압축기 켤 때 1, 정지 3 분 뒤 0 으로 EEPROM 에 씀 (전원이 끊긴 뒤 재기동 대기용)   // 12-25 QA: 팬 기준은 아래로만, 청소 감지 때만 위로   // 12-25 서비스: fire_lock 은 EEPROM 에 남아 전원을 다시 넣어도 풀리지 않음
void hp_service_clear_fire(void);
void hp_factory_ref(float rpm_cool, float rpm_still);   // 12-26: 공장·서비스 기준 측정 (식힘 송풍 60 %, 드럼 멈춤 송풍 100 %). 판정 횟수를 모두 처음부터
int hp_service_clear_hps(uint8_t switch_closed);   // 서비스 모드: 스위치를 손으로 복귀한 뒤 (닫힘) 에만 잠금을 풂. 풀어도 압축기는 새 시작 누름 전에는 안 돎   // 서비스 모드 (점검 후) 에서만 부름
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
void hp_fault_ext(HpCtrl* c, uint8_t detail);   // hp_safety.c 가 부름: 안전 회로(44)·화재 센서(12) 고장이면 바로 멈추고 잠금
void hp_step(HpCtrl* c, const HpIn* in, HpOut* out);

#ifdef __cplusplus
}
#endif
