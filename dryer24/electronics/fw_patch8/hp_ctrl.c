#include "hp_ctrl.h"
#include <math.h>

#define HPS_OPEN_MS 500u     // 12-26 인증: 운전 중 고압 스위치 열림 확인 0.5 s (전장과 확정 예정)
#define HPS_WIRING_MS 10000u // 압축기 정지 중 열림 (압력으로는 못 열림) 확인 10 s -> E36
#define SLOW_CHECK_MS (90u * 60u * 1000u)
#define SLOW_MOIST_PCT 40.0f
#define MIN_OFF_MS  180000u   // 압축기 최소 정지 3 분 (고저압 균형 후 재기동)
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
#define MAX_RUN_PT_MS (330u * 60u * 1000u)   // 10 kg: QA 모델 23 C 242 분, 43 C 238 분이라 240 분이면 덜 마른 채 끝남. QA 확정 전 어림
#define MAX_RUN_ALT_MS (360u * 60u * 1000u)  // 표준 코스, 1,000 m 이상
static uint8_t s_high_alt = 0;        // 시작할 때 HpIn.high_alt 를 붙잡음
static uint8_t s_soft_n = 0;          // 이번 운전 SW 고압 정지 횟수
static uint8_t s_mis_run = 0;         // 문 불일치가 운전 중에 시작됐나 (그때만 잠금)
static uint8_t s_fault_cool = 0;
static uint32_t s_hps_ms = 0;
static uint8_t s_hot = 0;
static uint8_t s_damp = 0;   // 최대 시간에 끝났는데 젖음
static uint8_t s_comp_ran = 0;   // 이번 전원에서 압축기가 돈 적 있음
static uint32_t s_dry_ms = 0, s_t_prev = 0;   // QA 12-26: 최대 시간은 실제 건조 시간 (RUN·CONFIRM) 만 셈
static uint32_t s_tank_t = 0, s_hps2_ms = 0;    // QA 12-26: 물통 가득 정지 시각 (압축기만 끄고 3 분 식힘 송풍·드럼)
static uint8_t s_ep = 0, s_ep_on = 0, s_ch_miss[2] = {0, 0};   // QA 12-26: 문 한 번 여닫는 동안 채널별 열림 봄, 같은 채널이 3 번 이어 못 보면 E29
static void fault_soft(HpCtrl* c, uint8_t err, uint8_t det, uint32_t t) {
  c->error = err; c->err_detail = det; c->comp = 0; c->t_comp_change = t;
  c->state = ST_COOL; c->t_cool = t; s_fault_cool = 1;
}
#define HP_PARAM_7CC_PTS_INIT { 28.2f, 56.3f, 45.0f, 60.0f, 57.0f, 78.6f, 35.0f, 45.0f, 32.6f, 56.3f, {28.2f, 32.6f, 40.0f, 45.0f, 49.0f, 56.3f} }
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
static uint32_t s_pt_wait = PT_UP_MS, s_pt_up_ms = 0;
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
static float s_cb_sum[6]; static uint16_t s_cb_n[6]; static uint8_t s_cb_i; static uint32_t s_cb_t;   // 식힘 송풍 회전수 10 s 칸 6개 (끝 1분)
static uint8_t s_fchk; static uint32_t s_fchk_t; static float s_fchk_sum; static uint16_t s_fchk_n;    // H09 시작 재확인
void hp_factory_ref(float rpm_cool, float rpm_still) {   // 공장 (또는 서비스 필터·코일 교체 뒤) 기준 재측정. 횟수를 모두 처음부터
  hp_log.fan_ref_cool = rpm_cool; hp_log.fan_ref_still = rpm_still; hp_log.cool_hi_n = 0; hp_log.h09_pend = 0; hp_log.warned = 0; hp_log.after_n = 0; hp_log.h04 = 0; hp_log.coil_n = 0; hp_log.coil_check = 0;
}
static float cool_rpm_1min(void) { float a = 0; uint32_t n = 0; for (int k = 0; k < 6; k++) { a += s_cb_sum[k]; n += s_cb_n[k]; } return n ? a / (float)n : 0.0f; }
static void filter_judge(HpCtrl* c, float m) {   // 식힘이 정상으로 끝날 때 한 번
  hp_log.fan_cool_last = m;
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
static uint8_t s_start_prev = 1;     // 1 로 시작: 전원 켤 때 눌려 있던 버튼은 누름으로 보지 않음
static uint8_t s_door_seen_open = 0; // 지난 운전 뒤 문 "열림" 을 한 번이라도 봤나 (센서 단락·붙음 확인)
static uint32_t s_door_mis_ms = 0;
static uint8_t s_mis_idle = 0, s_mis_open = 0; static uint32_t s_agree_ms = 0;   // 대기 중 채널 불일치 (비잠금)
#define DOOR_MIS_N 3   // 전장 12-26: 마지막 압축기 정지 시각. 0 = 전원 켠 때 (hp_log.comp_hot 이면 정전 뒤에도 3 분 기다림, 코스를 다시 시작해도 유지)
static float target_pct(uint8_t p) { return p == PRG_IRON ? 12.0f : (p == PRG_DELICATE ? 3.0f : 0.0f); }

void hp_fault_ext(HpCtrl* c, uint8_t detail) {   // 전장 12-26: 송풍 없이 바로 전부 끔 (차단 회로나 화재 감지를 믿을 수 없음)
  if (c->state == ST_FAULT && c->error != ERR_NONE && !s_fault_cool) return;
  s_fault_cool = 0; c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = detail;
}
void hp_init(HpCtrl* c, uint8_t program) {
  c->program = program; c->state = ST_IDLE; c->error = ERR_NONE; c->comp = 0; c->aux = 0; c->warn_filter = 0;
  c->t_start = c->t_comp_change = c->t_dry_ok = c->t_cool = c->t_pause_comp = c->t_drum_phase = 0;
  c->drum_dir = 0; c->dis_trips = 0; c->hz = 0; c->t_confirm = 0; c->t_resume = 0; c->confirm_n = 0; c->soft_hp = 0; c->warm_done = 0; c->ipm_fan = 0; s_v_low = 0; s_amb_lv = 0; s_pt_ms = 0; s_pt_wait = PT_UP_MS; s_pt_up_ms = 0; s_start_prev = 1; s_door_mis_ms = 0; s_mis_idle = 0; s_mis_open = 0; s_agree_ms = 0; s_fault_cool = 0; s_hps_ms = 0; s_hot = 0; s_damp = 0; s_comp_ran = hp_log.comp_hot; s_dry_ms = 0; s_t_prev = 0; s_tank_t = 0; s_hps2_ms = 0; s_ep = 0; s_ep_on = 0; s_ch_miss[0] = s_ch_miss[1] = 0; s_mis_run = 0; s_soft_n = 0; c->t_rpm_hi = 0; c->rpm_cap = 0; c->rpm_booked = 0; c->rpm_run_min = 0.0f; c->t_rpm_max = 0; c->warn_lint = 0; c->blow_only = 0;
  c->warn_sponge = hp_log.h04; c->blow_only = 0; c->warn_lint = 0; s_fchk = 0; s_cb_i = 0; s_cb_t = 0; for (int k = 0; k < 6; k++) { s_cb_sum[k] = 0; s_cb_n[k] = 0; }
 
  c->t_in_limit = (program == PRG_DELICATE) ? 55.0f : 68.0f;   // 드럼 입구 공기 상한 (옷감 보호)
  c->err_detail = ERRD_NONE;
  if (hp_log.fire_lock) { c->state = ST_FAULT; c->error = ERR_FIRE; }
  else if (hp_log.hps_lock) { c->state = ST_FAULT; c->error = ERR_HP; c->err_detail = ERRD_HPS_STUCK; }   // 12-26: 고압 스위치 잠금도 전원 재투입으로 안 풀림   // 12-25 서비스: 화재 잠금은 전원 재투입으로 안 풀림
}

static void comp_set(HpCtrl* c, uint8_t on, uint32_t t) {
  if (on == c->comp) return;
  if (on && hp_log.comp_hot && t - s_comp_off_ms < MIN_OFF_MS) return;
  if (on) { hp_log.comp_hot = 1; s_comp_ran = 1; }
  c->comp = on; c->t_comp_change = t;
}

void hp_step(HpCtrl* c, const HpIn* in, HpOut* o) {
  uint32_t t = in->t_ms;
  uint8_t comp_was = c->comp;
  int sensor_bad = isnan(in->t_drum_in) || isnan(in->t_cond) || isnan(in->t_dis) || isnan(in->t_drum_out);   /* t_amb 고장은 보조 팬 보통 단계로만 (치명 아님) */
  int active = (c->state == ST_RUN || c->state == ST_CONFIRM);
  uint8_t fin = hp_log.reed_fault ? 255 : in->filter_in;   // 스위치 고장이면 센서 없음으로 물러남 (매 기동 알림)
  if (fin == 0 && in->door_closed && (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL)) hp_log.reed_fault = 1;   // 문 닫힌 운전 중 "빠짐" = 스위치 고장
  // 성능 12-26: 코스별 최대 시간 (예상 최악 x 1.25). 10 kg 점 표일 때만, 7 kg 은 240 분 그대로. 나머지 코스 (빠른 300, 셔츠 150, 수건 240, 이불 270, 울 120, 시간 240) 는 hp_region 코스가 생기면 같은 표로
  const uint32_t max_sea = hp_param.hz_pts[0] <= 0.0f ? MAX_RUN_MS
                         : (c->program == PRG_DELICATE ? 120u * 60000u : c->program == PRG_IRON ? 300u * 60000u : MAX_RUN_PT_MS);
  // 성능·QA 12-26: 1,000 m 이상이면 표준 330 -> 360 분, 나머지 x 1.1. 시작할 때 정한 값을 그 운전 내내 씀
  const uint32_t max_run = !s_high_alt ? max_sea : max_sea == MAX_RUN_PT_MS ? MAX_RUN_ALT_MS : max_sea / 10u * 11u;
  if (s_t_prev && (c->state == ST_RUN || c->state == ST_CONFIRM)) s_dry_ms += t - s_t_prev;
  s_t_prev = t ? t : 1;
  const uint32_t slow_chk = hp_param.hz_pts[0] > 0.0f ? SLOW_CHECK_MS / 7u * 10u : SLOW_CHECK_MS;   // 10 kg 은 약 129 분에 판단
  // ---- 문 두 채널 교차 확인과 시작 에지
  uint8_t d1 = in->door_closed ? 1 : 0, d2 = (in->door2 == 255) ? d1 : (in->door2 ? 1 : 0);
  uint8_t door_ok = d1 && d2;                 // 하드웨어와 같은 논리: 어느 하나라도 열림이면 열림
  if (d1 != d2) { if (s_door_mis_ms == 0) { s_door_mis_ms = t ? t : 1; s_mis_run = (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL); } }
  else s_door_mis_ms = 0;
  s_door_seen_open |= (uint8_t)((d1 ? 0 : 1) | (d2 ? 0 : 2));   // 인증 12-26: 채널마다 "열림" 을 따로 봐야 함 (한 채널이 붙은 채 짧게 여닫은 경우)
  if (!door_ok) { if (!s_ep_on) { s_ep_on = 1; s_ep = 0; } s_ep |= (uint8_t)((d1 ? 0 : 1) | (d2 ? 0 : 2)); }
  else if (s_ep_on && d1 == d2) {   // 여닫음 한 번 끝
    s_ep_on = 0;
    if (in->door2 != 255) for (int k = 0; k < 2; k++) {
      if (s_ep & (1 << k)) s_ch_miss[k] = 0; else if (s_ch_miss[k] < 255u) s_ch_miss[k]++;
      if (s_ch_miss[k] >= DOOR_MIS_N && c->state != ST_FAULT) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_DOOR_MISMATCH; }
    }
  }
  uint8_t start_edge = (in->start_pressed && !s_start_prev && door_ok) ? 1 : 0;
  s_start_prev = in->start_pressed ? 1 : 0;
  if (s_door_mis_ms && t - s_door_mis_ms >= 2000u && c->state != ST_FAULT) {   // 2 s 넘게 두 채널이 다름
    if (!s_mis_run) {   // QA 12-26: 대기 중 (문을 살짝 연 채 등) 은 잠그지 않음: 시작 거부 + 문 안내, 3 회 이어지면 서비스 고장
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
  if (c->state == ST_IDLE && start_edge && fin == 0) c->warn_lint = 2;   // 필터 없이 압축기·팬 안 돌림
  else if (c->state == ST_IDLE) {
    if (start_edge && !in->hp_switch_ok) { c->state = ST_FAULT; c->error = ERR_HP; start_edge = 0;
      if (s_comp_ran) { c->err_detail = ERRD_HPS_STUCK; hp_log.hp_switch_trips++; hp_log.hps_lock = 1; }   // 압축기가 뜨거운 채 정전된 뒤 열려 있음 = 압력 열림 (E35, 전장 12-26)
      else c->err_detail = ERRD_HPS_WIRING; }   // 처음부터 열림 = 스위치·배선 (E36)
    if (start_edge) { s_high_alt = in->high_alt == 1; s_door_seen_open = 0; c->err_detail = ERRD_NONE; s_damp = 0; s_dry_ms = 0;
      hp_log.amb_start = in->t_amb; hp_log.amb_max = in->t_amb;
      s_hot = (!isnan(in->t_amb) && in->t_amb > 35.0f) ? 5 : 0; if (s_hot) hp_log.hot5_n++;
      if (fin == 255) c->warn_lint = hp_log.reed_fault ? 1 : 0;
      else {
        c->warn_lint = 0;   // 12-26: 필터를 뺀 기록으로 경고·송풍만 하지 않음 (법률·QA)
      }
      c->blow_only = 0; s_cb_i = 0; s_cb_t = 0; for (int k = 0; k < 6; k++) { s_cb_sum[k] = 0; s_cb_n[k] = 0; }
      if (hp_log.h09_pend && hp_log.fan_ref_still > 0.0f) { s_fchk = 1; s_fchk_t = t; s_fchk_sum = 0; s_fchk_n = 0; } else { s_fchk = 0; hp_log.h09_pend = 0; } c->state = ST_RUN; c->t_start = t; c->t_resume = t; c->t_drum_phase = t; c->drum_dir = 1; c->t_comp_change = 0; }
  }
  if (c->error != ERR_FIRE && !isnan(in->t_drum_out) && in->t_drum_out > FIRE_C) {   // 인증 12-26: 전원이 있으면 모든 상태 (대기·고장 정지·정전 복귀 뒤 포함) 감시
    c->state = ST_FAULT; c->error = ERR_FIRE; hp_log.fire_trips++; hp_log.fire_lock = 1;   // 잠금 (EEPROM): 서비스 점검 뒤 hp_service_clear_fire 로만 풀림
  }
  if (c->state != ST_IDLE && c->state != ST_FAULT && !isnan(in->t_hs) && in->t_hs > 105.0f) {
    c->state = ST_FAULT; c->error = ERR_IPM; hp_log.ipm_trips++;   // 팬 고장 대비 마지막 보호
  }
  if (c->state != ST_IDLE && c->state != ST_DONE && c->state != ST_FAULT) {
    if (s_fault_cool) { if (!door_ok) c->state = ST_FAULT;
      else if (isnan(in->t_drum_out)) { c->state = ST_FAULT; c->err_detail = ERRD_NTC_DRUM_OUT; } }   // 인증 12-26: 식힘 중 화재 감지를 잃으면 바로 전부 끔   // 식힘 중 문을 열면 (빨래 꺼냄) 바로 멈춤
    else if (sensor_bad) {
      if (isnan(in->t_drum_out)) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_NTC_DRUM_OUT; }   // 화재 감지를 잃음: 송풍 없이 바로 멈춤
      else fault_soft(c, ERR_SENSOR, isnan(in->t_drum_in) ? ERRD_NTC_DRUM_IN : isnan(in->t_cond) ? ERRD_NTC_COND : ERRD_NTC_DIS, t); }
    else if (c->state != ST_PAUSE_DOOR && door_ok && in->mot_fault == ERRD_BLOWER) { c->state = ST_FAULT; c->error = ERR_SENSOR; c->err_detail = ERRD_BLOWER; }   // 전장 12-26: 바람이 없으면 식힘도 못 함 -> 압축기부터 전부 끔
    else if (c->state != ST_PAUSE_DOOR && door_ok && in->mot_fault >= ERRD_BELT && in->mot_fault <= ERRD_DRUM_MOTOR) fault_soft(c, ERR_SENSOR, in->mot_fault, t);   // 드럼이 안 돌면 가열을 끄고 송풍만으로 식힘
    else if (!door_ok && c->state != ST_PAUSE_DOOR) { c->state = ST_PAUSE_DOOR; }
    else if (door_ok && c->state == ST_PAUSE_DOOR && in->tank_full) { c->state = ST_PAUSE_TANK; s_tank_t = 0; }
    else if (door_ok && c->state == ST_PAUSE_DOOR && start_edge && s_door_seen_open != 3) { c->err_detail = ERRD_DOOR_NO_OPEN; }   // 한 채널이 열림을 못 봄 -> 문을 다시 열었다 닫아야 함
    else if (door_ok && c->state == ST_PAUSE_DOOR && start_edge) { c->err_detail = ERRD_NONE; s_door_seen_open = 0; c->state = ST_RUN; c->t_dry_ok = 0; c->t_resume = t; }   // 닫힌 뒤 새 누름만
    if ((c->state == ST_RUN || c->state == ST_CONFIRM) && in->tank_full) { c->state = ST_PAUSE_TANK; s_tank_t = t ? t : 1; }
    if (c->state == ST_PAUSE_TANK && !in->tank_full && door_ok && start_edge) { c->state = ST_RUN; c->t_resume = t; }   // 물통 비운 뒤에도 새 누름만
  }
  // ---- 압축기
  uint8_t want = 0;
  active = (c->state == ST_RUN || c->state == ST_CONFIRM);
  if (active) {
    want = c->comp;
    if (c->comp && in->t_cond >= (hp_param.hz_pts[0] > 0.0f ? SOFT_HP_PT_C : SOFT_HP_C)) { if (s_soft_n < 255u) s_soft_n++; c->soft_hp = 1; c->comp = 0; c->t_comp_change = t; want = 0; hp_log.soft_hp_trips++; }   // SW 고압 제한: 고장 횟수에 넣지 않음
    if (hp_param.hz_pts[0] > 0.0f && s_soft_n >= SOFT_HP_MAX) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; c->err_detail = ERRD_SOFT_HP_END; if (hp_log.soft_end_n < 65535u) hp_log.soft_end_n++; s_damp = 1; }   /* 더운 방이면 H05/H06 이 먼저 보임 */   // QA 12-26: SW 고압 5 회. 더운 방이 아니면 H04 (바닥 필터·열교환기 보풀), 더운 방이면 H05/H06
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
    int trip = (in->t_dis >= DIS_TRIP_C) || (in->t_drum_in >= c->t_in_limit);
    if (c->state == ST_COOL) { want = 0; }
    else if (c->comp && trip) {
      want = 0;
      if (in->t_dis >= DIS_TRIP_C) c->dis_trips++;
      if (c->dis_trips >= 3) c->warn_filter = 1;          // 반복 과열 = 필터·증발기 막힘 의심
      c->comp = 0; c->t_comp_change = t;
      if (c->dis_trips >= 6) fault_soft(c, ERR_HP, ERRD_DIS_OVERHEAT, t);
    } else if (!c->comp && !c->soft_hp && in->t_drum_in < c->t_in_limit - 6.0f && in->t_dis < DIS_TRIP_C - 15.0f && in->hp_switch_ok
               && t - c->t_resume >= STAGGER_MS) {
      want = 1;
    }
    if (c->blow_only || s_fchk) want = 0;   // 12-26: H09 (막힘 심함) 송풍만, 재확인 60 s 동안도 압축기 끔
    if (want && !c->comp) comp_set(c, 1, t);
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
    if (s_hot == 0 && in->t_amb > 35.0f) { s_hot = 6; hp_log.hot6_n++; }
  }
  // ---- 진행이 너무 느리면 필터 청소 경고 (90 분에 수분 40 % 넘게 남음)
  if (c->state == ST_RUN && s_dry_ms >= slow_chk && in->moist_pct > SLOW_MOIST_PCT) c->warn_filter = 1;
  // ---- 송풍기 회전수: 운전 중 안전망만 (막힘 판정은 식힘 끝 filter_judge, 12-26 줄 270~284 옛 학습 지움)
  if (c->state == ST_RUN && in->fan_rpm > 500.0f && !s_fchk) {
    c->rpm_cap = (in->fan_rpm > RPM_CAP) ? 1 : (in->fan_rpm < RPM_CAP - 100.0f ? 0 : c->rpm_cap);
    if (in->fan_rpm >= RPM_MAX - 20.0f) { if (c->t_rpm_max == 0) c->t_rpm_max = t; if (t - c->t_rpm_max >= 60000u) c->warn_filter = 1; c->rpm_cap = 1; }
    else c->t_rpm_max = 0;
  }
  // ---- H09 재확인: 시작 처음 60 s 는 압축기·드럼 멈춤, 송풍만. 20~60 s 평균을 드럼 멈춤 기준과 비교
  if (s_fchk && c->state == ST_RUN) {
    uint32_t e = t - s_fchk_t;
    if (e >= FR_CHK_FROM && in->fan_rpm > 500.0f) { s_fchk_sum += in->fan_rpm; s_fchk_n++; }
    if (e >= FR_CHK_MS) {
      float m = s_fchk_n ? s_fchk_sum / (float)s_fchk_n : 0.0f;
      if (m > 0.0f && m <= hp_log.fan_ref_still * FR_REL_K) { hp_log.h09_pend = 0; c->blow_only = 0; }   // 풀림: 그대로 건조
      else if (m > 0.0f) c->blow_only = 1;                                                          // 아직 높음: 이번 운전 송풍만 (H09), 다음 시작 때 다시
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
    if (in->t_cond > hp_param.tc_warm_end) c->warm_done = 1;
    float base = c->warm_done ? hp_param.hz_run : hp_param.hz_warm;   // 55 Hz 데우기 -> 45 Hz 상한, 64 C 넘으면 아래 감속으로 35 Hz
    if (c->program == PRG_DELICATE) base = HZ_MIN + 10.0f;
    float want_hz = base;
    if (in->t_cond > TC_TARGET - 2.0f) want_hz = base - (in->t_cond - (TC_TARGET - 2.0f)) * 10.0f;   // 1 K 당 10 Hz 감속
    if (in->t_drum_in > c->t_in_limit - 3.0f) { float w2 = base - (in->t_drum_in - (c->t_in_limit - 3.0f)) * 8.0f; if (w2 < want_hz) want_hz = w2; }
    if (!isnan(in->t_hs) && in->t_hs > 95.0f) { want_hz = HZ_MIN; if (c->hz > HZ_MIN + 1.0f) hp_log.ipm_derate++; }   // QA 12-23: IPM 케이스 95 C 넘으면 감속
    if (c->rpm_cap && want_hz > RPM_HZ_CAP) want_hz = RPM_HZ_CAP;   // 12-25: 필터 막힘 팬 3,400 rpm 초과
    if (isnan(in->v_in) || in->v_in < V_LOW_ON) s_v_low = 1; else if (in->v_in > V_LOW_OFF) s_v_low = 0;
    { float vl = hp_param.hz_vlow > 0.0f ? hp_param.hz_vlow : SKIP_LO; if (s_v_low && want_hz > vl) want_hz = vl; }
    if (isnan(in->t_amb)) {   // QA 12-26: 실내 NTC 고장이면 더운 방으로 봄, 오류 번호만 남기고 계속
      if (c->err_detail == ERRD_NONE) c->err_detail = ERRD_NTC_AMB;
      if (hp_param.hz_pts[0] > 0.0f) want_hz = hp_param.hz_pts[0];
    } else if (hp_param.hz_amb30 > 0.0f) {
      if (in->t_amb > 35.0f) s_amb_lv = 2;
      else if (in->t_amb > 30.0f) { if (s_amb_lv < 1 || in->t_amb < 34.0f) s_amb_lv = 1; }
      else if (in->t_amb < 29.0f) s_amb_lv = 0;
      else if (s_amb_lv > 1) s_amb_lv = 1;
      float al = s_amb_lv == 2 ? hp_param.hz_amb35 : hp_param.hz_amb30;
      if (s_amb_lv && want_hz > al) want_hz = al;
    }
    if (hp_param.hz_pts[0] <= 0.0f && want_hz > HZ_HI_LIM) want_hz = HZ_HI_LIM;   // 전장·성능 12-26: 온도가 낮을 때만 55 Hz 넘게 허용하던 조건을 지움 (쓰지 않는 길이고 법률 요청). 실제 850 W 한도는 RX26T 가 버스 전력으로 지킴
    if (want_hz < HZ_MIN) want_hz = HZ_MIN;
    if (want_hz > SKIP_LO && want_hz < SKIP_HI) want_hz = SKIP_LO;   // 금지 대역은 목표로 삼지 않음
    int pts = hp_param.hz_pts[0] > 0.0f;
    if (pts) {   // 정해진 점에만 머묾: 원하는 값 이하의 가장 높은 점, 옮길 때는 한 번에 (실제 가감속은 RX26T 10 Hz/s 이상)
      float p = hp_param.hz_pts[0];
      for (int i = 1; i < 6; i++) if (hp_param.hz_pts[i] > 0.0f && hp_param.hz_pts[i] <= want_hz + 0.01f) p = hp_param.hz_pts[i];
      if (c->hz >= hp_param.hz_pts[0] && p > c->hz) {
        if (t - s_pt_ms < (c->warm_done ? s_pt_wait : 30000u)) p = c->hz;   // 데우기도 30 초에 한 칸씩 (43 C 에서 바로 56 Hz 로 뛰면 SW 고압 정지가 반복됨)
        else { for (int i = 1; i < 6; i++) if (hp_param.hz_pts[i] > c->hz + 0.1f) { p = hp_param.hz_pts[i]; break; } s_pt_up_ms = t; }
      } else if (c->warm_done && p < c->hz && s_pt_up_ms) {
        if (t - s_pt_up_ms < 600000u) s_pt_wait = (s_pt_wait * 2u > PT_UP_MAX_MS) ? PT_UP_MAX_MS : s_pt_wait * 2u; else s_pt_wait = PT_UP_MS;
        s_pt_up_ms = 0;
      }
      if (c->hz < hp_param.hz_pts[0]) p = hp_param.hz_pts[0];   // 기동은 가장 낮은 점에서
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
  } else c->hz = 0;
  // ---- 보조 냉각팬: 감속 하한에서도 응축이 올라갈 때만
  uint8_t aux_was = c->aux;
  int ptm = hp_param.hz_pts[0] > 0.0f;   // 점 표에서는 28.2·32.6 Hz 에서 62 C 부터 켜고 58 C 에서 끔 (칸을 옮길 때마다 팬이 꺼져 응축이 튀는 것 방지)
  if (c->comp && c->hz <= (ptm ? hp_param.hz_pts[1] : HZ_MIN) + 0.5f && in->t_cond >= (ptm ? TC_TARGET - 2.0f : TC_TARGET)) c->aux = (in->t_amb > hp_param.amb_hi) ? 2 : 1;
  else if (!c->comp || (in->t_cond <= (ptm ? 58.0f : AUX_OFF_C) && (!ptm || t - s_aux_ms >= PT_UP_MS))) c->aux = 0;
  if (ptm && c->comp && s_amb_lv == 2) c->aux = 2;   // 성능 12-26: 35 C 넘는 방에서는 압축기가 도는 동안 보조 팬 고속 고정
  if (c->aux && !aux_was) s_aux_ms = t;   // 점 표에서는 한 번 켜면 3 분 이상
  if (c->aux == 1 && in->t_amb > hp_param.amb_hi) c->aux = 2;   // 성능 12-23: 실내 35 C 넘으면 보조 팬 고속 (43 C 에서 SW 정지 0 회 목표)
  // ---- 건조 종료 판단
  if (c->state == ST_RUN) {
    if (in->moist_pct <= target_pct(c->program) + 0.5f) {
      if (c->t_dry_ok == 0) c->t_dry_ok = t;
      if (t - c->t_dry_ok >= DRY_CONFIRM_MS) {
        if (c->confirm_n < CONFIRM_MAX) { c->state = ST_CONFIRM; c->t_confirm = t; c->confirm_n++; }
        else { c->state = ST_COOL; c->t_cool = t; }
      }
    } else c->t_dry_ok = 0;
    if (s_dry_ms >= max_run) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; if (hp_log.timeout_n < 65535u) hp_log.timeout_n++; if (in->moist_pct > target_pct(c->program) + 2.0f) s_damp = 1; }
  } else if (c->state == ST_CONFIRM) {
    // 확인 회전: 가열·송풍 그대로 5 분 더 돌리며 전극 재확인. 덩어리 속 젖은 빨래가 전극에 닿으면 다시 RUN
    if (in->moist_pct > target_pct(c->program) + 2.0f) { c->state = ST_RUN; c->t_dry_ok = 0; }
    else if (t - c->t_confirm >= confirm_ms(c->t_confirm - c->t_start) || in->moist_pct <= OVERDRY_PCT) { c->state = ST_COOL; c->t_cool = t; }
    if (s_dry_ms >= max_run) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; if (hp_log.timeout_n < 65535u) hp_log.timeout_n++; if (in->moist_pct > target_pct(c->program) + 2.0f) s_damp = 1; }
  } else if (c->state == ST_COOL && t - c->t_cool >= COOL_MS && ((!isnan(in->t_drum_out) && in->t_drum_out <= COOL_END_C) || t - c->t_cool >= COOL_MAX_MS)) {
    if (s_fault_cool) c->state = ST_FAULT; else { c->state = ST_DONE; hp_log.door_mis_n = 0; if (c->error == ERR_NONE && !c->blow_only) filter_judge(c, cool_rpm_1min()); }   // 운전 끝 필터 비우기 알림은 그대로 매 운전 (o->warn_lint, DONE)
  }
  // ---- 드럼 정역
  uint8_t drum = 0;
  if (!in->tank_full) s_tank_t = 0;   // 인증 12-26: 물통을 한 번 빼면 식힘 끝 (다시 꽂아도 새 누름 전 움직임 없음)
  uint8_t tank_cool = (c->state == ST_PAUSE_TANK && s_tank_t && t - s_tank_t < COOL_MS && door_ok && in->tank_full);   // 물통을 빼면 식힘도 멈춤 (새 누름 전 움직임 없음)
  if (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || tank_cool) {
    uint32_t ph = t - c->t_drum_phase;
    uint32_t len = (c->drum_dir == 1) ? (c->state == ST_CONFIRM ? FWD_CONFIRM_MS : FWD_MS) : REV_MS;
    if (ph >= len + STOP_MS) { c->drum_dir = (c->drum_dir == 1) ? 2 : 1; c->t_drum_phase = t; ph = 0; }
    drum = (ph < len) ? c->drum_dir : 0;
    if (s_fchk && c->state == ST_RUN) drum = 0;   // H09 재확인은 드럼 멈춤 기준과 같은 조건
  }
  if (c->error == ERR_SENSOR && c->err_detail >= ERRD_BELT && c->err_detail <= ERRD_DRUM_MOTOR) drum = 0;   // 고장 난 드럼 축은 식힘 중에도 안 돌림
  if (!door_ok) drum = 0;   // 이중 확인 (하드웨어 차단이 먼저 끊음)
  // 방열판 팬 (칩 12-24, QA 값에서 역산한 추정): 압축기 운전 중 항상 돌되, 230 V 급 입력·케이스 75 C 미만이면 감속 (1.5 CFM, 약 0.6 W),
  // 케이스 75 C 이상이거나 입력 198 V 미만이거나 NTC 고장이면 전속 (3 CFM). 압축기 정지 중에는 케이스 60 C 아래로 내려가면 끔.
  if (c->comp || isnan(in->t_hs) || in->t_hs >= 70.0f) c->ipm_fan = 1;
  else if (in->t_hs <= 60.0f) c->ipm_fan = 0;
  o->ipm_fan = c->ipm_fan;
  o->ipm_fan_pct = !c->ipm_fan ? 0 : ((isnan(in->t_hs) || in->t_hs >= 75.0f || isnan(in->v_in) || in->v_in < 198.0f) ? 100 : FAN_SLOW_PCT);
  if (comp_was && !c->comp) s_comp_off_ms = t;
  if (!c->comp && hp_log.comp_hot && t - s_comp_off_ms >= MIN_OFF_MS) hp_log.comp_hot = 0;
  o->comp = c->comp; o->comp_hz = c->hz; o->aux_fan = c->aux; o->drum_dir = drum;
  o->fan_pct = (c->state == ST_RUN || c->state == ST_CONFIRM) ? 100 : ((c->state == ST_COOL || tank_cool) ? 60 : 0);
  o->pump = (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || c->state == ST_PAUSE_TANK) ? (((t / 1000u) % 120u) < 12u) : 0;
  o->buzzer = (c->state == ST_DONE || c->state == ST_FAULT || c->state == ST_PAUSE_TANK) ? 1 : 0;
  o->state = c->state; o->error = c->error; o->warn_filter = c->warn_filter; o->err_detail = c->err_detail; o->warn_sponge = c->warn_sponge; o->warn_hot = s_hot; o->alarm_fire = (c->state == ST_FAULT && c->error == ERR_FIRE) ? 1 : 0; o->warn_damp = s_damp; o->warn_lint = (c->warn_lint || c->state == ST_DONE) ? 1 : 0; o->blow_only = c->blow_only;   // 운전 끝마다 청소 알림 (QA 가)
}
