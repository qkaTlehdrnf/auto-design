#include "svc_menu.h"
#include "panel_cmd.h"
#include "ntc_conv.h"
#include "hp_region.h"
#include "codes.h"
#include <string.h>
#include <math.h>
static void fresh(App* a, uint32_t t) { hp_service_abort(&a->m.c, t); safe_cancel(); app_new_program(a, PRG_COTTON); }
static uint8_t comp_item(uint8_t i) { return i == SI_TEST_COMP || i == SI_REFRIG_TEST; }
void svm_init(SvcMenu* m, const NvIo* io, PLock* pl) {
  memset(m, 0, sizeof *m); m->pl = pl; m->io = io; const uint8_t need = hp_log.refc || (io && anv_need(io)); stg_init(&m->g, need);
  if (pl && io) { uint8_t f[PLOCK_LEN]; if (nv_load(io, NV_PLOCK, 1, f, sizeof f) != NV_OK) memset(f, 0, sizeof f); plock_unpack(f, pl); }
  if (hp_log.refc && pl) { plock_set(pl); m->save = m->saving = 1; } }
static void unpause(SvcMenu* m) { if (m->paused) { m->paused = 0; hp_service_refc_pause(0); } }
uint8_t svm_r40(void) { return hp_log.refrig_res >= 1u && hp_log.refrig_res <= 3u ? (uint8_t)(hp_log.refrig_res - 1u) : SVR_NONE; }
uint8_t svm_r41(void) { const uint8_t w = hp_log.refrig_why; return svm_r40() != SVR_CANNOT ? SVR_NONE : w >= SVW_STOP && w <= SVW_SENSOR ? w : (uint8_t)SVW_OTHER; }
static void result(SvcMenu* m, uint8_t r, uint8_t why) { hp_log.refrig_why = why; hp_log.refrig_res = (uint8_t)(r + 1u); m->why = why; m->judged = 1; }
static void meas_clear(SvcMenu* m) { memset(m->sum, 0, sizeof m->sum); m->cnt = 0; m->rpm = 0; m->hz_ms = 0; }
void svm_pre(SvcMenu* m, App* a, AppIn* in, const SvmIn* k, uint8_t end) {
  const uint8_t st = a->m.c.state, still = st == ST_IDLE || st == ST_DONE, mine = m->ran && st != ST_FAULT, dc = in->door_a == 1u && in->door_b == 1u;
  m->g.comp_ban = k->comp_ban; m->g.heater_fit = k->heater_fit;
  const uint8_t refc_set = hp_log.refc && !hp_log.fire_lock && !(st == ST_FAULT && a->m.c.error == ERR_FIRE);
  in->st_level = stg_step(&m->g, in->t_ms, still || mine || (refc_set && !m->paused), k->combo, k->svc_btn, k->leave);
  const uint8_t was = m->item, btn = in->start_btn, over = m->ran && still && (st == ST_DONE || m->judged || (!m->busy && in->t_ms - m->t0 > 1000u));   // 대기로 남음 = 시작이 거절됨 (자체 점검 중은 아님)
  if (in->st_level == STL_NONE) { m->item = 0; m->pass_btn = 0; if (m->ran) { if (!m->judged && was == SI_REFRIG_TEST) result(m, SVR_CANNOT, st == ST_FAULT ? SVW_FAULT : SVW_STOP); if (st != ST_FAULT) fresh(a, in->t_ms); m->ran = 0; }
    unpause(m);
    m->p_up = 0;
    if (!stg_start_ok(&m->g)) { in->start_btn = in->remote_req = in->arm_remote_btn = in->arm_sched_btn = in->go = 0; in->delay_min = 0; }   // 냉매 점검에 합격하기 전: 어느 길로도 시작 안 함
    return; }
  if (in->start_btn && !a->prev_start && !m->item && stg_motion_next(&m->g) == SI_AUX_FAN && (!dc || (refc_set && !m->paused))) a->at_st = ATR_BLOCK;   // 보조 팬 차례에 문이 열렸거나 E31 이면 결과 번호 6 (디자인)
  if (k->module_changed && m->g.level == STL_REFRIG) { stg_module_replaced(&m->g); if (m->pl) plock_set(m->pl); m->save = 1; }
  if (refc_set && !m->paused) {   // E31: 검지기 확인 전에는 아무 항목도 돌리지 않음. 문 두 채널과 시작 버튼은 주 기판에 바로 옴
    const uint8_t open = !in->door_a && door2_open(in->door_a, in->door_b);
    if (!in->start_btn) { m->p_up = 1; m->p_t = 0; } else if (!open || m->g.level != STL_REFRIG) { m->p_up = 0; m->p_t = 0; }
    else if (m->p_up) { if (!m->p_t) m->p_t = in->t_ms ? in->t_ms : 1; else if (in->t_ms - m->p_t >= SVM_CONFIRM_MS) {
      m->paused = 1; m->p_on = in->t_ms; m->g.need_refrig = 1; if (m->pl) plock_set(m->pl); m->save = 1; hp_service_refc_pause(1); fresh(a, in->t_ms); m->g.cur = STG_REFRIG_POS; m->g.btn_up = 0; } }
    m->item = 0; m->ran = 0; m->pass_btn = 0; in->start_btn = 0; return; }
  if (m->paused && !m->ran && in->t_ms - m->p_on >= SVM_CONFIRM_KEEP_MS) { unpause(m); m->p_up = 0; m->item = 0; in->start_btn = 0; return; }
  m->item = stg_motion_step(&m->g, btn, dc, comp_item(was) ? over : was == SI_AUX_FAN ? a->at_st >= ATR_PASS && a->at_st <= ATR_BLOCK : end, k->stop);
  in->svc_aux = m->item == SI_AUX_FAN;   // 보조 팬 항목은 app_step 이 돌리고 판정함. 끝나면 스스로 다음 차례로, 결과는 AppOut.aux_test 에 남음
  if (comp_item(was) && m->ran && (m->item != was || over)) {   // 문·정지·다음 차례·끝: 점검을 거둠. 문을 닫아도 보통 건조로 이어지지 않음
    if (was == SI_REFRIG_TEST && !m->judged) result(m, SVR_CANNOT, SVW_STOP);
    fresh(a, in->t_ms); m->ran = 0; unpause(m); m->p_up = 0; }   // 합격하지 않았으면 다시 E31
  if (comp_item(m->item) && m->item != was) {
    if (a->m.c.state != ST_IDLE) fresh(a, in->t_ms);
    m->ran = (uint8_t)(m->item == SI_REFRIG_TEST ? hp_service_refrig_test(&a->m.c, 1) : hp_service_comp_test(&a->m.c, 1));
    m->t0 = in->t_ms; m->on_ms = 0; meas_clear(m); m->pass_btn = 1;
    if (m->item == SI_REFRIG_TEST) { m->judged = 0; m->n = 0; m->why = 0; }
  }
  if (!btn) m->pass_btn = 0;
  if (!m->pass_btn) in->start_btn = 0;   // 점검 중 시작 버튼은 차례를 고르는 데만 씀: 압축기 시험을 시작한 그 누름만 건조 제어로 감
}
static void judge(SvcMenu* m, App* a, const AppIn* in, const AppOut* o) {
  DiagIn d; DiagOut r; memset(&d, 0, sizeof d); const float k = 1.0f / (float)m->cnt;
  for (int i = 0; i < NTC_N; i++) d.t[i] = d.t0[i] = m->sum[i] * k;   // 하나라도 끊기면 NAN -> 그 센서의 번호
  // 다른 항목 (펌프, 드럼, 전극, 팬) 은 저마다의 시험이 봄. 여기서는 정상 값을 넣어 냉매만 판정함
  d.v_in = a->rx.v_in; d.door_closed = d.float_moved = d.drum_hall_ok = 1; d.hp_switch_ok = in->hp_switch_ok; d.hp_tripped = hp_log.hps_lock;
  d.pump_mA = 350.0f; d.drum_rpm_pct = d.drum_accel_pct = 100.0f; d.ipm_fan_pct = o->ipm_fault ? 0.0f : 100.0f; d.drum_W = 45.0f; d.aux_fan_mA = 250.0f; d.moist_ohm_open = 2.0e7f; d.moist_ohm_short = 5.0e4f;
  d.comp_rpm_pct = 100.0f; d.blow_rpm_pct = 100.0f; d.blow_W = 64.0f;   // 송풍은 위에서 회전수로 확인함. 풍량을 맞추는 송풍이라 "회전수 고정에서 전력이 낮음" 은 이 제품에서 쓸 수 없음
  d.charge_g = o->charge_g; hp_diag(&d, &r);
  for (int i = 0; i < r.n && m->n < 8u; i++) { const uint8_t c = stg_code(&m->g, r.code[i]); if (c) m->code[m->n++] = c; }
  uint8_t sens = 0, refc = 0; for (int i = 0; i < NTC_N; i++) sens |= isnan(d.t[i]) ? 1 : 0;
  for (int i = 0; i < r.n; i++) refc |= r.code[i] == C_REFC;
  if (sens || (r.n && isnan(r.s_refc))) result(m, SVR_CANNOT, sens ? SVW_SENSOR : SVW_OTHER);
  else if (r.refc_skipped) result(m, r.refc_skipped == 1u ? SVR_NO_CHARGE : SVR_CANNOT, r.refc_skipped == 1u ? SVW_NONE : SVW_FLOW_DT);
  else result(m, SVR_JUDGED, SVW_NONE);
  if (refc) { m->paused = 0; stg_module_replaced(&m->g); if (m->pl) plock_set(m->pl); hp_refc_fail(&a->m.c); m->save = 1; }   // E31: 바로 세우고 환기, 예열 금지, 냉매 점검에 합격할 때까지 시작 막음
  else if (!r.n && !r.refc_skipped) { stg_refrig_passed(&m->g); if (hp_log.prot_lock && hp_log.prot_clr_n < 65535u) hp_log.prot_clr_n++; hp_log.prot_run = hp_log.prot_lock = hp_log.prot_dis = 0;   /* E34 두 번의 막힘은 냉매 점검에 번호 없이 합격해야 풀림 */ if (m->paused) { hp_service_clear_refc(1); m->paused = 0; m->save = 1; } }
}
void svm_post(SvcMenu* m, App* a, const AppIn* in, AppOut* o, SvmOut* s) {
  const uint32_t t = in->t_ms; const uint8_t need0 = m->g.need_refrig, st = a->m.c.state;
  memset(s, 0, sizeof *s);
  if (m->ran && m->item == SI_REFRIG_TEST && !m->judged) {
    const float amb = ntc_c(in->r_amb) + AMB_FIX_C, rpm = a->rx.fan_rpm, ref = hp_log.fan_ref_still; uint8_t bad = 0;
    if (st == ST_FAULT) { result(m, SVR_CANNOT, SVW_FAULT); }
    else if (t - m->t0 > 1000u && st == ST_IDLE && !o->safe.busy) result(m, SVR_CANNOT, SVW_FAULT);   // 시작이 거절됨: 화면에 그 까닭의 번호가 남아 있음
    else if (st == ST_COOL || st == ST_DONE) result(m, SVR_CANNOT, SVW_FAULT);
    else if (!(ref > 500.0f)) bad = SVW_REF;
    else if (!m->on_ms && !isnan(amb) && (amb < SVM_ROOM_LO || amb > SVM_ROOM_HI)) bad = SVW_ROOM;   // 점검을 시작할 때의 방 온도로만
    else if (t - m->t0 > SVM_MAX_MS) bad = SVW_HZ;
    else {
      if (!m->on_ms && o->hp.fan_pct) m->on_ms = t ? t : 1;
      if (m->on_ms && t - m->on_ms >= SVM_BLOW_MS) {
        if (!o->link_ok || rpm < ref * SVM_BLOW_LO) { bad = SVW_BLOW; m->code[m->n++] = C_BLOWER; }
        else if (rpm > ref * SVM_BLOW_HI) { bad = SVW_BLOW; m->code[m->n++] = C_FILTER; }   // 막힘은 송풍 회전수로만 (법률 LAW-29)
        else if (!o->hp.comp || fabsf(o->hp.comp_hz - 45.0f) > 0.2f) meas_clear(m);
        else {
          if (!m->hz_ms) m->hz_ms = t ? t : 1;
          if (t - m->hz_ms >= SVM_HOLD_MS - SVM_AVG_MS) {
            const float v[NTC_N] = { [NTC_AIR_IN] = ntc_c(in->r_drum_in), [NTC_AIR_OUT] = ntc_out_c(in->r_drum_out), [NTC_FIRE] = ntc_c(in->r_fire), [NTC_EVAP_IN] = ntc_c(in->r_evap_in), [NTC_SUCTION] = ntc_c(in->r_suction), [NTC_COND_OUT] = ntc_c(in->r_cond), [NTC_DISCHARGE] = ntc_dis_c(in->r_dis), [NTC_AMB] = amb, [NTC_IPM] = a->rx.t_hs };
            for (int i = 0; i < NTC_N; i++) m->sum[i] += v[i];
            m->cnt++;
          }
          if (t - m->hz_ms >= SVM_HOLD_MS) judge(m, a, in, o);
        }
      }
    }
#ifndef HP_PRODUCT
    if (!bad && !m->judged && !in->ntc2_fit) bad = SVW_SENSOR;   // 센서 두 개가 없는 시험 판. 제품은 늘 있음으로 보고, 끊겼으면 그 센서의 번호가 나옴
#endif
    if (bad) result(m, SVR_CANNOT, bad);
  }
  m->busy = o->safe.busy;
  if (m->ran && m->item == SI_REFRIG_TEST && m->judged) hp_service_test_end(&a->m.c, t);
  s->item = m->item; s->next = stg_motion_next(&m->g); s->busy = m->ran; s->end = m->judged && !m->ran; s->r40 = svm_r40(); s->why = m->why; s->n = m->n; memcpy(s->code, m->code, sizeof s->code);
  s->blocked = !stg_start_ok(&m->g); s->refc_wait = hp_refc_on() && m->g.level == STL_REFRIG;
  if (s->blocked && m->g.level == STL_NONE && !hp_log.refc && !hp_log.fire_lock && (st == ST_IDLE || st == ST_DONE) && o->hp.error == ERR_NONE && o->hp.err_detail != ERRD_LOCK_BLANK && o->hp.err_detail != C_POWER_HOT) o->hp.err_detail = C_REPAIR_CHECK;
  if (m->save || m->g.need_refrig != need0) m->saving = 1;
  if (m->saving && m->io && !a->m.o.comp && !a->m.o.fan_pct) {   // 지우는 동안 제어가 멈추므로 모터가 선 뒤에. 그 사이 정전이면 E31 사본이 남아 있어 다시 켤 때 같은 상태가 됨
    uint8_t ok = anv_need_set(m->io, m->g.need_refrig), f[PLOCK_LEN]; if (m->pl) { plock_pack(f, m->pl); ok &= nv_save(m->io, NV_PLOCK, 1, f, sizeof f); } if (ok) m->saving = 0; }
  s->need_save = m->save || m->g.need_refrig != need0; m->save = 0;
}
