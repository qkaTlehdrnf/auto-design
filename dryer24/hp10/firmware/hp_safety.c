#include "hp_safety.h"
#include <math.h>
#define V_OFF 5.0f          // 이 아래면 꺼짐 (IPM 저전압 차단은 약 10 V)
#define V_ON 12.0f
#define T_OFF_MS 500u       // 꺼져야 할 때 켜져 있어도 되는 시간 (계산 27 ms, 방전 여유)
#define T_MUST_OFF_MS 200u  // 인증·QA 12-27: 고압 스위치·몸통 과열·E39 뒤 이만큼 압축기 15 V 가 살아 있으면 공통 15 V 를 끊음
#define T_TEST_MS 300u      // 시험 단계마다. 화재 시험은 래치 지움 지연 (1.2 s) 보다 짧아야 함
#define T_STEP_MAX_MS 600u
#define T_WAKE_MS 3000u     // 대기에서 깨어 15 V 와 통신이 돌아올 때까지
#define T_END_MS 2000u      // 운전 끝 화재 시험: 래치까지 지워질 만큼 길게
#define NTC_DIFF_C 10.0f    // 화재 NTC 와 드럼 출구 NTC 차이. 시제품에서 확정
#define NTC_DIFF_MS 60000u
#define LOST_FIRE_C 85.0f    // 운전 중 15 V 를 잃었을 때 이 온도 이상이면 화재로 봄 (QA 12-26)
#define LOST_LOOK_MS 10000u  // 상실 앞 이 시간 안의 온도까지 봄
#define WIND_STOP_C 130.0f    // 송풍기 권선: 펌웨어가 먼저 멈춤 (비교기 140)
#define WIND_STOP_MS 2000u
#define WIND_START_C 110.0f   // 이 아래로 식어야 시작. QA 12-27: 80 이면 43 °C 방에서 문을 여닫은 정상품이 E25 가 됨. 비교기 약 136~144 °C 아래, 잠긴 송풍기는 RX26T 가 4초에 끊음 (axis_stall_1ms)
#define WIND_LOST_C 120.0f    // 15 V 를 잃기 앞 10초 안에 이 위였으면 권선 비교기가 끊은 것으로 봄
#define TCO_MS 500u
#define CMP_MS 100u         // 비교기 출력 확인
#define WARM_MS 600000u     // 첫 10분은 NTC 차이를 120 s 동안 봄 (QA 12-26)
#define V_MAINS_OFF 70.0f     // 이 아래면 콘센트 전기가 끊긴 것으로 봄 (가장 낮은 정격 100 V 의 -30 %)
#define T_MAINS_OFF_MS 300u   // 10 ms 순간 정전과 반주기 반복은 버스 콘덴서로 넘기고, 이보다 길면 정전 정지
#define T_MAINS_LOOK_MS 3000u // 15 V 나 통신을 잃기 앞 이 시간 안에 전기가 끊겼으면 회로 고장이 아니라 정전
SafeLog safe_log = {{0}, 0, 0, 0, 0, 0, 0, 0, 0};
#define HIST_MASK 0xFFFFFu   // 최근 20번
enum { S_WAIT, S_ON, S_HPS, S_HPS_BACK, S_FIRE, S_FIRE_BACK, S_WIND, S_WIND_KEEP, S_WIND_RST, S_WIND_BACK, S_ARMED, S_HOLD, S_END, S_END_CHECK };
static uint8_t s_st, s_open_ok, s_prev_start, s_noise, s_prev_state, s_pulse;
#define HOT_LOAD_C 50.0f
static uint8_t s_hot_load, s_boot;    // 뜨거운 빨래 안내, 전원 켠 뒤 첫 온도를 아직 안 봄
static float s_tdo;
#define WIND_COOL_OK_C 105.0f // 여기까지 식으면 "식는 중" 표시를 지움
#define WIND_COOL_MS 1800000u // 30분에도 110 아래로 안 내려가면 센서가 틀렸거나 달아오르는 것: E25 (인증 12-27)
static uint32_t s_must, s_tco, s_wind, s_wind_t, s_wcool;
static uint32_t s_now, s_vlo, s_vlo0;   // 지금, 마지막으로 전기가 끊겨 있던 때, 이번 끊김의 시작
static uint32_t s_t, s_bad, s_ntc, s_clr, s_on_max, s_run_t, s_hot_t, s_cmp;
void safe_init(void) { s_st = S_WAIT; s_open_ok = 0; s_prev_start = 1; s_noise = 0; s_prev_state = ST_IDLE; s_pulse = 0; s_t = s_bad = s_ntc = s_clr = s_run_t = s_hot_t = s_cmp = s_tco = s_wind = s_wind_t = s_wcool = s_must = s_now = s_vlo = s_vlo0 = 0; s_hot_load = 0; s_boot = 1; s_tdo = NAN; s_on_max = T_STEP_MAX_MS; }
void safe_service_unlock(void) { safe_log.lock = 0; safe_log.hist = 1u;   /* 다음 점검이 합격해야 풀림: 한 번만 실패해도 다시 잠금 (서비스 12-26) */ safe_log.fire_latch_bad = 0; }
static void book(uint8_t bad, uint8_t code) {
  safe_log.hist = ((safe_log.hist << 1) | bad) & HIST_MASK;
  uint8_t n = 0; for (uint32_t h = safe_log.hist; h; h &= h - 1u) n++;
  if (bad && (n >= 3u || (safe_log.hist & 3u) == 3u)) safe_log.lock = code;
}
// 정전 (QA 12-26): 전원을 껐다 켠 것과 같게 대기로. 고장 코드·횟수 없음, 새 누름이 있어야 다시 돎
static uint8_t mains_lost(void) { return s_vlo && s_now - s_vlo <= T_MAINS_LOOK_MS; }
static void outage(HpCtrl* c, SafeOut* o) {
  if (safe_log.outage_n < 65535u) safe_log.outage_n++;
  if (s_tdo > HOT_LOAD_C) s_hot_load = 1;
  hp_comp_lost_power(c, s_now);   // hp_init 만 부르면 3 분 기다림이 시작되지 않음
  hp_init(c, c->program); s_st = S_WAIT; s_open_ok = 0; s_bad = 0; o->latch_clr = 1; o->hold_lost = 1; s_clr = s_now ? s_now : 1;
}
static void fail(HpCtrl* c, SafeFail why) {
  if (c->state == ST_FAULT && c->error == ERR_SENSOR) return;
  if (why != SF_NTC && why != SF_OPEN_ON && why != SF_LATCH_STUCK && mains_lost()) { SafeOut x; outage(c, &x); return; }   // 래치는 S_WAIT 이 지움
  safe_log.last = (uint8_t)why; if (safe_log.fail_n[why] < 65535u) safe_log.fail_n[why]++;
  const uint8_t code = why == SF_NTC ? ERRD_NTC_DRUM_OUT : (why == SF_FIRE_CUT || why == SF_FIRE_LATCH) ? ERRD_FIRE_TEST
                     : (s_st == S_ARMED && c->state != ST_IDLE) ? ERRD_SAFE_LOST : ERRD_SAFE_CIRCUIT;   // 운전 중이면 E46: 문을 열라고 안내하지 않음 (서비스 12-26)
  s_st = S_WAIT; s_open_ok = 0;
  if (why == SF_COMP_SW) { hp_log.comp_sw = hp_log.comp_lock = 1; hp_fault_ext(c, ERRD_COMP_SWITCH); return; }   // QA 12-27: 한 번에 가열 잠금, 다음 시작은 송풍만
  if (why != SF_NTC) book(1, code);
  hp_fault_ext(c, code);
}
static void fire(HpIn* in, uint8_t why) { safe_log.fire_why = why; if (safe_log.fire_why_n < 255u) safe_log.fire_why_n++; in->t_drum_out = 91.0f; in->start_pressed = 0; }   // hp_step 이 지금의 화재 정지와 똑같이 잠금
static void wind_fault(HpCtrl* c, const SafeIn* s) {   // E25. 고객 화면은 송풍기 고장 하나, 까닭은 기록으로 (서비스·QA 12-27)
  if (c->state == ST_FAULT && c->error == ERR_SENSOR) return;
  safe_log.wind_why = !isnan(s->t_wind) ? WW_HOT : s->wind_open ? WW_OPEN : WW_SHORT; if (safe_log.wind_n < 65535u) safe_log.wind_n++;
  s_st = S_WAIT; s_open_ok = 0; hp_fault_ext(c, ERRD_BLOWER); }
void safe_cancel(void) { if (s_st != S_WAIT) { s_st = S_WAIT; s_open_ok = 0; s_bad = 0; s_clr = 0; s_noise = 1; } }   // s_noise 1: 다음 주기에 지우는 래치를 잡음으로 세지 않음
static uint8_t held(uint8_t cond, uint32_t* t0, uint32_t t, uint32_t ms) {   // cond 가 ms 동안 이어졌나
  if (!cond) { *t0 = 0; return 0; }
  if (*t0 == 0) *t0 = t ? t : 1;
  return t - *t0 >= ms;
}
#define PASS() do { s_bad = 0; book(0, 0); if (s->hold && !s->go && c->state != ST_PAUSE_DOOR) s_st = S_HOLD; else { s_st = S_ARMED; s_pulse = 1; s_run_t = t; s_cmp = 0; } } while (0)
void safe_step(HpCtrl* c, HpIn* in, const SafeIn* s, SafeOut* o) {
  const uint32_t t = in->t_ms;
  const uint8_t press = in->start_pressed, edge = press && !s_prev_start;
  const uint8_t closed = in->door_closed && door2_closed(in->door_closed, in->door2);   /* 12-26 QA·인증: 254 는 닫힘 아님. 값의 뜻은 hp_ctrl.h 한 곳 */
  const uint8_t open = !in->door_closed && door2_open(in->door_closed, in->door2);
  const uint8_t comm = !isnan(s->v15_fan) && !isnan(s->v15_comp);
  const uint8_t f_on = comm && s->v15_fan > V_ON, f_off = comm && s->v15_fan < V_OFF, c_on = comm && s->v15_comp > V_ON, c_off = comm && s->v15_comp < V_OFF;
  s_prev_start = press;
  o->tst_wind = o->wind_rst = o->tst_hps = o->tst_fire = o->latch_clr = o->busy = o->standby = o->hold_lost = 0;
  s_tdo = in->t_drum_out; if (s_boot && !isnan(s_tdo)) { s_boot = 0; if (s_tdo > HOT_LOAD_C) s_hot_load = 1; }   // 제어 전원까지 꺼진 긴 정전
  if (open || c->state == ST_RUN) s_hot_load = 0;
  s_now = t; if (!isnan(in->v_in)) { if (in->v_in < V_MAINS_OFF) { s_vlo = t ? t : 1; if (!s_vlo0) s_vlo0 = s_vlo; } else s_vlo0 = 0; }
  if (s_vlo && t - s_vlo > T_MAINS_LOOK_MS) s_vlo = 0;
  if (c->state == ST_FAULT) o->hold_lost = 1;   // 고장이면 예약·원격 허용을 지움. 저절로 다시 시도하지 않음 (서비스 12-26)
  in->start_pressed = 0;
  o->hot_load = s_hot_load;
  // ---- 화재 NTC: 드럼 출구 NTC 와 견줌. 둘 중 뜨거운 쪽으로 90 °C 를 봄
  if (c->state == ST_RUN || c->state == ST_CONFIRM || c->state == ST_CREASE) {   // 구김 방지 2시간도 무인이라 센서 끊김·어긋남을 봄 (QA 12-27)
    const uint8_t dead = isnan(s->t_fire);                                     // 단선: 0.5 s 확인. 그 사이 15 V 도 잃으면 아래에서 화재로 봄
    if (held(dead || (!isnan(in->t_drum_out) && fabsf(s->t_fire - in->t_drum_out) > NTC_DIFF_C), &s_ntc, t, dead ? T_OFF_MS : t - s_run_t < WARM_MS ? 2u * NTC_DIFF_MS : NTC_DIFF_MS) && f_on) { fail(c, SF_NTC); return; }
  } else s_ntc = 0;
  if (!isnan(s->t_fire) && !isnan(in->t_drum_out) && s->t_fire > 90.0f && s->t_fire > in->t_drum_out) in->t_drum_out = s->t_fire;
  if ((!isnan(s->t_fire) && s->t_fire >= LOST_FIRE_C) || (!isnan(in->t_drum_out) && in->t_drum_out >= LOST_FIRE_C)) s_hot_t = t ? t : 1;
  // ---- 온도 퓨즈: 어느 상태든, 문이 열려 있어도. 끊긴 채면 잠금을 풀어도 다시 잠김 (QA·서비스 12-27: E44 의 "문을 여닫으세요" 가 나오면 안 됨)
  if (held(s->tco == 2, &s_tco, t, TCO_MS) && !hp_log.fire_lock) { fire(in, FW_TCO); o->latch_clr = 1; s_st = S_WAIT; s_open_ok = 0; return; }
  // ---- 송풍기 권선
  if (s_wcool) {
    const uint8_t rest = c->state == ST_IDLE || c->state == ST_DONE || c->state == ST_PAUSE_DOOR || c->state == ST_PAUSE_TANK;
    if (!s->wind_fit || !rest || s->t_wind < WIND_COOL_OK_C) { s_wcool = 0; if (c->err_detail == ERRD_WIND_COOL) c->err_detail = ERRD_NONE; }
    else if (isnan(s->t_wind) || t - s_wcool >= WIND_COOL_MS) { s_wcool = 0; o->latch_clr = 1; wind_fault(c, s); return; }
    else if (c->error == ERR_NONE && c->err_detail == ERRD_NONE) c->err_detail = ERRD_WIND_COOL;
  }
  if (s->wind_fit) {
    if (!isnan(s->t_wind) && s->t_wind > 0 && s->t_wind > safe_log.wind_max) safe_log.wind_max = s->t_wind < 255.0f ? (uint8_t)s->t_wind : 255u;
    if (isnan(s->t_wind) || s->t_wind >= WIND_LOST_C) s_wind_t = t ? t : 1;
    if (held(isnan(s->t_wind) || s->t_wind >= WIND_STOP_C, &s_wind, t, isnan(s->t_wind) ? T_OFF_MS : WIND_STOP_MS) && c->state != ST_IDLE && c->state != ST_DONE && c->state != ST_FAULT) { o->latch_clr = 1; wind_fault(c, s); return; }
  }
  if (c->state == ST_FAULT && !c->comp && s_st != S_ARMED) return;   // 식힘 송풍 중 (S_ARMED) 이 아니면 할 일 없음
  // ---- 문이 열리면 어느 단계든 처음으로
  if (!closed) {
    if (s_st == S_HOLD) o->hold_lost = 1;
    if (s_st != S_WAIT) { s_st = S_WAIT; s_open_ok = 0; s_bad = 0; s_clr = 0; }
    if (open) {
      if (f_off && c_off) s_open_ok = 1;
      if (held(comm && !(f_off && c_off), &s_bad, t, T_OFF_MS)) fail(c, SF_OPEN_ON);
      if (held(s->latch_q, &s_clr, t, T_OFF_MS)) fail(c, SF_LATCH_STUCK);   // 문이 열렸는데 래치가 안 지워짐 (/CLR 끊김)
    } else s_clr = 0;
    s_noise = 0; s_prev_state = c->state;
    return;
  }
  switch (s_st) {
  case S_WAIT:
    if (edge) {
      if (safe_log.lock) { o->latch_clr = 1; s_clr = t ? t : 1; hp_fault_ext(c, safe_log.lock); break; }   // 잠금: 전원을 껐다 켜도 유지
      if (safe_log.fire_latch_bad) { safe_log.fire_latch_bad = 0; fail(c, SF_FIRE_LATCH); break; }
      if (s->wind_fit && s->t_wind >= WIND_START_C) {   // 뜨거움: 고장이 아니라 식는 중 (H65). 끊김·단락 (NaN) 은 아래에서 바로 E25
        o->latch_clr = 1; if (!s_wcool) s_wcool = t ? t : 1; if (c->error == ERR_NONE) c->err_detail = ERRD_WIND_COOL; break; }
      if (s->wind_fit && !(s->t_wind < WIND_START_C)) { o->latch_clr = 1; wind_fault(c, s); break; }
      if (!comm) { fail(c, SF_COMM); break; }
      if (!s_open_ok) { c->err_detail = ERRD_DOOR_NO_OPEN; s_clr = t ? t : 1; o->latch_clr = 1; break; }   // 두 채널이 함께 열리고 15 V 가 꺼진 것을 못 봄: H60 으로 거부하고 래치를 지움
      if (s_bad) { fail(c, SF_CLOSED_ON); break; }                         // 누르기 전부터 켜져 있었음
      s_st = S_ON; s_t = t; s_on_max = T_STEP_MAX_MS; break;
    }
    // 누르기 전: 래치와 15 V 가 모두 꺼져 있어야 함
    if (s->latch_q) {
      if (s_clr == 0) { s_clr = t ? t : 1; if (!s_noise) { s_noise = 1; if (safe_log.latch_noise_n < 65535u) safe_log.latch_noise_n++; } }
      if (t - s_clr < 200u) o->latch_clr = 1;                               // 노이즈로 켜졌으면 지우고 계속
      else fail(c, SF_LATCH_STUCK);
    } else {
      s_clr = 0;
      if (held(comm && !(f_off && c_off), &s_bad, t, T_OFF_MS)) fail(c, SF_CLOSED_ON);
    }
    break;
  // 송풍 쪽만 켜지고 SD 가 낮음 = 압축기 줄이 켜지지 않음 (옵토 2 고착 꺼짐, 몸통 비교기). SD 가 높으면 P-FET 2 끊김 -> SF_NOT_ON
  case S_ON:           // 누름 -> 둘 다 켜져야 함 (고압 스위치가 열려 있으면 압축기 쪽은 빼고 hp_step 이 E35/E36 판정)
    o->busy = 1; if (s->wind_fit && t - s_t < 100u) o->wind_rst = 1;   // 지난번에 붙든 권선 비교기를 풂 (권선은 위에서 WIND_START_C 아래로 확인함)
    if (f_on && !in->hp_switch_ok) { s_st = S_ARMED; s_pulse = 1; }
    else if (f_on && c_on) { s_st = S_HPS; s_t = t; }
    else if (t - s_t >= CMP_MS && s->cmp_fire) fire(in, FW_CMP);   // QA 12-27: 화재 쪽 증거가 있으면 E44 가 아니라 E50
    else if (t - s_t >= s_on_max) fail(c, !comm ? SF_COMM : f_on && s->sd == 2 ? SF_COMP_LINE : SF_NOT_ON);
    break;
  case S_HPS:          // 고압 줄만 끊음 -> 압축기 쪽만 꺼짐
    o->busy = 1; o->tst_hps = 1;
    if (t - s_t >= T_TEST_MS) { if ((c_off || hp_log.comp_sw) && f_on && s->sd == 1) fail(c, SF_SD);   // SD 길이 끊김: 평소에는 안 보이는 고장
      else if ((c_off || hp_log.comp_sw) && f_on) { s_st = S_HPS_BACK; s_t = t; o->tst_hps = 0; } else fail(c, !comm ? SF_COMM : !f_on || c_off || !s->sd ? SF_HPS_CUT : s->sd == 2 ? SF_FET2_ON : SF_OPTO2_ON); }   // 15 V 가 살았는데 SD 가 낮음 = P-FET 2 단락, SD 도 높음 = 옵토 2 고착 켜짐 (또는 시험 트랜지스터 끊김) (QA 12-27)
    break;
  case S_HPS_BACK:
    o->busy = 1;
    if (f_on && c_on && s->sd != 2) { if (isnan(s->t_fire)) fail(c, SF_NTC); else { s_st = S_FIRE; s_t = t; } }
    else if (t - s_t >= T_STEP_MAX_MS) fail(c, !comm ? SF_COMM : f_on && s->sd == 2 ? SF_COMP_LINE : SF_NOT_ON);
    break;
  case S_FIRE:         // 화재 비교기를 넘김 -> 둘 다 꺼짐
    o->busy = 1; o->tst_fire = 1;
    if (t - s_t >= T_TEST_MS) { if (f_off && c_off) { s_st = S_FIRE_BACK; s_t = t; o->tst_fire = 0; } else fail(c, comm ? SF_FIRE_CUT : SF_COMM); }
    break;
  case S_FIRE_BACK:
    o->busy = 1;
    if (f_on && c_on) { if (s->wind_fit) { s_st = S_WIND; s_t = t; } else PASS(); }
    else if (t - s_t >= T_STEP_MAX_MS) fail(c, comm ? SF_NOT_ON : SF_COMM);
    break;
  // 권선 비교기: 넘기면 둘 다 꺼짐 (화재 비교기는 그대로) -> 시험을 거둬도 꺼진 채 (스스로 안 돌아옴) -> 줄을 잠깐 끊으면 돌아옴
  case S_WIND:
    o->busy = 1; o->tst_wind = 1;
    if (t - s_t >= T_TEST_MS) { if (f_off && c_off && !s->cmp_fire) { s_st = S_WIND_KEEP; s_t = t; o->tst_wind = 0; } else fail(c, comm ? SF_FIRE_CUT : SF_COMM); }
    break;
  case S_WIND_KEEP:
    o->busy = 1;
    if (t - s_t >= T_TEST_MS / 2u) { if (f_off && c_off) { s_st = S_WIND_RST; s_t = t; } else fail(c, comm ? SF_FIRE_CUT : SF_COMM); }
    break;
  case S_WIND_RST:
    o->busy = 1; o->wind_rst = 1;
    if (t - s_t >= 100u) { s_st = S_WIND_BACK; s_t = t; o->wind_rst = 0; }
    break;
  case S_WIND_BACK:
    o->busy = 1;
    if (f_on && c_on) PASS();
    else if (t - s_t >= T_STEP_MAX_MS) fail(c, comm ? SF_NOT_ON : SF_COMM);
    break;
  case S_ARMED:        // 점검 통과. 물통 비운 뒤 같은 누름은 그대로 넘김
    if (s_pulse) { s_pulse = 0; in->start_pressed = 1; }
    else in->start_pressed = press;
    if (held(c_on && (!in->hp_switch_ok || hp_comp_must_off(c)), &s_must, t, T_MUST_OFF_MS)) { o->latch_clr = 1; in->start_pressed = 0; s_clr = t ? t : 1; fail(c, SF_COMP_SW); break; }
    if (c->state == ST_DONE && s_prev_state != ST_DONE) { s_st = S_END; s_t = t; break; }
    if (c->state == ST_FAULT) { o->latch_clr = 1; in->start_pressed = 0; s_clr = t ? t : 1; s_st = S_WAIT; s_open_ok = 0; break; }   // 고장으로 완전히 멈춤 (식힘 송풍은 ST_COOL)
    if (c->state != ST_IDLE) {                                              // 운전 중 상실: 화재 의심이면 E50 (QA·서비스 12-26)
      uint8_t why = 0;
      if (held(s->cmp_fire, &s_cmp, t, CMP_MS)) why = FW_CMP;
      else if (!f_on && comm) why = s->cmp_fire ? FW_CMP : (s_hot_t && t - s_hot_t <= LOST_LOOK_MS) ? FW_LOST_HOT : isnan(s->t_fire) ? FW_NTC : 0;
      else if (!comm && s_bad && t - s_bad >= T_OFF_MS) why = (s_hot_t && t - s_hot_t <= LOST_LOOK_MS + T_OFF_MS) ? FW_LOST_HOT : isnan(s->t_fire) ? FW_NTC : 0;
      if (why) { fire(in, why); break; }
      if (!f_on && comm && s->tco != 2 && s_wind_t && t - s_wind_t <= LOST_LOOK_MS && s->wind_fit) { o->latch_clr = 1; wind_fault(c, s); break; }   // 권선 비교기가 끊음
    }
    if (c->state == ST_CREASE && ((s_vlo0 && t - s_vlo0 >= T_MAINS_OFF_MS) || (!f_on && mains_lost()))) { c->state = ST_DONE; in->start_pressed = 0; o->latch_clr = 1; s_clr = t ? t : 1; s_st = S_WAIT; s_open_ok = 0; break; }   // 구김 방지 중 정전: 건조는 끝났으므로 정전 기록·안내 없이 그대로 끝
    if (c->state != ST_IDLE && c->state != ST_DONE && ((s_vlo0 && t - s_vlo0 >= T_MAINS_OFF_MS) || (!f_on && mains_lost()))) { in->start_pressed = 0; outage(c, o); break; }   // 화재 의심은 위에서 이미 갈라짐
    if (held(!f_on, &s_bad, t, T_OFF_MS)) fail(c, comm ? SF_LOST : SF_COMM);   // 운전 중 전원을 잃음 (화재 비교기가 먼저 끊은 경우도 멈춤)
    break;
  case S_HOLD:         // 예약·원격 대기 (최대 24시간). 15 V 와 통신은 꺼져 있으므로 보지 않음
    if (!s->latch_q) { o->hold_lost = 1; s_st = S_WAIT; s_open_ok = 0; }                     // 정전 등으로 래치가 풀림
    else if (s->go) { s_st = S_ON; s_t = t; s_on_max = T_WAKE_MS; }                          // 깨워서 처음부터 다시 점검
    else if (!s->hold) { o->latch_clr = 1; s_clr = t ? t : 1; s_st = S_WAIT; s_open_ok = 0; }   // 취소·24시간 지남
    else o->standby = 1;
    break;
  case S_END:          // 운전 끝마다: 길게 시험해 래치까지 지워지는지
    o->tst_fire = 1;
    if (t - s_t >= T_END_MS) { s_st = S_END_CHECK; s_t = t; o->tst_fire = 0; }
    break;
  case S_END_CHECK:
    if (t - s_t >= T_TEST_MS) { if (s->latch_q || !f_off || !c_off) { safe_log.fire_latch_bad = 1; o->latch_clr = 1; } s_st = S_WAIT; s_open_ok = 0; s_bad = 0; }   // 다음 시작을 거부
    break;
  }
  s_prev_state = c->state;
}
