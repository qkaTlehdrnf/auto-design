#include "hp_ctrl.h"
#include "codes.h"   /* 12-26: E18·E21 번호 */
#include <math.h>
#include <string.h>

#define HPS_OPEN_MS 500u     // 12-26 인증: 운전 중 고압 스위치 열림 확인 0.5 s (전장과 확정 예정)
#define HPS_WIRING_MS 10000u // 압축기 정지 중 열림 (압력으로는 못 열림) 확인 10 s -> E36
#define SLOW_CHECK_MS (90u * 60u * 1000u)
#define SLOW_MOIST_PCT 40.0f
#define MIN_OFF_MS  180000u   // 압축기 최소 정지 3 분 (고저압 균형 후 재기동)
#define H57_CLEAN_N 2u         // 필터 안내 (H01·H09) 없는 H07 이 이만큼
#define H57_ALL_N   3u         // 또는 섞어서 모두 이만큼이면 H57 (인증 100절)
#define PROT_LOCK_RUNS 2u        // E34 로 끝난 운전이 이만큼 이어지면 (사이에 다 마르고 끝난 운전 없이) 다음 시작을 막음
#define DIS_TRIP_C  105.0f    // 토출 온도 보호
#define AUX_ON_C    66.0f     // 보조 팬: 감속 하한 (35 Hz) 에서도 64 C 를 넘을 때만
#define AUX_OFF_C   62.0f
#define TC_TARGET   64.0f     // 응축 온도 목표 상한
#define HZ_RAMP     0.5f      // Hz/s 가감속
#define RPM_WARN_K  1.15f     // 12-25 성능·QA: 깨끗한 필터 기준 회전수보다 15 % 넘게 오르면 "필터 청소"
#define RPM_CAP     3400.0f   // 이 위면 압축기 45 Hz 상한 (린트 80 % 에서 L3 3,131 rpm, 최대 3,600)
#define RPM_HZ_CAP  45.0f
#define RPM_LEARN_MS 180000u  // 기동 3~5분 회전수 최저값 = 이번 운전 필터 상태
#define RPM_BOOK_MS  300000u  // 5분에 운전 1회로 기록
#define RPM_CLEAN_K  0.92f    // 지난 운전보다 8 % 넘게 떨어지면 청소로 봄 -> 기준 다시 잡음 (위로도)
#define RPM_MAX      3600.0f  // 팬 최대: 60 s 붙어 있으면 300 m³/h 못 지킴 -> 바로 필터 청소 + 45 Hz (성능 안전망)
#define RPM_SPONGE_N 3u       // 기동 직후부터 +15 % 인 운전이 3회 이어지면 스펀지 청소 (첫 10회 평균은 서비스 기록만)
// (12-26 법률·QA: 필터를 뺀 기록은 판정에 쓰지 않음) #define LINT_WARN_N  2u       // 12-25 QA (나): 필터를 마지막으로 뺀 뒤 운전 2회면 기동 때 경고
// #define LINT_LIMIT_N 4u       // 4회면 송풍만 (압축기 안 켬, 성능 의견: 거부보다 고객 불만 적음, 최종은 QA). 시제품 가득 차는 회차로 다시 정함
#define RPM_DRIFT_N  10u      // 청소 감지 없으면 10회당 +0.5 %, 합계 5 % 까지 (그 뒤 고정)
// ---- 12-26 필터 판정 (QA 고정 기준안, 법률 허용): 공장에서 잰 기준 두 개 (hp_factory_ref) 만 씀. 학습·필터 뺀 기록 없음
#define FR_H01_K     1.08f    // 식힘 끝 1분 회전수가 기준보다 8 % 넘게 높은 운전이
#define FR_H01_N     3u       //   3번 이어지면 H01
#define FR_H09_K     1.15f    // 한 번이라도 15 % 넘으면 다음 시작 처음 60 s 에 다시 잼
#define FR_RUN_K     1.15f    // QA 12-27: 막힘을 운전 30분 안에 알림. 운전 10분 뒤부터 10분 평균이 드럼 멈춤 기준보다 15 % 넘게 높거나 최고 회전수에 60 s 붙으면 (알림만, 멈추지 않음). 젖은 빨래 저항이 올리는 몫은 시제품에서 재고 다시 정함
#define FR_RUN_MS    600000u
#define FR_REL_K     1.10f    // 다시 잰 값이 이 아래면 풀림 (잠정, 시제품에서 정함)
#define FR_CHK_MS    60000u   // 다시 재는 시간 (압축기·드럼 멈춤, 송풍만)
#define FR_CHK_FROM  20000u   //   그 가운데 20~60 s 평균
#define FR_H04_N     3u       // 서비스 12-26 (잠정): H01·H09 경고 뒤에도 8 % 넘는 운전이 3번 이어지면 H04
#define FR_COIL_K    1.04f    // 성능 12-26: 경고 없는 최근 90회가 모두 4 % 이상이면 "코일·스펀지 점검" 기록 (고객 화면 없음)
#define FR_COIL_N    90u
#define DRY_CONFIRM_MS 60000u
#define CONFIRM_MAX_MS 300000u  // 성능·QA 12-23: 감지 건조 120 분 넘으면 5 분
#define CONFIRM_MIN_MS 120000u  // 작은 부하 (감지 건조 60 분 이하) 2 분, 그 사이는 직선
#define OVERDRY_PCT  -2.0f      // 평균 함수율이 이 아래로 내려가면 확인 회전 조기 종료 (과건조 방지)
#define CONFIRM_MAX 2         // 확인 중 다시 젖으면 RUN 으로 돌아가는 횟수 상한
#define SOFT_HP_C   67.0f     // 성능 12-22: SW 고압 제한 24 bar = 응축 약 67 C
#define SOFT_HP_RE_C 60.0f    // 자동 재기동 조건 (3 분 최소 정지와 함께)
#define FIRE_C      90.0f     // QA 12-23: 드럼 출구 90 C 초과 -> 전부 정지, 잠금
#define FAN_SLOW_PCT 45      // 1.5 CFM 에 해당하는 PWM (팬 공급사 곡선으로 확정)
#define STAGGER_MS  3000u     // 성능 12-23: 압축기와 드럼 모터 동시 기동 금지 (115 V 15 A)
#define COOL_MS     180000u
#define COOL_MAX_MS 1200000u   // 인증 12-26 (22.105): 식힘은 최소 180 s, 드럼 출구 ≤ COOL_END_C 이면 끝, 최대 20분
#define COOL_END_C  55.0f
#define HPS_POST_MS 60000u    // 인증·QA 12-26: 압축기가 꺼진 뒤 60 s 안 열림도 압력 열림 (E35 잠금). 이번 전원에서 압축기가 돈 적이 있으면 언제든 E35, 없을 때만 E36
#define MAX_RUN_MS  (240u * 60u * 1000u)
#define FWD_MS      240000u   // 정회전 4 분
#define REV_MS      30000u    // 역회전 30 초 (엉킴 방지)
#define FWD_CONFIRM_MS 120000u // QA 12-23: 확인 회전 중에는 정회전 2 분 / 역회전 30 초 (뭉친 젖은 품목 풀기, 추가 시간 없음)
#define STOP_MS     3000u     // 방향 바꿀 때 정지

static uint32_t confirm_ms(uint32_t dry_ms) {
  const uint32_t a = 60u * 60000u, b = 120u * 60000u;
  if (dry_ms >= b) return CONFIRM_MAX_MS;
  if (dry_ms <= a) return CONFIRM_MIN_MS;
  return CONFIRM_MIN_MS + (uint32_t)((uint64_t)(CONFIRM_MAX_MS - CONFIRM_MIN_MS) * (dry_ms - a) / (b - a));
}
// 성능·QA 12-23: 빠른 코스 (66/72 Hz) 삭제 -> 최고 55 Hz (데우기). 132 Hz 뒤판 모드 문제도 없어짐
HpLog hp_log = {0, 0, 0, 0, 0, 0};
void hp_service_clear_fire(void) { hp_log.fire_lock = 0; }
int hp_service_clear_hps(uint8_t switch_closed) { if (!switch_closed) return 0; hp_log.hps_lock = 0; return 1; }   // 스위치가 아직 열려 있으면 거절
/* 12-26 인증·QA: 화재·문 불일치·구동 소자 과열·드럼 출구/화재 센서 고장이 아닌 고장은 압축기만 끄고 식힘 (송풍 60 %, 드럼 회전) 뒤 멈춤.
   뜨거운 빨래를 사람이 없어도 식힘 (IEC 60335-2-11 7.12 경고만으로는 부족). 식힘 중에도 화재 감지와 문 차단은 그대로. */
#define SOFT_HP_PT_C 66.0f            // 성능 12-26: 점 표에서 SW 고압 제한 Tc 66 C (약 23.9 bar), 26 bar 스위치보다 먼저
#define SOFT_HP_MAX  5u               // 인증·성능 12-26: 한 운전에서 이만큼 걸리면 식힘으로 끝냄 (횟수는 QA 확정 전 어림)
#define MAX_RUN_PT_MS (420u * 60u * 1000u)   // 10 kg 표준·에코: 나쁜 쪽 모델 336 분 x 1.25 (성능 PERF-18, QA 수용 12-27). 고장을 잡는 마지막 그물일 뿐, 끝내는 것은 수분 전극. 시제품 실측 뒤 줄임
#define MAX_RUN_ALT_MS (460u * 60u * 1000u)  // 1,000 m 넘음
static uint8_t s_soft_n = 0;          // 이번 운전 SW 고압 정지 횟수
#define LOST_MAX     5u               // QA 12-26 (잠정): 까닭 모르는 멈춤이 한 운전에 이만큼이면 끝냄
#define LOST_RET_MAX 2u               // QA 12-27: 회전 잃음·기동 실패·느린 과부하·순간 과전류는 2번이면 끝냄
#define TRIP_CHK_MS  500u             // 압축기 15 V 만 없는 것이 이만큼 이어지면 하드웨어 느린 차단. LOST_CHK_MS 보다 짧아야 E37 로 먼저 세지 않음
#define SHELL_RESET_C 80.0f
#define SHELL_START_C 105.0f          // 비교기 (112~118) 아래. 이보다 뜨거우면 시작 거부
#define SHELL_WHY_C   108.0f          // 15 V 가 끊긴 때 앞 10초의 최고가 이 이상이면 몸통 과열로 봄 (읽기 오차 몫)
#define SHELL_SW_C    121.0f          // 비교기가 안 끊었을 때의 소프트웨어 차단
#define SHELL_NAN_MS  1000u
#define SHELL_HOT_MS  100u
#define SHELL_OFF_RUN 1200000u        // 떨어짐 의심 (QA 잠정 12-27): 압축기가 20분 넘게 이어 돌고 몸통이 토출관보다 40 K 넘게 낮은 것이 2분
#define SHELL_LOW_PCT 50u             // 실내에서 오른 폭이 토출관의 절반 미만: 세기만 함. 정상 최저가 계산 53 % 라 너무 가까움. 시생산 30대에서 정상 최저가 문턱과 10 % 넘게 떨어지면 정지로 올림 (QA 12-27)
#define SHELL_OFF_MS  120000u
#define WHY_SLOWCUT   11u             // comp_prot.h: 느린 차단이 IPM 의 SD 로 끊은 것을 모터 칩이 봄
#define TRIP_REP_RUNS 2u              // QA 12-27: E39 가 정상 운전 없이 2번이면 가열 잠금
#define LOST_PWR_MAX 10u              // QA 12-26 (잠정): 전원 끊김은 이만큼을 넘으면 끝냄
#define LOST_REP_RUNS 3u
#define SUS_OK_MS    600000u          // 까닭 모르는 멈춤 뒤 압축기가 이만큼 이어 돌면 의심을 지움 (전장 잠정)
#define SUS_V_MIN    80.0f            // 입력 전압이 살아 있을 때만 의심. 플러그를 뽑아 멈추는 것은 고장이 아님
#define SVC_TEST_MS  1800000u
#define SVC_REF_HZ   45.0f      // 냉매 점검 회전수. hp_diag.c 문턱과 한 묶음
#define HS_KNOWN_C   100.0f           // IPM 과열·온도 센서 고장은 제 코드 (E42·E18) 가 있으므로 안 셈
#define LOST_CHK_MS  700u             // 문을 열거나 고압 스위치가 열려도 압축기 15 V 가 먼저 끊겨 '멈춤' 알림이 옴 -> 이 동안 그 까닭이 안 보일 때만 셈
static uint8_t s_c15_off = 0, s_trip_on = 0, s_lost_ret = 0; static uint32_t s_trip_t = 0, s_sh_t = 0, s_sh_nan = 0, s_sh_hot = 0, s_sh_off = 0, s_sh_win = 0; static float s_sh_wpk = 0, s_sh_pk = NAN, s_shell = NAN; static uint8_t s_shell_fit = 0, s_shell_why = 0;
static uint8_t s_lost = 0, s_lost_n = 0, s_lost_pwr_n = 0; static uint32_t s_lost_t = 0; static CompRec s_rec; static uint8_t s_rec_ok = 0, s_svc_test = 0; static float s_lost_hz = 0;   // s_lost: 1 까닭 모름, 2 전원 (확인 중)
static uint8_t s_mis_run = 0;         // 문 불일치가 운전 중에 시작됐나 (그때만 잠금)
static uint8_t s_fault_cool = 0;
static uint32_t s_hps_ms = 0;
static uint8_t s_hot = 0;
#define WARM_HOLD_MS 600000u     // 압축기 기동 뒤 이만큼은 데우기 끝을 안 봄
#define WARM_NEAR_C  61.5f      // 34판 (성능·법률·인증 12-28): 기동 10분 뒤 이 위가 WARM_NEAR_MS 이어져도 데우기 끝. 한 표본으로 걸지 말 것 (인증). 이 잠금으로 팬을 켜거나, 빨래 양에 따라 문턱을 바꾸거나, 닿은 횟수를 필터 판정에 쓰지 말 것 (법률)
#define WARM_NEAR_MS 4000u
#define WARM_END_MS 60000u       // 60 °C 가 이만큼 이어지면 데우기 끝
static uint32_t s_warm_t = 0;
// 구김 방지 (마케팅·성능·인증 12-27): 처음 30분은 5분마다, 그 뒤 120분까지 10분마다 10초, 방향 번갈아 (모두 15번). 출하 때 꺼짐
#define CREASE_MAX_MS  7200000u
#define CREASE_FAST_MS 1800000u
#define CREASE_ON_MS   10000u      // 각 칸의 마지막 10초에 드럼
#define CREASE_FAN_PCT 60          // 드럼 앞 30초와 드럼이 도는 동안 송풍. 60초 넘게 멈췄다 돌 때는 송풍이 먼저 (인증 R290 규칙, PREBLOW 와 같음). 드럼 출구·화재 센서가 드럼 안 공기를 보는 때이기도 함 (QA)
#define CREASE_START_C 55.0f       // 빨래가 이보다 뜨거우면 시작 안 함 (인증)
static uint8_t s_cr_set = 0, s_cr_fan = 0; static uint32_t s_cr_t = 0; static uint8_t s_cr_quiet = 0;
static const uint32_t CREASE_GAP[2][2] = { { 300000u, 600000u }, { 600000u, 1800000u } };   // [보통, 저소음][처음 30분, 그 뒤]: 15번, 6번 (마케팅·QA·인증 12-27)
void hp_crease(uint8_t on) { s_cr_set = on ? 1 : 0; }
void hp_crease_quiet(uint8_t on) { s_cr_quiet = on ? 1 : 0; }
// 응축 온도로 켜는 보조 팬 (점 표 판, QA·법률 LAW-31 고침 12-27): 62 °C 부터 한 점씩 감속. 64 °C 에 한 번이라도 닿으면 바로 28.2 Hz + 팬 고속, 상한 45 Hz (언제까지인지는 s_drop).
//  앞 판의 "28.2 Hz 에서 62 °C 면 약풍" 은 버림. 다시 올림은 시간으로만 (분당 1 Hz 이하): 28 Hz 와 45 Hz 를 몇 분마다 오가던 흔들림을 막음. 35 °C 넘는 방에서 처음부터 도는 고속은 따로
#define AUX_TC_HI   64.0f        // 이 값 하나로 28.2 Hz 강하와 팬 고속이 함께 일어남. 팬 문턱은 모든 응축 감속 문턱 (62, 64) 과 같거나 높아야 함
#define OIL_TC_MAX  60.0f
#define DROP_UP_MS  60000u       // 강하 뒤 다시 올릴 때 1 Hz 에 걸리는 시간 (분당 1 Hz 이하). 점 표라 다음 점까지의 Hz 만큼 기다렸다 한 칸
// 62 °C 감속 뒤 (QA 확정·법률 12-27): 다시 올림은 분당 1 Hz 이하. 기동 HOT_LATE_MS 뒤, 한 운전의 감속이 DN_LOCK_N 번째거나 62 °C 이상이 모두 HOT_SUM_MS 쌓이면 그때 점 바로 아래를 끝까지 상한으로. 팬은 안 켬
#define HOT_LATE_MS  600000u     // 기동 뒤 이만큼은 끝까지 잠그는 것을 안 함 (64 °C 도 같음, 인증)
#define DN_LOCK_N    2u
#define HOT_SUM_MS   600000u
// 느린 기동 (QA 확정 12-27): 압축기를 켜기 직전 방 센서가 30 °C 를 넘거나 응축 센서가 SLOW_TC 이상이면 한 칸 SLOW_STEP_MS 로 45 Hz 까지 5 분.
//  법률 (LAW-34, EP2733257): 표는 켜기 직전에 한 번만 고름. 올리는 도중에 온도를 보고 바꾸지 말 것. 올림의 계기는 시간뿐. 이 값으로 드럼·송풍·보조 팬을 바꾸지 말 것
#define SLOW_TC      35.0f
#ifndef SLOW_STEP_MS
#define SLOW_STEP_MS 100000u
#endif
static uint32_t s_near_t = 0;
static uint8_t s_dn = 0; static uint32_t s_hot_sum = 0, s_hot_p = 0;
static uint8_t s_slow = 0; static float s_ban = 0;   // s_ban: 이 점부터 위는 이 운전에서 안 씀 (0 = 없음)
// 64 °C 강하: 닿는 순간 28.2 Hz + 팬 고속 (튀어도 바로). QA·인증·법률 확정 12-27:
//  1 = 기동 HOT_LATE_MS 안: 느린 다시 올림만. 팬은 응축이 55 °C 아래로 10 분 이어지면 끔 (더운 방은 거기까지 안 식음)
//  2 = 그 뒤에 닿음 (DROP_HOLD_MS 이어지면. 지금 0 = 바로), 또는 SW 정지 두 번: 상한 45 Hz 와 팬 고속을 끝까지
#define DROP_HOLD_MS 0u
#define FAN_REL_C    55.0f
#define FAN_REL_MS   600000u
static uint8_t s_drop = 0; static uint32_t s_tch_t = 0, s_rel_t = 0;
// 오일 회수 (QA 12-27): 가장 낮은 점이 오래 이어지면 한 번 올려 오일을 돌림. 압축기 윤활이 먼저라 한도 앞에서는 뜨거워도 함. 시간 값은 가정 (압축기 공급사 자료 없음)
#define OIL_LIM_MS  (120u * 60000u)   // 공급사가 허용할 "가장 낮은 회전수 연속 시간" (가정)
#define OIL_LOW_MS  (OIL_LIM_MS - 30u * 60000u)   // 이때부터 응축 60 °C 아래면 회수 (팬이 돌아도 됨, 법률·QA)
#define OIL_STOP_MS (OIL_LIM_MS - 5u * 60000u)    // 이때까지 못 했으면 무조건 멈췄다 다시 켬
#define OIL_TRY_MS  180000u            // 64 °C 에 닿아 끊겼으면 이만큼 뒤 다시
#define OIL_RUN_MS  120000u
#define OIL_HZ_I    3            // hz_pts 의 칸 (45 Hz). 도중에 64 °C 에 닿으면 끊음
static uint32_t s_oil_low = 0, s_oil_run = 0, s_oil_p = 0, s_oil_x = 0; static uint8_t s_oil_n = 0;   // s_oil_x: 끊긴 때. s_oil_n: 오일 때문에 멈춘 횟수. SW 고압 정지 (soft_hp, s_soft_n) 와 따로 셈
// 방 온도 (성능·QA·인증 12-27). 센서가 앞 아래 (x530 z62) 로 옮겨져 운전 중에는 캐비닛 공기를 읽음: 방보다 1~4 K 높음 (성능 어림). 그래서
//  - 방 온도는 시작할 때의 값. 앞 운전이 끝난 지 60분이 안 됐으면 지난번 방 온도와 지금 값 가운데 낮은 쪽 (아직 따뜻함)
//  - 운전 중에는 (읽은 값 - 3 K) 가 그보다 높을 때만 올림 = 방이 적어도 이만큼은 더움
#define ROOM_REST_MS  3600000u
#define ROOM_RUN_OVER 3.0f       // 성능 어림 1~3 K (QA·성능 12-27). 시제품에서 잼
static float s_room = NAN;
static uint32_t s_act_t = 0; static uint8_t s_act = 0;   // 압축기나 보조 팬이 마지막으로 돈 때
// 실내 센서가 주위와 어긋나는지 (QA 12-27). 기록만: 제어, 필터 판정, 송풍·드럼 속도에 쓰지 말 것 (LAW-29, 법률). 압축기가 돌면 입구가 데워지므로 송풍만 도는 25초째에 한 번 견줌
#define GAP_AT_MS   25000u
#define GAP_K       5.0f
#define GAP_REST_MIN 180u        // 쉰 지 3시간 안이면 앞 운전 열 때문이라 안 적음 (서비스)
// 32판 (QA·마케팅 12-27). 압축기 짧은 되풀이 금지: 한 번 켜면 3분, 60분에 6번까지. 보호 정지 (응축, 토출, 고압, 누설, 화재, 문, 물) 는 기다리지 않음
#define CMP_ON_MS     180000u
#define CMP_HR_N      6u
#define CMP_HR_MS     3600000u
#define CMP_IN_OVER   5.0f        // 3분을 채우는 동안에도 드럼 입구가 한도보다 이만큼 높으면 바로 끔 (전장 값, QA 확인 필요)
#define DEL_ROOM_MAX  38.0f       // 섬세 코스를 시작할 수 있는 방 온도
#define IPM_COOL_MS 600000u
#define DEL_HOT_HZ    40.0f
#ifndef RUN_HOT_C
#define RUN_HOT_C  32.0f       // 운전 중 방 센서 (보정 안 한 값). 문턱은 이 한 곳만 고칠 것. 시작 문턱 30.5 (AMB_FAN_ON) 는 따로이고 그대로. 40판: 33 → 32 (센서가 2 K 낮게 읽어도 35 °C 방에서 걸리게, 성능·법률 12-31)
#endif
#define RUN_HOT_MS 300000u
// 40판 (법률·인증 104·118·139절, 성능·마케팅 12-31): 기계가 따뜻하면 방 센서에 앞 운전의 남은 열이 있을 수 있으므로 늘 빼고 RUN_HOT_C 와 견줌. 남은 열 = 15 K x exp(-운전 분/40) - RUN_RES_OFF, 0 아래로는 안 감
//   따뜻함 = 앞 운전이 끝난 지 60분 안이거나 응축기·토출관이 방보다 따뜻함. 앞 운전을 더운 방 (30.5 °C 초과) 에서 시작했으면 안 뺌. 압축기가 처음 켜질 때 한 번 정하고 그 뒤에는 시간으로만 줄임 (응축·토출·드럼·함수율·전류로 다시 셈하지 말 것, 다시 늘리지 말 것)
//   15 K 와 40분은 가정, 시제품에서 잴 것. 구조와 32 °C 를 그대로 두면 상수만 고쳐도 됨 (법률)
#define RUN_RES_K    15.0f
#define RUN_RES_TAU  2400000.0f
#ifndef RUN_RES_REST
#define RUN_RES_REST 0           // 0 = 쉰 시간을 안 셈, 끝값 4 K (인증 147절·마케팅·성능 12-31 이 받은 값). 1 = 쉰 시간까지 셈, 끝값 0 (전장 안: 26~30 °C 헛켜짐이 훨씬 적고 더운 방에서 늦게 켜짐. 인증이 받기 전에는 쓰지 말 것)
#endif
#define RUN_RES_OFF  (RUN_RES_REST ? 0.0f : 4.0f)
#define HELD_REST_MS 420000u     // 7분: 3분 돌고 7분 쉬면 6번이 한 시간에 고르게 나뉨
#define LATE_REST_MS 900000u     // 15분
#define RUN_RES_KEEP 60000u      // 이만큼 이어서 넘을 것
#define RUN_RES_MAX  (RUN_RES_REST ? 5400000u : 3240000u)    // 기다림의 끝 (54분: 남은 열이 0 이 되는 53분 뒤. 쉰 시간을 세는 안은 90분). 넘으면 H05·H67 을 보통대로 봄
#define DEL_HELD_SHOW_MIN 130u   // 화면만: 팬을 기다렸다 켠 섬세 (모의 120~128분, 마케팅 12-31 이 130 까지 받음)
#define DEL_HOT_SHOW_MIN 105u    // 화면만 (마케팅 12-28)
#ifndef DEL_CTL_DN
#define DEL_CTL_DN    0.0f       // 35판: 1 → 0 K (성능 요청). 35 °C 방 섬세 2 kg 97 → 86분, 입구 최고 43.3 °C (모의). 한도 45 °C 는 그대로
#endif
#define AMB_FAN_ON    30.5f      // 잠정 (성능·마케팅 12-28): 33 °C 안팎으로 올리는 안을 계산 중. 이 두 줄만 고치면 바뀜
#define AMB_FAN_OFF   29.5f
#ifndef AMB_FAN_ONCE
#define AMB_FAN_ONCE  1          // 1 = 30.5 °C 규칙은 시작 때 한 번만 정함 (법률 12-28). 0 = 운전 중 더워져도 켬 (인증이 걱정하는 "29 °C 에서 시작해 더워지는 방" 용, 법률 확인 전)
#endif
static float s_room0 = NAN;   // 시작할 때 읽은 방 온도. 60분 안에 이어 돌리면 앞 값과 견준 낮은 쪽. H66 에만 씀
static uint8_t s_amb_fan = 0, s_amb_set = 0, s_del_cap = 0, s_del_set = 0, s_del_ok = 0; static float s_del_rm = NAN; static uint8_t s_run_hot = 0, s_run_cap = 0;   /* s_run_hot: 모든 코스 보조 팬 + 섬세 40 Hz. 판단은 하나 (법률 12-31). s_run_cap: 방 센서가 문턱을 5분 넘음 (기다리는 중인지 보는 데만 씀) */ static uint8_t s_run_res = 0, s_prev_hot = 0, s_run_late = 0; static float s_run_rk = 0; static uint32_t s_run_t = 0, s_res_t = 0, s_res_t0 = 0; static uint32_t s_aux_sum = 0, s_aux_p = 0;
#define DEL_ROOM_OK   36.0f       // 막은 뒤 이 아래로 내려가면 안내를 지우고 시작을 받음 (디자인)
#define HOT_END_ROOM  35.0f       // 섬세를 식힘으로 끝내는 조건: 방 센서 10분 평균
#define HOT_END_N     3u          //   그리고 드럼 입구 한도로 압축기가 이만큼 꺼짐
#define HOT_END_COOL  600000u
#define HOT_END_C     45.0f
#define HOT_ROOM_HZ   45.0f       // 35 °C 넘는 방의 상한 (전에는 hz_amb35 = 32.6). 응축은 62·64·66 °C 규칙이 지킴. 고지대는 hz_amb35 그대로
#ifndef SLOW_CAP
#define SLOW_CAP 0             // 1 = 응축 때문에 한 번 내려왔으면 그 운전은 45 Hz 까지만 (되돌림을 줄이는 안, QA 판정 전이라 꺼 둠)
#endif
static uint32_t s_cst[CMP_HR_N]; static uint8_t s_starts = 0, s_ctl_stop = 0;   // s_ctl_stop: 스스로 (입구 한도, 토출) 껐음. 문, 물통, 정전, IPM 으로 멈춘 뒤의 기동은 시간당 횟수에 안 셈 (따로 한도가 있음)
static uint8_t s_cst_i = 0, s_cst_n = 0, s_in_trip = 0, s_hot_blk = 0, s_hot_end = 0, s_rm_i = 0, s_rm_n = 0; static uint16_t s_rm_k = 0; static float s_rm[10], s_rm_s = 0; static uint32_t s_rm_t = 0;
static uint8_t s_cyc_end = 0; static uint8_t s_rec_on = 0, s_rec_pg = 0; static uint32_t s_rec_t = 0, s_rec_now = 0;
static uint8_t s_h07_pend = 0;   // H07 로 끝나 식는 중
uint8_t hp_h57(void) { return hp_log.h07_run >= H57_CLEAN_N || hp_log.h07_all >= H57_ALL_N; }
static void run_rec(uint8_t why, uint32_t t) { const uint32_t m = (t - s_rec_t) / 60000u; s_rec_on = 0; hp_log.fan_held = 0; hp_log.last_aux_min = (uint16_t)((s_aux_sum + 59999u) / 60000u); hp_log.last_min = m > 65535u ? 65535u : (uint16_t)m; hp_log.last_end = (uint8_t)(s_rec_pg * 10u + why); if (hp_log.ipm_ago < 65535u) hp_log.ipm_ago++; if (hp_log.aux_stop_n && hp_log.aux_ago < 65535u) hp_log.aux_ago++; hp_log.last_starts = s_starts; if (why == 1u) hp_log.prot_run = hp_log.prot_dis = hp_log.h07_run = hp_log.h07_all = 0;   /* 다 마르고 끝난 운전이 사이에 있으면 처음부터 */ if (why == 7u) { if (hp_log.cyc_end_n < 255u) hp_log.cyc_end_n++; } else if (why != 6u && why != 4u) hp_log.cyc_end_n = 0; }   // 서비스 r30, r31
uint8_t hp_hot_block(void) { return s_hot_blk; }
void hp_hot_ack(void) { if (hp_log.hot_note) { hp_log.hot_note = 0; s_hot_end = 0; s_hot = 0; } }
uint8_t hp_hot_end(void) { return s_hot_end; }
static uint8_t cmp_hr_ok(uint32_t t) { return s_cst_n < CMP_HR_N || t - s_cst[s_cst_i] >= CMP_HR_MS; }   // s_cst_i = 여섯 번 앞의 기동
static float room_mean(void) { float m = 0; for (int i = 0; i < s_rm_n; i++) m += s_rm[i]; return s_rm_n >= 10u ? m / 10.0f : NAN; }
static uint32_t s_gap_t = 0; static uint16_t s_gap_rest = 0;
static int room_rested(uint32_t t) { return !s_act || t - s_act_t >= ROOM_REST_MS; }
static float room_c(const HpIn* in) { return isnan(s_room) ? in->t_amb : s_room; }   // 믿을 시작 값이 없으면 읽은 값 (인증)
static uint8_t s_damp = 0;   // 최대 시간에 끝났는데 젖음
static uint8_t s_comp_ran = 0;   // 이번 전원에서 압축기가 돈 적 있음
// "더 마름" (기본 코스 건조 정도 3단계, -4 % 표시). 전극이 0 % 아래를 읽는지 몰라 0 % 까지 걸린 시간에 비례해 더 말림 (인증·법률 12-27). 빨래 양 어림도 마르는 속도도 안 봄
//  5분 + 0.12 x (0 % 까지 걸린 시간), 상한 36분 (성능·인증·법률 확정). 기준 시간과 견주는 단계를 넣지 말 것 (EP2537975)
#define VDRY_K        0.12f
#define VDRY_ADD_MIN  5.0f
#define MORE_MAX_MIN  36.0f
static uint8_t s_vdry = 0; static uint32_t s_ok_ms = 0, s_more_ms = 0, s_more_p = 0, s_cf_ms = 0;   // s_ok_ms: 0 % 에 닿기까지 말린 시간. s_more_ms: 그 뒤 실제로 말린 시간 (물통·문으로 멈춘 동안은 안 셈, 이어서 돎)
static uint8_t s_moist_open = 0, s_timed_chk = 0; static uint32_t s_timed_ms = 0;   // 전장 12-26: 전극 선 끊김, 시간 건조 (0 = 자동)
static uint32_t s_dry_ms = 0, s_t_prev = 0;   // QA 12-26: 최대 시간은 실제 건조 시간 (RUN·CONFIRM) 만 셈
static uint32_t s_tank_t = 0, s_hps2_ms = 0;    // QA 12-26: 물통 가득 정지 시각 (압축기만 끄고 3 분 식힘 송풍·드럼)
static uint8_t s_b_pend = 0;          // 인증·전장 12-26: 걸쇠 (A) 는 열렸는데 홀 (B) 은 못 본 여닫음이 있었음. 그 뒤 시작을 눌러야 1 회로 셈
static uint8_t s_ep = 0, s_ep_on = 0, s_ch_miss[2] = {0, 0};   // QA 12-26: 문 한 번 여닫는 동안 채널별 열림 봄, 같은 채널이 3 번 이어 못 보면 E29
static void water_block(HpCtrl* c, uint32_t t);
// "보호 정지 반복" (40판, 법률·인증 94·97절): 토출 보호 E34 가 두 번 이은 운전에서 나거나 E34 와 몸통 과열 E49 가 (순서 상관없이) 이어지면 다음 시작을 막음. E49 두 번과 E39 두 번은 전부터 E37 가열 잠금이 맡으므로 여기서 안 막음
//  횟수만 셈. 까닭 (누설, 막힘) 을 판정·표시·기록하지 말 것, 보조 팬을 돌리지 말 것, 온도 변화나 지난 값을 보지 말 것. 더운 방 안내 (H05·H06) 가 켜진 운전은 안 셈
static void prot_rep(uint8_t dis) { if (s_svc_test || s_hot) return; if (hp_log.prot_run < 255u) hp_log.prot_run++; if (hp_log.prot_run >= PROT_LOCK_RUNS && (dis || hp_log.prot_dis)) hp_log.prot_lock = 1; hp_log.prot_dis = dis; }
static void fault_soft(HpCtrl* c, uint8_t err, uint8_t det, uint32_t t) {
  c->error = err; c->err_detail = det; c->comp = 0; c->t_comp_change = t;
  c->state = ST_COOL; c->t_cool = t; s_fault_cool = 1;
}
#ifndef HZ_WARM_PT
#define HZ_WARM_PT 55.7f   // 데우기 점. 성능 재계산, QA·인증 동의 12-27: 모든 시장 같음. 점 창 55.7~57.0 의 아래 끝, 금지 대역 57 Hz 까지 1.3 Hz. RX26T 수정 진동자 필수
#endif
#define HP_PARAM_7CC_PTS_INIT { 28.2f, HZ_WARM_PT, 45.0f, 60.0f, 57.0f, 78.6f, 35.0f, 45.0f, 32.6f, HZ_WARM_PT, {28.2f, 32.6f, 40.0f, 45.0f, 49.0f, HZ_WARM_PT} }
#ifdef HP_10KG   /* QA 12-26: 10 kg 빌드는 점 표가 기본 (빌드 검사 test_build10.c) */
HpParam hp_param = HP_PARAM_7CC_PTS_INIT;
#else
HpParam hp_param = { 35.0f, 55.0f, 45.0f, 60.0f, 57.0f, 69.0f, 35.0f, 0.0f, 0.0f, 0.0f, {0} };
#endif
// 모드 52.6·53·60·61·69.9·74.8 Hz 에서 1배·2배 모두 5 % 이상 떨어진 창: 27.9~28.5, 32.1~33.2, 39.3~49.9, 55.7~57.0, 64.1~66.4 (35 와 55 는 못 씀)
const HpParam HP_PARAM_7CC_PTS = HP_PARAM_7CC_PTS_INIT;
const HpParam HP_PARAM_10CC = { 25.0f, 49.0f, 45.0f, 60.0f, 49.9f, 78.6f, 35.0f, 40.0f, 25.0f, 45.0f, {25.0f, 40.0f, 45.0f, 49.0f, 0.0f, 0.0f} };
#define PT_UP_MS 180000u             // 데우기 뒤에는 한 칸씩만, 3 분 넘게 머문 뒤 올림. 올린 지 10 분 안에 다시 내려오면 기다림을 두 배로 (최대 30 분). 내리는 것은 바로
#define PT_UP_MAX_MS 1800000u
static uint32_t s_aux_ms = 0;
#define AUX_MIN_OFF_C 45.0f   // 압축기가 멈춘 뒤 응축기가 이 아래로 식으면 최소 단도 끔
static uint8_t s_aux_hold = 0;
static uint8_t s_aux_min = 0;   // 전장 12-27: R290 이 새면 바닥에 고이는 것을 막으려고 운전 중 보조 팬을 늘 최소로 (hp_aux_min). 기본 0 = 지금까지와 같음, 성능 판정 뒤 1
#ifdef HP_PRODUCT
static uint8_t s_heat_block = 1;   // 부르는 줄이 빠져도 안전 쪽
#else
static uint8_t s_heat_block = 0;
#endif
   // 전장·QA·인증 12-27: 잠금 기록이 비었거나 깨짐 (nv_lock.c) -> 송풍만. 서비스 압축기 시험으로도 못 넘김
static uint8_t s_ntc_hold, s_ntc_blow;   // E54. s_ntc_blow: 이번 운전이 송풍만인 까닭이 s_ntc_hold
#define HB (s_heat_block || s_ntc_hold)
void hp_ntc_hold(uint8_t on) { s_ntc_hold = on ? 1 : 0; }
void hp_ntc_fault(HpCtrl* c, uint32_t t) { if (c->state == ST_RUN || c->state == ST_CONFIRM) fault_soft(c, ERR_SENSOR, ERRD_NTC_MIXUP, t); }
void hp_heat_block(uint8_t on) { s_heat_block = on ? 1 : 0; }
void hp_aux_min(uint8_t on) { s_aux_min = on ? 1 : 0; }
static uint8_t s_refc_pause, s_refc_hot = 0;   // s_refc_hot: E31 이 도는 압축기를 세움. 그때를 남겨 3분 쉼을 지킴 (36판)
void hp_refc_fail(HpCtrl* c) { s_refc_pause = 0; if (!hp_log.refc) { hp_log.refc = REFC_SERVICE; if (hp_log.refc_n < 65535u) hp_log.refc_n++; } s_refc_hot = c->comp; c->comp = 0; c->hz = 0; }
static uint8_t s_refc_pause = 0;
void hp_service_refc_pause(uint8_t on) { s_refc_pause = on == 1u && hp_log.refc; }
uint8_t hp_refc_on(void) { return hp_log.refc && !s_refc_pause; }
int hp_service_clear_refc(uint8_t refrig_ok) { if (!refrig_ok) return 0; hp_log.refc = 0; s_refc_pause = 0; return 1; }
static uint32_t s_pt_wait = PT_UP_MS, s_pt_up_ms = 0, s_ww = 30000u;   // s_ww: 데우는 동안 한 칸 올리는 사이. 올린 뒤 응축 때문에 되돌아오면 두 배로 (더운 방에서 1분마다 튀는 것을 막음, 12-27)
static uint32_t s_pt_ms = 0;         // 마지막으로 점을 바꾼 시각
static uint8_t s_amb_lv = 0;         // 실내 온도 단계 0/1/2, 1 K 되돌림 폭
#define HZ_MIN  (hp_param.hz_min)
#define SKIP_LO (hp_param.skip_lo)
#define SKIP_HI (hp_param.skip_hi)
#define V_LOW_ON    108.0f    // 전장 12-26: 입력이 이 아래면 버스 850 W 한도 (98 V 950 W 는 IPM 케이스 98 C 불합격)
#define V_LOW_OFF   112.0f
#define SKIP_STEP   20.0f     // QA 12-26: 금지 대역 통과 10 Hz/s 이상 -> 목표를 한 번에 건너편으로 (실제 가속은 RX26T 10 Hz/s)
#define HZ_HI_LIM   55.0f     // 점 표를 안 쓸 때 회전수 상한 (온도와 무관)
static uint8_t s_v_low = 0;          // 저전압 회전수 제한 중 (HpCtrl 배치를 바꾸지 않으려고 파일 안에 둠, HIL ctypes 와 맞음)
static uint32_t s_comp_off_ms = 0;
/* 12-26 인증·QA (IEC 60335-2-11 20.104, 문 구멍 200 mm·드럼 60 L 초과): 문이 열렸거나 물통으로 멈춘 뒤에는
   문이 닫힌 다음 "새로" 누른 시작 버튼으로만 다시 돈다. 붙은 버튼은 새 누름이 아님 (에지).
   정전 복귀 (hp_init), 고장 뒤, 예약·원격 시작도 이 에지를 거쳐야 함 (hp_region 은 start 를 직접 RUN 으로 넣지 말 것). */
static uint8_t s_press_bad = 0;   // 기압 센서 고장 (해수면 값) 이면 H01·H09 쉼
static float s_cb_sum[6]; static uint16_t s_cb_n[6]; static uint8_t s_cb_i; static uint32_t s_cb_t;   // 식힘 송풍 회전수 10 s 칸 6개 (끝 1분)
static float s_rl_sum; static uint32_t s_rl_n, s_rl_t;   // 운전 중 10분 평균
static uint8_t s_fchk, s_slow_log; static uint32_t s_fchk_t; static float s_fchk_sum; static uint16_t s_fchk_n, s_fchk_max;    // H09 시작 재확인
void hp_factory_ref(float rpm_cool, float rpm_still) {   // 공장 (또는 서비스 필터·코일 교체 뒤) 기준 재측정. 횟수를 모두 처음부터
  hp_log.fan_ref_cool = rpm_cool; hp_log.fan_ref_still = rpm_still; hp_log.cool_hi_n = 0; hp_log.h09_pend = 0; hp_log.warned = 0; hp_log.after_n = 0; hp_log.h04 = 0; hp_log.coil_n = 0; hp_log.coil_check = 0;
}
static float cool_rpm_1min(void) { float a = 0; uint32_t n = 0; for (int k = 0; k < 6; k++) { a += s_cb_sum[k]; n += s_cb_n[k]; } return n ? a / (float)n : 0.0f; }
static void filter_judge(HpCtrl* c, float m) {   // 식힘이 정상으로 끝날 때 한 번
  hp_log.fan_cool_last = m;
  if (s_press_bad) return;   // 기압 센서 고장 (해수면 값) 동안 쉼
  if (hp_log.fan_ref_cool <= 0.0f || m < 500.0f) return;   // 기준 없음 (공장 미측정) 이나 회전수 모름: 판정 안 함
  float r = m / hp_log.fan_ref_cool; uint8_t hi8 = r > FR_H01_K, hi15 = r > FR_H09_K, warn_run = 0;
  if (hp_log.warned) { if (hi8) { if (hp_log.after_n < 255u) hp_log.after_n++; } else { hp_log.after_n = 0; hp_log.warned = 0; hp_log.h04 = 0; } }
  if (hi8) { if (hp_log.cool_hi_n < 255u) hp_log.cool_hi_n++; } else hp_log.cool_hi_n = 0;
  if (hp_log.cool_hi_n >= FR_H01_N) { c->warn_filter = 1; hp_log.warned = 1; warn_run = 1; }
  if (hi15) { hp_log.h09_pend = 1; hp_log.warned = 1; warn_run = 1; }
  if (hp_log.after_n >= FR_H04_N) { hp_log.h04 = 1; warn_run = 1; }
  c->warn_sponge = hp_log.h04;
  if (!warn_run && !hi8) { if (r >= FR_COIL_K) { if (hp_log.coil_n < 0xFFFFu) hp_log.coil_n++; } else hp_log.coil_n = 0; if (hp_log.coil_n >= FR_COIL_N) hp_log.coil_check = 1; }
}
static uint8_t s_alt = 0;   // 시작 때 정한 고지대 여부 (운전 중 날씨로 바뀌지 않게)
static uint8_t s_start_prev = 1;     // 1 로 시작: 전원 켤 때 눌려 있던 버튼은 누름으로 보지 않음
static uint8_t s_door_seen_open = 0; // 지난 운전 뒤 문 "열림" 을 한 번이라도 봤나 (센서 단락·붙음 확인)
static uint32_t s_door_mis_ms = 0;
static uint8_t s_mis_idle = 0, s_mis_open = 0; static uint32_t s_agree_ms = 0;   // 대기 중 채널 불일치 (비잠금)
#define DOOR_MIS_N 3   // 전장 12-26: 마지막 압축기 정지 시각. 0 = 전원 켠 때 (hp_log.comp_hot 이면 정전 뒤에도 3 분 기다림, 코스를 다시 시작해도 유지)
// 성능 perf/courses/course_table_1227.md 와 디자인 LCD_REQ.md 의 시작 값 (12-27, 모의 값, 시제품에서 확정)
const HpCourse hp_course[PRG_N] = {   //  목표  입구   Hz 상한(0=보통) 최대  시작  최소  더 말림  양 단계별 전체 시간 (3 kg, 7 kg 까지. 0 = 안 고침, 디자인)
  /* 기본 */                          {  0.0f, 60.0f, 0, 420, 260,   0, 0, {100, 195} },
  /* 다림질 정도 (건조 정도 1단계) */ { 12.0f, 60.0f, 0, 300, 205,   0, 0, {75, 150} },
  /* 섬세 */                          {  1.0f, 45.0f, 49.0f, 150,  90,   0, 0 },
  /* 셔츠·합성 */                     {  2.0f, 60.0f, 0, 180, 100,   0, 0 },
  /* 수건 */                          {  0.0f, 60.0f, 0, 300, 180,   0, 0.04f, {105, 180} },   // 성능 목표 -1 %. 전극이 0 % 아래를 읽는지 몰라 0 % 까지 걸린 시간의 4 % 를 더 (6 kg 6.4분, 법률 가능)
  /* 이불 */                          {  0.0f, 60.0f, 0, 270, 190, 120, 0 },
  /* 소량 */                          {  1.0f, 60.0f, 0,  60,  50,   0, 0 },   // 60분이면 젖지 않은 한 정상으로 끝
};
static const HpCourse* crs(uint8_t p) { return &hp_course[p < PRG_N ? p : PRG_COTTON]; }
static float target_pct(uint8_t p) { return crs(p)->target; }

void hp_fault_ext(HpCtrl* c, uint8_t detail) {   // 전장 12-26: 송풍 없이 바로 전부 끔 (차단 회로나 화재 감지를 믿을 수 없음)
  if (c->state == ST_FAULT && c->error != ERR_NONE && !s_fault_cool) return;
  s_fault_cool = 0; c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = detail;
}
/* ---- 12-26 추위·예열·물받이 (QA 사양, 법률 조건: 예열 전류 고정, 날짜·시각 조건 없음, 얼음 막으려 압축기 켰다 껐다 안 함) */
#define COLD_C        5.0f
#define PRE_MAX_MS    (120u * 60000u)   // 예열 상한 (경과 시간)
#define NOPRE_WAIT_MS (240u * 60000u)   // 예열 없으면 5 °C 넘은 뒤 4 시간
#define COLD_WIN_MS   (30u * 60000u)    // 추위가 풀린 뒤 30 분 안의 물받이 높음 = 펌프가 아직 얼음 (H61)
#define SUMP_FILT_MS  5000u
#define SUMP_PUMP_MS  60000u
#define PCHK_SOFT_MS  30000u
#define WBLK_FAN_MS   600000u     // 물받이 높음으로 멈춘 뒤 송풍 10분: 증발기에서 떨어지는 물이 줄어듦 (성능 어림 30~50 %, 시제품에서 확정)
// 운전 중 펌프는 물받이 플로트로 켬 (QA·성능 12-27: 시간으로 켜면 공기를 빨아 꾸르륵 소리가 되풀이됨). 물받이 여유 50~70 mL (펌프 멈춤 수위에서 플로트 높음까지) 가 있어야 함
#define PUMP_LVL_MS   5000u      // 플로트가 내려간 뒤 이만큼 더 돌려 물받이를 비움 (QA: 늘 차 있으면 냄새·보풀·얼음)
#define SUMP_COMP_MS  10000u     // 펌프를 돌려도 이만큼 높으면 압축기 정지, 송풍 유지
#define PUMP_BAK_MS   240000u    // 이만큼 한 번도 안 돌았으면 12초 돌림: 플로트가 아래에 걸린 때의 예비 (최대 0.6 mL/s 면 144 mL)
#define PUMP_BAK1_MS  120000u    // 플로트 신호가 없을 때 (255)
#define PUMP_BAK_ON   12000u
#define PUMP_FAST_N   5u         // 100초 안에 5번, 또는 10분에 17번 켜지면 퍼낸 물이 되돌아오는 것 (물 구멍 막힘). 정상품은 최대 0.9 mL/s 에서 10분에 12번쯤
#define PUMP_FAST_MS  100000u
#define PUMP_SLOW_N   17u
#define PUMP_SLOW_MS  600000u
static uint32_t s_pp[PUMP_SLOW_N], s_pump_off = 0, s_bak = 0, s_sump_lo = 0; static uint8_t s_pp_i = 0, s_pp_n = 0;
static uint8_t s_sump2 = 255; static uint32_t s_s2_t = 0; static uint8_t s_s2_was = 0;
void hp_sump2(uint8_t wet) { s_sump2 = wet; }
static uint32_t s_pump_c = 0; uint32_t hp_pump_starts(void) { return s_pump_c; }   // 물받이 "높음" 으로 펌프를 켠 횟수. 물통이 가득인지 볼 때만 쓸 것 (법률)
static uint8_t pump_mark(uint32_t t) { s_pump_c++;   // 켜진 때를 적고, 너무 잦으면 1
  s_pp[s_pp_i] = t; s_pp_i = (uint8_t)((s_pp_i + 1u) % PUMP_SLOW_N); if (s_pp_n < PUMP_SLOW_N) s_pp_n++;
  return (s_pp_n >= PUMP_FAST_N && t - s_pp[(s_pp_i + PUMP_SLOW_N - PUMP_FAST_N) % PUMP_SLOW_N] <= PUMP_FAST_MS) || (s_pp_n >= PUMP_SLOW_N && t - s_pp[s_pp_i] <= PUMP_SLOW_MS);
}
#ifndef PREBLOW_MS
#define PREBLOW_MS    30000u   // 인증 12-27: 공기 길 안 섞기. 주 송풍만 먼저, 그다음 드럼·압축기. 0u 이면 옛 순서
                                // 법률 12-27: 이 동안 보조 팬 끔, 공기 길을 밖으로 안 엶, 이 동안의 회전수·전류로 필터·빨래 양·누설을 판정하지 않음 (송풍기 고장 판정은 유지, 전원을 준 채 목표와 견줌)
#endif
#define PREBLOW_OFF_MS 60000u  // 송풍이 이만큼 넘게 멈춰 있었을 때만 다시 (잠깐 문을 연 뒤에는 바로 드럼)
static uint8_t s_wblk = 0, s_wblk_n = 0;   // 물이 물통에 안 들어감 (H02 와 같게). 물통을 뺐다 끼우면 (tank_full 1 -> 0) 풀림
static uint32_t s_pb_t = 0, s_pb_off = 0;
static uint8_t s_pb = 0, s_pb_ok = 0;
#define PCHK_RETRY_MS 600000u           // 펌프 확인 실패 뒤 10 분 있다가 한 번 더
#define CS_MS         180000u           // 기다린 뒤 첫 기동 3 분은 가장 낮은 점 (28.2 Hz)
static uint8_t s_cold = 0, s_cold_fail = 0, s_pchk = 0, s_pre_on = 0, s_cold_start = 0, s_sump = 0, s_sump_idle = 0, s_ipm_nan = 0;
static uint32_t s_cold_clr = 0, s_pchk_t = 0, s_pre_t = 0, s_sump_t = 0, s_sump_p = 0, s_cs_t = 0;
static int cold_any(const HpIn* in) {   // 값이 있는 온도 센서 하나라도 5 °C 미만 (센서는 −30 °C 까지 유효)
  const float v[4] = { in->t_drum_in, in->t_cond, in->t_dis, in->t_amb };
  for (int k = 0; k < 4; k++) if (!isnan(v[k]) && v[k] < COLD_C) return 1;
  if (s_shell_fit && s_shell < COLD_C) return 1;   // 몸통은 관보다 늦게 풀림. NaN 이면 거짓
  return 0;
}
static int pre_need(const HpIn* in, uint32_t t, uint8_t heating) {   // 1 = 아직 기다림. 예열 중: 토출 ≥ 실내 −5 K 이고 ≥ 10 °C. 예열 없음: 토출 ≥ 실내 −5 K 이고 추위 풀린 뒤 4 시간
  float a = isnan(in->t_amb) ? in->t_dis : in->t_amb;
  if (heating) return in->t_dis < a - 5.0f || in->t_dis < 10.0f;
  return in->t_dis < a - 5.0f || (s_cold_clr && t - s_cold_clr < NOPRE_WAIT_MS);
}
// 물이 물통에 안 들어감 (플로트가 구멍을 막은 채 굳음, 구멍·호스 막힘, 펌프 멈춤): 처음에는 물통 가득과 같게 멈추고 H02, 비워 끼운 뒤 같은 운전에서 또 그러면 E21
static void water_block(HpCtrl* c, uint32_t t) {
  if (s_wblk_n) { fault_soft(c, ERR_SENSOR, C_PUMP_JAM, t); return; }
  s_wblk_n = 1; s_wblk = 1; hp_log.tank_why = TW_BLOCK; if (c->state != ST_PAUSE_DOOR) { c->state = ST_PAUSE_TANK; s_tank_t = t ? t : 1; }
}
static void sus_take(void);
void hp_init(HpCtrl* c, uint8_t program) {
  if (s_rec_on) run_rec(6, s_rec_now);   // 도중에 그만둠
  s_timed_ms = 0; s_timed_chk = 0; s_vdry = 0; s_ok_ms = s_more_ms = 0; s_in_trip = s_hot_blk = s_hot_end = 0; s_rm_n = s_rm_i = s_rm_k = 0; s_rm_s = 0; s_rm_t = 0;   /* s_moist_open 은 매 주기 다시 받으므로 그대로 */
  s_wblk = 0; s_wblk_n = 0; s_pp_n = 0; s_bak = 0; s_pump_off = 0; s_pb = 0;
  s_pchk = 0; s_pre_on = 0; s_cold_start = 0; s_sump = 0; s_sump_idle = 0; s_sump_t = 0; s_cs_t = 0;   /* s_cold·s_cold_fail·s_cold_clr 는 코스를 바꿔도 유지 (4 시간 기다림을 코스 바꿈으로 못 건너뜀) */
  c->program = program; c->state = ST_IDLE; c->error = ERR_NONE; c->comp = 0; c->aux = 0; s_aux_hold = 0; c->warn_filter = 0;
  c->t_start = c->t_comp_change = c->t_dry_ok = c->t_cool = c->t_pause_comp = c->t_drum_phase = 0;
  c->drum_dir = 0; c->dis_trips = 0; c->hz = 0; c->t_confirm = 0; c->t_resume = 0; c->confirm_n = 0; c->soft_hp = 0; c->warm_done = 0; s_warm_t = 0; s_near_t = 0; s_amb_fan = s_amb_set = s_del_cap = s_run_hot = s_run_cap = s_run_res = 0; s_run_t = 0; s_aux_sum = 0; s_ww = 30000u; s_drop = 0; s_tch_t = s_rel_t = 0; s_slow = 0; s_ban = 0; s_dn = 0; s_hot_sum = 0; s_oil_low = s_oil_run = 0; s_oil_n = 0; c->ipm_fan = 0; s_v_low = 0; s_amb_lv = 0; s_pt_ms = 0; s_pt_wait = PT_UP_MS; s_pt_up_ms = 0; s_start_prev = 1; s_door_mis_ms = 0; s_mis_idle = 0; s_mis_open = 0; s_agree_ms = 0; s_fault_cool = 0; s_hps_ms = 0; s_hot = 0; s_damp = 0; s_comp_ran = hp_log.comp_hot; s_dry_ms = 0; s_t_prev = 0; s_tank_t = 0; s_hps2_ms = 0; s_ep = 0; s_ep_on = 0; s_ch_miss[0] = s_ch_miss[1] = 0; s_b_pend = 0; s_mis_run = 0; s_soft_n = 0; s_lost = s_lost_n = s_lost_pwr_n = 0; s_svc_test = 0; c->t_rpm_hi = 0; c->rpm_cap = 0; c->rpm_booked = 0; c->rpm_run_min = 0.0f; c->t_rpm_max = 0; c->warn_lint = 0; c->blow_only = 0;
  c->warn_sponge = hp_log.h04; c->blow_only = s_ntc_blow = 0; c->warn_lint = 0; s_fchk = 0; s_cb_i = 0; s_cb_t = 0; for (int k = 0; k < 6; k++) { s_cb_sum[k] = 0; s_cb_n[k] = 0; }
 
  c->t_in_limit = crs(program)->t_in;   // 드럼 입구 공기 상한 (옷감 보호)
  c->err_detail = ERRD_NONE; sus_take();
  if (hp_log.fire_lock) { c->state = ST_FAULT; c->error = ERR_FIRE; }
  else if (hp_log.hps_lock) { c->state = ST_FAULT; c->error = ERR_HP; c->err_detail = ERRD_HPS_STUCK; }
  else if (hp_log.shell_hot) { c->error = ERR_TIMEOUT; c->err_detail = ERRD_SHELL_HOT; }
  else if (hp_log.comp_trip) { c->error = ERR_TIMEOUT; c->err_detail = ERRD_COMP_TRIP; }   // E39: 전원을 껐다 켜도 본체 누름 전에는 남음
  else if (hp_log.comp_lock) { c->error = ERR_TIMEOUT; c->err_detail = hp_log.comp_sw ? ERRD_COMP_SWITCH : ERRD_COMP_STOPS; }   // E37 가열 잠금: 송풍만은 시작할 수 있음   // 12-26: 고압 스위치 잠금도 전원 재투입으로 안 풀림   // 12-25 서비스: 화재 잠금은 전원 재투입으로 안 풀림
}

static void comp_set(HpCtrl* c, uint8_t on, uint32_t t) {
  if (on == c->comp) return;
  if (on && hp_log.comp_hot && t - s_comp_off_ms < MIN_OFF_MS) return;
  if (on) { hp_log.comp_hot = 1; s_comp_ran = 1; }
  if (on && s_starts < 255u) s_starts++;
  if (on && (s_ctl_stop || !s_cst_n)) { s_ctl_stop = 0; s_cst[s_cst_i] = t; s_cst_i = (uint8_t)((s_cst_i + 1u) % CMP_HR_N); if (s_cst_n < CMP_HR_N) s_cst_n++; }
  c->comp = on; c->t_comp_change = t;
}

static uint32_t max_run_ms(uint8_t prog) {
  // 성능 12-26: 코스별 최대 시간 (예상 최악 x 1.25). 10 kg 점 표일 때만, 7 kg 은 240 분 그대로. 나머지 코스 (빠른 300, 셔츠 150, 수건 240, 이불 270, 울 120, 시간 240) 는 hp_region 코스가 생기면 같은 표로
  const uint32_t m0 = hp_param.hz_pts[0] <= 0.0f ? MAX_RUN_MS : crs(prog)->max_min * 60000u;
  // QA·성능 12-27: 고지대 (시작 때 89.9 kPa 이하) 면 표준 (10 kg 점 표) 460 분, 나머지 x 1.1. 덜 마른 채 끝나면 H07 (warn_damp) 그대로
  return !s_alt ? m0 : (hp_param.hz_pts[0] > 0.0f && m0 == MAX_RUN_PT_MS ? MAX_RUN_ALT_MS : m0 + m0 / 10u);
}
static uint32_t e19_cap_ms(uint8_t prog) { return (prog == PRG_DELICATE ? E19_TIMED_DEL_MIN : E19_TIMED_MIN) * 60000u; }
void hp_moist_link(uint8_t open) { s_moist_open = open == 1u; }
uint8_t hp_timed_check(void) { return s_timed_chk; }
static uint8_t s_aux_test = 0; void hp_aux_fan_test(uint8_t lv) { s_aux_test = lv; }   // 서비스 "보조 팬" 항목: 0 끔, 1 느린 단, 2 최대 (40판)
static uint8_t s_ipm_test = 0; void hp_ipm_fan_test(uint8_t on) { s_ipm_test = on ? 1 : 0; }
// 화면에 처음 보일 남은 시간 (분). 고정 값 둘 가운데 하나를 시작할 때 한 번 고름. 표시에만 씀: 끝 판정, 압축기·팬·드럼 속도, 필터 판정, 안내가 읽지 말 것. 실제 걸린 시간으로 고치지 말 것 (법률 12-28)
static float res_heat(uint32_t t) { const float h = s_run_res ? s_run_rk * expf(-(float)(t - s_res_t0) / RUN_RES_TAU) - RUN_RES_OFF : 0.0f; return h > 0.0f ? h : 0.0f; }
static int fan_wait(uint32_t t) { return s_run_res && s_run_cap && !s_run_hot && t - s_res_t0 < RUN_RES_MAX; }   // 40판: 방이 더워 보조 팬이 곧 켜질 것인데 앞 운전의 남은 열일까 봐 기다리는 중. 그동안 입구 한도로 멈춘 횟수로 젖은 채 끝내지 않음 (H05·H67). 팬을 켜는 조건은 안 바뀜 (방 온도와 시간뿐)
uint8_t hp_run_hot(void) { return s_run_hot; }
uint8_t hp_del_slow(const HpCtrl* c) { return c->program == PRG_DELICATE && s_run_hot && (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || c->state == ST_PAUSE_DOOR || c->state == ST_PAUSE_TANK); }
uint8_t hp_del_wait(const HpCtrl* c) { return c->program == PRG_DELICATE && c->state == ST_RUN && !s_del_set; }
uint8_t hp_fan_wait(uint32_t t) { return (uint8_t)fan_wait(t); }
uint16_t hp_del_held(const HpCtrl* c) { return !hp_del_slow(c) || s_del_cap ? 0u : s_run_late ? DEL_HELD_SHOW_MIN : DEL_HOT_SHOW_MIN; }
uint16_t hp_del_hot(const HpCtrl* c) { return c->program == PRG_DELICATE && s_del_cap && (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || c->state == ST_PAUSE_DOOR || c->state == ST_PAUSE_TANK) ? DEL_HOT_SHOW_MIN : 0u; }
uint8_t hp_oil_run(void) { return s_oil_run != 0; }
uint8_t hp_oil_stops(void) { return s_oil_n; }
uint8_t hp_more_dry(HpCtrl* c, uint8_t on) {   // hp_set_timed 처럼 코스를 고른 뒤 대기에서만. 기본 코스에만. 반환 = 지금 값
  if (on <= 1u && c->state == ST_IDLE) s_vdry = on && c->program == PRG_COTTON && !s_timed_ms; return s_vdry; }
uint8_t hp_is_more_dry(void) { return s_vdry; }
float hp_more_min(uint8_t prog, float dry_min) {   // 0 % 뒤 더 말리는 분. 전극이 끊겼으면 (E19) 안 더함
  const float m = s_moist_open ? 0.0f : s_vdry ? VDRY_ADD_MIN + VDRY_K * dry_min : crs(prog)->more_k * dry_min; return m > MORE_MAX_MIN ? MORE_MAX_MIN : m; }
uint8_t hp_is_timed(void) { return s_timed_ms != 0; }
uint16_t hp_timed_min(void) { return (uint16_t)(s_timed_ms / 60000u); }
uint16_t hp_set_timed(HpCtrl* c, uint16_t min) {
  if (c->state != ST_IDLE) return 0;
  uint32_t v = (uint32_t)min * 60000u, m = max_run_ms(c->program);
  if (m > TIMED_MAX_MIN * 60000u) m = TIMED_MAX_MIN * 60000u;
  if (s_moist_open && e19_cap_ms(c->program) < m) m = e19_cap_ms(c->program);
  s_timed_ms = v < m ? v : m; if (s_timed_ms) s_vdry = 0; return (uint16_t)(s_timed_ms / 60000u);
}
void hp_service_clear_comp(void) { hp_log.comp_end_run = hp_log.comp_sus = 0; hp_log.comp_lock = hp_log.comp_sw = 0; hp_log.comp_trip = hp_log.comp_trip_run = hp_log.shell_hot = hp_log.shell_hot_run = 0; }
int hp_service_comp_test(HpCtrl* c, uint8_t ok) { if (!ok || c->state != ST_IDLE) return 0; s_svc_test = 1; c->error = ERR_NONE; c->err_detail = ERRD_NONE; return 1; }
int hp_service_refrig_test(HpCtrl* c, uint8_t ok) { if (!hp_service_comp_test(c, ok)) return 0; s_svc_test = 2; return 1; }
void hp_service_abort(HpCtrl* c, uint32_t t) { if (c->comp) { c->comp = 0; c->hz = 0; s_comp_off_ms = t; hp_log.comp_hot = 1; } s_svc_test = 0; }
void hp_service_test_end(HpCtrl* c, uint32_t t) { if (s_svc_test && (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_PREHEAT)) { c->state = ST_COOL; c->t_cool = t; } }
static uint8_t u8(float v) { return v > 0.0f ? (v < 255.0f ? (uint8_t)(v + 0.5f) : 255) : 0; }
void hp_service_comp_replaced(void) { hp_service_clear_comp(); hp_log.comp_oc_n = 0; hp_log.comp_trip_n = hp_log.shell_hot_n = hp_log.shell_low_n = 0; hp_log.shell_ratio = 0; hp_log.shell_max = hp_log.trip_shell = hp_log.trip_dis = hp_log.trip_amb = 0; hp_log.comp_rec_i = 0; for (int k = 0; k < 5; k++) hp_log.comp_rec[k] = (CompRec){0}; }
void hp_comp_rec(uint8_t id, uint8_t why, float hz, float amp, float vbus) {
  static uint8_t last = 0; if (id != last) { last = id; if ((why & 0x80u) && hp_log.comp_oc_n < 65535u) hp_log.comp_oc_n++; }   // 같은 기록을 10번 보내므로 번호로 한 번만
  s_rec.why = why; s_rec.hz = u8(hz); s_rec.amp10 = u8(amp * 10.0f); s_rec.vbus = vbus > 0.0f ? (vbus < 999.0f ? (uint16_t)(vbus + 0.5f) : 999) : 0; s_rec_ok = 1; }
static void comp_end(HpCtrl* c, const HpIn* in, uint8_t det, uint32_t t) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; c->err_detail = det; s_damp = in->moist_pct > target_pct(c->program) + 2.0f; }
static void lost(HpCtrl* c, uint32_t t, uint8_t power) {
  if (!c->comp) { if (s_lost && power) s_lost = 2; return; }
  c->comp = 0; c->t_comp_change = t; s_comp_off_ms = t; hp_log.comp_hot = 1; s_lost = power ? 2 : 1; s_lost_t = t; s_rec_ok = 0; s_lost_hz = c->hz;
}
void hp_comp_lost(HpCtrl* c, uint32_t t) { lost(c, t, 0); }
void hp_comp_lost_power(HpCtrl* c, uint32_t t) { lost(c, t, 1); }
void hp_comp_supply(uint8_t off) { s_c15_off = off == 1u; }
static void rec_put(void) {
  if (!s_rec_ok) { s_rec.why = 0; s_rec.hz = u8(s_lost_hz); s_rec.amp10 = 0; s_rec.vbus = 0; }
  if (hp_log.comp_rec_i > 4u) hp_log.comp_rec_i = 0;
  hp_log.comp_rec[hp_log.comp_rec_i] = s_rec; hp_log.comp_rec_i = (uint8_t)((hp_log.comp_rec_i + 1u) % 5u);
}
void hp_comp_rep_check(void) { if (hp_log.comp_end_run >= LOST_REP_RUNS || hp_log.comp_trip_run >= TRIP_REP_RUNS || hp_log.shell_hot_run >= TRIP_REP_RUNS) hp_log.comp_lock = 1; }
static void end_run_n(void) { if (s_svc_test) return; if (hp_log.comp_end_run < 255u) hp_log.comp_end_run++; hp_comp_rep_check(); }
static void sus_take(void) { if (hp_log.comp_sus) { hp_log.comp_sus = 0; end_run_n(); } }   // 판정이 안 끝난 채 전원이 끊겼거나 취소하고 다시 시작함
void hp_shell(uint8_t fit, float t, uint8_t why) { s_shell_fit = fit == 1u; s_shell = t; s_shell_why = why; }
uint8_t hp_comp_must_off(const HpCtrl* c) { return (s_shell_fit && s_shell >= SHELL_SW_C) || (hp_log.comp_trip && c->state == ST_COOL && c->err_detail == ERRD_COMP_TRIP); }
static void shell_bad(HpCtrl* c, uint8_t why, uint32_t t) { hp_log.shell_why = why; s_trip_on = 0; if (c->comp) lost(c, t, 0); s_lost = 0; s_pre_on = 0; s_sh_off = 0; fault_soft(c, ERR_SENSOR, ERRD_NTC_SHELL, t); }
int hp_start_refuse(HpCtrl* c) {
  if (!s_shell_fit || (c->state != ST_IDLE && c->state != ST_DONE && c->state != ST_PAUSE_DOOR)) return 0;
  const uint8_t ps = c->state == ST_PAUSE_DOOR;   // 멈춰 둔 운전을 이을 수 없으면 거기서 끝냄
  if (isnan(s_shell)) { c->error = ERR_SENSOR; c->err_detail = ERRD_NTC_SHELL; hp_log.shell_why = s_shell_why; if (ps) c->state = ST_FAULT; return 1; }
  if (s_shell < COLD_C) { s_cold = 1; if (ps) { c->state = ST_IDLE; } c->err_detail = ERRD_COLD_ROOM; return 1; }   // 비교기가 추위를 끊김으로 보므로 자체 점검 (E44) 보다 먼저 H61
  if ((hp_log.shell_hot && s_shell >= SHELL_RESET_C) || s_shell >= SHELL_START_C) { c->error = ERR_TIMEOUT; c->err_detail = ERRD_SHELL_HOT; if (ps) c->state = ST_DONE; return 1; }
  if (c->error == ERR_SENSOR && c->err_detail == ERRD_NTC_SHELL) { c->error = ERR_NONE; c->err_detail = ERRD_NONE; }
  return 0;
}
// 압축기 보호가 끊음 (전장·QA·인증 12-27): 재시도 없이 끝냄. 모터 칩의 "멈춤" 알림이 없어도 15 V 로 스스로 앎. 예열 중에도 봄
static void trip_end(HpCtrl* c, const HpIn* in, uint8_t det, uint32_t t) {
  s_trip_on = 0; if (c->comp) lost(c, t, 0);
  s_lost = 0; rec_put(); hp_log.trip_shell = s_shell_fit ? s_sh_pk : NAN; hp_log.trip_dis = in->t_dis; hp_log.trip_amb = in->t_amb;
  if (det == ERRD_SHELL_HOT) { hp_log.shell_hot = 1; if (hp_log.shell_hot_n < 65535u) hp_log.shell_hot_n++; if (!s_svc_test && hp_log.shell_hot_run < 255u) hp_log.shell_hot_run++; prot_rep(0); }
  else { hp_log.comp_trip = 1; if (hp_log.comp_trip_n < 65535u) hp_log.comp_trip_n++; if (!s_svc_test && hp_log.comp_trip_run < 255u) hp_log.comp_trip_run++; }
  end_run_n();
  if (c->state == ST_PREHEAT) { s_pre_on = 0; c->state = ST_DONE; c->error = ERR_TIMEOUT; c->err_detail = det; } else comp_end(c, in, det, t);
}
static void trip_judge(HpCtrl* c, const HpIn* in, uint8_t door_ok, uint32_t t) {
  const uint8_t act = c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_PREHEAT, fit = s_shell_fit && !HB && !(hp_log.comp_lock && !s_svc_test), nan = fit && isnan(s_shell);
  if (!act) { s_trip_on = 0; s_sh_nan = s_sh_hot = s_sh_off = s_sh_win = 0; s_sh_pk = NAN; return; }
  if (fit && !nan) { if (!(s_shell < s_sh_pk) || t - s_sh_t > 10000u) { s_sh_pk = s_shell; s_sh_t = t; } if (s_shell > hp_log.shell_max) hp_log.shell_max = s_shell; }
  if (!nan) s_sh_nan = 0; else if (!s_sh_nan) s_sh_nan = t ? t : 1;
  if (!(fit && s_shell >= SHELL_SW_C)) s_sh_hot = 0; else if (!s_sh_hot) s_sh_hot = t ? t : 1;
  if (nan && t - s_sh_nan >= SHELL_NAN_MS) { shell_bad(c, s_shell_why, t); return; }
  { if (!(fit && !nan && c->comp && t - c->t_comp_change >= SHELL_OFF_RUN && s_shell < in->t_dis - 40.0f)) s_sh_off = 0; else if (!s_sh_off) s_sh_off = t ? t : 1; else if (t - s_sh_off >= SHELL_OFF_MS) { shell_bad(c, 3, t); return; } }
  if (!(fit && !nan && c->comp && t - c->t_comp_change >= SHELL_OFF_RUN && in->t_dis - in->t_amb >= 25.0f)) s_sh_win = 0;   // 기록만 (QA 12-27). 2분 창의 최고 비율, 그 가운데 가장 낮은 창
  else {
    const float r = 100.0f * (s_shell - in->t_amb) / (in->t_dis - in->t_amb);
    if (!s_sh_win) { s_sh_win = t ? t : 1; s_sh_wpk = r; } else if (r > s_sh_wpk) s_sh_wpk = r;
    if (t - s_sh_win >= SHELL_OFF_MS) {
      const uint8_t p = s_sh_wpk < 1 ? 1 : s_sh_wpk > 200 ? 200 : (uint8_t)(s_sh_wpk + 0.5f), was = hp_log.shell_ratio;
      if (!was || p < was) { hp_log.shell_ratio = p; if (p < SHELL_LOW_PCT && (!was || was >= SHELL_LOW_PCT) && hp_log.shell_low_n < 65535u) hp_log.shell_low_n++; }
      s_sh_win = 0;
    }
  }
  if (s_sh_hot && t - s_sh_hot >= SHELL_HOT_MS) { trip_end(c, in, ERRD_SHELL_HOT, t); return; }
  if (s_lost && s_rec_ok && (s_rec.why & 0x3Fu) == WHY_SLOWCUT && door_ok && in->hp_switch_ok) {   // 15 V 스위치가 붙어 있어도 앎. SD 는 몸통 비교기도 누르므로 까닭 11 만으로 E39 라 하지 않음
    if (nan) { s_lost = 0; return; }
    trip_end(c, in, fit && s_sh_pk >= SHELL_WHY_C ? ERRD_SHELL_HOT : ERRD_COMP_TRIP, t); return;
  }
  if (!s_c15_off || !door_ok || !in->hp_switch_ok) { s_trip_on = 0; return; }
  if (!s_trip_on) { if (!c->comp && !s_lost && !(c->state == ST_PREHEAT && s_pre_on)) return; s_trip_on = 1; s_trip_t = t; return; }
  if (t - s_trip_t < TRIP_CHK_MS) return;
  if (nan) { s_lost = 0; return; }   // 센서가 끊겨 비교기가 끊은 것: 위에서 곧 E51
  trip_end(c, in, fit && s_sh_pk >= SHELL_WHY_C ? ERRD_SHELL_HOT : ERRD_COMP_TRIP, t);
}
static void lost_judge(HpCtrl* c, const HpIn* in, uint8_t door_ok, uint32_t t) {
  if (!s_lost) return;
  if (!door_ok || !in->hp_switch_ok || (c->state != ST_RUN && c->state != ST_CONFIRM)) { s_lost = 0; return; }   // 문 열림·고압 스위치·다른 정지는 제 코드가 있음
  if (t - s_lost_t < LOST_CHK_MS) return;
  const uint8_t lw = s_rec_ok ? s_rec.why & 0x3Fu : 0, pwr = s_lost == 2 && !(lw >= 7u && lw <= 10u); s_lost = 0;   // 전류 보호 (까닭 7~10) 가 끊은 것은 입력이 낮았어도 전원 탓으로 보지 않음 (인증 12-27)
  if (!pwr && (isnan(in->t_hs) || in->t_hs >= HS_KNOWN_C)) return;
  rec_put();
  if (pwr) {
    if (hp_log.comp_lost_pwr_n < 65535u) hp_log.comp_lost_pwr_n++;
    if (++s_lost_pwr_n > LOST_PWR_MAX) comp_end(c, in, ERRD_POWER_UNSTABLE, t);
  } else {
    if (hp_log.comp_lost_n < 65535u) hp_log.comp_lost_n++;
    const uint8_t w = s_rec_ok ? s_rec.why & 0x3Fu : 0;
    if (w == 1u || w == 3u || w == 4u || w == 7u || (s_rec_ok && (s_rec.why & 0x80u))) s_lost_ret++;   // comp_guard.h CS_OC (다른 까닭과 겹친 것 포함), CS_STALL, CS_START, 느린 과부하 (comp_prot.h)
    if (++s_lost_n >= LOST_MAX || s_lost_ret >= LOST_RET_MAX) { comp_end(c, in, ERRD_COMP_STOPS, t); end_run_n(); }
  }
}
void hp_step(HpCtrl* c, const HpIn* in, HpOut* o) {
  uint32_t t = in->t_ms;
  if (hp_refc_on() && !hp_log.fire_lock && !(c->state == ST_FAULT && c->error == ERR_FIRE)) {   // E31: 불꽃이 날 수 있는 것은 모두 세우고 바깥 공기만 바꿈. 화재 (E50) 는 이보다 먼저: 바람을 넣지 않음
    if (c->comp || s_refc_hot) { c->comp = 0; s_refc_hot = 0; s_comp_off_ms = t; hp_log.comp_hot = 1; }
    c->hz = 0; c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_REFC; c->aux = 2; c->drum_dir = 0; c->ipm_fan = 0; s_pre_on = 0; s_fault_cool = 0;
    if (!isnan(in->t_drum_out) && in->t_drum_out > FIRE_C) { c->error = ERR_FIRE; c->err_detail = 0; c->aux = 0; hp_log.fire_trips++; hp_log.fire_lock = 1; }
    memset(o, 0, sizeof *o); o->aux_fan = c->aux; o->state = c->state; o->error = c->error; o->err_detail = c->err_detail; o->buzzer = 1; o->alarm_fire = c->error == ERR_FIRE;
    return;
  }
  uint8_t comp_was = c->comp;
  s_press_bad = in->press_bad ? 1 : 0;
  int sensor_bad = isnan(in->t_drum_in) || isnan(in->t_cond) || isnan(in->t_dis) || isnan(in->t_drum_out);   /* t_amb 고장은 보조 팬 보통 단계로만 (치명 아님) */
  int active = (c->state == ST_RUN || c->state == ST_CONFIRM);
  uint8_t fin = hp_log.reed_fault ? 255 : in->filter_in;   // 스위치 고장이면 센서 없음으로 물러남 (매 기동 알림)
  if (fin == 0 && in->door_closed && (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL)) hp_log.reed_fault = 1;   // 문 닫힌 운전 중 "빠짐" = 스위치 고장
  const uint32_t max_run = max_run_ms(c->program);
  if (s_t_prev && (c->state == ST_RUN || c->state == ST_CONFIRM)) s_dry_ms += t - s_t_prev;
  s_t_prev = t ? t : 1;
  const uint32_t slow_chk = hp_param.hz_pts[0] > 0.0f ? SLOW_CHECK_MS / 7u * 10u : SLOW_CHECK_MS;   // 10 kg 은 약 129 분에 판단
  // ---- 문 두 채널 교차 확인과 시작 에지
  uint8_t d1 = in->door_closed ? 1 : 0, d2 = door2_closed(d1, in->door2);   // 254 = 홀 전원 꺼짐·안정 전 (인증 12-26: 열림으로 읽고, 열림을 봤다고 세지 않음)
  uint8_t door_ok = d1 && d2;                 // 하드웨어와 같은 논리: 어느 하나라도 열림이면 열림
  uint8_t b_unk = in->door2 == 254;   // 홀 꺼짐: 불일치·여닫음 횟수에 넣지 않음
  if (d1 != d2 && !b_unk) { if (s_door_mis_ms == 0) { s_door_mis_ms = t ? t : 1; s_mis_run = (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL); } }
  else s_door_mis_ms = 0;
  s_door_seen_open |= (uint8_t)((d1 ? 0 : 1) | ((d2 || in->door2 == 254) ? 0 : 2));   // 인증 12-26: 채널마다 "열림" 을 따로 봐야 함 (한 채널이 붙은 채 짧게 여닫은 경우)
  if (b_unk) { }
  else if (!door_ok) { if (!s_ep_on) { s_ep_on = 1; s_ep = 0; } s_ep |= (uint8_t)((d1 ? 0 : 1) | (d2 ? 0 : 2)); }
  else if (s_ep_on && d1 == d2) {   // 여닫음 한 번 끝
    s_ep_on = 0;
    if (in->door2 != 255 && in->door2 != 254) for (int k = 0; k < 2; k++) {
      if (s_ep & (1 << k)) { s_ch_miss[k] = 0; if (k == 1) s_b_pend = 0; } else if (k == 1) s_b_pend = 1; else if (s_ch_miss[k] < 255u) s_ch_miss[k]++;   // B: 문을 살짝만 연 것일 수 있어 여기서는 안 셈
      if (s_ch_miss[k] >= DOOR_MIS_N && c->state != ST_FAULT) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_DOOR_MISMATCH; }
    }
  }
  uint8_t start_edge = (in->start_pressed && !s_start_prev && door_ok) ? 1 : 0;
  s_start_prev = in->start_pressed ? 1 : 0;
  if (start_edge && s_b_pend) {   // 살짝 열었다 닫고 누름: 시작은 아래에서 거부 + "문을 활짝 열었다 닫으세요". 안내 뒤에도 되풀이되면 (3 회) 홀이 닫힘으로 붙은 것 -> E29
    s_b_pend = 0; if (s_ch_miss[1] < 255u) s_ch_miss[1]++;
    if (s_ch_miss[1] >= DOOR_MIS_N && c->state != ST_FAULT) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_DOOR_MISMATCH; }
  }
  if (s_door_mis_ms && t - s_door_mis_ms >= 2000u && c->state != ST_FAULT) {   // 2 s 넘게 두 채널이 다름
    if (!s_mis_run || (!d1 && d2)) {   // 인증·전장 12-26: 운전 중이라도 걸쇠만 열림 = 문을 살짝 연 것일 수 있음 (홀은 문 끝 20 mm 까지 닫힘) -> 이미 멈췄으니 잠그지 않고, 두 채널이 함께 열림을 볼 때까지 시작 거부. 홀만 열림은 전처럼 잠금
      // QA 12-26: 대기 중 (문을 살짝 연 채 등) 은 잠그지 않음: 시작 거부 + 문 안내, 3 회 이어지면 서비스 고장
      if (!s_mis_idle) { s_mis_idle = 1; s_mis_open = 0; if (hp_log.door_mis_n < 255u) hp_log.door_mis_n++; }
      c->err_detail = ERRD_DOOR_MISMATCH;
      /* QA 12-26: 대기 중 불일치는 기록만 (3 회 잠금 없앰). 대신 채널별 3 회 못 봄이면 E29 */
    } else { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_DOOR_MISMATCH; }   // 운전·일시정지 중 불일치는 잠금
    
  }
  if (s_mis_idle) {   // 풀림: 두 채널이 함께 "열림" 을 본 뒤 함께 "닫힘" 으로 2 s 이상
    if (!d1 && !d2) s_mis_open = 1;
    if (d1 == d2) { if (s_agree_ms == 0) s_agree_ms = t ? t : 1; } else s_agree_ms = 0;
    if (s_mis_open && door_ok && s_agree_ms && t - s_agree_ms >= 2000u) { s_mis_idle = 0; s_mis_open = 0; if (c->err_detail == ERRD_DOOR_MISMATCH) c->err_detail = ERRD_NONE; }
    else start_edge = 0;
  }
  if (c->state == ST_IDLE && start_edge && s_door_seen_open != 3) { c->err_detail = ERRD_DOOR_NO_OPEN; start_edge = 0; }   // 문 열림을 못 봤으면 센서 붙음 의심 -> 시작 거부 (문을 열었다 닫으면 풀림)
  // 더운 방에서 덜 마르고 끝난 안내 (H05·H06): 자동 꺼짐과 정전 뒤에도 남음. 지우는 것은 app 이 hp_hot_ack 로 (켜진 화면에서 버튼·문), 또는 새 시작
  if ((c->state == ST_IDLE || c->state == ST_DONE) && (hp_log.hot_note & 15u)) { s_hot_end = hp_log.hot_note & 15u; s_hot = hp_log.hot_note >> 4; }
  if (c->state == ST_IDLE && start_edge && fin == 0) c->warn_lint = 2;   // 필터 없이 압축기·팬 안 돌림
  else if (c->state == ST_IDLE) {
    if (start_edge && !in->hp_switch_ok) { c->state = ST_FAULT; c->error = ERR_HP; start_edge = 0;
      if (s_comp_ran) { c->err_detail = ERRD_HPS_STUCK; hp_log.hp_switch_trips++; hp_log.hps_lock = 1; }   // 압축기가 뜨거운 채 정전된 뒤 열려 있음 = 압력 열림 (E35, 전장 12-26)
      else c->err_detail = ERRD_HPS_WIRING; }   // 처음부터 열림 = 스위치·배선 (E36)
    if (start_edge && (s_cold || cold_any(in))) { s_cold = 1; c->err_detail = ERRD_COLD_ROOM; start_edge = 0; }   // H61 시작 거부 (펌프 확인을 마칠 때까지)
    if (start_edge && isnan(in->t_hs)) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = C_NTC_IPM; start_edge = 0; }   // E18
    if (start_edge && s_moist_open && !s_timed_ms && !s_svc_test) { c->err_detail = ERRD_MOIST; start_edge = 0; }   // E19: 자동 코스 거부, 시간 건조만 (QA 12-26). H61·E18 이 먼저
    if (s_hot_blk && (!door_ok || in->t_amb < DEL_ROOM_OK)) { s_hot_blk = 0; if (c->err_detail == C_DELICATE_HOT) c->err_detail = ERRD_NONE; }
    if (start_edge) {   // 섬세: 방이 38 °C 를 넘으면 시작하지 않고 안내 (QA·마케팅 12-27). 방 온도는 아래와 같은 규칙 (이어 돌리면 낮은 쪽)
      // 35판: 운전 중에 센서 값을 따라 올라가는 s_room 대신 시작할 때 읽은 값 (s_room0) 과 견줌. 방 35 °C, 센서 +3 K, 운전 중 데워짐 +4 K 가 겹쳐도 다음 섬세가 막히지 않음
      const float r = room_rested(t) || hp_log.aux_bad || isnan(s_room0) || in->t_amb < s_room0 ? in->t_amb : s_room0;
      s_hot_blk = c->program == PRG_DELICATE && !s_svc_test && r > (s_hot_blk ? DEL_ROOM_OK : DEL_ROOM_MAX);
      // 35 °C 이하 방에서 앞 운전의 열 때문에 막히면 안 됨 (법률): 60분 안이면 앞 운전의 시작 값과 견준 낮은 쪽 (r). 그 값이 없으면 (정전, 60분 뒤) 기계가 식어 있을 때만 막음. 못 믿을 때는 시작시키고 아래의 더운 방 끝내기에 맡김
      const uint8_t known = !room_rested(t) && !hp_log.aux_bad && !isnan(s_room0);
      if (s_hot_blk && !known && (in->t_cond > in->t_amb + 2.0f || in->t_dis > in->t_amb + 3.0f)) s_hot_blk = 0;
      if (s_hot_blk) { start_edge = 0; c->err_detail = C_DELICATE_HOT; }
    }
    const uint8_t rm_known = !room_rested(t) && !hp_log.aux_bad && !isnan(s_room0);   // 60분 안이고 앞 운전의 시작 값이 있음: 아래에서 낮은 쪽을 씀
    if (start_edge) { s_cst_n = s_cst_i = s_starts = s_ctl_stop = 0;   /* 시간당 횟수는 한 운전 안에서 셈 (문·물통·정전 뒤 이어 돌기 포함). 사람이 새로 시작한 것은 최소 정지 3분만 */ s_in_trip = 0; s_hot_end = s_cyc_end = 0; hp_log.hot_note = 0; s_rm_n = s_rm_i = s_rm_k = 0; s_rm_s = 0; s_rm_t = t; sus_take(); s_timed_chk = 0; s_alt = in->high_alt == 1; /* 255 = 모름 -> 평지 */ s_door_seen_open = 0; c->err_detail = ERRD_NONE; s_damp = 0; s_dry_ms = 0; s_lost = s_lost_n = s_lost_pwr_n = s_lost_ret = s_trip_on = 0; hp_log.shell_max = 0; hp_log.shell_ratio = 0; if (hp_body_only()) { hp_log.comp_trip = hp_log.shell_hot = 0; if (c->error == ERR_TIMEOUT) c->error = ERR_NONE; }   /* 예약·원격은 rl78_app 이 앞에서 막으므로 여기는 본체 누름만 */
      if (room_rested(t) || hp_log.aux_bad || isnan(s_room0) || in->t_amb < s_room0) s_room0 = in->t_amb;
      if (room_rested(t) || hp_log.aux_bad /* E27: 팬이 안 돌면 낮은 쪽을 쓰지 않음 (QA) */ || isnan(s_room) || in->t_amb < s_room) s_room = in->t_amb;
      const float am0 = hp_log.amb_start;   // 저장된 앞 운전의 시작 방 온도. 시계가 없어 언제인지는 모르지만, 기계가 아직 따뜻하면 얼마 안 된 것 (인증 74절: 건조 직후 전원을 뽑았다 꽂음)
      s_amb_fan = s_amb_set = 0;   // 앞 운전의 방 온도로 켜 둔 것을 이어받지 않음
      // 앞 운전의 남은 열로 서늘한 방에서 헛걸리지 않게 (법률 12-28): 앞 운전의 시작 값이 없는데 (정전, 60분 뒤) 응축기나 토출관이 아직 따뜻하면 센서도 데워졌을 수 있으므로 안 걺. 이때도 45 °C 감속과 정지는 그대로
      s_del_cap = s_del_set = 0; s_del_rm = s_room; s_run_hot = s_run_cap = s_run_res = s_run_late = 0; s_run_t = 0; s_prev_hot = am0 > AMB_FAN_ON; s_del_ok = rm_known || !(in->t_cond > in->t_amb + 2.0f || in->t_dis > in->t_amb + 3.0f) || am0 > AMB_FAN_ON;   // 판단은 아래 보조 팬과 같은 자리 (바람이 약 30초 돈 뒤 압축기가 켜질 때) 에서 한 번. 여기서는 판단해도 되는지만 봄
      hp_log.amb_start = isnan(in->t_amb) ? in->t_amb : s_room; hp_log.amb_max = in->t_amb;   
      s_hot = (!isnan(in->t_amb) && s_room > 35.0f) ? 5 : 0; if (s_hot) hp_log.hot5_n++;
      if (fin == 255) c->warn_lint = hp_log.reed_fault ? 1 : 0;
      else {
        c->warn_lint = 0;   // 12-26: 필터를 뺀 기록으로 경고·송풍만 하지 않음 (법률·QA)
      }
      c->blow_only = s_ntc_blow = 0; s_cb_i = 0; s_cb_t = 0; for (int k = 0; k < 6; k++) { s_cb_sum[k] = 0; s_cb_n[k] = 0; }
      s_slow_log = 0;
      if (hp_log.h09_pend) { s_fchk = 1; s_fchk_t = t; s_fchk_sum = 0; s_fchk_n = 0; s_fchk_max = 0;  } else s_fchk = 0;   /* QA 12-26: 기준이 없어도 재확인 (최고 회전수에 붙는지만) */ c->state = ST_RUN; c->t_start = t; c->t_resume = t; c->t_drum_phase = t; c->drum_dir = 1; c->t_comp_change = 0;
      s_cold_start = 0; s_cs_t = 0;
      s_gap_rest = !s_act ? 65535u : (t - s_act_t) / 60000u > 65534u ? 65534u : (uint16_t)((t - s_act_t) / 60000u); s_gap_t = t ? t : 1;
      if (!HB && !(hp_log.comp_lock && !s_svc_test) /* 가열 잠금이면 압축기를 안 쓰므로 기다리지 않음 */ && !isnan(in->t_dis) && pre_need(in, t, in->preheat_ok)) { c->state = ST_PREHEAT; s_pre_t = t; s_pre_on = in->preheat_ok ? 1 : 0; c->drum_dir = 0; } }
  }
  // ---- 12-26 예열 대기 (ST_PREHEAT): 문 열면 취소 (새 누름 필요), 센서 고장, 다시 추워지면 H61
  if (c->state == ST_PREHEAT) {
    if (!door_ok) { c->state = ST_IDLE; s_pre_on = 0; }
    else if (sensor_bad) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = isnan(in->t_drum_out) ? ERRD_NTC_DRUM_OUT : isnan(in->t_drum_in) ? ERRD_NTC_DRUM_IN : isnan(in->t_cond) ? ERRD_NTC_COND : ERRD_NTC_DIS; s_pre_on = 0; }
    else if (isnan(in->t_hs)) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = C_NTC_IPM; s_pre_on = 0; }
    else if (cold_any(in)) { c->state = ST_IDLE; s_cold = 1; c->err_detail = ERRD_COLD_ROOM; s_pre_on = 0; }
    else if (s_moist_open && !s_timed_ms && !s_svc_test) { c->state = ST_IDLE; c->err_detail = ERRD_MOIST; s_pre_on = 0; }   // 기다리는 동안 끊김: 압축기가 아직 안 돌았으므로 바로 대기로
    else {
      if (s_pre_on && (t - s_pre_t >= PRE_MAX_MS || !in->preheat_ok)) s_pre_on = 0;   // 상한이나 예열 금지 -> 예열 없는 길로 계속 기다림
      if (!pre_need(in, t, s_pre_on)) { c->state = ST_RUN; c->t_start = t; c->t_resume = t; c->t_drum_phase = t; c->drum_dir = 1; c->t_comp_change = 0; s_pre_on = 0; s_cold_start = 1; s_cs_t = 0; }
    }
  }
  // ---- 12-26 추위 풀림 뒤 펌프 확인 (대기), 물받이 수위
  if (c->state == ST_IDLE || c->state == ST_DONE) {
    if (isnan(in->t_hs)) { if (!s_ipm_nan) { s_ipm_nan = 1; if (hp_log.svc_ipm_nan < 65535u) hp_log.svc_ipm_nan++; } } else s_ipm_nan = 0;   // 대기 중엔 기록만
    if (s_cold && !cold_any(in) && !in->tank_full) {
      if (!s_pchk && (!s_pchk_t || t - s_pchk_t >= PCHK_RETRY_MS)) { s_pchk = 1; s_pchk_t = t ? t : 1; }
      if (s_pchk && t - s_pchk_t >= SUMP_PUMP_MS) {
        s_pchk = 0;
        if (in->sump_hi == 1) { if (++s_cold_fail >= 2) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = C_PUMP_JAM; s_cold = 0; s_cold_fail = 0; } }
        else { s_cold = 0; s_cold_fail = 0; s_pchk_t = 0; s_cold_clr = t ? t : 1; if (c->err_detail == ERRD_COLD_ROOM) c->err_detail = ERRD_NONE; }
      }
    } else if (s_cold) { s_pchk = 0; s_pchk_t = 0; }   // 다시 추워짐: 확인은 풀린 뒤 처음부터
  }
  // 물통이 가득이거나 빠져 있으면 펌프를 안 돌리므로 (아래) 물받이가 높아도 고장으로 세지 않음. 물통을 끼우면 처음부터 셈
  if (s_wblk && in->tank_full) s_wblk = 2;
  if (s_wblk == 2 && !in->tank_full) { s_wblk = 0; s_pp_n = 0; }
  if (in->sump_hi == 1 && !in->tank_full && !s_wblk) { if (!s_sump_t) s_sump_t = t ? t : 1; } else { s_sump_t = 0; if (!s_sump_lo) s_sump_lo = t ? t : 1; const uint8_t more = in->sump_hi == 0 && !in->tank_full && !s_wblk && t - s_sump_lo < PUMP_LVL_MS; if (!(s_sump == 1 && more)) s_sump = 0; if (!(s_sump_idle == 1 && more)) s_sump_idle = 0; }
  if (in->sump_hi == 1) s_sump_lo = 0;
  // 넘침 쪽 2차 감지 (QA 필수 12-27): 젖으면 1초 뒤 바로 압축기 정지, 펌프 (최대 60초), 송풍 식힘, E21
  if (s_sump2 != 1) s_s2_t = 0; else if (!s_s2_t) s_s2_t = t ? t : 1;
  // 물통 가득·물 막힘으로 이미 멈춘 동안은 증발기에서 떨어지는 물로도 젖음: H02 안내를 유지. 이어 돌린 뒤 60초는 펌프가 퍼내기를 기다림 (압축기는 끔)
  const uint8_t s2_wait = c->state == ST_PAUSE_TANK || (c->state == ST_RUN && s_s2_was && t - c->t_resume < SUMP_PUMP_MS);
  if (!s_s2_t) { if (c->state != ST_PAUSE_TANK) s_s2_was = 0; } else if (c->state == ST_PAUSE_TANK) s_s2_was = 1;
  if (s_s2_t && !s2_wait && t - s_s2_t >= 1000u && !s_fault_cool && c->state != ST_FAULT && c->error != ERR_FIRE) {
    if (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || c->state == ST_PAUSE_TANK) { fault_soft(c, ERR_SENSOR, C_PUMP_JAM, t); c->comp = 0; c->hz = 0; c->t_comp_change = t; }
    else { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = C_PUMP_JAM; }
  }
  { uint8_t sump_lv = s_sump_t && t - s_sump_t >= 1000u, sump_on = s_sump_t && t - s_sump_t >= SUMP_FILT_MS;
    uint8_t cold_win = s_cold_clr && t - s_cold_clr < COLD_WIN_MS;
    if (c->state == ST_IDLE || c->state == ST_DONE) {
      if (sump_on && !s_cold && cold_any(in)) { s_cold = 1; s_pchk_t = 0; c->err_detail = ERRD_COLD_ROOM; }   // 추울 때 물받이가 높으면 얼었을 수 있음: 바로 안 돌리고 풀린 뒤 끊어 돌림 (QA 12-27)
      if (sump_on && !s_sump_idle && !s_pchk && !s_cold) { s_sump_idle = 1; s_sump_p = t; }   // 한 번 펌프를 돌려 봄
      if (s_sump_idle == 1 && t - s_sump_p >= SUMP_PUMP_MS) {
        s_sump_idle = 2;   // 같은 높음에 한 번만
        if (cold_win) { s_cold = 1; c->err_detail = ERRD_COLD_ROOM; if (++s_cold_fail >= 2) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = C_PUMP_JAM; s_cold = 0; s_cold_fail = 0; } }
        else { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = C_PUMP_JAM; }
      }
    } else if (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || c->state == ST_PAUSE_TANK || c->state == ST_PAUSE_DOOR) {
      if (sump_lv && !s_sump) {
        s_sump = 1; s_sump_p = t;
        if (pump_mark(t) && !s_fault_cool && !cold_win && c->state != ST_COOL) { water_block(c, t); s_sump = 0; s_sump_t = 0; }   // 펌프가 도는 동안만 내려갔다가 되돌아옴
      }
      if (s_sump == 1 && t - s_sump_p >= SUMP_PUMP_MS) {
        s_sump = 2;
        if (s_fault_cool) { }   // 이미 고장 식힘 중
        else if (cold_win) { s_cold = 1; if (++s_cold_fail >= 2) { fault_soft(c, ERR_SENSOR, C_PUMP_JAM, t); s_cold = 0; s_cold_fail = 0; } else fault_soft(c, ERR_NONE, ERRD_COLD_ROOM, t); }
        else if (c->state != ST_COOL) { water_block(c, t); s_sump = 0; s_sump_t = 0; }   // QA 12-27: 물통 가득과 같게 (H02). 통을 비워 끼운 뒤에도 그러면 E21
        else fault_soft(c, ERR_SENSOR, C_PUMP_JAM, t);
      }
    }
  }
  if (c->error != ERR_FIRE && !isnan(in->t_drum_out) && in->t_drum_out > FIRE_C) {   // 인증 12-26: 전원이 있으면 모든 상태 (대기·고장 정지·정전 복귀 뒤 포함) 감시
    c->state = ST_FAULT; c->error = ERR_FIRE; hp_log.fire_trips++; hp_log.fire_lock = 1;   // 잠금 (EEPROM): 서비스 점검 뒤 hp_service_clear_fire 로만 풀림
  }
  if (c->state != ST_IDLE && c->state != ST_FAULT && !isnan(in->t_hs) && in->t_hs > 105.0f) {
    c->state = ST_FAULT; c->error = ERR_IPM; hp_log.ipm_trips++;   // 팬 고장 대비 마지막 보호
  }
  if (c->state == ST_CREASE && (!door_ok || start_edge || !s_cr_set || t - s_cr_t >= CREASE_MAX_MS)) c->state = ST_DONE;   // 문을 열거나 시작을 누르면 끝 (멈춤이 아니라 끝남: 문을 닫아도 다시 안 돎)
  if (c->state != ST_IDLE && c->state != ST_DONE && c->state != ST_FAULT && c->state != ST_PREHEAT) {
    if (s_fault_cool) { if (!door_ok) c->state = ST_FAULT;
      else if (isnan(in->t_drum_out)) { c->state = ST_FAULT; c->err_detail = ERRD_NTC_DRUM_OUT; } }   // 인증 12-26: 식힘 중 화재 감지를 잃으면 바로 전부 끔   // 식힘 중 문을 열면 (빨래 꺼냄) 바로 멈춤
    else if (sensor_bad) {
      if (isnan(in->t_drum_out)) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_NTC_DRUM_OUT; }   // 화재 감지를 잃음: 송풍 없이 바로 멈춤
      else fault_soft(c, ERR_SENSOR, isnan(in->t_drum_in) ? ERRD_NTC_DRUM_IN : isnan(in->t_cond) ? ERRD_NTC_COND : ERRD_NTC_DIS, t); }
    else if (c->state != ST_PAUSE_DOOR && door_ok && in->mot_fault == ERRD_BLOWER) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_BLOWER; }   // 전장 12-26: 바람이 없으면 식힘도 못 함 -> 압축기부터 전부 끔
    else if (c->state != ST_PAUSE_DOOR && door_ok && in->mot_fault >= ERRD_BELT && in->mot_fault <= ERRD_DRUM_MOTOR) fault_soft(c, ERR_SENSOR, in->mot_fault, t);   // 드럼이 안 돌면 가열을 끄고 송풍만으로 식힘
    else if (!door_ok && c->state == ST_COOL && c->error == ERR_TIMEOUT && (c->err_detail == ERRD_COMP_STOPS || c->err_detail == ERRD_COMP_TRIP || c->err_detail == ERRD_SHELL_HOT || c->err_detail == ERRD_POWER_UNSTABLE || c->err_detail == ERRD_MOIST)) c->state = ST_DONE;   // E37·H38 로 끝난 운전: 식힘 중 문을 열면 거기서 끝 (이어서 가열하지 않음)
    else if (!door_ok && c->state != ST_PAUSE_DOOR) { c->state = ST_PAUSE_DOOR; }
    else if (door_ok && c->state == ST_PAUSE_DOOR && (in->tank_full || s_wblk)) { c->state = ST_PAUSE_TANK; s_tank_t = 0; }
    else if (door_ok && c->state == ST_PAUSE_DOOR && start_edge && s_door_seen_open != 3) { c->err_detail = ERRD_DOOR_NO_OPEN; }   // 한 채널이 열림을 못 봄 -> 문을 다시 열었다 닫아야 함
    else if (door_ok && c->state == ST_PAUSE_DOOR && start_edge) { c->err_detail = ERRD_NONE; s_door_seen_open = 0; c->state = ST_RUN; c->t_dry_ok = 0; c->t_resume = t; }   // 닫힌 뒤 새 누름만
    if ((c->state == ST_RUN || c->state == ST_CONFIRM) && in->tank_full) { c->state = ST_PAUSE_TANK; s_tank_t = t ? t : 1; hp_log.tank_why = TW_FULL; }
    if (c->state == ST_PAUSE_TANK && !in->tank_full && !s_wblk && door_ok && start_edge) { c->state = ST_RUN; c->t_resume = t; }   // 물통 비운 뒤에도 새 누름만
  }
  trip_judge(c, in, door_ok, t); lost_judge(c, in, door_ok, t);
  if (s_svc_test || c->state == ST_COOL || c->state == ST_DONE || c->state == ST_FAULT) hp_log.comp_sus = 0;   // 제 코드로 끝났거나 (E37·E39·E49 는 이미 셈) 정상으로 끝남
  else if (in->v_in >= SUS_V_MIN && ((s_lost == 1 || s_trip_on) && door_ok && in->hp_switch_ok)) hp_log.comp_sus = 1;   // 멈춘 순간. NaN 이면 거짓
  else if (!s_lost && !s_trip_on && (!s_lost_ret && !s_lost_n || (c->comp && t - c->t_comp_change >= SUS_OK_MS))) { if (c->state != ST_IDLE) hp_log.comp_sus = 0; }
  if (s_moist_open && !s_timed_ms && !s_svc_test && (c->state == ST_RUN || c->state == ST_CONFIRM)) { comp_end(c, in, ERRD_MOIST, t); s_damp = 1; }   // E19 운전 중: 식힘 뒤 끝냄. 읽은 수분은 못 믿으므로 덜 마름으로 기록
  if (s_svc_test && (!door_ok || c->state == ST_DONE || c->state == ST_FAULT)) s_svc_test = 0;
  if (s_svc_test && (c->state == ST_RUN || c->state == ST_CONFIRM) && t - c->t_start >= SVC_TEST_MS) { c->state = ST_COOL; c->t_cool = t; }
  // ---- 압축기
  uint8_t want = 0;
  active = (c->state == ST_RUN || c->state == ST_CONFIRM);
  if (active) {
    want = c->comp;
    if (c->comp && in->t_cond >= (hp_param.hz_pts[0] > 0.0f ? SOFT_HP_PT_C : SOFT_HP_C)) { if (s_soft_n < 255u) s_soft_n++; c->soft_hp = 1; if (hp_param.hz_pts[0] > 0.0f) { if (s_soft_n >= 2u || t - c->t_comp_change >= HOT_LATE_MS) { s_drop = 2; c->warm_done = 1; } else if (!s_drop) s_drop = 1; s_slow = 1; s_rel_t = 0; } c->comp = 0; c->t_comp_change = t; want = 0; hp_log.soft_hp_trips++; }   // SW 고압 제한: 고장 횟수에 넣지 않음
    if (hp_param.hz_pts[0] > 0.0f && s_soft_n >= SOFT_HP_MAX) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; c->err_detail = hp_log.cyc_end_n ? C_SHORT_CYCLE : ERRD_SOFT_HP_END; s_cyc_end = 1; if (hp_log.soft_end_n < 65535u) hp_log.soft_end_n++; s_damp = 1; }   /* 더운 방이면 H05/H06 이 먼저 보임 */   // QA 12-26: SW 고압 5 회. 더운 방이 아니면 H04 (바닥 필터·열교환기 보풀), 더운 방이면 H05/H06
    if (c->soft_hp && in->t_cond <= SOFT_HP_RE_C) c->soft_hp = 0;
    // 12-26 인증 확정: 26 bar 스위치는 수동 복귀. 압축기 운전 중 0.5 s 열림이면 그 자리에서 잠금 (압축기는 하드웨어가 이미 끊음), 직전 상태 기록
    uint8_t comp_recent = c->comp || s_comp_ran || (c->t_comp_change && t - c->t_comp_change < HPS_POST_MS);   // 같은 순간 과열·응축 문턱으로 먼저 꺼져도 압력 열림으로 봄
    if (comp_recent && !in->hp_switch_ok) {
      if (s_hps_ms == 0) s_hps_ms = t ? t : 1;
      if (t - s_hps_ms >= HPS_OPEN_MS) {
        hp_log.hp_switch_trips++; hp_log.hps_lock = 1; hp_log.hps_tc = in->t_cond; hp_log.hps_hz = c->hz; hp_log.hps_aux = c->aux;
        fault_soft(c, ERR_HP, ERRD_HPS_STUCK, t); want = 0; s_hps_ms = 0;
      }
    } else s_hps_ms = 0;
    const int in_hot = in->t_drum_in >= c->t_in_limit && (t - c->t_comp_change >= CMP_ON_MS || in->t_drum_in >= c->t_in_limit + CMP_IN_OVER);
    int trip = (in->t_dis >= DIS_TRIP_C) || in_hot;
    if (c->state == ST_COOL) { want = 0; }
    else if (c->comp && trip) {
      want = 0;
      if (in->t_dis >= DIS_TRIP_C) c->dis_trips++; else if (s_in_trip < 255u) s_in_trip++;
      s_ctl_stop = 1;
      if (c->dis_trips == 3 && hp_log.svc_dis3_n < 65535u) hp_log.svc_dis3_n++;   // QA 12-26: 토출 과열 3회는 서비스 기록만 (고객 H01 아님, 더운 방·큰 젖은 빨래에서 거짓 H01)
      c->comp = 0; c->t_comp_change = t;
      if (c->dis_trips >= 6) { fault_soft(c, ERR_HP, ERRD_DIS_OVERHEAT, t); prot_rep(1); }   // 40판: 보호 정지 반복 (법률·인증 94절): 토출 보호 한도 횟수만 셈. 까닭을 판정·표시·기록하지 않고 보조 팬도 안 돌림. 더운 방 안내 (H05·H06) 가 켜진 운전은 안 셈
    } else if (!c->comp && !c->soft_hp && in->t_drum_in < c->t_in_limit - 4.0f && in->t_dis < DIS_TRIP_C - 15.0f && in->hp_switch_ok
               && t - c->t_resume >= STAGGER_MS && cmp_hr_ok(t)
               && !(s_run_res && s_in_trip && (s_run_hot ? s_run_late : s_run_t != 0) && t - c->t_comp_change < (s_run_hot ? LATE_REST_MS : HELD_REST_MS))) {   // 40판: 보조 팬을 기다리는 동안 입구 한도로 멈췄으면 더 쉼. 3분 쉬고 3분 도는 것을 되풀이하면 입구가 돌 때마다 0.5 K 씩 쌓이고 (1초 모의 51 °C) 시간당 6번을 33분에 다 씀. 기다리다 팬이 켜진 뒤에도 처음에는 기계가 달아 있어 45 °C 를 0.3 K 넘으므로 더 길게 식힘
      want = 1;
    }
    if (s_ntc_blow && !s_ntc_hold) { s_ntc_blow = 0; c->blow_only = 0; }   // E54 c05: 센서 자리를 확인했으므로 같은 운전에서 가열로 넘어감 (다른 까닭이 남았으면 아래에서 다시 송풍만)
    if (s_ntc_hold && !c->blow_only) s_ntc_blow = 1;
    if (HB || (hp_log.comp_lock && !s_svc_test)) { c->blow_only = 1; want = 0; }   // E37 잠금: 압축기 없이 송풍만
    // 인증 12-27: 1분 넘게 멈췄다 도는 첫 30 s 는 주 송풍만 (공기 길 안 섞기)
    if (PREBLOW_MS && !s_pb && (!s_pb_ok || t - s_pb_off > PREBLOW_OFF_MS)) { s_pb = 1; s_pb_t = t; }
    if (s_pb && t - s_pb_t >= PREBLOW_MS) { s_pb = 0; s_pb_ok = 1; s_pb_off = t; c->t_drum_phase = t; }
    if (s_pb) want = 0;
    const uint8_t sump_stop = s_sump && s_sump_t && t - s_sump_p >= SUMP_COMP_MS;   // 펌프를 10초 돌려도 높음
    if (s_s2_t) want = 0;   // 2차 전극이 젖어 있으면 압축기는 안 켬
    if (c->blow_only || s_fchk || sump_stop) want = 0;   /* 12-26: 물받이 높음이면 압축기 끔 */   // 12-26: H09 (막힘 심함) 송풍만, 재확인 60 s 동안도 압축기 끔
    if (want && !c->comp) comp_set(c, 1, t);
    if ((sump_stop || HB) && c->comp) { c->comp = 0; c->t_comp_change = t; }   // 임시 허가가 끝나도 바로 정지
  } else if (c->comp) {
    c->comp = 0; c->t_comp_change = t;                    // 운전 외 상태에선 즉시 정지
  }
  // 인증 12-26: 운전 상태가 아니어도 (물통 식힘·문 정지·식힘·대기) 압축기 정지 60 s 안 열림은 E35 로 잠그고 기록
  if (!active && c->state != ST_FAULT && !hp_log.hps_lock && c->t_comp_change && t - c->t_comp_change < HPS_POST_MS + HPS_OPEN_MS && !in->hp_switch_ok) {
    if (s_hps2_ms == 0) s_hps2_ms = t ? t : 1;
    if (t - s_hps2_ms >= HPS_OPEN_MS) {
      hp_log.hp_switch_trips++; hp_log.hps_lock = 1; hp_log.hps_tc = in->t_cond; hp_log.hps_hz = c->hz; hp_log.hps_aux = c->aux;
      if (c->state == ST_IDLE || c->state == ST_DONE) { c->state = ST_FAULT; c->error = ERR_HP; c->err_detail = ERRD_HPS_STUCK; }
      else if (!s_fault_cool) fault_soft(c, ERR_HP, ERRD_HPS_STUCK, t);
      else { c->error = ERR_HP; c->err_detail = ERRD_HPS_STUCK; }
      s_hps2_ms = 0;
    }
  } else s_hps2_ms = 0;
  // ---- 압축기가 안 도는데 고압 스위치가 열림 (압력으로는 열릴 수 없음) = 스위치·배선 (E36). 10 s 확인
  active = (c->state == ST_RUN || c->state == ST_CONFIRM);
  if (active && !c->comp && !s_comp_ran && !(c->t_comp_change && t - c->t_comp_change < HPS_POST_MS) && !in->hp_switch_ok) {
    if (c->t_pause_comp == 0) c->t_pause_comp = t;
    if (t - c->t_pause_comp >= HPS_WIRING_MS) fault_soft(c, ERR_HP, ERRD_HPS_WIRING, t);
  } else c->t_pause_comp = 0;
  // ---- 더운 방 (서비스 H05/H06, 안내만)
  if (active && !isnan(in->t_amb)) {
    if (in->t_amb > hp_log.amb_max) hp_log.amb_max = in->t_amb;
    // 39판 (성능·법률 12-31): 운전 중 방 센서가 RUN_HOT_C 를 넘은 채 5분 이어지면 끝까지 보조 팬 고속 (모든 코스 같은 문턱) + 섬세 40 Hz 상한. 압축기가 쉬는 동안에도 셈. 팬은 압축기가 돌 때만 돎 (아래). 방 온도만 볼 것: 빨래 양·함수율·입구 온도·정지 횟수·코스를 섞지 말 것
    //  시작할 때 이미 그 문턱을 넘게 읽었는데 시작 판단에서 거른 경우 (앞 운전의 남은 열일 수 있음) 는 25분 (인증 76절). 5분과 25분 가운데 어느 쪽인지는 시작 때 (압축기가 처음 켜질 때) 한 번만 정하고 안 바꿈 (법률)
    if (!(in->t_amb > RUN_HOT_C)) s_run_t = 0; else if (!s_run_t) { s_run_t = t ? t : 1; s_res_t = t; } else if (!s_svc_test && t - s_run_t >= RUN_HOT_MS) { s_run_cap = 1; if (fan_wait(t) && t - s_run_t >= RUN_HOT_MS + 2u * RUN_RES_KEEP) hp_log.fan_held = 1;   /* 정말 기다리기 시작함: 정전 뒤 다시 기다리지 않게 저장 */ if (!(in->t_amb - res_heat(t) > RUN_HOT_C)) s_res_t = t; if (!s_run_res || t - s_res_t >= RUN_RES_KEEP) { if (s_run_res && !s_run_hot) s_in_trip = 0;   /* 팬을 기다리는 동안의 멈춤은 안 셈 */ if (!s_run_hot) s_run_late = t - s_res_t0 >= 1200000u; s_run_hot = 1; } }
    if (in->t_amb - ROOM_RUN_OVER > s_room) s_room = in->t_amb - ROOM_RUN_OVER;
    if (in->t_amb < s_room) s_room = in->t_amb;   // 데워진 센서가 이만큼이면 방은 그보다 높지 않음
    if (s_hot == 0 && s_room > 35.0f) { s_hot = 6; hp_log.hot6_n++; }
  }
  // ---- 진행이 너무 느리면 필터 청소 경고 (90 분에 수분 40 % 넘게 남음)
  if (c->state == ST_RUN && s_dry_ms >= slow_chk && in->moist_pct > SLOW_MOIST_PCT && !s_slow_log && !s_moist_open) { s_slow_log = 1; if (hp_log.svc_slow_n < 65535u) hp_log.svc_slow_n++; }   // QA 12-26: 느린 진행은 서비스 기록만
  // ---- 송풍기 회전수: 운전 중 안전망만 (막힘 판정은 식힘 끝 filter_judge, 12-26 줄 270~284 옛 학습 지움)
  if (c->state == ST_RUN && in->fan_rpm > 500.0f && !s_fchk && !s_pb) {
    c->rpm_cap = (in->fan_rpm > RPM_CAP) ? 1 : (in->fan_rpm < RPM_CAP - 100.0f ? 0 : c->rpm_cap);
    if (in->fan_rpm >= RPM_MAX - 20.0f) { if (c->t_rpm_max == 0) c->t_rpm_max = t; if (t - c->t_rpm_max >= 60000u && !hp_log.h09_pend) { hp_log.h09_pend = 1; hp_log.h09_max = 1; } c->rpm_cap = 1; }   // QA 12-26: 최고 회전수 60 s 는 다음 시작 재확인 (H09 쪽). 빨래양·전류로 보정 안 함 (법률)
    else c->t_rpm_max = 0;
  }
  if (c->state == ST_RUN && !s_fchk && !s_pb && !s_press_bad && in->fan_rpm > 500.0f && s_dry_ms >= FR_RUN_MS) {
    if (!s_rl_n) s_rl_t = s_dry_ms;
    s_rl_sum += in->fan_rpm; s_rl_n++;
    if (s_dry_ms - s_rl_t >= FR_RUN_MS) { if (hp_log.fan_ref_still > 0.0f && s_rl_sum / (float)s_rl_n > hp_log.fan_ref_still * FR_RUN_K) c->warn_filter = 1; s_rl_sum = 0; s_rl_n = 0; }
    if (c->t_rpm_max && t - c->t_rpm_max >= 60000u) c->warn_filter = 1;
  } else if (c->state != ST_RUN) { s_rl_sum = 0; s_rl_n = 0; }
  // ---- H09 재확인: 시작 처음 60 s 는 압축기·드럼 멈춤, 송풍만. 20~60 s 평균을 드럼 멈춤 기준과 비교
  if (s_fchk && c->state == ST_RUN) {
    uint32_t e = t - s_fchk_t;
    if (e >= FR_CHK_FROM && !s_pb && in->fan_rpm > 500.0f) { s_fchk_sum += in->fan_rpm; s_fchk_n++; if (in->fan_rpm >= RPM_MAX - 20.0f) s_fchk_max++; }
    if (e >= FR_CHK_MS) {
      float m = s_fchk_n ? s_fchk_sum / (float)s_fchk_n : 0.0f;
      uint8_t stuck = s_fchk_n && s_fchk_max * 10u >= s_fchk_n * 9u;                                // 최고 회전수에 붙음 (기준과 무관한 절대 신호, 표본 90 % 이상)
      uint8_t hi = stuck || (hp_log.fan_ref_still > 0.0f && m > hp_log.fan_ref_still * FR_REL_K);     // 비율 판정은 기준이 있을 때만
      if (m <= 0.0f) { }                                                                              // 회전수 모름: 그대로 두고 다음에 다시
      else if (!hi) { hp_log.h09_pend = 0; hp_log.h09_max = 0; c->blow_only = 0; }                    // 풀림: 그대로 건조
      else c->blow_only = 1;                                                                          // 아직 높음: 이번 운전 송풍만 (H09), 다음 시작 때 다시
      s_fchk = 0; c->t_resume = t; c->t_drum_phase = t; c->drum_dir = 1;
    }
  } else if (s_fchk && c->state != ST_PAUSE_DOOR && c->state != ST_PAUSE_TANK) s_fchk = 0;
  // ---- 식힘 송풍 회전수 (끝 1분 평균용 10 s 칸)
  if (c->state == ST_COOL && !s_fault_cool && in->fan_rpm > 500.0f) {
    if (!s_cb_t) s_cb_t = t ? t : 1;
    if (t - s_cb_t >= 10000u) { s_cb_t = t; s_cb_i = (uint8_t)((s_cb_i + 1u) % 6u); s_cb_sum[s_cb_i] = 0; s_cb_n[s_cb_i] = 0; }
    s_cb_sum[s_cb_i] += in->fan_rpm; s_cb_n[s_cb_i]++;
  }
  // ---- 인버터 회전수: 응축 64 C 와 드럼 입구 상한을 감속으로 먼저 지킴 (정지는 SW 고압 67 C 에서만)
  if (c->comp) {
    // 데우기 끝 (45 Hz 잠금) 만 늦춤: 기동 직후 응축이 잠깐 튀어 끝까지 느려지지 않게 (성능·QA 12-27). 62 °C 위 감속, SW 고압 정지, 고압 스위치, 토출 한도는 이 시간과 상관없이 바로
    if (t - c->t_comp_change < WARM_HOLD_MS || in->t_cond < hp_param.tc_warm_end - 0.5f || isnan(in->t_cond)) s_warm_t = 0;
    else if (in->t_cond > hp_param.tc_warm_end && !s_warm_t) s_warm_t = t ? t : 1;
    if (t - c->t_comp_change < HOT_LATE_MS || isnan(in->t_cond) || in->t_cond < WARM_NEAR_C) s_near_t = 0; else if (!s_near_t) s_near_t = t ? t : 1;
    if ((s_near_t && t - s_near_t >= WARM_NEAR_MS) || (s_warm_t && t - s_warm_t >= WARM_END_MS) || s_soft_n >= 2u) c->warm_done = 1;   // SW 고압으로 두 번 멈췄으면 튐이 아니라 정말 뜨거운 것: 바로 45 Hz (5번이면 H04 로 끝나므로)
    float base = c->warm_done || (SLOW_CAP && s_slow) ? hp_param.hz_run : hp_param.hz_warm;
    if (crs(c->program)->hz_max > 0.0f && base > crs(c->program)->hz_max) base = crs(c->program)->hz_max;   // 코스 표 한 칸만 고치면 바뀜 (섬세 49, 성능·QA·마케팅)
    // 37판 (성능·법률 12-28): 섬세는 시작 때 방이 30.5 °C 를 넘으면 40 Hz 까지만. 40 → 45 Hz 로 올린 직후 입구가 잠깐 튀어 센서가 1 K 낮으면 45 °C 에 닿기 때문. 빨래 양·함수율로 바꾸지 않고, 송풍·드럼 속도도 그대로. 올림 계기는 전처럼 시간뿐
    if (c->program == PRG_DELICATE && (s_del_cap || s_run_hot) && base > DEL_HOT_HZ) base = DEL_HOT_HZ;
    float want_hz = base;
    if (in->t_cond > TC_TARGET - 2.0f) want_hz = base - (in->t_cond - (TC_TARGET - 2.0f)) * 10.0f;   // 1 K 당 10 Hz 감속
    const float in_ctl = c->t_in_limit - 3.0f - (c->program == PRG_DELICATE ? DEL_CTL_DN : 0.0f);   // 섬세: 한도 45 는 그대로, 감속은 DEL_CTL_DN 만큼 일찍
    if (in->t_drum_in > in_ctl) { float w2 = base - (in->t_drum_in - in_ctl) * 8.0f; if (w2 < want_hz) want_hz = w2; }
    if (!isnan(in->t_hs) && in->t_hs > 95.0f) { want_hz = HZ_MIN; if (c->hz > HZ_MIN + 1.0f) hp_log.ipm_derate++; }   // QA 12-23: IPM 케이스 95 C 넘으면 감속
    if (c->rpm_cap && want_hz > RPM_HZ_CAP) want_hz = RPM_HZ_CAP;   // 12-25: 필터 막힘 팬 3,400 rpm 초과
    if (isnan(in->v_in) || in->v_in < V_LOW_ON) s_v_low = 1; else if (in->v_in > V_LOW_OFF) s_v_low = 0;
    { float vl = hp_param.hz_vlow > 0.0f ? hp_param.hz_vlow : SKIP_LO; if (s_v_low && want_hz > vl) want_hz = vl; }
    if (isnan(in->t_amb)) {   // QA 12-26: 실내 NTC 고장이면 더운 방으로 봄, 오류 번호만 남기고 계속
      if (c->err_detail == ERRD_NONE) c->err_detail = ERRD_NTC_AMB;
      if (hp_param.hz_pts[0] > 0.0f) want_hz = hp_param.hz_pts[0];
    } else if (hp_param.hz_amb30 > 0.0f) {
      const float hot = s_alt ? 30.0f : 35.0f;   // QA 12-26: 약 1,000 m 이상이면 더운 방 감속을 30 °C 부터 (안내 H05·H06 은 35 °C 그대로)
      const float rm = room_c(in); s_amb_lv = rm > hot ? 2 : rm > 30.0f ? 1 : 0;   // 응축 온도로 하는 감속 (62 °C) 과 SW 정지 (66 °C) 는 이와 상관없이 바로
      float al = s_amb_lv == 2 ? (hp_param.hz_pts[0] > 0.0f && !s_alt ? HOT_ROOM_HZ : hp_param.hz_amb35) : hp_param.hz_amb30;   // 43 °C 방 45 Hz 까지 (QA·마케팅 12-27)
      if (s_amb_lv && want_hz > al) want_hz = al;
    }
    if (s_svc_test == 2 && want_hz > SVC_REF_HZ) want_hz = SVC_REF_HZ;
    if (hp_param.hz_pts[0] <= 0.0f && want_hz > HZ_HI_LIM) want_hz = HZ_HI_LIM;   // 전장·성능 12-26: 온도가 낮을 때만 55 Hz 넘게 허용하던 조건을 지움 (쓰지 않는 길이고 법률 요청). 실제 850 W 한도는 RX26T 가 버스 전력으로 지킴
    if (want_hz < HZ_MIN) want_hz = HZ_MIN;
    if (want_hz > SKIP_LO && want_hz < SKIP_HI) want_hz = SKIP_LO;   // 금지 대역은 목표로 삼지 않음
    int pts = hp_param.hz_pts[0] > 0.0f;
    if (pts) {   // 정해진 점에만 머묾: 원하는 값 이하의 가장 높은 점, 옮길 때는 한 번에 (실제 가감속은 RX26T 10 Hz/s 이상)
      float p = hp_param.hz_pts[0];
      for (int i = 1; i < 6; i++) if (hp_param.hz_pts[i] > 0.0f && hp_param.hz_pts[i] <= want_hz + 0.01f) p = hp_param.hz_pts[i];
      const int late = t - c->t_comp_change >= HOT_LATE_MS;
      if (c->hz < hp_param.hz_pts[0]) { s_hot_p = t; if ((room_c(in) > 30.0f || in->t_cond >= SLOW_TC) && s_ww < SLOW_STEP_MS) s_ww = SLOW_STEP_MS; }
      { const uint32_t dt = t - s_hot_p; s_hot_p = t; if (late && in->t_cond >= TC_TARGET - 2.0f && c->hz > hp_param.hz_pts[0] + 0.1f && dt < 5000u) s_hot_sum += dt; }
      if (s_hot_sum >= HOT_SUM_MS) { s_ban = c->hz; s_hot_sum = 0; }
      if (c->hz > hp_param.hz_pts[0] + 0.1f && p < c->hz && in->t_cond > TC_TARGET - 2.0f && !s_oil_run) {   // 응축 때문에 내려옴. 올린 적이 있을 때만 한 번으로 셈 (45 -> 40 -> 32.6 이 잇달아도 한 번)
        if (s_pt_up_ms && s_dn < 255u) s_dn++;
        if (s_pt_up_ms && late && s_dn >= DN_LOCK_N && (s_ban <= 0.0f || c->hz < s_ban)) s_ban = c->hz;
        s_slow = 1; s_pt_up_ms = 0;
      }
      if (s_ban > 0.0f) while (p >= s_ban - 0.1f && p > hp_param.hz_pts[0]) { float q = hp_param.hz_pts[0]; for (int i = 1; i < 6; i++) if (hp_param.hz_pts[i] < p - 0.1f && hp_param.hz_pts[i] > q) q = hp_param.hz_pts[i]; p = q; }
      if (c->hz >= hp_param.hz_pts[0] && p > c->hz) {
        uint32_t wait = c->warm_done ? s_pt_wait : s_ww;
        if (s_drop || s_slow) for (int i = 1; i < 6; i++) if (hp_param.hz_pts[i] > c->hz + 0.1f) { const uint32_t w = (uint32_t)((hp_param.hz_pts[i] - c->hz) * (float)DROP_UP_MS); if (w > wait) wait = w; break; }
        if (t - s_pt_ms < wait) p = c->hz;   // 데우기도 30 초에 한 칸씩 (43 C 에서 바로 56 Hz 로 뛰면 SW 고압 정지가 반복됨)
        else { for (int i = 1; i < 6; i++) if (hp_param.hz_pts[i] > c->hz + 0.1f) { p = hp_param.hz_pts[i]; break; } s_pt_up_ms = t; }
      } else if (!c->warm_done && p < c->hz && s_pt_up_ms && in->t_cond > TC_TARGET - 2.0f) { s_ww = s_ww * 2u > PT_UP_MAX_MS ? PT_UP_MAX_MS : s_ww * 2u; s_pt_up_ms = 0;
      } else if (c->warm_done && p < c->hz && s_pt_up_ms) {
        if (t - s_pt_up_ms < 600000u) s_pt_wait = (s_pt_wait * 2u > PT_UP_MAX_MS) ? PT_UP_MAX_MS : s_pt_wait * 2u; else s_pt_wait = PT_UP_MS;
        s_pt_up_ms = 0;
      }
      if (c->hz < hp_param.hz_pts[0]) p = hp_param.hz_pts[0];   // 기동은 가장 낮은 점에서
      if (in->t_cond >= AUX_TC_HI) {
        if (!s_tch_t) s_tch_t = t ? t : 1;
        p = hp_param.hz_pts[0]; if (!s_drop) s_drop = 1; s_slow = 1;
        if (late && t - s_tch_t >= DROP_HOLD_MS) { s_drop = 2; c->warm_done = 1; }
      } else s_tch_t = 0;
      if (s_drop == 1 && in->t_cond < FAN_REL_C) { if (!s_rel_t) s_rel_t = t ? t : 1; else if (t - s_rel_t >= FAN_REL_MS) { s_drop = 0; s_rel_t = 0; } } else s_rel_t = 0;
      if (s_oil_run && in->t_cond < AUX_TC_HI) p = hp_param.hz_pts[OIL_HZ_I];
      if (p != c->hz) s_pt_ms = t;
      want_hz = p;
    }
    float prev = c->hz;
    if (prev < HZ_MIN) prev = HZ_MIN;
    int crossing = (prev > SKIP_LO && prev < SKIP_HI) || (prev >= SKIP_HI && prev - HZ_RAMP * 2.0f < SKIP_HI && want_hz < SKIP_HI) || (prev <= SKIP_LO && prev + HZ_RAMP * 2.0f > SKIP_LO && want_hz > SKIP_LO);
    float step = crossing ? SKIP_STEP : HZ_RAMP * 2.0f;                                         // 호출 주기 약 2 s 가정 -> 1 Hz/주기
    float nx = (want_hz > prev + step) ? prev + step : (want_hz < prev - step) ? prev - step : want_hz;
    if (pts) nx = want_hz;
    c->hz = nx;
    if (s_cold_start) { if (!s_cs_t) s_cs_t = t ? t : 1; if (t - s_cs_t < CS_MS) c->hz = pts ? hp_param.hz_pts[0] : HZ_MIN; else s_cold_start = 0; }   // 12-26 QA: 기다린 뒤 첫 기동 3 분 가장 낮은 점
  } else c->hz = 0;
  // ---- 보조 냉각팬: 감속 하한에서도 응축이 올라갈 때만
  uint8_t aux_was = c->aux;
  int ptm = hp_param.hz_pts[0] > 0.0f;   // 점 표에서는 28.2·32.6 Hz 에서 62 C 부터 켜고 58 C 에서 끔 (칸을 옮길 때마다 팬이 꺼져 응축이 튀는 것 방지)
  if (ptm) {
    const uint8_t low = c->comp && c->hz > 0.0f && c->hz <= hp_param.hz_pts[0] + 0.1f; const uint32_t dt = t - s_oil_p; s_oil_p = t;
    c->aux = s_drop && c->comp ? 2 : 0;
    if (!c->comp) s_oil_low = s_oil_run = s_oil_x = 0;
    else if (s_oil_run) { s_oil_run += dt; if (in->t_cond >= AUX_TC_HI) { s_oil_run = 0; s_oil_x = t ? t : 1; } else if (s_oil_run >= OIL_RUN_MS) s_oil_run = s_oil_low = s_oil_x = 0; }
    else {
      if (low) s_oil_low += dt; else if (s_oil_low < OIL_LOW_MS) s_oil_low = 0;
      if (s_oil_low >= OIL_STOP_MS) { c->comp = 0; c->hz = 0; c->t_comp_change = t; c->aux = 0; s_oil_low = s_oil_x = 0; if (s_oil_n < 255u) s_oil_n++; }
      else if (s_oil_low >= OIL_LOW_MS && (!s_oil_x || t - s_oil_x >= OIL_TRY_MS) && in->t_cond < OIL_TC_MAX) s_oil_run = 1;
    }
  }
  else if (c->comp && c->hz <= HZ_MIN + 0.5f && in->t_cond >= TC_TARGET) c->aux = 2;   // 39판: 응축 64 °C 팬은 늘 고속. 방 35 °C 로 세기를 가르던 것은 뺌 (방 온도 문턱은 하나만, 법률 12-31)
  else if (!c->comp || in->t_cond <= AUX_OFF_C) c->aux = 0;
  // 34판 (인증·법률·마케팅 12-28): 방이 AMB_FAN_ON 을 넘으면 압축기가 도는 동안 보조 팬 고속. 앞 판은 35 °C. 30~35 °C 방에서 섬세가 28.2 Hz 로도 입구 한도를 넘어 젖은 채 끝나던 것을 막음 (모의)
  //  모든 코스에서 같음: 코스, 회전수 상한, 입구 한도, 빨래 양, 함수율을 조건에 넣지 말 것 (EP2920356B1, US10100460B2). 방 온도 (room_c: 시작 직전 값, 60분 규칙) 로만. 켜짐과 꺼짐 사이 1 K
  // 섬세 40 Hz 상한 (37판)과 화면 1:45·온도계 (38판): 방 온도만으로 (시작을 누를 때와 바람이 돈 뒤 가운데 낮은 쪽; 데워진 센서가 기다리는 동안 올린 값은 안 씀) 한 번 정하고 끝까지 안 바꿈. 빨래 양·풍량·함수율·팬 상태를 섞지 말 것 (법률)
  //  39판: 보조 팬도 같은 판단 값을 씀 (법률 12-28). 안 켜기만 하고 문턱은 안 바꿈. 응축 64 °C 팬과 운전 중 방 온도 팬은 이와 상관없음
  if (c->comp && !s_del_set) { s_del_set = 1; s_del_cap = s_del_ok && !isnan(in->t_amb) && fminf(s_del_rm, room_c(in)) > AMB_FAN_ON; s_run_res = !s_del_cap && !s_prev_hot && !hp_log.fan_held && !isnan(in->t_cond) && !isnan(in->t_dis) /* 못 읽으면 기다리지 않음 (인증 113절) */ && ((!room_rested(t) || (RUN_RES_REST && s_act)) || in->t_cond > in->t_amb + 2.0f || in->t_dis > in->t_amb + 3.0f);
    s_run_rk = RUN_RES_K * (RUN_RES_REST && s_act ? expf(-(float)(t - s_act_t) / RUN_RES_TAU) : 1.0f); s_res_t0 = t; if (AMB_FAN_ONCE) { s_amb_fan = s_del_cap; s_amb_set = 1; } }
  if (!isnan(in->t_amb)) { const float rm = room_c(in);
    if (!AMB_FAN_ONCE) { if (rm > AMB_FAN_ON) s_amb_fan = 1; else if (rm < AMB_FAN_OFF) s_amb_fan = 0; }
    if (s_run_hot) s_amb_fan = 1; }   // 운전 중 방 센서 RUN_HOT_C, 5분 (39판). 앞 판의 "보정한 방 온도 35 °C 를 넘으면 바로" 는 뺌: 문턱이 둘이 되고, 정전 뒤 데워진 센서로 바로 켜졌음
  if (ptm && c->comp && s_amb_fan && s_svc_test != 2) c->aux = 2;
  { const uint32_t d = t - s_aux_p; s_aux_p = t; if (c->aux && c->state != ST_IDLE && c->state != ST_DONE && d < 5000u) s_aux_sum += d; }   // 이번 운전에 보조 팬이 돈 시간 (인증: 등급 시험에서 0 인지 확인)
  if (c->aux && !aux_was) s_aux_ms = t;   // 점 표에서는 한 번 켜면 3 분 이상
  // ---- 건조 종료 판단
  // 섬세 + 더운 방: 입구 한도를 지키며 돌릴 수 없으면 식힘으로 끝냄 (고장 아님, QA 기준 12-27)
  if (c->state == ST_RUN || c->state == ST_CONFIRM) {
    if (!isnan(in->t_amb) && !isnan(s_room)) { s_rm_s += s_room; s_rm_k++; }   // 보정한 방 온도 (운전 중 센서가 1~3 K 높게 읽음)
    if (t - s_rm_t >= 60000u) { if (s_rm_k) { s_rm[s_rm_i] = s_rm_s / (float)s_rm_k; s_rm_i = (uint8_t)((s_rm_i + 1u) % 10u); if (s_rm_n < 10u) s_rm_n++; } s_rm_s = 0; s_rm_k = 0; s_rm_t = t; }
    if (!s_svc_test && !c->comp && s_in_trip && c->program == PRG_DELICATE && !s_timed_ms && s_in_trip >= HOT_END_N && !fan_wait(t) && room_mean() > HOT_END_ROOM && in->moist_pct > target_pct(c->program) + 0.5f) {
      const float over = in->moist_pct - target_pct(c->program);
      s_hot_end = over <= 3.0f ? 1 : over <= 10.0f ? 2 : 3; c->state = ST_COOL; c->t_cool = t;
      if (hp_log.hot_end_n < 65535u) hp_log.hot_end_n++;
      if (!s_hot) s_hot = 6;   // 화면은 H05·H06 으로 (서비스)
      hp_log.hot_note = (uint8_t)(s_hot_end | (s_hot << 4));
    }
  }
  if ((c->state == ST_RUN || c->state == ST_CONFIRM) && !s_svc_test && !c->comp && s_in_trip && !fan_wait(t) && !(s_run_res && s_run_hot && s_in_trip < HOT_END_N) /* 40판: 팬을 기다리느라 기동을 다 썼으면 시간이 풀릴 때까지 쉬었다 이어 돎 */ && !c->dis_trips && !cmp_hr_ok(t)) {
    // 시간당 6번을 넘음: 까닭을 말하지 않는 안내 H67 하나 (법률 12-27: 방 온도나 멈춘 횟수로 필터 막힘을 판정하면 EP2333149). 토출 과열이 한 번이라도 있었으면 냉매 부족일 수 있으므로 여기로 안 오고 E34 쪽 판정에 맡김
    c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; c->err_detail = hp_log.cyc_end_n ? C_SHORT_CYCLE : ERRD_SOFT_HP_END; s_cyc_end = 1;   // 다음 운전도 같은 까닭이면 E55 (서비스 연락, 다음 운전은 안 막음)
    s_damp = in->moist_pct > target_pct(c->program) + 2.0f;
  }
  uint8_t quick_ok = 0;   // 소량은 60분이 정해진 끝: 거의 말랐으면 고장·안내 없이 끝
  if (s_svc_test && (c->state == ST_RUN || c->state == ST_CONFIRM)) { }   // 서비스 압축기 시험은 빈 드럼 (늘 마름) 이라 수분으로 끝내지 않음. 30 분 상한은 위에서
  else if (s_timed_ms && (c->state == ST_RUN || c->state == ST_CONFIRM)) {   // 시간 건조: 수분을 보지 않음. 최대 시간, 온도 한도, 끝 식힘은 자동 코스와 같음
    uint32_t lim = s_timed_ms < max_run ? s_timed_ms : max_run; const uint32_t cap = e19_cap_ms(c->program);
    if (s_moist_open && lim >= cap) lim = cap;
    if (s_dry_ms >= lim) { c->state = ST_COOL; c->t_cool = t; if (s_moist_open && lim == cap) s_timed_chk = 1;
      if (!s_moist_open && s_timed_ms >= TIMED_MAX_MIN * 60000u && in->moist_pct > target_pct(c->program) + 2.0f) { c->error = ERR_TIMEOUT; s_damp = 1; } }   // 240분을 다 쓰고도 젖음: H07 (마케팅·디자인 12-27). 더 짧게 고른 시간은 고객의 선택이라 알리지 않음
  } else if (c->state == ST_RUN) {
    if (s_dry_ms >= crs(c->program)->min_min * 60000u && in->moist_pct <= target_pct(c->program) + 0.5f) {   // 이불: 120분 전에는 마름 판정을 아예 안 함 (법률 LAW-32: "일찍 마르면 남은 시간만큼 더" 가 아님)
      if (c->t_dry_ok == 0) { c->t_dry_ok = t; s_cf_ms = s_more_p = s_dry_ms; if (!s_ok_ms) s_ok_ms = s_dry_ms ? s_dry_ms : 1; }
      s_more_ms += s_dry_ms - s_more_p; s_more_p = s_dry_ms;
      uint32_t more = (uint32_t)(hp_more_min(c->program, (float)s_ok_ms / 60000.0f) * 60000.0f);
      if (more && s_dry_ms + 900000u >= max_run) more = 0;   // 최대 시간 안에서만: 다 말랐는데 "시간 초과" 로 끝나지 않게
      if (s_dry_ms - s_cf_ms >= DRY_CONFIRM_MS && s_more_ms >= DRY_CONFIRM_MS + more) {
        if (c->confirm_n < CONFIRM_MAX) { c->state = ST_CONFIRM; c->t_confirm = t; c->confirm_n++; }
        else { c->state = ST_COOL; c->t_cool = t; }
      }
    } else { c->t_dry_ok = 0; if (in->moist_pct > target_pct(c->program) + 2.0f) s_ok_ms = s_more_ms = 0; }   // 다시 젖음 (빨래를 더 넣음): 처음부터 셈
    if (s_dry_ms >= max_run) { c->state = ST_COOL; c->t_cool = t; if (c->program == PRG_QUICK && in->moist_pct <= target_pct(PRG_QUICK) + 2.0f) quick_ok = 1; else c->error = ERR_TIMEOUT; if (!quick_ok && hp_log.timeout_n < 65535u) hp_log.timeout_n++; if (in->moist_pct > target_pct(c->program) + 2.0f) s_damp = 1; }
  } else if (c->state == ST_CONFIRM) {
    // 확인 회전: 가열·송풍 그대로 5 분 더 돌리며 전극 재확인. 덩어리 속 젖은 빨래가 전극에 닿으면 다시 RUN
    if (in->moist_pct > target_pct(c->program) + 2.0f) { c->state = ST_RUN; c->t_dry_ok = 0; }
    else if (t - c->t_confirm >= confirm_ms(c->t_confirm - c->t_start) || in->moist_pct <= OVERDRY_PCT) { c->state = ST_COOL; c->t_cool = t; }
    if (s_dry_ms >= max_run) { c->state = ST_COOL; c->t_cool = t; if (c->program == PRG_QUICK && in->moist_pct <= target_pct(PRG_QUICK) + 2.0f) quick_ok = 1; else c->error = ERR_TIMEOUT; if (!quick_ok && hp_log.timeout_n < 65535u) hp_log.timeout_n++; if (in->moist_pct > target_pct(c->program) + 2.0f) s_damp = 1; }
  } else if (c->state == ST_COOL && s_hot_end && c->error == ERR_NONE && t - c->t_cool < COOL_MAX_MS && (t - c->t_cool < HOT_END_COOL || !(in->t_drum_out < HOT_END_C && in->t_drum_in < HOT_END_C))) {   // 10분 이상, 45 °C 아래까지 (상한 20분)
  } else if (c->state == ST_COOL && t - c->t_cool >= COOL_MS && ((!isnan(in->t_drum_out) && in->t_drum_out <= COOL_END_C) || t - c->t_cool >= COOL_MAX_MS)) {
    if (s_fault_cool && c->error == ERR_NONE) { c->state = ST_IDLE; s_fault_cool = 0; }   /* H61: 식힌 뒤 대기 (펌프 확인 뒤 다시 시작) */
    else if (s_fault_cool) c->state = ST_FAULT; else { c->state = ST_DONE; if (s_cr_set && !hp_log.refc && in->t_drum_out < CREASE_START_C && c->error == ERR_NONE && c->err_detail == ERRD_NONE && !s_damp && !s_hot_end && !c->blow_only && !s_svc_test) { c->state = ST_CREASE; s_cr_t = t; } hp_log.door_mis_n = 0; if (c->err_detail != ERRD_POWER_UNSTABLE && c->err_detail != ERRD_COMP_STOPS && c->err_detail != ERRD_COMP_TRIP && c->err_detail != ERRD_SHELL_HOT && c->err_detail != ERRD_MOIST && !c->blow_only && !s_svc_test) hp_log.comp_end_run = hp_log.comp_trip_run = hp_log.shell_hot_run = hp_log.comp_sus = 0; if (c->error == ERR_NONE && !c->blow_only) filter_judge(c, cool_rpm_1min()); }   // 운전 끝 필터 비우기 알림은 그대로 매 운전 (o->warn_lint, DONE)
  }
  // ---- 드럼 정역
  uint8_t drum = 0;
  if (!in->tank_full && !s_wblk) s_tank_t = 0;   // 인증 12-26: 물통을 한 번 빼면 식힘 끝 (다시 꽂아도 새 누름 전 움직임 없음)
  uint8_t tank_cool = (c->state == ST_PAUSE_TANK && s_tank_t && t - s_tank_t < (s_wblk ? WBLK_FAN_MS : COOL_MS) && door_ok && (in->tank_full || s_wblk));   // 물통을 빼면 식힘도 멈춤 (새 누름 전 움직임 없음)
  if (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || tank_cool) {
    uint32_t ph = t - c->t_drum_phase;
    uint32_t len = (c->drum_dir == 1) ? (c->state == ST_CONFIRM ? FWD_CONFIRM_MS : FWD_MS) : REV_MS;
    if (ph >= len + STOP_MS) { c->drum_dir = (c->drum_dir == 1) ? 2 : 1; c->t_drum_phase = t; ph = 0; }
    drum = (ph < len) ? c->drum_dir : 0;
    if (s_fchk && c->state == ST_RUN) drum = 0;   // H09 재확인은 드럼 멈춤 기준과 같은 조건
  }
  s_cr_fan = 0;
  if (c->state == ST_CREASE) { const uint32_t e = t - s_cr_t, *g = CREASE_GAP[s_cr_quiet], slot = g[e >= CREASE_FAST_MS], left = slot - e % slot;
    if (left <= CREASE_ON_MS) drum = ((e / slot + (e < CREASE_FAST_MS ? 0u : CREASE_FAST_MS / g[0] - CREASE_FAST_MS / g[1])) & 1u) ? 2 : 1;   // 칸 번호가 이어지게 세어 방향을 번갈음
    s_cr_fan = left <= CREASE_ON_MS + 30000u; }
  if (c->error == ERR_SENSOR && c->err_detail >= ERRD_BELT && c->err_detail <= ERRD_DRUM_MOTOR) drum = 0;   // 고장 난 드럼 축은 식힘 중에도 안 돌림
  if (s_pb && c->state != ST_RUN && c->state != ST_CONFIRM) s_pb = 0;   // 30 s 를 못 채우고 멈춤: 다음에 처음부터
  if (s_pb) drum = 0;
  if (!door_ok) drum = 0;   // 이중 확인 (하드웨어 차단이 먼저 끊음)
  // 방열판 팬 (칩 12-24, QA 값에서 역산한 추정): 압축기 운전 중 항상 돌되, 230 V 급 입력·케이스 75 C 미만이면 감속 (1.5 CFM, 약 0.6 W),
  // 케이스 75 C 이상이거나 입력 198 V 미만이거나 NTC 고장이면 전속 (3 CFM). 압축기 정지 중에는 케이스 60 C 아래로 내려가면 끔.
  // 32판: 압축기가 돌아도 케이스 50 °C 아래면 끔, 60 °C 에서 켬 (제어 전력 약 -1 W). 입력 198 V 미만, 예열, 센서 고장이면 전처럼 늘 켬
  // 36판: 온도를 모르면 (통신 끊김, 센서 끊김) 전속. 다만 대기에서는 모터 칩 전원이 꺼져 늘 모르므로, 마지막으로 돈 뒤 10분만
  { static uint32_t s_hs_t; static uint8_t s_hs_on; const uint8_t use = c->comp || s_pre_on || o->fan_pct || drum || (c->state != ST_IDLE && c->state != ST_DONE && c->state != ST_FAULT);
    if (!t) s_hs_on = 0;
    if (use) { s_hs_on = 1; s_hs_t = t; } else if (t - s_hs_t >= IPM_COOL_MS) s_hs_on = 0;
    if (isnan(in->t_hs) && !s_hs_on && !s_ipm_test) c->ipm_fan = 0; else
  if (s_pre_on || s_svc_test || s_ipm_test || isnan(in->t_hs) || in->t_hs >= 60.0f || (c->comp && (isnan(in->v_in) || in->v_in < 198.0f))) c->ipm_fan = 1;   /* 예열 중 IPM 약 14 W */
  else if (in->t_hs <= 50.0f) c->ipm_fan = 0; }
  o->ipm_fan = c->ipm_fan;
  o->ipm_fan_pct = !c->ipm_fan ? 0 : ((s_svc_test || s_ipm_test || isnan(in->t_hs) || in->t_hs >= 75.0f || isnan(in->v_in) || in->v_in < 198.0f) ? 100 : FAN_SLOW_PCT);
  if (s_heat_block && !hp_log.comp_lock && c->state != ST_FAULT && c->error == ERR_NONE && c->err_detail == ERRD_NONE) c->err_detail = ERRD_LOCK_BLANK;
  else if (c->err_detail == ERRD_LOCK_BLANK && (!s_heat_block || hp_log.comp_lock || c->error != ERR_NONE)) c->err_detail = ERRD_NONE;
  if ((hp_log.comp_lock && !s_svc_test) && c->state != ST_FAULT && (c->error == ERR_NONE || c->error == ERR_TIMEOUT) && c->err_detail == ERRD_NONE) { c->error = ERR_TIMEOUT; c->err_detail = hp_log.comp_sw ? ERRD_COMP_SWITCH : ERRD_COMP_STOPS; }   // 송풍만 도는 동안에도 E37
  // E19 표시: 다른 고장·안내가 없을 때만. 이어지면 지움 (운전을 끝낸 error 3 은 다음 코스 선택까지 남김)
  if (s_moist_open && c->state != ST_FAULT && c->error == ERR_NONE && c->err_detail == ERRD_NONE) c->err_detail = ERRD_MOIST;
  else if (!s_moist_open && c->error == ERR_NONE && c->err_detail == ERRD_MOIST) c->err_detail = ERRD_NONE;
  if (comp_was && !c->comp) s_comp_off_ms = t;
  if (!c->comp && hp_log.comp_hot && t - s_comp_off_ms >= MIN_OFF_MS) hp_log.comp_hot = 0;
  o->comp = c->comp; o->comp_hz = c->hz; o->aux_fan = s_refc_pause && !s_svc_test && c->error != ERR_FIRE && !hp_log.fire_lock ? 2 : c->aux;   // E31 을 쉬는 동안에도 점검이 도는 때 말고는 환기
  o->drum_dir = drum;
  // c->aux (응축 온도 때문에 켠 것) 는 그대로 두고 나가는 값만 올림: 켜고 끄는 문턱과 고압 정지 기록 (hps_aux) 이 바뀌지 않음
  // 법률·성능·QA 12-27 (EP 4 159 911): 압축기보다 먼저 켜지 않음. 압축기가 도는 동안과, 그 뒤 식힘 (ST_COOL) 에서 응축기가 식을 때까지만. 운전 중 압축기가 쉬는 동안은 끔 (다시 켜질 때 팬이 먼저 돌고 있지 않게)
  if (c->comp) s_aux_hold = 1;
  else if (c->state != ST_COOL || !(in->t_cond > AUX_MIN_OFF_C)) s_aux_hold = 0;
  if (s_aux_min && !o->aux_fan && s_aux_hold) o->aux_fan = 1;
  if (s_pb && c->state == ST_RUN) o->aux_fan = 0;   // 법률: 섞는 30 s 동안 보조 팬 끔 (E31 의 최대 환기는 운전 상태가 아니라 그대로)
  if (s_gap_t && (c->comp || c->state != ST_RUN)) s_gap_t = 0;
  if (s_gap_t && t - s_gap_t >= GAP_AT_MS) { const float g = in->t_amb - in->t_drum_in; s_gap_t = 0;
    if (s_gap_rest >= GAP_REST_MIN && (g > GAP_K || g < -GAP_K)) { hp_log.amb_gap = g; hp_log.amb_gap_rest = s_gap_rest; if (hp_log.amb_gap_n < 65535u) hp_log.amb_gap_n++; } }
  if (s_aux_test && (c->state == ST_IDLE || c->state == ST_DONE)) o->aux_fan = s_aux_test;
  if (o->comp || o->aux_fan) { s_act = 1; s_act_t = t; }
  s_rec_now = t;
  // H57 세는 규칙 (인증 100절, 법률 12절). 식힘이 끝난 뒤에 셈 (H01·H09 는 식힘 끝에 나옴). 횟수만: 온도나 걸린 시간을 견주지 말 것. 거꾸로 이 횟수로 H01·H04·H09 를 켜거나 문턱을 바꾸지 말 것
  if (s_h07_pend && c->state != ST_COOL) { s_h07_pend = 0; if (hp_log.h07_all < 255u) hp_log.h07_all++; if (!(c->warn_filter || c->warn_lint || c->blow_only) && hp_log.h07_run < 255u) hp_log.h07_run++; }
  if (c->state == ST_RUN && !s_rec_on) { s_h07_pend = 0; s_rec_on = 1; s_rec_pg = c->program; s_rec_t = t; }
  else if (s_rec_on && c->state != ST_RUN && c->state != ST_CONFIRM && c->state != ST_PAUSE_DOOR && c->state != ST_PAUSE_TANK) {
    s_h07_pend = c->error == ERR_TIMEOUT && c->err_detail == ERRD_NONE && !s_cyc_end && !s_hot_end && !s_timed_ms && !s_fault_cool && !s_hot;   // H05·H06·H67 로 끝난 운전과 시간 건조는 세지도 0 으로 돌리지도 않음
    run_rec(s_cyc_end ? 7 : s_hot_end ? 3 : c->state == ST_IDLE ? 6 : c->state == ST_FAULT || s_fault_cool || (c->error != ERR_NONE && (c->error != ERR_TIMEOUT || c->err_detail != ERRD_NONE)) ? 4 : c->error == ERR_TIMEOUT ? 2 : s_timed_ms ? 5 : 1, t);
  }
  o->fan_pct = (c->state == ST_RUN || c->state == ST_CONFIRM) ? 100 : ((c->state == ST_COOL || tank_cool) ? 60 : (c->state == ST_CREASE && s_cr_fan && door_ok) ? CREASE_FAN_PCT : 0);
  { const uint8_t wet = c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || c->state == ST_PAUSE_TANK;
    if (!wet) { s_bak = 0; s_pump_off = t; } else if (!s_bak && t - s_pump_off >= (in->sump_hi > 1 ? PUMP_BAK1_MS : PUMP_BAK_MS)) s_bak = t ? t : 1;
    if (s_bak && t - s_bak >= PUMP_BAK_ON) s_bak = 0;
    o->pump = s_bak || (c->state == ST_COOL && t - c->t_cool >= COOL_MS - 10000u && t - c->t_cool < COOL_MS - 10000u + PUMP_LVL_MS); }   // 끝나기 전에 한 번 비움
  if (o->fan_pct && !s_pb) s_pb_off = t;
  if (s_sump == 1 || s_sump_idle == 1) o->pump = 1;
  if (s_s2_t && t - s_s2_t >= 1000u && (t - s_s2_t < 1000u + SUMP_PUMP_MS || (s_s2_was && t - c->t_resume < SUMP_PUMP_MS)) && !s_cold) o->pump = 1;   // 1초 확인 뒤에 켬: 먼저 켜면 수위가 내려가 확인을 못 채우고 펌프만 되풀이 (32판)
  if (s_pchk) o->pump = t - s_pchk_t >= PCHK_SOFT_MS || (t - s_pchk_t) % 10000u < 2000u;   // 얼었던 펌프: 처음 30초는 2초 돌리고 8초 쉼 (얼음이 남아 잠겨 있어도 모터가 안 뜨거워지게, QA 12-27)   // 12-26: 물받이 높음·추위 뒤 확인은 60 s 계속
  if (in->tank_full || s_wblk) o->pump = 0;   // 12-27: 가득 찼거나 빠져 있거나 물이 안 들어가면 더 퍼 올리지 않음 (남은 물은 물받이에. 물통 구멍이 막히기 전 여유 3 mm 를 펌프가 먹지 않게)
  if (o->pump) s_pump_off = t;
  o->preheat = (c->state == ST_PREHEAT && s_pre_on && !HB) ? 1 : 0;
  o->wait_min = 0;
  if (c->state == ST_PREHEAT) {
    uint32_t left = s_pre_on ? (t - s_pre_t < PRE_MAX_MS ? PRE_MAX_MS - (t - s_pre_t) : 0) : (s_cold_clr && t - s_cold_clr < NOPRE_WAIT_MS ? NOPRE_WAIT_MS - (t - s_cold_clr) : 0);
    o->wait_min = (uint16_t)((left + 59999u) / 60000u);
  }
  o->buzzer = (c->state == ST_DONE || c->state == ST_CREASE /* 건조가 끝난 때 한 번. 구김 방지가 끝날 때는 새로 안 울림 */ || c->state == ST_FAULT || c->state == ST_PAUSE_TANK) ? 1 : 0;
  o->state = c->state; o->error = c->error; o->warn_filter = c->warn_filter; o->err_detail = c->err_detail; o->warn_sponge = c->warn_sponge; o->warn_hot = s_hot; o->alarm_fire = (c->state == ST_FAULT && c->error == ERR_FIRE) ? 1 : 0; o->warn_damp = s_damp; o->warn_lint = (c->warn_lint || c->state == ST_DONE || c->state == ST_CREASE) ? 1 : 0; o->blow_only = c->blow_only;   // 운전 끝마다 청소 알림 (QA 가)
}
