#include "rl78_app.h"
#include "pump_test.h"
#include "wifi_gate.h"
#include "ntc_conv.h"
#include "codes.h"
#include <math.h>
#include <string.h>
#define NO_REMOTE (hp_log.prot_lock || hp_log.ipm_bad || hp_log.ipm_lock || (AUX_BAD_BLOCK && hp_log.aux_bad))   // 팬이 멈춰 있으면 예약·원격 시작을 안 받음
static uint16_t crc16(const uint8_t* p, unsigned n) { uint16_t c = 0xFFFFu; while (n--) { c ^= (uint16_t)((uint16_t)*p++ << 8); for (int i = 0; i < 8; i++) c = (uint16_t)((c & 0x8000u) ? ((unsigned)c << 1) ^ 0x1021u : (unsigned)c << 1); } return c; }
static void put(uint8_t* p, int32_t v) { p[0] = (uint8_t)(v & 0xFF); p[1] = (uint8_t)((v >> 8) & 0xFF); }
static uint16_t get(const uint8_t* p) { return (uint16_t)(p[0] | (uint16_t)(p[1] << 8)); }
void link_pack(uint8_t f[LINK_LEN], const RxStat* s) {
  memset(f, 0, LINK_LEN); f[0] = 0xA5; f[1] = s->seq; f[2] = s->flags;
  put(f + 3, (int32_t)(s->v_in * 10.0f)); put(f + 5, (int32_t)(s->v15_fan * 10.0f)); put(f + 7, (int32_t)(s->v15_comp * 10.0f));
  put(f + 9, isnan(s->t_hs) ? 0x7FFF : (int32_t)(s->t_hs * 10.0f)); put(f + 11, (int32_t)s->fan_rpm); put(f + 14, crc16(f, 14));
}
int link_unpack(const uint8_t f[LINK_LEN], RxStat* s) {
  if (f[0] != 0xA5 || get(f + 14) != crc16(f, 14)) return 0;
  s->seq = f[1]; s->flags = f[2]; s->v_in = (float)get(f + 3) * 0.1f; s->v15_fan = (float)get(f + 5) * 0.1f; s->v15_comp = (float)get(f + 7) * 0.1f;
  uint16_t h = get(f + 9); s->t_hs = h == 0x7FFFu ? NAN : (float)(int16_t)h * 0.1f; s->fan_rpm = (float)get(f + 11); return 1;
}
static int32_t u16(float v, float k) { v *= k; return v > 0.0f ? (v < 65535.0f ? (int32_t)v : 65535) : 0; }
void stop_pack(uint8_t f[LINK_LEN], uint8_t id, uint8_t why, float hz, float amp, float vbus) {
  memset(f, 0, LINK_LEN); f[0] = 0xA6; f[1] = why; put(f + 2, u16(hz, 10.0f)); put(f + 4, u16(amp, 100.0f)); put(f + 6, u16(vbus, 10.0f)); f[8] = id; put(f + 14, crc16(f, 14));
}
int stop_unpack(const uint8_t f[LINK_LEN], uint8_t* id, uint8_t* why, float* hz, float* amp, float* vbus) {
  if (f[0] != 0xA6 || get(f + 14) != crc16(f, 14)) return 0;
  *id = f[8]; *why = f[1]; *hz = (float)get(f + 2) * 0.1f; *amp = (float)get(f + 4) * 0.01f; *vbus = (float)get(f + 6) * 0.1f; return 1;
}
static int seen_2s(const App* a) { return a->pw.powered && a->pw_prev && a->m.c.state != ST_RUN && a->pw_seen; }
void app_new_program(App* a, uint8_t program) { if (seen_2s(a)) hp_hot_ack();   /* 켜는 순간의 기본 코스 고르기로는 안 지움 */ hp_main_init(&a->m, program); a->blow_on = a->blow_low = a->blow_dead = 0; }
void app_init(App* a, uint8_t program) { memset(a, 0, sizeof *a); app_new_program(a, program); press_init(&a->pr, 0.0f, 0); ml_init(&a->ml); a->moist_use = 60.0f; hp_moist_link(0); safe_init(); hp_power_init(&a->pw, RG_KR); a->prev_start = 1; a->prev_door = 1; }
void app_touch(App* a) { a->ae_on = 0; }
void svc_r04_text(int16_t v, char s[4]) {
  if (v == R04_NONE) { s[0] = s[1] = s[2] = '-'; } else { const int neg = v < 0, p = neg ? (v < -99 ? 99 : -v) : v > 999 ? 999 : v; s[0] = neg ? '-' : (char)('0' + p / 100); s[1] = (char)('0' + p / 10 % 10); s[2] = (char)('0' + p % 10); }
  s[3] = 0; }
uint8_t app_more_dry(App* a, uint8_t on) { return hp_more_dry(&a->m.c, on); }
uint16_t app_set_timed(App* a, uint16_t min) { return hp_set_timed(&a->m.c, min); }
void app_set_region(App* a, uint8_t region) { if (region < RG_N) { a->region = region; a->region_ok = 1; hp_power_init(&a->pw, region); } }
static AppNv* s_nv;
void app_set_nv(AppNv* nv) { s_nv = nv; }
void app_press_saved(App* a, float kpa, uint8_t ok) { press_init(&a->pr, kpa, ok); }
// 인증 조건 (12-27): 판 설정이 0 이면 점검을 조용히 건너뛰므로 제품 빌드 (-DHP_PRODUCT) 에서는 설정을 읽지 않고 늘 있음으로 봄.
// 출하 시험 콘솔은 app_product_build() 가 1 이 아니면 불합격
#ifdef HP_PRODUCT
#define FIT(x) ((void)(x), 1)
uint8_t app_product_build(void) { return 1; }
#else
#define FIT(x) (x)
uint8_t app_product_build(void) { return 0; }
#endif
void app_step(App* a, const AppIn* in, AppOut* out) {
  const uint32_t t = in->t_ms;
  // ---- 통신: 순번이 바뀐 새 묶음만 센다 (같은 값을 되풀이하는 고장도 끊김으로 봄)
  uint8_t why, id, hose_new = 0, hose_ok = 0, cal_r = 0; float rh, ra, rv;
  if (in->frame && stop_unpack(in->frame, &id, &why, &rh, &ra, &rv)) hp_comp_rec(id, why, rh, ra, rv);   // 통신이 살아 있다는 근거로는 쓰지 않음
  else if (in->frame) { RxStat r; if (link_unpack(in->frame, &r)) { if (!a->rx_any || r.seq != a->rx.seq) { a->rx = r; a->rx_ms = t; a->rx_any = 1; } } else if (a->bad_frames < 65535u) a->bad_frames++; }
  const uint8_t link = a->rx_any && t - a->rx_ms <= LINK_LOST_MS;
  // 모터 칩이 다시 켜지면 끊김 기록을 잃으므로, 받은 입력 전압으로도 봄 (100 ms 평균이라 짧은 끊김은 모터 칩 표시가 맡음)
  if (link && a->rx.v_in < IN_LOW_V) { a->in_low = 1; a->in_low_ms = t; } else if (a->in_low && t - a->in_low_ms > IN_LOW_LOOK_MS) a->in_low = 0;
  if (link && (a->rx.flags & RXF_COMP_STOP)) { if ((a->rx.flags & RXF_COMP_PWR) || a->in_low) hp_comp_lost_power(&a->m.c, t); else hp_comp_lost(&a->m.c, t); }   // QA 12-26: 밖에서 멈춘 압축기도 3 분 기다림
  HpIn h; memset(&h, 0, sizeof h); h.t_ms = t;
  h.t_drum_in = ntc_c(in->r_drum_in); h.t_drum_out = ntc_out_c(in->r_drum_out); h.t_cond = ntc_c(in->r_cond); h.t_dis = ntc_dis_c(in->r_dis); { const float ts = FIT(in->shell_fit) ? ntc_shell_c(in->r_shell) : NAN; hp_shell(FIT(in->shell_fit), ts, in->r_shell < 0.5f ? 2 : 1); a->shell_c = ts; } h.t_amb = ntc_c(in->r_amb) + AMB_FIX_C;
  h.t_hs = link ? a->rx.t_hs : NAN; h.v_in = link ? a->rx.v_in : NAN; h.fan_rpm = link ? a->rx.fan_rpm : 0.0f; h.moist_pct = in->moist_pct;
  h.door_closed = in->door_a; h.door2 = in->door_b; h.tank_full = in->tank_full; h.hp_switch_ok = in->hp_switch_ok; h.start_pressed = in->start_btn; h.filter_in = in->filter_in; h.sump_hi = in->sump_hi; hp_sump2(in->sump2 > 1 ? 255 : in->sump2);
  // 전장 12-27: 선이 접지에 붙으면 필터는 늘 "있음", 바닥 물은 늘 "낮음" 으로 보임. 필터는 스위치 고장 길 (매 기동 알림), 물은 높은 것으로 봄 -> 펌프 60 s 뒤 E21
  if (in->hall_low & HL_FILTER) hp_log.reed_fault = 1;
  if (in->hall_low & HL_FLOAT) h.sump_hi = 1;
  const uint8_t still = a->m.c.state == ST_IDLE || a->m.c.state == ST_DONE, fac = s_nv && lk_factory_mark(&s_nv->lk);
  // ---- 물통 (33판): 가득·뺌·고장은 모두 hp_ctrl 에 "가득" 으로 (펌프와 압축기가 멈춤). 화면만 다름
  uint8_t chk = 0, sbe = in->start_btn && !a->sb_prev; a->sb_prev = in->start_btn ? 1 : 0;
  if (FIT(in->tank_fit)) {
    a->tk = tk_step(t, in->tank_v1, in->tank_v2, hp_pump_starts()); h.tank_full = a->tk != TK_OK;
    // 배수 호스 맞춤: 운전 중이 아니고 문이 닫혀 있을 때. H68 로 멈춘 동안도 됨. 건조 동작은 두 맞춤에서 같음 (인증)
    const uint8_t idle = still || (a->m.c.state == ST_PAUSE_TANK && a->tk == TK_OK && tk_view().chk);
    hose_ok = idle && in->door_a && door2_closed(in->door_a, in->door_b) && !in->st_level;
    hose_new = in->hose_cmd && (hose_ok || (in->st_level && still)) && tk_hose(in->hose_cmd == 2);   // 서비스 메뉴에서는 문이 열린 채로도
    if (sbe) tk_ack();
    if (in->tank_cal && in->st_level && still) { const int q = in->tank_cal == 'Z' || in->tank_cal == 'E' ? tk_cal(in->tank_cal) : 9; cal_r = q ? (uint8_t)q : 1; }
    chk = tk_view().chk; if (chk && TANK_CHK_STOP && !still) h.tank_full = 1;   // 대기에서는 막지 않음: 시작을 누르면 확인한 것
  } else a->tk = TK_OK;
  const uint8_t put = put_step(t, fac && still && !hp_refc_on() && !hp_log.fire_lock, h.sump_hi, h.tank_full);   // 공장 펌프 시험
  if (fac && still) h.sump_hi = 0;   // 공장에서 부은 물에 대기 중 자동 펌프가 먼저 돌지 않게
  if (in->hall_low & HL_TANK) h.tank_full = 1;   // 물통 가득 홀 (인증 12-27): 신호선이 접지에 붙으면 가득으로. 선 끊김·전원 없음·자석 빠짐은 회로에서 이미 높음 = 가득
  h.preheat_ok = in->preheat_ok;
  if (t - a->pr_ms >= 1000u) { a->pr_ms = t; press_step_1s(&a->pr, in->press_ack, in->press_raw, in->press_kpa); }
  h.high_alt = press_filter_ok(&a->pr) && press_use(&a->pr) <= ALT_KPA;   // 해수면 값을 쓰는 중이면 늘리지 않음
  h.press_bad = !press_filter_ok(&a->pr);   // 설계 12-26: 해수면 값을 쓰는 동안 H01·H09 쉼 (filter_judge)
  SafeIn s; memset(&s, 0, sizeof s); s.v15_fan = link ? a->rx.v15_fan : NAN; s.v15_comp = link ? a->rx.v15_comp : NAN; s.t_fire = ntc_c(in->r_fire);
  s.sd = !FIT(in->sd_fit) ? 0 : link && (a->rx.flags & RXF_SD_LOW) ? 2 : 1;
  s.tco = !FIT(in->tco_fit) || !in->tco_a ? 0 : in->tco_b ? 1 : 2; s.wind_fit = FIT(in->wind_fit) ? 1 : 0; s.t_wind = s.wind_fit ? ntc_wind_c(in->r_wind) : NAN; s.wind_open = !(in->r_wind < 0.5f);
  s.cmp_fire = in->cmp_fire; s.latch_q = in->latch_q; s.hold = in->hold; s.go = in->go;
  // ---- 설계 12-26: 예약·원격·자동 끔 (hp_region). 인증: hp_power_fault 를 매 주기 hp_power_step 앞에서
  { const uint8_t dc = in->door_a && door2_closed(in->door_a, in->door_b), st = in->st_level != 0;
    if ((in->start_btn && !a->prev_start) || dc != a->prev_door || in->arm_remote_btn || in->arm_sched_btn || in->delay_min || in->wifi_set) hp_power_input(&a->pw, t);
    a->prev_start = in->start_btn ? 1 : 0; a->prev_door = dc;
    hp_power_door(&a->pw, dc);
    const uint8_t lock = a->m.c.state == ST_FAULT || hp_log.fire_lock || hp_log.hps_lock || safe_log.lock || hp_body_only();   /* E39·E49: 예약·원격 허용을 지우고 새로 못 받음 */
    const uint8_t rl = lock || a->mix_last || NO_REMOTE;   // H64·E54 동안 원격 시작과 예약을 받지 않음 (인증 12-27). 전원 자동 끔은 그대로
    if (a->mix_last || NO_REMOTE) a->pw.remote_armed = a->pw.sched_armed = a->pw.delay_on = 0;
    hp_power_fault(&a->pw, lock, a->m.c.error == ERR_FIRE || hp_log.fire_lock, h.t_drum_out);
    wg_rl78_step(&a->pw, in->st_level);   /* 전장 fw_patch10: 점검 중 매 주기 예약·원격 허용 지움 */
    if (in->wifi_set == 1 && !st) a->pw.wifi_on = 1; else if (in->wifi_set == 2) a->pw.wifi_on = 0;
    if (!st && !rl && in->arm_remote_btn) hp_power_arm_remote(&a->pw, t, dc);
    if (!st && !rl && in->arm_sched_btn) hp_power_arm_sched(&a->pw, t, dc);
    if (!st && !rl && dc && in->delay_min && (in->delay_local || a->pw.sched_armed) && hp_power_set_delay(&a->pw, a->region, t, (uint32_t)in->delay_min * 60000u) && !in->delay_local) a->pw.sched_armed = 0;   /* 인증 12-27: 앱 예약 허용은 한 번만 */
    if (in->remote_req && hp_power_remote_start(&a->pw, t, dc, rl || st) == 1) s.go = 1;
    const uint8_t cs = a->m.c.state, running = cs != ST_IDLE && cs != ST_DONE && cs != ST_FAULT;
    if (hp_power_step(&a->pw, a->region, t, running) == 1) s.go = 1;
    if (running && !a->pw.was_started) { hp_power_started(&a->pw); }   /* 인증 12-27: 어떤 길로든 운전이 시작되면 예약·두 허용을 지움 (본체 버튼 포함) */
    a->pw.was_started = running;
    s.hold = s.hold || a->pw.delay_on || a->pw.remote_armed;
    if (a->at_st == ATR_HIGH || a->at_st == ATR_LOW) h.start_pressed = 0;   // 보조 팬 항목이 도는 동안 압축기·히터·드럼은 안 켬
    if (NO_REMOTE) s.go = s.hold = 0;   /* E26: 예약·원격으로는 안 돎 */
    if (AUX_BAD_BLOCK == 2 && hp_log.aux_bad && !in->st_level && (a->m.c.state == ST_IDLE || a->m.c.state == ST_DONE)) h.start_pressed = 0;
    if (hp_log.prot_lock && !in->st_level && (a->m.c.state == ST_IDLE || a->m.c.state == ST_DONE || a->m.c.state == ST_FAULT)) {   /* 보호 정지 반복: 막힌 채 시작이나 예약을 누르면 5초 동안 E34 와 거절 소리 */
      const uint8_t p = in->start_btn || in->arm_remote_btn || in->arm_sched_btn || in->delay_min; if (p && !a->prot_p) { a->prot_ms = t ? t : 1; a->prot_bp = 1; } a->prot_p = p; h.start_pressed = 0; } else a->prot_p = 0;
    if (hp_log.ipm_lock && !in->st_level) { if (in->start_btn) a->ipm_ms = t ? t : 1; h.start_pressed = 0; }   /* 막힌 채 시작을 누르면 5초 동안 E42 (서비스 12-28) */
    if (hp_body_only()) s.go = s.hold = 0; }   /* 인증·QA 12-27 (60335-1 22.10): 본체 누름만 E39·E49 를 풂 */
  // E39 가 남은 채 예약·원격을 누르고 시작을 누르면, 예약이 거절됐으므로 바로 돌지 않게 그 누름 한 번을 버림 (다음 누름은 운전)
  // 인증 68절: E26 일 때도 같음. 예약만 거절되고 곧바로 도는 일이 없게
  if (!hp_body_only() && !NO_REMOTE) a->trip_deny = 0;
  else if (in->arm_remote_btn || in->arm_sched_btn || in->delay_min) a->trip_deny = 1;
  if (a->trip_deny) { h.start_pressed = 0; if (in->start_btn) a->trip_deny = 2; else if (a->trip_deny == 2) a->trip_deny = 0; }
  if (h.start_pressed && hp_start_refuse(&a->m.c)) { if (!a->prev_ref && a->m.c.err_detail == ERRD_SHELL_HOT) a->ref_ms = t ? t : 1; a->prev_ref = 1; h.start_pressed = 0; } else if (!in->start_btn) a->prev_ref = 0;   // E51·E49: 자체 점검에 넘기지 않음
  // ---- E54: 온도 센서 바꿔 꽂힘. 화재 쪽 증거나 누설이 있으면 판정도 거절도 하지 않음 (E50·E31 이 먼저, QA·서비스 12-27)
  uint8_t mix = NM_OK;
  if (FIT(in->ntc3_fit)) {
    if ((a->prev_lv && !in->st_level) || in->ntc_recheck) { hp_log.ntc_ok = 0; a->mix.code = a->mix.cand = 0; }   // 서비스 모드가 끝남: 다시 확인할 때까지 가열 금지
    a->prev_lv = in->st_level;
    const uint8_t fire = hp_log.fire_lock || a->m.c.error == ERR_FIRE || s.tco == 2 || (in->cmp_fire && !a->tst_fire_prev) || s.t_fire >= 85.0f || h.t_drum_out >= 85.0f || hp_refc_on(), cs = a->m.c.state;
    const float r3[NS_N] = {in->r_drum_in, in->r_drum_out, in->r_wind}; float ref[5] = {h.t_cond, h.t_amb, s.t_fire, h.t_dis, a->shell_c};   // 출구 센서는 값이 가장 작아 바뀌어도 늘 차갑게 읽힘 -> 헛 E50 없음
    const uint8_t blow = cs == ST_RUN && a->m.c.blow_only && !a->m.c.comp, flow = a->blow_on && a->m.o.fan_pct && t - a->blow_on_ms >= NM_FLOW_MS;
    if (a->m.c.comp || !a->off_ms) a->off_ms = t ? t : 1;
    uint8_t nref = 5;
    if (blow && flow && t - a->off_ms >= NM_FLOW_MS && fabsf(h.t_cond - s.t_fire) <= NM_UNIFORM_K) { ref[1] = h.t_cond; nref = 3; }   // 압축기 없이 5분 넘게 바람이 돌면 공기 길이 고름: 응축과 화재 센서 둘이면 됨 (따뜻한 채 서비스를 끝낸 제품)
    if (ntc_mix_step(&a->mix, t, !fire && (cs == ST_IDLE || cs == ST_DONE || blow), r3, ref, nref)) { hp_log.ntc_ok = 1; a->mix.w1 = a->mix.w2 = 0; }
    if (!(blow && nref == 3u && (a->mix.odd & NM_IO_OK))) a->io_ms = t;
    if (cs != ST_RUN && cs != ST_CONFIRM) { a->pass = 0; a->chk_ms = t; } else if (!blow) a->chk_ms = t;
    else if (t - a->io_ms >= NM_RUN_MS && t - a->blow_on_ms >= NM_PASS_MS) a->pass = 1;
    a->mix.odd = nref == 3u ? 0 : (uint8_t)(a->mix.odd & 31u);
    const uint8_t c0 = a->mix_last;
    if (!fire && ntc_mix_warm(&a->mix, t, cs == ST_RUN || cs == ST_CONFIRM, flow, h.t_cond, s.t_fire, h.t_amb)) hp_ntc_fault(&a->m.c, t);
    if (a->mix.code) hp_log.ntc_ok = 0;
    if (!fire) mix = a->mix.code ? a->mix.code : hp_log.ntc_ok ? NM_OK : NM_WAIT;
    if (mix != NM_WAIT) a->wait_on = a->wait_long = 0; else if (!a->wait_on) { a->wait_on = 1; a->wait_ms = t; } else if (t - a->wait_ms >= 86400000u) a->wait_long = 1;
    if (mix == NM_WAIT && !a->pass && blow && t - a->chk_ms >= NM_BLOW_MAX) { a->wait_long = 1; hp_ntc_fault(&a->m.c, t); }   // 확인 송풍 60분
    if (mix && mix != NM_WAIT && mix != c0 && blow) hp_ntc_fault(&a->m.c, t);   // 확인 송풍 중에 틀린 센서를 찾음
    if (mix && mix != NM_WAIT) { h.start_pressed = 0; s.go = 0; }   // E25·E11 보다 먼저: 시작을 자체 점검에 넘기지 않음
    hp_ntc_hold(mix != NM_OK && !(mix == NM_WAIT && a->pass)); }
  else hp_ntc_hold(0);
  a->mix_last = mix;
  hp_comp_supply(link && a->rx.v15_fan > 12.0f && a->rx.v15_comp < 5.0f && !a->in_low);
  // ---- 송풍기: 모터 전원 (15 V) 이 실제로 있고 문이 닫힌 동안만. 처음부터 안 도는 것과 아주 느린 것까지 봄 (hp_tick 은 한 번 돈 뒤의 0 만 봄)
  const uint8_t power = link && a->rx.v15_fan > 12.0f && in->door_a && in->door_b;
  if (power && a->m.o.fan_pct) {
    if (!a->blow_on) { a->blow_on = 1; a->blow_on_ms = t; a->blow_low = 0; }
    if (t - a->blow_on_ms >= BLOWER_START_MS && a->rx.fan_rpm < BLOWER_MIN_RPM) { if (!a->blow_low) { a->blow_low = 1; a->blow_low_ms = t; } else if (t - a->blow_low_ms >= BLOWER_LOST_MS) a->blow_dead = 1; }
    else a->blow_low = 0;
  } else a->blow_on = a->blow_low = 0;
  // ---- 전극 연결 (E19). 결과가 3 s 넘게 안 오는 것은 시험 회로 쪽 일이라 여기서 판단하지 않음
  uint8_t mt = 0;
  if (FIT(in->moist_fit)) { mt = ml_step(&a->ml, t, a->m.c.state, in->start_btn, a->m.o.drum_dir != 0, a->m.c.t_dry_ok != 0, in->moist_new, ml_classify(in->moist_node, in->moist_q)); hp_moist_link(a->ml.open);
    // 시험 펄스 동안과 직후에 읽은 수분은 버리고 앞의 값을 씀. 펄스 응답은 이어짐·끊김에만 쓰고 수분 계산·보정에는 쓰지 않음 (법률 12-26)
    if (mt) { a->ml_hold = 1; a->ml_ms = t; } else if (a->ml_hold == 1 && in->moist_new) { a->ml_hold = 2; a->ml_ms = t; }
    else if (a->ml_hold && t - a->ml_ms >= (a->ml_hold == 2 ? MOIST_SETTLE_MS : MOIST_HOLD_MAX)) a->ml_hold = 0;
    if (!a->ml_hold) a->moist_use = in->moist_pct;
    h.moist_pct = a->moist_use; }
  // ---- 안전 점검이 시작 누름을 붙잡고, 통과하면 건조 제어로 넘김
  const uint8_t why_n = safe_log.fire_why_n; memset(out, 0, sizeof *out); safe_step(&a->m.c, &h, &s, &out->safe);
  HpMainIn mi = { in->hall_new, in->hall_ms, link ? (uint8_t)(a->rx.flags & RXF_DRUM_TURN) : 255, a->blow_dead ? ERRD_BLOWER : 0, power, in->drum_rpm };
  { const uint8_t f0 = hp_log.fire_lock, n0 = why_n, b0 = a->m.c.err_detail == ERRD_BLOWER && a->m.c.state == ST_FAULT; hp_tick(&a->m, &h, &mi);
    if (!b0 && a->m.c.err_detail == ERRD_BLOWER && a->m.c.state == ST_FAULT) safe_log.wind_why = 0;   // 회전 문제로 멈춤: 전에 남은 권선 까닭을 보이지 않음 (서비스 12-27)
    if (!f0 && hp_log.fire_lock && safe_log.fire_why_n == n0) { safe_log.fire_why = FW_HOT; if (safe_log.fire_why_n < 255u) safe_log.fire_why_n++; } }   // 펌웨어의 90 도 판정 (c01)
  out->hall_short = (in->hall_low & (HL_FILTER | HL_FLOAT | HL_TANK)) != 0;
  if (FIT(in->tank_fit)) tk_nv(still && !a->m.o.pump);
  if (s_nv) { const float v[8] = {h.t_amb, ntc_c(in->r_drum_in), ntc_out_c(in->r_drum_out), h.t_cond, h.t_dis, ntc_c(in->r_fire), FIT(in->ntc2_fit) ? ntc_c(in->r_evap_in) : NAN, FIT(in->ntc2_fit) ? ntc_c(in->r_suction) : NAN}; memcpy(s_nv->tc, v, sizeof v); }
  if (s_nv) anv_step(s_nv, t, a->m.o.state, h.t_drum_out, s.t_fire);   // 잠금 판정과 같은 주기에 기록. 없으면 (시험) 건너뜀, 제품 빌드는 그때 가열 금지
  if (out->safe.hold_lost) { a->pw.remote_armed = 0; a->pw.sched_armed = 0; a->pw.delay_on = 0; a->pw.t_delay_end = 0; }   // 문 열림·래치 풀림·고장: 예약·원격 허용 지움
  // ---- 보조 팬: 멈추지 않고 알림만 (QA 12-27). 결과는 EEPROM 에 남아 다음 시작 때부터 보임
  // 서비스 항목 16 "보조 팬" (40판, 서비스 12-31): 최대 20초, 느린 단 20초. 두 단 모두 회전 신호가 맞으면 합격이고 E27 을 지움. 불합격·중단이면 남김. 손으로 지우는 길은 없음
  const uint8_t at_pre = a->at_st == ATR_HIGH || a->at_st == ATR_LOW;
  { const uint8_t go = in->svc_aux && in->st_level && !a->at_was, on = a->at_st == ATR_HIGH || a->at_st == ATR_LOW; a->at_was = in->svc_aux != 0;
    const uint8_t no = hp_refc_on() || hp_log.fire_lock || !still || !FIT(in->aux_fit);
    if (!in->st_level) a->at_st = ATR_NONE;
    else if (go) { a->at_st = no ? ATR_BLOCK : ATR_HIGH; a->at_ms = t; a->at_bad = 0; aux_mon_init(&a->ax); }
    else if (on && (no || !in->svc_aux)) a->at_st = ATR_STOP;
    else if (on && t - a->at_ms >= AUX_TEST_MS) { const uint8_t hi = a->at_st == ATR_HIGH;   // 최대 단이 불합격이어도 느린 단까지 돌려 어느 단인지 가름 (디자인)
      if (a->ax.fault || a->ax.rpm < (hi ? AUX_MIN_RPM2 : AUX_MIN_RPM)) a->at_bad |= hi ? 1 : 2;
      if (hi) { a->at_st = ATR_LOW; a->at_ms = t; aux_mon_init(&a->ax); }
      else { a->at_st = (uint8_t)(ATR_PASS + a->at_bad); if (a->at_bad && !hp_log.aux_bad) { if (hp_log.aux_stop_n < 65535u) hp_log.aux_stop_n++; hp_log.aux_ago = 0; } hp_log.aux_bad = a->at_bad != 0; } }
    hp_aux_fan_test(a->at_st == ATR_HIGH ? 2 : a->at_st == ATR_LOW ? 1 : 0); out->aux_test = a->at_st;
    out->aux_left = a->at_st == ATR_HIGH || a->at_st == ATR_LOW ? (uint8_t)((a->at_st == ATR_HIGH ? 20u : 0u) + (AUX_TEST_MS - (t - a->at_ms) + 999u) / 1000u) : 0; }
  const uint8_t at_on = at_pre || a->at_st == ATR_HIGH || a->at_st == ATR_LOW;
  if (FIT(in->aux_fit)) { aux_mon_step(&a->ax, t, a->m.o.aux_fan, in->aux_pulses); if (!at_on && a->m.o.aux_fan && a->ax.was && t - a->ax.on_ms >= AUX_START_MS + AUX_LOST_MS) { if (a->ax.fault && !hp_log.aux_bad) { if (hp_log.aux_stop_n < 65535u) hp_log.aux_stop_n++; hp_log.aux_ago = 0; } hp_log.aux_bad = a->ax.fault; } }
  else hp_log.aux_bad = 0;
  if (FIT(in->ipm_fit)) { aux_mon_step(&a->ipm, t, a->m.o.ipm_fan_pct, in->ipm_pulses); if (a->m.o.ipm_fan_pct && a->ipm.was && t - a->ipm.on_ms >= AUX_START_MS + AUX_LOST_MS) { if (a->ipm.fault && !hp_log.ipm_bad) { if (hp_log.ipm_stop_n < 65535u) hp_log.ipm_stop_n++; hp_log.ipm_ago = 0; } hp_log.ipm_bad = a->ipm.fault; } }
  else hp_log.ipm_bad = 0;
  // 37판 (인증 67절): 팬이 멈춘 채 과열 정지 (E42) 까지 가면 새 시작을 막음. 전원을 꺼도 남고, 서비스 메뉴에서 팬이 정말 도는 것을 봐야 풀림
  if (hp_log.ipm_bad && a->m.c.state == ST_FAULT && a->m.c.error == ERR_IPM) hp_log.ipm_lock = 1;
  hp_ipm_fan_test(in->st_level != 0 && (hp_log.ipm_lock || hp_log.ipm_bad) && still);
  if (hp_log.ipm_lock && in->st_level && a->ipm.was && t - a->ipm.on_ms >= AUX_START_MS + AUX_LOST_MS && !a->ipm.fault && a->ipm.rpm >= AUX_MIN_RPM) hp_log.ipm_lock = 0;
  if (a->m.o.error == ERR_FIRE) out->safe.hot_load = 0;   // 인증 12-26: E50 이 H63 보다 먼저, 문 깜박임도 끔
  if (a->ref_ms && t - a->ref_ms >= 3000u) a->ref_ms = 0;
  out->shell_wait = a->ref_ms != 0; out->shell_c = isnan(a->shell_c) ? 0 : (uint8_t)(a->shell_c > 0 ? a->shell_c < 199 ? a->shell_c + 0.5f : 199 : 0);
  out->powered = a->pw.powered; out->wifi_on = a->pw.wifi_on && a->pw.powered && in->st_level == 0; out->delay_on = a->pw.delay_on; out->remote_armed = a->pw.remote_armed; out->sched_armed = a->pw.sched_armed;
  { const float v = h.t_amb * 10.0f; out->r04_x10 = isnan(v) ? R04_NONE : v < -99.0f ? -99 : v > 999.0f ? 999 : (int16_t)(v + (v < 0 ? -0.5f : 0.5f)); }
  out->ipm_fault = hp_log.ipm_bad || hp_log.ipm_lock; out->aux_fault = hp_log.aux_bad; out->aux_note = hp_log.aux_bad && a->m.o.warn_hot != 0;
  if (hp_refc_on() && !hp_log.fire_lock) { out->powered = 1; out->safe.standby = 0; }   // E31: 15 분 자동 끔이 환기를 멈추지 않게
  out->alarm_refc = 0;
  out->alarm_lv = fire_sound(&a->fsnd, t, (uint8_t)(hp_log.fire_lock || out->hp.alarm_fire), in->st_level != 0, h.t_drum_out, s.t_fire);
  { const uint8_t tf = FIT(in->tank_fit) ? a->tk != TK_OK : h.tank_full;
    out->tank = a->tk == TK_OUT ? 2 : tf || (a->m.o.state == ST_PAUSE_TANK && !chk);
    out->charge_g = a->region_ok ? hp_charge_g(a->region) : 0; out->tank_chk = chk; out->hose = tk_view().hose; out->hose_ok = hose_ok; out->hose_beep = hose_new; out->tank_cal_r = cal_r; }
  out->hp = a->m.o; if (put) out->hp.pump = 1; out->mot_fault = h.mot_fault; out->link_ok = link; out->hall_half = a->m.d.half; out->eco = out->powered && in->st_level == 0 && hp_region_eco(a->region, a->m.c.program, hp_is_timed() || hp_is_more_dry()); out->press_fault = a->pr.fault; out->moist_test = mt; out->timed_check = hp_timed_check();
  if (hp_refc_on() && !hp_log.fire_lock && out->hp.error != ERR_FIRE) { const uint32_t p = t % 2400u; out->alarm_refc = p < 1000u && (p / 200u) % 2u == 0; out->hp.buzzer = 0; }   // 일반 부저 소리와 겹치지 않게
  { const uint8_t pg = a->m.c.program < PRG_N ? a->m.c.program : 0; const HpCourse* k = &hp_course[pg];
    TlIn q = { t, a->m.o.state, h.moist_pct, k->target, k->full_min, hp_timed_min(), in->drum_nm > 0.0f ? in->drum_nm : NAN, k->min_min, k->cls_min[0], k->cls_min[1], 0, 0 };
    if (!hp_timed_min()) { q.more_add = hp_more_min(pg, 0); q.more_k = (hp_more_min(pg, 100) - q.more_add) / 100.0f; if (hp_is_more_dry()) { q.full_min = 295; q.cls1 = 115; q.cls2 = 220; } }   // 더 마름 시작 값 (디자인 LCD_REQ)
    q.hot_min = hp_timed_min() ? 0u : hp_del_hot(&a->m.c); q.held_wait = !hp_timed_min() && a->m.c.program == PRG_DELICATE && hp_fan_wait(t); q.held_min = hp_timed_min() ? 0u : hp_del_held(&a->m.c); out->left = tl_step(&a->tl, &q);
    out->room_wait = !hp_timed_min() && hp_del_wait(&a->m.c); out->hot_slow = DEL_HOT_ICON && (q.hot_min || (!hp_timed_min() && hp_del_slow(&a->m.c))); out->left_blink = (q.hot_min || q.held_min) && a->tl.hot && t - a->tl.hot_t < 3000u;
    out->dry_lv = hp_timed_min() ? 0 : pg == PRG_IRON ? 1 : pg == PRG_COTTON ? (hp_is_more_dry() ? 3 : 2) : 0;
    if (!out->powered) { a->ae_on = 0; if (a->ae_wet) a->ae_wet = 3; }
    else if (!a->pw_prev) { if (hp_log.aux_bad) hp_hot_ack(); if (!in->st_level) a->ae_on = t ? t : 1; }   // 덜 마른 끝의 "한 번 더" (H05·H06) 와 겹치면 E27 5초 한 번만
    if (a->ae_on && (t - a->ae_on >= 5000u || in->start_btn || in->st_level)) a->ae_on = 0;
    // 켤 때 5초 번호는 한 번에 하나만: E31, 지금 멈춘 고장, E34 막기, E27, H07 두 번 (LCD_REQ)
    { const uint8_t pon = a->ae_on != 0, rest = a->m.o.state == ST_IDLE || a->m.o.state == ST_DONE; out->prot_lock = hp_log.prot_lock; out->prot_on = hp_log.prot_lock && rest && !in->st_level && (pon || a->prot_ms); out->prot_beep = a->prot_bp; a->prot_bp = 0;
      out->aux_on = pon && hp_log.aux_bad && !out->prot_on; }
    if (!out->powered) { a->pw_prev = 0; a->pw_seen = 0; } else { if (!a->pw_prev) { a->pw_prev = 1; a->pw_t = t; } if (t - a->pw_t >= 2000u) a->pw_seen = 1; }
    { const uint8_t dn = h.door_closed && h.door2; if (a->pw_seen && ((a->door_was && !dn) || in->start_btn) && (a->m.o.state == ST_DONE || a->m.o.state == ST_IDLE)) { hp_hot_ack(); if (a->ae_wet == 1) a->ae_wet = 2; } a->door_was = dn; }   // 켜진 지 2초 넘은 화면에서 문을 열거나 시작을 누름. 꺼져 있다가 문으로 켜진 때는 한 번 보임
    out->hot_block = hp_hot_block(); out->hot_end = hp_hot_end(); if (out->hot_end) out->left.show = 0;
    // 보조 팬 고장 (E27) 인 채 끝남 (디자인·법률·서비스 12-31). 덜 마름: 방 (H05·H06) 이나 필터 (H07) 를 까닭으로 말하지 않고 E27 만. 다 마름: 5초 뒤부터 0:00 과 번갈아 한 번
    { const uint8_t cs = a->m.o.state, act = cs == ST_RUN || cs == ST_CONFIRM || cs == ST_COOL || cs == ST_PREHEAT || cs == ST_PAUSE_DOOR || cs == ST_PAUSE_TANK, done = cs == ST_DONE || cs == ST_CREASE;
      const uint8_t wet = out->hot_end || ((cs == ST_COOL || cs == ST_DONE) && out->hp.error == ERR_TIMEOUT && (out->hp.err_detail == ERRD_NONE || out->hp.err_detail == C_SHORT_CYCLE || out->hp.err_detail == ERRD_SOFT_HP_END)) || (a->ae_wet && done);
      out->aux_end = hp_log.aux_bad && wet && (!act || cs == ST_COOL); out->aux_beep = out->aux_alt = 0;
      if (done && a->ae_run && hp_log.aux_bad) { if (wet) { a->ae_wet = 1; out->aux_beep = 1; } else if (out->hp.error == ERR_NONE) a->ae_t = t ? t : 1; }
      a->ae_run = act; if (!done) a->ae_t = 0; if (!done) a->ae_wet = 0;   /* ae_wet 1: 덜 마른 끝을 보이는 중, 2: 사람이 문을 열거나 시작을 눌러 봄, 3: 화면이 꺼짐 (다시 켜면 aux_on 5초) */
      if (a->ae_t && (!(h.door_closed && h.door2) || in->start_btn || !out->powered || !hp_log.aux_bad || t - a->ae_t >= 900000u)) a->ae_t = 0;
      if (a->ae_t) { const uint32_t e = t - a->ae_t; out->aux_alt = e < 5000u || ((e - 5000u) / 3000u) & 1u ? 1 : 2; }
      if (a->ae_wet >= 2) { out->aux_end = 0; if (a->ae_wet == 2) out->left.show = 0; if (out->hp.error == ERR_TIMEOUT) { out->hp.error = ERR_NONE; out->hp.err_detail = ERRD_NONE; } }
      if (out->aux_end) { out->hot_end = 0; out->left.show = 0; out->hot_slow = 0; out->hp.warn_hot = 0; out->hp.warn_filter = 0; out->hp.warn_lint = 0; } }
    out->tank_soon = !out->hose && out->dry_lv == 3 && a->tl.cls == 3 && out->left.show && out->left.min > 0;
    fl_step(&a->fl, pg == PRG_DUVET && !hp_timed_min(), a->m.o.state, a->tl.ms, h.moist_pct, &out->flip, &out->flip_beep); }
  // 36판 (인증 59절): E31 은 잠금 기록이 다 써진 뒤에 화면과 소리로. 압축기·송풍은 이미 섰고 환기도 돎. 쓰기가 안 되면 1초 뒤에는 그냥 보임
  if (hp_refc_on() && !hp_log.fire_lock && out->hp.error == ERR_SENSOR && out->hp.err_detail == ERRD_REFC) { if (!a->refc_ms) a->refc_ms = t ? t : 1;
    if (s_nv && !s_nv->lk.have.refc && t - a->refc_ms < 1000u) { out->hp.error = ERR_NONE; out->hp.err_detail = ERRD_NONE; out->alarm_refc = 0; } } else a->refc_ms = 0;
  a->tst_fire_prev = out->safe.tst_fire; out->ntc_mix = mix; out->ntc_odd = FIT(in->ntc3_fit) ? a->mix.odd : 0; for (int i = 0; i < 3; i++) out->ntc_t[i] = a->mix.t[i];
  if (mix && !hp_refc_on() && !hp_log.fire_lock && out->hp.error != ERR_FIRE && out->hp.err_detail != ERRD_LOCK_BLANK && !(mix == NM_WAIT && !a->wait_long && (out->hp.error != ERR_NONE || out->hp.err_detail != ERRD_NONE)) && (out->hp.state == ST_IDLE || out->hp.state == ST_DONE || (mix == NM_WAIT && !a->pass && out->hp.state == ST_RUN && out->hp.error == ERR_NONE && out->hp.err_detail == ERRD_NONE))) { out->hp.error = ERR_NONE; out->hp.err_detail = mix == NM_WAIT && !in->st_level && !a->wait_long ? ERRD_NTC_WAIT : ERRD_NTC_MIXUP; }   // 화면만. 안에 남은 코드 (E39 등) 는 그대로. H64 는 다른 안내 (문, 추위, 물통) 가 없을 때만
  if (out->safe.hot_load && out->hp.error == ERR_NONE && (out->hp.err_detail == ERRD_NONE || out->hp.err_detail == C_COLD_ROOM || out->hp.err_detail == C_MOIST || out->hp.err_detail == C_DOOR_SENSOR || out->hp.err_detail == C_DOOR_CHECK)) out->hp.err_detail = C_POWER_HOT;   /* 서비스 17:40: H61·문 안내보다도 먼저 */   /* 설계 12-26 (서비스·인증): H63. 고장 (E50 포함) 이 있으면 그 코드가 먼저. 문을 열면 hp_safety 가 지움 */
  if (a->prot_ms && t - a->prot_ms >= 5000u) a->prot_ms = 0;
  // H57 두 번 이어 안 마름 (법률·인증 98절, 디자인): 막지 않음. 순서는 E31, 지금 멈춘 고장, E34 막기, H57, E27. 더운 방·물통 안내가 있으면 안 보임. 까닭 (필터가 아니다, 누설이다) 을 적지 말 것
  if (in->svc_h57_clr && !a->clr_p && in->st_level == 2u /* STL_REFRIG */ && hp_log.h07_all) { hp_log.h07_run = hp_log.h07_all = 0; if (hp_log.h57_clr_n < 65535u) hp_log.h57_clr_n++; } a->clr_p = in->svc_h57_clr;
  { const uint8_t st = out->hp.state, act = st == ST_RUN || st == ST_CONFIRM || st == ST_COOL || st == ST_PREHEAT || st == ST_PAUSE_DOOR || st == ST_PAUSE_TANK, h07 = st == ST_DONE && a->m.o.error == ERR_TIMEOUT && a->m.o.err_detail == ERRD_NONE;
    if (act || !hp_h57()) a->d2_seen = 0; else if (!out->powered || in->start_btn || !(h.door_closed && h.door2)) a->d2_seen = 1;
    const uint8_t no = act || st == ST_FAULT || hp_refc_on() || out->hp.warn_hot || out->tank || out->tank_chk || out->hot_end || (out->hp.error && !h07) || (out->hp.err_detail && !h07) || out->prot_on || in->st_level;
    out->dry2 = !hp_h57() ? 0 : no ? 3 : h07 && !a->d2_seen ? 1 : a->ae_on ? 2 : 3;
    if (out->dry2 == 1 || out->dry2 == 2) { out->hp.error = ERR_TIMEOUT; out->hp.err_detail = ERRD_NOT_DRY; out->aux_end = out->aux_on = out->hot_slow = 0; out->hp.warn_filter = out->hp.warn_lint = out->hp.blow_only = 0; /* H57 만 (법률 12절) */ if (out->dry2 == 1) out->left.show = 0; }
    else if (h07 && a->d2_seen && !no) { out->hp.error = ERR_NONE; out->left.show = 0; } }
  // 정상 끝의 필터 그림: 늘 같게. 온도계는 먼저 끔
  out->end_filter = (out->hp.state == ST_DONE || out->hp.state == ST_CREASE) && a->m.o.error == ERR_NONE && a->m.o.err_detail == ERRD_NONE && !out->hot_end && !out->aux_end && !in->st_level;
  if (out->end_filter) { out->hot_slow = 0; out->hp.warn_hot = 0; }
  if (a->ipm_ms && t - a->ipm_ms >= 5000u) a->ipm_ms = 0;
  if (a->ipm_ms && hp_log.ipm_lock && !in->st_level && (out->hp.state == ST_IDLE || out->hp.state == ST_DONE) && out->hp.error == ERR_NONE) out->hp.error = ERR_IPM;
  out->code_alt = out->ipm_fault && app_code(out) == C_IPM_FAN && out->hp.state != ST_IDLE && out->hp.state != ST_DONE && out->hp.state != ST_FAULT; }
uint8_t app_code(const AppOut* o) {
  if (o->aux_end) return C_AUX_FAN;   // 방이 더운 탓으로 말하지 않음: 팬은 회전 신호로 확인된 고장
  // H68 은 멈춘 까닭이거나 (TANK_CHK_STOP), 다른 안내가 없을 때의 안내. 고장과 물통 뺌·가득이 먼저
  if (o->tank_chk && !o->tank && o->hp.state != ST_FAULT) { const uint8_t k = code_show(o->hp.error, o->hp.err_detail, 0, 0, o->hp.state == ST_PAUSE_DOOR, o->hp.warn_hot, o->hp.warn_lint, o->hp.blow_only, o->hp.warn_filter, o->hp.warn_sponge);
    return k && !(TANK_CHK_STOP && o->hp.state == ST_PAUSE_TANK) ? k : C_TANK_CHECK; }
  const uint8_t k = code_show(o->hp.error, o->hp.err_detail, o->hp.state == ST_FAULT, o->tank, o->hp.state == ST_PAUSE_DOOR, o->hp.warn_hot, o->hp.warn_lint, o->hp.blow_only, o->hp.warn_filter, o->hp.warn_sponge);
  if (o->prot_on && o->hp.state != ST_FAULT && (!k || k == C_FILTER || k == C_COIL || k == C_TIMEOUT)) return C_DIS_OVERHEAT;   // E34 막기. 지금 멈춘 고장과 문·물통 안내가 먼저
  if ((o->aux_alt == 2 || (o->aux_on && o->hp.state != ST_FAULT)) && (!k || k == C_FILTER || k == C_COIL)) return C_AUX_FAN;   // 멈춤·거절 번호가 먼저. 필터·코일 안내는 5초 동안 양보
  return k ? k : o->ipm_fault && !o->aux_alt ? C_IPM_FAN : 0; }
