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

enum { PRG_COTTON = 0, PRG_IRON = 1, PRG_DELICATE = 2, PRG_SHIRT = 3, PRG_TOWEL = 4, PRG_DUVET = 5, PRG_QUICK = 6, PRG_N };   // 12-27: 코스 7개 가운데 시간 건조는 hp_set_timed. PRG_IRON 은 화면에서 기본 코스의 건조 정도 1단계
// 코스 값 (여섯 시장 같음, 마케팅·QA 12-27). 보호 (응축, 토출, 화재, 문, 누설) 는 표에 없음: 모든 코스가 같음. 3~6 의 값은 성능 확인 전 잠정
typedef struct { float target, t_in, hz_max; uint16_t max_min, full_min, min_min; float more_k; uint16_t cls_min[2]; } HpCourse;   // min_min: 이보다 일찍 안 끝냄, more_k: 0 % 까지 걸린 시간의 이만큼 더 말림. 앞 다섯:   // 끝 함수율 %, 드럼 입구 상한 °C, 압축기 상한 Hz (0 = 보통), 최대 시간 (분, 10 kg 점 표), 가장 많은 양의 시간 (남은 시간 표시의 시작 값)
extern const HpCourse hp_course[PRG_N];
uint8_t hp_h57(void);   // 1 = H57 을 보일 때 (인증 100절)
void hp_aux_fan_test(uint8_t lv);   // 서비스 "보조 팬" 항목: 0 끔, 1 느린 단, 2 최대
void hp_ipm_fan_test(uint8_t on);   // 서비스 메뉴에서 방열팬을 전속으로 (팬 확인)
uint8_t hp_oil_run(void);        // 1 = 오일 회수 중 (서비스 화면·시험)
void hp_sump2(uint8_t wet);      // 넘침 쪽 물 감지 (QA 필수): 1 = 젖음, 0 = 마름, 255 = 센서 없음 (시제품 전). 매 주기 넣음
uint8_t hp_oil_stops(void);      // 이번 운전에서 오일 때문에 멈췄다 다시 켠 횟수
uint16_t hp_timed_min(void);      // 시간 건조로 맞춘 분, 0 = 자동
enum { ST_IDLE = 0, ST_RUN, ST_COOL, ST_PAUSE_TANK, ST_PAUSE_DOOR, ST_DONE, ST_FAULT, ST_CONFIRM, ST_PREHEAT, ST_CREASE };   /* ST_CREASE (12-27): 건조가 끝난 뒤 구김 방지. 열·압축기 없이 송풍 30초 뒤 드럼 10초씩. 고객에게는 "끝남" */   // 12-26: ST_PREHEAT = 시작 뒤 압축기가 차가워 기다림 (예열 또는 예열 없이 대기, 화면 "준비 중 {wait_min}분")
enum { ERRD_COLD_ROOM = 61 };   // 12-26 QA·법률: H61. E18·E21 은 서비스 표 codes.h 의 C_NTC_IPM·C_PUMP_JAM 을 그대로 씀 (서비스 gen_codes FW 목록에 아직 없음)
enum { ERR_NONE = 0, ERR_SENSOR = 1, ERR_HP = 2, ERR_TIMEOUT = 3, ERR_FIRE = 4, ERR_IPM = 5 };
// 12-25 서비스: 세부 코드 (화면 번호 = 서비스 hp_diag.h 의 C 코드와 같게). ERR_SENSOR: 10 + 센서 번호, ERR_HP: 아래
enum { ERRD_NONE = 0, ERRD_SOFT_HP_END = 4,   /* 서비스·QA 12-26: SW 고압 5 회로 끝남 -> H04 (error 3 과 함께) */ ERRD_SAFE_CIRCUIT = 44, ERRD_FIRE_TEST = 45, ERRD_SAFE_LOST = 46,   /* 전장 12-26: 안전 차단 회로 자체 점검 (hp_safety.c) */ ERRD_DOOR_MISMATCH = 29, ERRD_DOOR_NO_OPEN = 60,   /* 12-26 서비스 단일 코드표 (service/codes/codes.csv, gen_codes.py --check) */ ERRD_NTC_DRUM_IN = 10, ERRD_NTC_DRUM_OUT = 12, ERRD_NTC_COND = 15, ERRD_NTC_DIS = 16, ERRD_NTC_AMB = 17,   // 17: 실내 NTC 고장 (멈추지 않고 가장 낮은 회전수로 계속)
      
       ERRD_DIS_OVERHEAT = 34,   // 토출 과열 반복 (냉매 부족·모세관 막힘·필터 막힘 의심, 서비스 C31/C32 로 가려냄)
       ERRD_HPS_WIRING = 36,     // 압축기가 돈 기록 없이 처음부터 (또는 정지 중) 고압 스위치 열림: 스위치·배선
       ERRD_HPS_STUCK = 35,
       ERRD_COMP_STOPS = 37,     // QA·서비스 12-26: 까닭 모르게 압축기가 멈춘 것이 한 운전에 5번 -> E37 (error 3 과 함께, 식힘 뒤 DONE). 3번 운전 연속이면 가열 잠금
       ERRD_MOIST = 19,          // QA·서비스 12-26: 수분 전극 선 끊김 (오염은 아님). 대기 중 error 0, 운전 중 끝나면 error 3 과 함께
       ERRD_COMP_TRIP = 39,      // 전장·QA 12-27: 하드웨어 느린 과전류 차단이 압축기 15 V 를 끊고 붙듦 -> 재시도 없이 식힘 뒤 끝냄 (error 3 과 함께). 본체 시작 누름으로만 풀림. 2번 연속이면 가열 잠금
       ERRD_SHELL_HOT = 49,      // QA 12-27: 압축기 몸통 온도 비교기 (115 ±3 C) 가 압축기 15 V 를 끊음 -> 식힘 뒤 끝냄 (error 3). 몸통 80 C 아래 + 본체 시작 누름만 풂. 2번 연속이면 가열 잠금
       ERRD_NTC_SHELL = 51,      // 압축기 몸통 NTC 단선·단락 (error 1). 하드웨어도 끄는 쪽. 고치면 풀림
       ERRD_WIND_COOL = 65,      // 인증 12-27: 송풍기 권선 110 °C 이상이라 시작을 미룸. 고장 아님 (error 0). 식으면 사라지고, 안 식으면 E25 (hp_safety.c)
       ERRD_NTC_WAIT = 64,       // 서비스 12-27: 점검 뒤 아직 온도 센서 자리를 확인 못 함. 고객 화면 (송풍만, 식으면 저절로 풀림). 서비스 모드와 24시간 뒤에는 54
       ERRD_NTC_MIXUP = 54,      // QA·서비스 12-27: 드럼 입구·출구·송풍기 권선 온도 센서가 바꿔 꽂힘 (ntc_mix.c). error 0, 시작 거부. 아직 확인 못 했으면 송풍만
       ERRD_LOCK_BLANK = 53,     // 서비스·QA 12-27: 가열 잠금 기록이 비었거나 깨짐 (nv_lock.c). error 0. 송풍만 됨. 켜진 잠금 (E37·E52) 이 있으면 그 번호가 먼저
       ERRD_NOT_DRY = 57,  // H57 (error 3 과 함께, 화면만): 최대 시간까지 안 마른 운전이 두 번 이어짐. 막지 않음. rl78_app 이 끝 화면과 켤 때 5초에만 넣음
       ERRD_REFC = 31,           // 냉매 회로 불합격 (누설이나 막힘) E31 (error 1). 까닭은 HpLog.refc
       ERRD_COMP_SWITCH = 52,    // 인증·QA 12-27: 끊겨야 할 압축기 15 V 가 살아 있음 (P-FET 2 단락 등). 공통 15 V 까지 끊고 바로 잠금 (error 1)
       ERRD_POWER_UNSTABLE = 38, // 전원 끊김으로 멈춘 것이 한 운전에 10번을 넘음 -> H38 (error 3 과 함께). 고장 아님
       ERRD_BELT = 22, ERRD_DRUM_JAM = 23, ERRD_DRUM_MOTOR = 24, ERRD_BLOWER = 25 };   // 전장 12-26: 드럼이나 바람이 멈추면 가열을 끔    // 운전 중 26 bar 고압 스위치 작동 (수동 복귀, 인증 12-26 확정). 첫 열림 0.5 s 에 잠금, EEPROM 유지, 스위치 복귀 + 서비스 모드 해제 둘 다

// 12-26 QA·인증: 둘째 문 채널 (door2) 값의 뜻은 여기서만 정함. 1 닫힘, 0 열림, 254 홀 전원 꺼짐·안정 전, 255 채널 없음. 1 밖의 값은 모두 "닫힘 아님"
#define DOOR2_UNK  254u
#define DOOR2_NONE 255u
static inline uint8_t door2_closed(uint8_t door1, uint8_t door2) { return door2 == DOOR2_NONE ? (door1 ? 1u : 0u) : (door2 == 1u ? 1u : 0u); }   // 254 = 열림으로 읽음
static inline uint8_t door2_open(uint8_t door1, uint8_t door2) { return door2 == DOOR2_NONE ? (door1 ? 0u : 1u) : (door2 == 1u ? 0u : 1u); }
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
  uint8_t press_bad;                // 전장·QA 12-26: 1 = 기압 센서 고장으로 해수면 값을 씀 -> H01·H09 판정 쉼 (정풍량 회전수가 믿을 수 없음)
  uint8_t high_alt;                 // 전장·QA 12-26: 대기압 89.9 kPa 이하 (약 1,000 m 이상). 시작할 때 한 번만 읽어 최대 시간 x 1.1 (기압 센서 고장 + 저장값 없으면 0)
  uint8_t sump_hi;                  // 12-26 QA: 바닥 물받이 플로트 1 = 물 높음, 0 = 정상, 255 = 없음. 5 s 걸러 씀
  uint8_t preheat_ok;               // 12-26 전장: 1 = 권선 예열 가능 (plock_allow 와 공급사 승인 품번). 0 이면 예열 없는 길 (4 시간 기다림)
} HpIn;

typedef struct {
  uint8_t comp, aux_fan, pump, drum_dir;   // aux_fan: 0 끔, 1 보통, 2 고속   // drum_dir: 0 정지, 1 정회전, 2 역회전
  float comp_hz;
  uint8_t ipm_fan;                         // 방열판 팬 켬/끔
  uint8_t ipm_fan_pct;                     // 칩 12-24: 속도. RL78 이 직접 PWM 을 냄 (36판, 인증 65절): 팬은 안전 저압 24 V 이고 RX26T 는 고압 쪽 접지라 그쪽에 이으면 강화 절연이 없어짐. 198 V 이상·케이스 75 C 미만이면 감속 (1.5 CFM 아래로는 안 내림), 아니면 전속                           // 인버터 지령 (0 = 정지)
  uint8_t fan_pct, buzzer, state, error, warn_filter;
  uint8_t err_detail;                      // 12-25 서비스: 세부 코드 (ERRD_*)
  uint8_t warn_lint, blow_only;            // 12-26: warn_lint 1 = 필터 스위치 고장 (매 기동), 2 = "필터를 넣어 주세요" (없이 기동 안 함). 운전 끝 (DONE) 에는 매번 1 (필터 비우기 그림). blow_only = H09
                                           //   blow_only: 4회 안 뺌 -> 송풍만, 화면 "필터를 비우면 건조가 다시 됩니다". reed_fault 면 매 기동 warn_lint 1
  uint8_t warn_sponge;                     // 12-25 성능: 기동 3~5분 회전수가 기준 +15 % 넘는 운전이 3회 이어짐 (린트 필터를 비워도 안 내려감) -> "바닥 스펀지 청소"
  uint8_t warn_hot;                        // 12-26 서비스: 0 없음, 5 = 시작 때부터 실내 35 °C 초과 (H05), 6 = 운전 중 35 °C 넘음 (H06). 안내일 뿐 고장 아님
  uint8_t alarm_fire;                      // 12-26 QA: 1 = 화재 정지 (E50) 전용 부저 계속, 소리 끄기 설정과 무관
  uint8_t warn_damp;                       // 12-26 성능: 최대 시간에 닿았는데 전극이 아직 젖음. 기록·앱 전용 (서비스: 화면 문구는 code_show 결과 H07 만 씀)
  uint8_t preheat;                         // 12-26: 1 = RX26T 에 압축기 권선 직류 예열 지령 (전류는 품번 고정값, 스위칭은 운전과 같은 6 kHz, 법률 조건)
  uint16_t wait_min;                       // ST_PREHEAT 동안 남은 분 (상한 기준, 표시용). 0 = 모름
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
// QA 12-23: 반품 분석용 EEPROM 기록 (펌웨어 쪽에서 변하면 저장)
typedef struct { uint8_t why, hz, amp10; uint16_t vbus; } CompRec;   // 까닭 (comp_guard.h CS_*, 0 = 기록 못 받음), Hz, 상전류 꼭지 0.1 A, 버스 V (0 = 모름)
typedef struct { uint32_t soft_hp_trips, hp_switch_trips, ipm_derate, ipm_trips, fire_trips; uint8_t fire_lock; float fan_rpm_ref, fan_rpm_last, ref_drift_pct, fan_rpm_first, first_sum; uint16_t runs_since_clean, first_n; uint8_t hi_start_runs, runs_since_filter_out, reed_seen_out, reed_fault;  uint8_t comp_hot; uint8_t door_mis_n; uint8_t hps_lock, hps_aux; float hps_tc, hps_hz, amb_start, amb_max; uint16_t hot5_n, hot6_n; uint16_t timeout_n; uint16_t soft_end_n;
  float fan_ref_cool, fan_ref_still, fan_cool_last;   // 12-26 공장 기준 (식힘 송풍, 드럼 멈춤 송풍) 과 지난 식힘 끝 1분 값. 위 fan_rpm_ref·runs_since_filter_out 등은 안 씀
  uint16_t coil_n; uint8_t cool_hi_n, h09_pend, warned, after_n, h04, coil_check;
  uint8_t h09_max; uint16_t svc_dis3_n, svc_slow_n; uint16_t svc_ipm_nan; uint16_t comp_lost_n, comp_lost_pwr_n; uint8_t comp_end_run, comp_lock, comp_rec_i; CompRec comp_rec[5]; uint16_t comp_oc_n; uint8_t comp_trip, comp_trip_run; uint16_t comp_trip_n;
  uint8_t shell_hot, shell_hot_run; uint16_t shell_hot_n; uint8_t comp_sw, shell_why; float shell_max, trip_shell, trip_dis, trip_amb; uint8_t shell_ratio; uint16_t shell_low_n;
  uint8_t refc, aux_bad; uint16_t refc_n, nv_bad_n; uint8_t comp_sus; uint8_t ntc_ok; uint8_t tank_why; float amb_gap; uint16_t amb_gap_n, amb_gap_rest; uint16_t hot_end_n, last_min; uint8_t last_end, last_starts, cyc_end_n, hot_note; uint16_t last_aux_min; uint8_t refrig_res, refrig_why, ipm_bad, ipm_lock; uint16_t ipm_stop_n, ipm_ago; uint16_t aux_stop_n, aux_ago; uint8_t prot_run, prot_lock, prot_dis, h07_run, h07_all; uint16_t prot_clr_n, h57_clr_n; uint8_t fan_held; } HpLog;   // fan_held: 앞 운전의 남은 열일까 봐 보조 팬을 기다린 운전이 아직 안 끝남. 정전 뒤 다시 켜면 1 로 되살아나 기다림이 두 번 붙지 않음 (인증 104절)   // prot_run: E34 로 끝난 운전이 이어진 횟수, prot_lock: 두 번 이어져 새 시작을 막음 (기사 점검 합격이면 풀림). prot_dis: 마지막 보호 정지가 토출 (E34). prot_clr_n: 막힘을 푼 횟수 (r45). h57_clr_n: 기사가 H57 을 지운 횟수 (r46). h07_run: 필터 안내 없는 H07 이 이어진 횟수, h07_all: 섞어서 모두 (다 마른 운전이 있으면 둘 다 0)   // aux_*: 보조 팬이 멈춘 횟수와 그 뒤 끝난 운전 횟수 (r44, r42 와 같은 뜻). 새 칸은 늘 맨 끝에
        // ipm_lock: 방열팬이 멈춘 채 E42 까지 감 -> 새 시작 막음 (인증 67절). ipm_stop_n: 팬이 멈춘 횟수, ipm_ago: 마지막으로 멈춘 뒤 끝난 운전 횟수 (r42)
     // ipm_bad: 방열판 팬이 돌라는데 안 돎 (E26, rl78_app)
      // refrig_res: 마지막 냉매 자가 점검 결과 + 1 (0 = 한 적 없음). 서비스 r40 = 이 값 - 1: 0 판정함, 1 냉매량 값이 없음, 2 판정하지 못함. 한 적 없으면 화면 "---"   // last_aux_min: 마지막 운전에서 보조 팬이 돈 분 (올림. r39, 등급 시험에서는 0 이어야 함)
     // hot_end_n: 더운 방에서 섬세를 덜 말리고 끝낸 횟수 (고장 아님). 마지막 운전: last_min 걸린 분, last_end 코스 x 10 + 까닭 (1 다 마름, 2 최대 시간, 3 더운 방, 4 고장·보호, 5 시간 건조 끝, 6 도중에 그만둠, 7 시간당 기동 6번을 넘거나 응축 온도로 5번 멈춤 (H67)). last_starts 그 운전의 압축기 기동 횟수, cyc_end_n 까닭 7 이 이어진 횟수 (다른 까닭으로 끝까지 가면 0). 방 온도 최고값은 amb_max
     // amb_gap: 시작 25초째 실내 센서 - 드럼 입구 센서 (K, 5 K 넘을 때만. 음수 = 실내가 낮음), 횟수, 앞 운전 뒤 쉰 분 (65535 = 모름)
     // tank_why: 마지막 물통 멈춤 (H02) 의 까닭 TW_* (서비스 12-27). 전원이 꺼져도 남음 (app_nv.c)
enum { TW_FULL = 1, TW_BLOCK = 2 };   // c01 가득이거나 물통이 빠짐, c02 물이 물통에 안 들어감   // comp_sus: 압축기 고장을 판정하는 중. 정상으로 풀리면 0. 켜진 채 다시 켜지거나 새로 시작하면 E37 한 번으로 셈 (QA 12-27)   // nv_bad_n: 잠금 기록 두 벌이 다 깨진 채 켜진 횟수   // refc: E31 (냉매 부족 의심) 붙듦, EEPROM. 켜져 있으면 전원을 다시 넣어도 환기하고 아무것도 안 돌림. aux_bad: 보조 팬이 안 돎 (E27)   // shell_ratio: 이번 (또는 지난) 운전에서 몸통 오름 / 토출관 오름의 최저 %, 0 = 못 잼. shell_low_n: 50 % 아래였던 운전 수. 서비스 모드 표시용, 멈추지 않음
     // shell_*: E49 (같은 뜻), comp_sw: E52 (서비스 모드에서만 풂, 가열 잠금과 함께), shell_why: E51 까닭 (1 끊김, 2 단락, 3 몸통에서 떨어짐 의심), shell_max: 이번 운전 몸통 최고 (시제품에서 115 C 와 10 K 여유 확인용), trip_*: 마지막 E39·E49 때의 몸통·토출·실내 온도   // comp_trip: E39 붙듦 (EEPROM, 본체 누름으로 시작한 운전이 돌 때만 지움), comp_trip_run: 정상 운전 없이 이어진 E39 수, comp_trip_n: 모두   // comp_lost_n: 까닭 모르는 멈춤, _pwr_n: 전원 끊김 (정전으로 대기에 간 것은 safe_log.outage_n). comp_end_run: E37 로 끝난 운전이 이어진 수 (3 이상 = 서비스 기록 "반복"), comp_lock: 가열 잠금 (EEPROM), comp_oc_n: 과전류로 멈춘 적 (0 아니면 절연이 낮은 압축기를 다시 돌리지 말 것, QA; 압축기 모듈을 바꿀 때만 지움), comp_rec: 마지막 5번, comp_rec_i 가 가장 오래된 칸   /* svc_ipm_nan: 대기 중 IPM NTC 값 없음 (기록만) */
uint32_t hp_pump_starts(void);      // tank_sense.c 가 물통 확인 (H68) 에만 씀
void hp_service_clear_fire(void);
void hp_comp_rep_check(void);      // 되풀이 횟수가 한도면 가열 잠금. 켤 때 app_nv 도 부름 (횟수만 쓰이고 잠금 전에 꺼진 경우)
void hp_factory_ref(float rpm_cool, float rpm_still);   // 12-26: 공장·서비스 기준 측정 (식힘 송풍 60 %, 드럼 멈춤 송풍 100 %). 판정 횟수를 모두 처음부터
int hp_service_clear_hps(uint8_t switch_closed);   // 서비스 모드: 스위치를 손으로 복귀한 뒤 (닫힘) 에만 잠금을 풂. 풀어도 압축기는 새 시작 누름 전에는 안 돎   // 서비스 모드 (점검 후) 에서만 부름
extern HpLog hp_log;
static inline uint8_t hp_body_only(void) { return hp_log.comp_trip || hp_log.shell_hot; }   // 1 = 본체 시작 누름만 받음 (예약·원격 금지)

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
void hp_service_clear_comp(void);   // 서비스 모드에서만: E37 가열 잠금을 풂. 기록 (comp_rec, comp_oc_n) 은 남김. 화면은 다음 hp_init 에서 지워짐
void hp_service_comp_replaced(void);   // 압축기 모듈 교체: 기록까지 지움
int hp_service_refrig_test(HpCtrl* c, uint8_t ok);   // 냉매 점검 (35판): 위와 같고 회전수를 45 Hz 까지로, 방 온도 보조 팬 규칙은 쉼 (문턱을 그 상태로 계산했음). 64 °C 감속과 보조 팬, 정지 규칙은 그대로
void hp_service_abort(HpCtrl* c, uint32_t t);        // hp_init 으로 거두기 바로 앞: 돌던 압축기가 멈춘 때를 남겨 3분 쉼을 지킴
void hp_service_test_end(HpCtrl* c, uint32_t t);                 // 시험을 끝냄: 압축기를 끄고 식힘으로
int hp_service_comp_test(HpCtrl* c, uint8_t ok);   // 서비스 모드 압축기 시험: hp_init 뒤, 시작 누름을 넘기기 바로 앞에 부름. ok = selftest_gate 가 SI_TEST_COMP·SI_REFRIG_TEST 를 허락함 (문 닫힘, E70 꺼짐). E37 잠금만 비켜 가고 다른 보호는 그대로. 문을 열거나 끝나면 저절로 꺼짐, 최대 30분
// 전장·QA 12-26 (fw_patch10): 수분 전극 선 끊김과 시간 건조. 구조체를 바꾸지 않으려고 함수로 둠 (HIL ctypes 와 맞음)
#define TIMED_MAX_MIN      240u     // 시간 건조 상한 (인증·QA 12-27): 수분 판정 없이 돌므로 마른 빨래를 오래 데우지 않게
#define E19_TIMED_MIN      150u     // 끊긴 채 시간 건조 상한 (QA 잠정)
#define E19_TIMED_DEL_MIN  60u      // 섬세 코스
enum { REFC_SENSOR = 1, REFC_SERVICE = 2, REFC_PRESTART = 3 };   // HpLog.refc 의 값 = 서비스 화면의 c01~c03 (QA·서비스 12-27). 가스 센서는 채택 전이라 지금은 2 만 나옴
void hp_refc_fail(HpCtrl* c);            // 냉매 회로 불합격 (지금은 자가 점검의 E31): 바로 압축기·송풍·드럼·펌프·예열 끔, 보조 팬 최대, 정전 뒤에도 이어짐 (QA 12-27). 부르는 쪽은 plock_set 과 stg_module_replaced 도 부르고 저장할 것
void hp_service_refc_pause(uint8_t on);   // 36판: 기사가 검지기 0 을 확인한 뒤 냉매 점검을 돌릴 수 있게 E31 정지를 잠깐 쉼. 기록 (hp_log.refc) 은 그대로라 메뉴를 나가거나 전원이 꺼지면 다시 환기
uint8_t hp_refc_on(void);                // 1 = E31 정지·환기 중 (쉬는 동안은 0)
int  hp_service_clear_refc(uint8_t refrig_ok);   // 서비스 냉매 단계에서 냉매 점검이 합격한 뒤에만
void hp_ntc_fault(HpCtrl* c, uint32_t t);   // E54 운전 중: 압축기를 끄고 식힌 뒤 멈춤 (QA 12-27)
void hp_ntc_hold(uint8_t on);       // 매 주기. 1 = 온도 센서 자리를 아직 확인 못 함: 가열 없이 송풍만
void hp_heat_block(uint8_t on);      // 매 주기 lk_heat_ok 의 반대 값 (nv_lock.h). 화면은 E53. 제품 빌드는 1 에서 시작: 아무도 안 부르면 가열 금지
void hp_aux_min(uint8_t on);        // 기판 설정: 1 = 압축기가 도는 동안과 식힘에서 응축기가 식을 때까지 보조 팬을 최소 이상 (R290 환기). 압축기보다 먼저 켜지 않음 (법률). 기본 0
void hp_moist_link(uint8_t open);   // 매 주기 hp_step 앞에서. 1 = 끊김 확정 (moist_link.c)
void hp_crease(uint8_t on);         // 구김 방지 설정. 전원을 켜면 꺼짐 (0). 켜 두면 정상으로 끝난 운전 뒤에만. 도는 중에 0 을 주면 바로 끝
void hp_crease_quiet(uint8_t on);   // 1 = 저소음으로 돌린 운전: 구김 방지를 6번만 (처음 30분 10분마다, 그 뒤 30분마다)
uint8_t hp_is_timed(void);         // 1 = 시간 건조로 맞춰짐
uint8_t hp_more_dry(HpCtrl* c, uint8_t on);   // "더 마름". 코스를 고른 뒤 대기에서만, 기본 코스에만. 다음 hp_init 에서 풀림 (eco 와 기본 건조 정도에는 안 붙음)
uint8_t hp_hot_block(void);   // 1 = 방이 38 °C 를 넘어 섬세를 시작하지 않음 (H66, 안내, 고장 아님). 문을 열거나 코스를 바꾸거나 다시 시작하면 지워짐
uint8_t hp_hot_end(void);     // 0 아님 = 방이 더워 덜 말리고 끝냄: 1 거의 마름, 2 조금 젖음, 3 젖음 (끝 함수율 어림)
void hp_hot_ack(void);        // 덜 말랐음 안내를 봤음: 켜진 화면에서 버튼을 누르거나 문을 열 때
uint8_t hp_is_more_dry(void); float hp_more_min(uint8_t prog, float dry_min);
uint16_t hp_set_timed(HpCtrl* c, uint16_t min);   // 코스를 고른 뒤 (hp_init 뒤) 대기에서만. 0 = 자동 코스로. 반환 = 받아들인 분 (0 = 거절이나 자동). 최대 시간·끊김 상한으로 자름
uint8_t hp_timed_check(void);       // 1 = 끊긴 채 상한까지 돌고 끝남 -> "다 말랐는지 확인하세요". hp_init 에서 지워짐
void hp_comp_rec(uint8_t id, uint8_t why, float hz, float amp, float vbus);   // 모터 칩이 보낸 멈춘 순간의 값
int hp_start_refuse(HpCtrl* c);   // 시작 누름마다 자체 점검 앞: 1 = 거부 (E51 센서 고장, E49 몸통이 아직 뜨거움). 앞에서 막지 않으면 점검이 압축기 15 V 가 없다고 보아 E44 로 잠금
uint8_t hp_comp_must_off(const HpCtrl* c);   // 1 = 하드웨어가 압축기 15 V 를 이미 끊었어야 하는 때 (고압 스위치는 hp_safety 가 따로 봄)
void hp_shell(uint8_t fit, float t, uint8_t why);   // 매 주기 hp_step 앞: 압축기 몸통 온도 (NaN = 센서 고장, why 1 끊김 2 단락), fit 0 = 이 판에는 없음 (내장 보호기 압축기). HpIn 을 바꾸면 HIL 이 깨지므로 따로 받음
void hp_comp_supply(uint8_t off);   // 매 주기 hp_step 앞: 1 = 문 닫힘·고압 스위치 정상·송풍 15 V 가 있는데 압축기 15 V 만 없음 (하드웨어 느린 차단이나 그 줄의 고장). E39
void hp_comp_lost_power(HpCtrl* c, uint32_t t);   // 전원 끊김으로 설명되는 멈춤 (H38 쪽으로 셈)
void hp_comp_lost(HpCtrl* c, uint32_t t);   // 까닭 모르는 멈춤 (E37 쪽으로 셈).   // 전장·QA 12-26: 압축기가 지령과 달리 멈춤 (모터 칩 알림, 정전). 지금부터 3 분을 셈. 꺼져 있으면 아무 일 없음

#define FW_VER 40   // 펌웨어 판. 서비스 화면 r43, 시리얼 VER?
uint8_t hp_run_hot(void);   // 운전 중 더워져 팬·섬세 상한이 걸렸음 (기록·시험용)
uint8_t hp_del_slow(const HpCtrl* c);   // 섬세: 운전 중 더워져 느리게 도는 중 (온도계 표시 전용)
uint8_t hp_del_wait(const HpCtrl* c);   // 섬세: 방 온도 판단을 기다리는 중 (표시 전용)
uint8_t hp_fan_wait(uint32_t t); uint16_t hp_del_held(const HpCtrl* c);   // 40판: 앞 운전의 남은 열일까 봐 보조 팬을 기다리는 중, 그 뒤 팬이 켜진 섬세의 화면 시간 (분). 화면에만 씀
uint16_t hp_del_hot(const HpCtrl* c);   // 섬세: 더운 방으로 판단했으면 화면 시작 값 (분), 아니면 0 (표시 전용)
#ifdef __cplusplus
}
#endif
