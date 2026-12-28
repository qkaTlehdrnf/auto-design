#include "hp_ctrl.h"
#include <math.h>

#define HPS_STUCK_MS 600000u  // 고압 스위치 고착 판정 10 분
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
#define LINT_WARN_N  2u       // 12-25 QA (나): 필터를 마지막으로 뺀 뒤 운전 2회면 기동 때 경고
#define LINT_LIMIT_N 4u       // 4회면 송풍만 (압축기 안 켬, 성능 의견: 거부보다 고객 불만 적음, 최종은 QA). 시제품 가득 차는 회차로 다시 정함
#define RPM_DRIFT_N  10u      // 청소 감지 없으면 10회당 +0.5 %, 합계 5 % 까지 (그 뒤 고정)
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
HpParam hp_param = { 35.0f, 55.0f, 45.0f, 60.0f, 57.0f, 69.0f, 35.0f };
#define HZ_MIN  (hp_param.hz_min)
#define SKIP_LO (hp_param.skip_lo)
#define SKIP_HI (hp_param.skip_hi)
static float skip_band(float hz, float prev) {
  if (hz > SKIP_LO && hz < SKIP_HI) return (prev >= SKIP_HI) ? SKIP_HI : SKIP_LO;   // 금지 대역 안에 머물지 않음 (지나갈 때만 통과)
  return hz;
}
static float target_pct(uint8_t p) { return p == PRG_IRON ? 12.0f : (p == PRG_DELICATE ? 3.0f : 0.0f); }

void hp_init(HpCtrl* c, uint8_t program) {
  c->program = program; c->state = ST_IDLE; c->error = ERR_NONE; c->comp = 0; c->aux = 0; c->warn_filter = 0;
  c->t_start = c->t_comp_change = c->t_dry_ok = c->t_cool = c->t_pause_comp = c->t_drum_phase = 0;
  c->drum_dir = 0; c->dis_trips = 0; c->hz = 0; c->t_confirm = 0; c->t_resume = 0; c->confirm_n = 0; c->soft_hp = 0; c->warm_done = 0; c->ipm_fan = 0; c->t_rpm_hi = 0; c->rpm_cap = 0; c->rpm_booked = 0; c->rpm_run_min = 0.0f; c->t_rpm_max = 0; c->warn_lint = 0; c->blow_only = 0;
  c->warn_sponge = (hp_log.hi_start_runs >= RPM_SPONGE_N) ? 1 : 0;
 
  c->t_in_limit = (program == PRG_DELICATE) ? 55.0f : 68.0f;   // 드럼 입구 공기 상한 (옷감 보호)
  c->err_detail = ERRD_NONE;
  if (hp_log.fire_lock) { c->state = ST_FAULT; c->error = ERR_FIRE; }   // 12-25 서비스: 화재 잠금은 전원 재투입으로 안 풀림
}

static void comp_set(HpCtrl* c, uint8_t on, uint32_t t) {
  if (on == c->comp) return;
  if (on && t - c->t_comp_change < MIN_OFF_MS && c->t_comp_change != 0) return;
  c->comp = on; c->t_comp_change = t;
}

void hp_step(HpCtrl* c, const HpIn* in, HpOut* o) {
  uint32_t t = in->t_ms;
  int sensor_bad = isnan(in->t_drum_in) || isnan(in->t_cond) || isnan(in->t_dis) || isnan(in->t_drum_out);   /* t_amb 고장은 보조 팬 보통 단계로만 (치명 아님) */
  int active = (c->state == ST_RUN || c->state == ST_CONFIRM);
  uint8_t fin = hp_log.reed_fault ? 255 : in->filter_in;   // 스위치 고장이면 센서 없음으로 물러남 (매 기동 알림)
  if (fin == 0) { hp_log.runs_since_filter_out = 0; hp_log.reed_seen_out = 1; }   // 12-25 QA: 필터를 뺐다 = 청소한 것으로 봄
  if (fin == 0 && in->door_closed && (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL)) hp_log.reed_fault = 1;   // 문 닫힌 운전 중 "빠짐" = 스위치 고장
  if (c->state == ST_IDLE && in->start_pressed && in->door_closed && fin == 0) c->warn_lint = 2;   // 필터 없이 압축기·팬 안 돌림
  else if (c->state == ST_IDLE) {
    if (in->start_pressed && in->door_closed) {
      if (fin == 255) c->warn_lint = hp_log.reed_fault ? 1 : 0;
      else {
        if (hp_log.runs_since_filter_out >= LINT_WARN_N) c->warn_lint = 1;
        if (hp_log.runs_since_filter_out >= LINT_LIMIT_N) c->blow_only = 1;
        if (hp_log.runs_since_filter_out < 255u) hp_log.runs_since_filter_out++;
      } c->state = ST_RUN; c->t_start = t; c->t_resume = t; c->t_drum_phase = t; c->drum_dir = 1; c->t_comp_change = 0; }
  }
  if (c->state != ST_IDLE && c->state != ST_FAULT && !isnan(in->t_drum_out) && in->t_drum_out > FIRE_C) {
    c->state = ST_FAULT; c->error = ERR_FIRE; hp_log.fire_trips++; hp_log.fire_lock = 1;   // 잠금 (EEPROM): 서비스 점검 뒤 hp_service_clear_fire 로만 풀림
  }
  if (c->state != ST_IDLE && c->state != ST_FAULT && !isnan(in->t_hs) && in->t_hs > 105.0f) {
    c->state = ST_FAULT; c->error = ERR_IPM; hp_log.ipm_trips++;   // 팬 고장 대비 마지막 보호
  }
  if (c->state != ST_IDLE && c->state != ST_DONE && c->state != ST_FAULT) {
    if (sensor_bad) { c->state = ST_FAULT; c->error = ERR_SENSOR;
      c->err_detail = isnan(in->t_drum_in) ? ERRD_NTC_DRUM_IN : isnan(in->t_cond) ? ERRD_NTC_COND : isnan(in->t_dis) ? ERRD_NTC_DIS : ERRD_NTC_DRUM_OUT; }
    else if (!in->door_closed && c->state != ST_PAUSE_DOOR) { c->state = ST_PAUSE_DOOR; }
    else if (in->door_closed && c->state == ST_PAUSE_DOOR) { c->state = in->tank_full ? ST_PAUSE_TANK : ST_RUN; c->t_dry_ok = 0; c->t_resume = t; }
    if ((c->state == ST_RUN || c->state == ST_CONFIRM) && in->tank_full) c->state = ST_PAUSE_TANK;
    if (c->state == ST_PAUSE_TANK && !in->tank_full && in->door_closed) { c->state = ST_RUN; c->t_resume = t; }
  }
  // ---- 압축기
  uint8_t want = 0;
  active = (c->state == ST_RUN || c->state == ST_CONFIRM);
  if (active) {
    want = c->comp;
    if (c->comp && in->t_cond >= SOFT_HP_C) { c->soft_hp = 1; c->comp = 0; c->t_comp_change = t; want = 0; hp_log.soft_hp_trips++; }   // SW 고압 제한: 고장 횟수에 넣지 않음
    if (c->soft_hp && in->t_cond <= SOFT_HP_RE_C) c->soft_hp = 0;
    int trip = (in->t_dis >= DIS_TRIP_C) || (in->t_drum_in >= c->t_in_limit) || !in->hp_switch_ok;
    if (c->comp && trip) {
      want = 0;
      if (in->t_dis >= DIS_TRIP_C || !in->hp_switch_ok) c->dis_trips++;
      if (!in->hp_switch_ok) hp_log.hp_switch_trips++;
      if (c->dis_trips >= 3) c->warn_filter = 1;          // 반복 과열 = 필터·증발기 막힘 의심
      if (c->dis_trips >= 6) { c->state = ST_FAULT; c->error = ERR_HP; c->err_detail = !in->hp_switch_ok ? ERRD_HPS_REPEAT : ERRD_DIS_OVERHEAT; }
      c->comp = 0; c->t_comp_change = t;
    } else if (!c->comp && !c->soft_hp && in->t_drum_in < c->t_in_limit - 6.0f && in->t_dis < DIS_TRIP_C - 15.0f && in->hp_switch_ok
               && t - c->t_resume >= STAGGER_MS) {
      want = 1;
    }
    if (c->blow_only) want = 0;   // 12-25: 린트 필터 4회 안 뺌 -> 송풍만
    if (want && !c->comp) comp_set(c, 1, t);
  } else if (c->comp) {
    c->comp = 0; c->t_comp_change = t;                    // 운전 외 상태에선 즉시 정지
  }
  // ---- 고압 스위치가 압축기 정지 중에도 10 분 넘게 열려 있으면 스위치/배선 고장
  if (active && !c->comp && !in->hp_switch_ok) {
    if (c->t_pause_comp == 0) c->t_pause_comp = t;
    if (t - c->t_pause_comp >= HPS_STUCK_MS) { c->state = ST_FAULT; c->error = ERR_HP; c->err_detail = ERRD_HPS_STUCK; }
  } else c->t_pause_comp = 0;
  // ---- 진행이 너무 느리면 필터 청소 경고 (90 분에 수분 40 % 넘게 남음)
  if (c->state == ST_RUN && t - c->t_start >= SLOW_CHECK_MS && in->moist_pct > SLOW_MOIST_PCT) c->warn_filter = 1;
  // ---- 12-25: 송풍기 회전수로 필터 막힘 감시 (정풍량이라 막히면 회전수가 오름)
  if (c->state == ST_RUN && in->fan_rpm > 500.0f && t - c->t_start >= RPM_LEARN_MS) {
    if (!c->rpm_booked) {
      if (c->rpm_run_min <= 0.0f || in->fan_rpm < c->rpm_run_min) c->rpm_run_min = in->fan_rpm;
      if (t - c->t_start >= RPM_BOOK_MS) {   // 운전 1회 기록 (12-25 QA: 떠다니는 기준 막기)
        float m = c->rpm_run_min;
        if (hp_log.fan_rpm_ref <= 0.0f || (hp_log.fan_rpm_last > 0.0f && m < hp_log.fan_rpm_last * RPM_CLEAN_K)) {
          if (hp_log.fan_rpm_ref > 0.0f && in->filter_in != 255 && !hp_log.reed_seen_out) hp_log.reed_fault = 1;   // 12-25 QA: 회전수로는 청소했는데 스위치가 한 번도 안 바뀜 = 고장
          hp_log.fan_rpm_ref = m; hp_log.runs_since_clean = 0; hp_log.ref_drift_pct = 0.0f; hp_log.reed_seen_out = 0;   // 처음 또는 청소 감지: 기준 다시 잡음
        } else {
          if (m < hp_log.fan_rpm_ref) hp_log.fan_rpm_ref = m;                                  // 아래로는 자유
          if (hp_log.runs_since_clean < 0xFFFFu) hp_log.runs_since_clean++;
          if (hp_log.runs_since_clean % RPM_DRIFT_N == 0 && hp_log.ref_drift_pct < 5.0f) { hp_log.fan_rpm_ref *= 1.005f; hp_log.ref_drift_pct += 0.5f; }
        }
        if (hp_log.first_n < 10u) { hp_log.first_sum += m; hp_log.first_n++; if (hp_log.first_n == 10u) hp_log.fan_rpm_first = hp_log.first_sum / 10.0f; }
        if (m > hp_log.fan_rpm_ref * RPM_WARN_K) { if (hp_log.hi_start_runs < 255u) hp_log.hi_start_runs++; } else hp_log.hi_start_runs = 0;
        c->warn_sponge = (hp_log.hi_start_runs >= RPM_SPONGE_N) ? 1 : 0;
        hp_log.fan_rpm_last = m; c->rpm_booked = 1;
      }
    }
    if (hp_log.fan_rpm_ref > 0.0f && in->fan_rpm > hp_log.fan_rpm_ref * RPM_WARN_K) { if (c->t_rpm_hi == 0) c->t_rpm_hi = t; if (t - c->t_rpm_hi >= 60000u) c->warn_filter = 1; }
    else c->t_rpm_hi = 0;
    c->rpm_cap = (in->fan_rpm > RPM_CAP) ? 1 : (in->fan_rpm < RPM_CAP - 100.0f ? 0 : c->rpm_cap);
    if (in->fan_rpm >= RPM_MAX - 20.0f) { if (c->t_rpm_max == 0) c->t_rpm_max = t; if (t - c->t_rpm_max >= 60000u) c->warn_filter = 1; c->rpm_cap = 1; }
    else c->t_rpm_max = 0;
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
    if (want_hz < HZ_MIN) want_hz = HZ_MIN;
    float prev = c->hz;
    if (prev < HZ_MIN) prev = HZ_MIN;
    float step = HZ_RAMP * 2.0f;                                         // 호출 주기 약 2 s 가정 -> 1 Hz/주기
    float nx = (want_hz > prev + step) ? prev + step : (want_hz < prev - step) ? prev - step : want_hz;
    c->hz = skip_band(nx, c->hz);
  } else c->hz = 0;
  // ---- 보조 냉각팬: 감속 하한에서도 응축이 올라갈 때만
  if (c->comp && c->hz <= HZ_MIN + 0.5f && in->t_cond >= TC_TARGET) c->aux = (in->t_amb > hp_param.amb_hi) ? 2 : 1;
  else if (!c->comp || in->t_cond <= AUX_OFF_C) c->aux = 0;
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
    if (t - c->t_start >= MAX_RUN_MS) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; }
  } else if (c->state == ST_CONFIRM) {
    // 확인 회전: 가열·송풍 그대로 5 분 더 돌리며 전극 재확인. 덩어리 속 젖은 빨래가 전극에 닿으면 다시 RUN
    if (in->moist_pct > target_pct(c->program) + 2.0f) { c->state = ST_RUN; c->t_dry_ok = 0; }
    else if (t - c->t_confirm >= confirm_ms(c->t_confirm - c->t_start) || in->moist_pct <= OVERDRY_PCT) { c->state = ST_COOL; c->t_cool = t; }
    if (t - c->t_start >= MAX_RUN_MS) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; }
  } else if (c->state == ST_COOL && t - c->t_cool >= COOL_MS) {
    c->state = ST_DONE;
  }
  // ---- 드럼 정역
  uint8_t drum = 0;
  if (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL) {
    uint32_t ph = t - c->t_drum_phase;
    uint32_t len = (c->drum_dir == 1) ? (c->state == ST_CONFIRM ? FWD_CONFIRM_MS : FWD_MS) : REV_MS;
    if (ph >= len + STOP_MS) { c->drum_dir = (c->drum_dir == 1) ? 2 : 1; c->t_drum_phase = t; ph = 0; }
    drum = (ph < len) ? c->drum_dir : 0;
  }
  // 방열판 팬 (칩 12-24, QA 값에서 역산한 추정): 압축기 운전 중 항상 돌되, 230 V 급 입력·케이스 75 C 미만이면 감속 (1.5 CFM, 약 0.6 W),
  // 케이스 75 C 이상이거나 입력 198 V 미만이거나 NTC 고장이면 전속 (3 CFM). 압축기 정지 중에는 케이스 60 C 아래로 내려가면 끔.
  if (c->comp || isnan(in->t_hs) || in->t_hs >= 70.0f) c->ipm_fan = 1;
  else if (in->t_hs <= 60.0f) c->ipm_fan = 0;
  o->ipm_fan = c->ipm_fan;
  o->ipm_fan_pct = !c->ipm_fan ? 0 : ((isnan(in->t_hs) || in->t_hs >= 75.0f || isnan(in->v_in) || in->v_in < 198.0f) ? 100 : FAN_SLOW_PCT);
  o->comp = c->comp; o->comp_hz = c->hz; o->aux_fan = c->aux; o->drum_dir = drum;
  o->fan_pct = (c->state == ST_RUN || c->state == ST_CONFIRM) ? 100 : (c->state == ST_COOL ? 60 : 0);
  o->pump = (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_COOL || c->state == ST_PAUSE_TANK) ? (((t / 1000u) % 120u) < 12u) : 0;
  o->buzzer = (c->state == ST_DONE || c->state == ST_FAULT || c->state == ST_PAUSE_TANK) ? 1 : 0;
  o->state = c->state; o->error = c->error; o->warn_filter = c->warn_filter; o->err_detail = c->err_detail; o->warn_sponge = c->warn_sponge; o->warn_lint = (c->warn_lint || c->state == ST_DONE) ? 1 : 0; o->blow_only = c->blow_only;   // 운전 끝마다 청소 알림 (QA 가)
}
