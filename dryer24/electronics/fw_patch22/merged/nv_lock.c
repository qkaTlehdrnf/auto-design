#include "nv_lock.h"
#include <string.h>
static NvLock collect(const HpLog* h, const SafeLog* s) { NvLock k = {0}; k.fire_lock = h->fire_lock; k.comp_lock = h->comp_lock; k.comp_sw = h->comp_sw; k.hps_lock = h->hps_lock; k.comp_trip = h->comp_trip; k.shell_hot = h->shell_hot; k.leak = h->leak; k.safe_lock = s->lock; k.fire_latch_bad = s->fire_latch_bad; return k; }
#define N_BIT (sizeof(NvLock) - 1u)   // prov 뒤의 칸 모두
static const uint8_t* bits(const NvLock* k) { return (const uint8_t*)k + 1; }
static uint8_t any(const NvLock* k) { uint8_t r = 0; for (unsigned i = 0; i < N_BIT; i++) r |= bits(k)[i]; return r != 0; }
static void merge(const NvLock* k, HpLog* h, SafeLog* s) {   // 기록에 있는 잠금은 켜기만 함
  if (k->fire_lock) h->fire_lock = k->fire_lock; if (k->comp_lock) h->comp_lock = k->comp_lock; if (k->comp_sw) h->comp_sw = k->comp_sw; if (k->hps_lock) h->hps_lock = k->hps_lock;
  if (k->comp_trip) h->comp_trip = k->comp_trip; if (k->shell_hot) h->shell_hot = k->shell_hot; if (k->leak) h->leak = k->leak; if (k->safe_lock) s->lock = k->safe_lock; if (k->fire_latch_bad) s->fire_latch_bad = k->fire_latch_bad; }
static uint8_t hard(const NvLock* k) { NvLock x = *k; x.lost = 0; return any(&x); }   // 깨짐 표시 말고 진짜 잠금
static uint8_t flag_blank(const NvIo* io) { uint8_t b[32]; for (uint16_t i = 0; i < NV_BLOCK; i += sizeof b) { io->read((uint16_t)(NV_FLAG_OFF + i), b, sizeof b); for (unsigned j = 0; j < sizeof b; j++) if (b[j] != 0xFF) return 0; } return 1; }
// 가열 허용은 RAM 에 값과 뒤집은 값으로 (인증 12-27, 클래스 B): 한 비트만 뒤집혀도 금지
static void mark(NvLockM* m) { m->ok = m->st == NV_OK && m->have.prov == 1 && !m->have.lost ? 0xA5u : 0u; m->ok_n = (uint8_t)~m->ok; }
static uint8_t permit_on(const NvLockM* m) { return m->permit == 0xA5u && m->permit_n == 0x5Au && m->st == NV_BLANK && m->t_permit == ~m->t_permit_n; }
static void permit_off(NvLockM* m) { m->permit = 0; m->permit_n = 0xFFu; }
static void look2(NvLockM* m, const NvIo* io) {   // 두 벌을 따로 읽어 합침: 둘 중 하나라도 잠겼으면 잠김
  NvLock x[2]; for (uint8_t k = 0; k < 2; k++) m->slot[k] = nv_slot(io, NV_LOCK, LK_VER, k, &x[k], sizeof x[k]);
  m->flag = !flag_blank(io); memset(&m->have, 0, sizeof m->have);
  for (int k = 0; k < 2; k++) if (m->slot[k] == NV_OK) for (unsigned i = 0; i < sizeof(NvLock); i++) if (((uint8_t*)&x[k])[i]) ((uint8_t*)&m->have)[i] = ((uint8_t*)&x[k])[i];
  if (!m->flag && m->slot[0] == NV_OK && m->slot[1] == NV_OK && !memcmp(&x[0], &x[1], sizeof x[0])) m->st = NV_OK;
  else m->st = !m->flag && m->slot[0] == NV_BLANK && m->slot[1] == NV_BLANK ? NV_BLANK : NV_LOST;
  mark(m); }
static uint8_t commit(NvLockM* m, const NvIo* io, const NvLock* v) {   // 1 = 두 벌 모두 v 이고 표시가 지워짐
  const uint8_t z = 0; if (flag_blank(io) && !io->write((uint16_t)NV_FLAG_OFF, &z, 1)) { look2(m, io); return 0; }
  uint8_t ok = !flag_blank(io) && nv_save2(io, NV_LOCK, LK_VER, v, sizeof *v); NvLock x;
  for (uint8_t k = 0; k < 2; k++) ok = ok && nv_slot(io, NV_LOCK, LK_VER, k, &x, sizeof x) == NV_OK && !memcmp(&x, v, sizeof x);
  if (ok) io->erase((uint16_t)NV_FLAG_OFF);
  look2(m, io); return ok && m->st == NV_OK; }
void lk_boot(NvLockM* m, const NvIo* io, HpLog* h, SafeLog* s) { memset(m, 0, sizeof *m); look2(m, io); if (m->st == NV_LOST && h->nv_bad_n < 65535u) h->nv_bad_n++; merge(&m->have, h, s); permit_off(m); }
uint8_t lk_heat_ok(const NvLockM* m) { return (m->ok == 0xA5u && m->ok_n == 0x5Au && m->st == NV_OK && m->have.prov == 1 && !m->have.lost) || permit_on(m); }
uint8_t lk_factory_mark(const NvLockM* m) { return permit_on(m); }
uint8_t lk_step(NvLockM* m, const NvIo* io, uint32_t t, HpLog* h, SafeLog* s) {
  if (!permit_on(m) || t - m->t_permit >= LK_PERMIT_MS) permit_off(m);   // 두 벌이 다르면 끔
  NvLock now = collect(h, s); now.prov = m->have.prov; now.lost = m->have.lost || m->st == NV_LOST;
  { NvLock a = now, b = m->have; a.lost = b.lost = 0; if (!memcmp(&a, &b, sizeof a)) return 0; }   // 깨진 기록은 새 잠금이 생기거나 풀릴 때만 다시 쓰고, 깨졌다는 표시 (lost) 를 함께 남김
  if (m->fail_w && t - m->t_retry < (m->fail_w < 10u ? LK_RETRY_MS : 60u * LK_RETRY_MS)) { merge(&m->want, h, s); return 0; }
  NvLock both = m->have; if (m->fail_w) for (unsigned i = 0; i < N_BIT; i++) if (bits(&m->want)[i]) ((uint8_t*)&both)[1 + i] = bits(&m->want)[i];
  for (unsigned i = 0; i < N_BIT; i++) if (bits(&now)[i]) ((uint8_t*)&both)[1 + i] = bits(&now)[i];
  if (commit(m, io, &now)) { m->fail_w = 0; m->armed = 0; permit_off(m); return 1; }
  m->t_retry = t; if (m->fail_w < 65535u) m->fail_w++;
  m->want = both; m->want.lost = 0; merge(&m->want, h, s);   // 쓰기 실패: 켜진 것도 끄려던 것도 잠긴 채로
  return 0;
}
// 화재 잠금 (E50) 은 식으면 다시 안 잡히므로, 판정 (90 도) 전에 85 도부터 표시 1 바이트를 미리 써 둠: 그 뒤 언제 꺼져도 E53. 식으면 지움. 85 도는 hp_safety 의 LOST_FIRE_C 와 같음
void lk_prearm(NvLockM* m, const NvIo* io, uint32_t t, float a, float b) {
  const uint8_t hot = a >= LK_HOT_C || b >= LK_HOT_C, cool = a < LK_HOT_OFF_C && b < LK_HOT_OFF_C;   // NaN 은 둘 다 거짓: 켜지도 지우지도 않음
  if (!cool) m->t_cool = t;
  if (hot && !m->armed && m->st == NV_OK && !hard(&m->have)) { const uint8_t z = 0; m->armed = io->write((uint16_t)NV_FLAG_OFF, &z, 1); if (!m->armed && !flag_blank(io)) m->armed = 1; }
  else if (m->armed && cool && t - m->t_cool >= LK_HOT_OFF_MS) { m->armed = 0; if (m->st == NV_OK) io->erase((uint16_t)NV_FLAG_OFF); }   // 그 사이 잠겼으면 commit 이 이미 정리했음
}
void lk_challenge(NvLockM* m, uint32_t t, uint32_t rnd) { m->nonce = rnd; m->t_nonce = t; m->nonce_on = 1; }
static uint8_t auth(NvLockM* m, uint32_t t, uint8_t cmd, uint32_t unit, const uint8_t mac[8], LkMac f) {
  if (m->fail_n >= LK_FAIL_MAX) { if (t - m->t_fail < LK_FAIL_MS) { m->nonce_on = 0; return 0; } m->fail_n = 0; }
  if (!m->nonce_on || t - m->t_nonce >= LK_NONCE_MS) { m->nonce_on = 0; return 0; }
  m->nonce_on = 0;                                        // 맞든 틀리든 난수는 한 번만
  uint8_t b[9], o[8], d = 0; for (int i = 0; i < 4; i++) { b[i] = (uint8_t)(m->nonce >> (8 * i)); b[5 + i] = (uint8_t)(unit >> (8 * i)); } b[4] = cmd;
  f(cmd, b, sizeof b, o); for (int i = 0; i < 8; i++) d |= o[i] ^ mac[i];
  if (d) { m->fail_n++; m->t_fail = t; return 0; }
  m->fail_n = 0; return 1;
}
uint8_t lk_permit(NvLockM* m, uint32_t t, uint32_t unit, const uint8_t mac[8], LkMac f) {
  if (!auth(m, t, LK_CMD_PERMIT, unit, mac, f)) return LK_NO_AUTH;
  if (m->st != NV_BLANK) return LK_NOT_BLANK;
  if (!permit_on(m)) { m->permit = 0xA5u; m->permit_n = 0x5Au; m->t_permit = t; m->t_permit_n = ~t; }     // 이미 있으면 그대로: 시간을 늘리지 않음
  return LK_OK;
}
static uint8_t write_free(NvLockM* m, const NvIo* io) { NvLock z = {0}; z.prov = 1; uint8_t ok = commit(m, io, &z); permit_off(m); return ok ? LK_OK : LK_WRITE; }
uint8_t lk_factory_write(NvLockM* m, const NvIo* io, uint32_t t, uint32_t unit, const uint8_t mac[8], LkMac f) {
  if (!auth(m, t, LK_CMD_FACTORY, unit, mac, f)) return LK_NO_AUTH;
  look2(m, io); if (m->st == NV_BLANK) return write_free(m, io);
  return hard(&m->have) ? LK_LOCKED : LK_NOT_BLANK;
}
uint8_t lk_code(const NvLockM* m) { return m->st == NV_OK && m->have.prov && !m->have.lost ? 0 : ERRD_LOCK_BLANK; }
uint8_t lk_svc_step(LkSvc* v, uint32_t t, const LkSvcIn* i) {
  if (v->open && t - v->t_done >= LK_OPEN_MS) memset(v, 0, sizeof *v);
  if (!v->open) {
    if (!i->refrig_level) { memset(v, 0, sizeof *v); return 0; }
    if (i->detector_ok == 1) v->det = 1;
    if (!v->det || i->door_closed != 1 || !i->fan_cmd || !(i->fan_rpm >= LK_BLOW_RPM)) { v->blowing = 0; return 0; }   // 끊기면 처음부터. 회전수가 NaN 이어도 끊긴 것
    if (!v->blowing) { v->blowing = 1; v->t0 = t; }
    if (t - v->t0 < LK_BLOW_MS) return 0;
    v->open = 1; v->t_done = t; v->up = v->down = v->go = 0;
  }
  if (!i->refrig_level || i->door_closed != 0 || !(i->t_in < LK_COOL_C) || !(i->t_out < LK_COOL_C)) { v->up = v->down = v->go = 0; return 1; }
  v->go = 0;
  if (!i->svc_btn) { v->go = v->down && t - v->t_btn >= LK_BTN_MS; v->up = 1; v->down = 0; }
  else if (v->up && !v->down) { v->down = 1; v->t_btn = t; }
  return v->go ? 2 : 1;
}
uint8_t lk_service_write(NvLockM* m, const NvIo* io, LkSvc* v, const LkSvcRec* r, const HpLog* h, const SafeLog* s) {
  if (!v->open || !v->go) return LK_NO_AUTH;
  v->go = 0;
  look2(m, io); NvLock now = collect(h, s);
  if (hard(&now) || hard(&m->have)) return LK_LOCKED;       // 켜진 잠금은 저마다의 해제 절차로만
  if (m->st == NV_OK && m->have.prov && !m->have.lost) return LK_NOT_BLANK;
  if (r->old < LK_OLD_YES || r->old > LK_OLD_UNKNOWN) return LK_CHECK;
  if ((r->old != LK_OLD_NO || m->st != NV_BLANK) && !r->cause_ok) return LK_CHECK;
  LkSvcRec old, w = *r; uint8_t o = nv_load(io, NV_FACTORY, LK_VER, &old, sizeof old); w.n = o == NV_OK && old.n < 65535u ? old.n + 1u : 1u; w.was = m->st;
  if (!nv_save(io, NV_FACTORY, LK_VER, &w, sizeof w)) return LK_WRITE;        // 기록을 못 남기면 풀지도 않음
  uint8_t q = write_free(m, io); if (q == LK_OK) memset(v, 0, sizeof *v); return q;
}
