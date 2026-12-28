#include "hp_ctrl.h"
#include <math.h>

#define HPS_STUCK_MS 600000u  // 고압 스위치 고착 판정 10 분
#define SLOW_CHECK_MS (90u * 60u * 1000u)
#define SLOW_MOIST_PCT 40.0f
#define MIN_OFF_MS  180000u   // 압축기 최소 정지 3 분 (고저압 균형 후 재기동)
#define DIS_TRIP_C  105.0f    // 토출 온도 보호
#define AUX_ON_C    66.0f
#define AUX_OFF_C   62.0f
#define DRY_CONFIRM_MS 60000u
#define COOL_MS     180000u
#define MAX_RUN_MS  (240u * 60u * 1000u)
#define FWD_MS      240000u   // 정회전 4 분
#define REV_MS      30000u    // 역회전 30 초 (엉킴 방지)
#define STOP_MS     3000u     // 방향 바꿀 때 정지

static float target_pct(uint8_t p) { return p == PRG_IRON ? 12.0f : (p == PRG_DELICATE ? 3.0f : 0.0f); }

void hp_init(HpCtrl* c, uint8_t program) {
  c->program = program; c->state = ST_IDLE; c->error = ERR_NONE; c->comp = 0; c->aux = 0; c->warn_filter = 0;
  c->t_start = c->t_comp_change = c->t_dry_ok = c->t_cool = c->t_pause_comp = c->t_drum_phase = 0;
  c->drum_dir = 0; c->dis_trips = 0;
  c->t_in_limit = (program == PRG_DELICATE) ? 55.0f : 68.0f;   // 드럼 입구 공기 상한 (옷감 보호)
}

static void comp_set(HpCtrl* c, uint8_t on, uint32_t t) {
  if (on == c->comp) return;
  if (on && t - c->t_comp_change < MIN_OFF_MS && c->t_comp_change != 0) return;
  c->comp = on; c->t_comp_change = t;
}

void hp_step(HpCtrl* c, const HpIn* in, HpOut* o) {
  uint32_t t = in->t_ms;
  int sensor_bad = isnan(in->t_drum_in) || isnan(in->t_cond) || isnan(in->t_dis);
  if (c->state == ST_IDLE) {
    if (in->start_pressed && in->door_closed) { c->state = ST_RUN; c->t_start = t; c->t_drum_phase = t; c->drum_dir = 1; c->t_comp_change = 0; }
  }
  if (c->state != ST_IDLE && c->state != ST_DONE && c->state != ST_FAULT) {
    if (sensor_bad) { c->state = ST_FAULT; c->error = ERR_SENSOR; }
    else if (!in->door_closed && c->state != ST_PAUSE_DOOR) { c->state = ST_PAUSE_DOOR; }
    else if (in->door_closed && c->state == ST_PAUSE_DOOR) { c->state = in->tank_full ? ST_PAUSE_TANK : ST_RUN; }
    if (c->state == ST_RUN && in->tank_full) c->state = ST_PAUSE_TANK;
    if (c->state == ST_PAUSE_TANK && !in->tank_full && in->door_closed) c->state = ST_RUN;
  }
  // ---- 압축기
  uint8_t want = 0;
  if (c->state == ST_RUN) {
    want = c->comp;
    int trip = (in->t_dis >= DIS_TRIP_C) || (in->t_drum_in >= c->t_in_limit) || !in->hp_switch_ok;
    if (c->comp && trip) {
      want = 0;
      if (in->t_dis >= DIS_TRIP_C || !in->hp_switch_ok) c->dis_trips++;
      if (c->dis_trips >= 3) c->warn_filter = 1;          // 반복 과열 = 필터·증발기 막힘 의심
      if (c->dis_trips >= 6) { c->state = ST_FAULT; c->error = ERR_HP; }
      c->comp = 0; c->t_comp_change = t;
    } else if (!c->comp && in->t_drum_in < c->t_in_limit - 6.0f && in->t_dis < DIS_TRIP_C - 15.0f && in->hp_switch_ok) {
      want = 1;
    }
    if (want && !c->comp) comp_set(c, 1, t);
  } else if (c->comp) {
    c->comp = 0; c->t_comp_change = t;                    // 운전 외 상태에선 즉시 정지
  }
  // ---- 고압 스위치가 압축기 정지 중에도 10 분 넘게 열려 있으면 스위치/배선 고장
  if (c->state == ST_RUN && !c->comp && !in->hp_switch_ok) {
    if (c->t_pause_comp == 0) c->t_pause_comp = t;
    if (t - c->t_pause_comp >= HPS_STUCK_MS) { c->state = ST_FAULT; c->error = ERR_HP; }
  } else c->t_pause_comp = 0;
  // ---- 진행이 너무 느리면 필터 청소 경고 (90 분에 수분 40 % 넘게 남음)
  if (c->state == ST_RUN && t - c->t_start >= SLOW_CHECK_MS && in->moist_pct > SLOW_MOIST_PCT) c->warn_filter = 1;
  // ---- 보조 냉각팬
  if (c->comp && in->t_cond >= AUX_ON_C) c->aux = 1;
  else if (!c->comp || in->t_cond <= AUX_OFF_C) c->aux = 0;
  // ---- 건조 종료 판단
  if (c->state == ST_RUN) {
    if (in->moist_pct <= target_pct(c->program) + 0.5f) {
      if (c->t_dry_ok == 0) c->t_dry_ok = t;
      if (t - c->t_dry_ok >= DRY_CONFIRM_MS) { c->state = ST_COOL; c->t_cool = t; }
    } else c->t_dry_ok = 0;
    if (t - c->t_start >= MAX_RUN_MS) { c->state = ST_COOL; c->t_cool = t; c->error = ERR_TIMEOUT; }
  } else if (c->state == ST_COOL && t - c->t_cool >= COOL_MS) {
    c->state = ST_DONE;
  }
  // ---- 드럼 정역
  uint8_t drum = 0;
  if (c->state == ST_RUN || c->state == ST_COOL) {
    uint32_t ph = t - c->t_drum_phase;
    uint32_t len = (c->drum_dir == 1) ? FWD_MS : REV_MS;
    if (ph >= len + STOP_MS) { c->drum_dir = (c->drum_dir == 1) ? 2 : 1; c->t_drum_phase = t; ph = 0; }
    drum = (ph < len) ? c->drum_dir : 0;
  }
  o->comp = c->comp; o->aux_fan = c->aux; o->drum_dir = drum;
  o->fan_pct = (c->state == ST_RUN) ? 100 : (c->state == ST_COOL ? 60 : 0);
  o->pump = (c->state == ST_RUN || c->state == ST_COOL || c->state == ST_PAUSE_TANK) ? (((t / 1000u) % 120u) < 12u) : 0;
  o->buzzer = (c->state == ST_DONE || c->state == ST_FAULT || c->state == ST_PAUSE_TANK) ? 1 : 0;
  o->state = c->state; o->error = c->error; o->warn_filter = c->warn_filter;
}
