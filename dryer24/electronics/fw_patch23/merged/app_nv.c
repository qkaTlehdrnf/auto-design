#include "app_nv.h"
#include "cmac.h"
#include <string.h>
#include <stdio.h>
#define LOG_VER 1u
static const AppNv* s_a;   // 열쇠를 읽는 mac() 용. 한 기판에 하나
static void save_log(AppNv* a, uint32_t t) { NvLogRec r; memset(&r, 0, sizeof r); r.hp = hp_log; r.safe = safe_log; a->t_log = t; nv_save(a->io, NV_LOG, LOG_VER, &r, sizeof r); }
void anv_boot(AppNv* a, const NvIo* io, uint32_t unit) {
  memset(a, 0, sizeof *a); a->io = io; a->unit = unit; NvLogRec r;
  if (nv_load(io, NV_LOG, LOG_VER, &r, sizeof r) == NV_OK) { hp_log = r.hp; safe_log = r.safe; }
  lk_boot(&a->lk, io, &hp_log, &safe_log);
hp_heat_block(!lk_heat_ok(&a->lk)); }
void anv_step(AppNv* a, uint32_t t, uint8_t st, float t_out, float t_fire) {
  const uint8_t w = lk_step(&a->lk, a->io, t, &hp_log, &safe_log); lk_prearm(&a->lk, a->io, t, t_out, t_fire); hp_heat_block(!lk_heat_ok(&a->lk));
  // 지우는 동안 (표의 최대가 0.26 s 급) 제어가 멈추므로, 운전 기록은 모터가 선 상태에서만 씀 (서비스·QA 12-27: E46 헛알림)
  if (w || (a->state_prev != st && (st == ST_DONE || st == ST_FAULT || st == ST_IDLE))) a->log_due = 1;
  const uint8_t still = st == ST_IDLE || st == ST_DONE || st == ST_FAULT;
  if (a->log_due && still && a->lk.st == NV_OK && a->state_prev == st && !w) { a->log_due = 0; save_log(a, t); }
  a->state_prev = st; }
static void mac(uint8_t key, const uint8_t* m, uint8_t n, uint8_t out[8]) {
  NvKeys k; uint8_t f[16]; if (nv_load(s_a->io, NV_KEYS, 1, &k, sizeof k) != NV_OK) memset(&k, 0, sizeof k);
  aes_cmac(key == LK_CMD_PERMIT ? k.permit : k.factory, m, n, f); memcpy(out, f, 8); memset(&k, 0, sizeof k); }
static uint8_t keys_ok(const AppNv* a) {   // 열쇠가 없거나 둘이 같거나 모두 같은 값이면 명령을 받지 않음
  NvKeys k; if (nv_load(a->io, NV_KEYS, 1, &k, sizeof k) != NV_OK || !memcmp(k.permit, k.factory, 16)) return 0;
  uint8_t p = 0, f = 0; for (int i = 1; i < 16; i++) { p |= k.permit[i] ^ k.permit[0]; f |= k.factory[i] ^ k.factory[0]; } return p && f; }
static int hexv(char c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1; }
static uint8_t hex8(const char* s, uint8_t o[8]) { for (int i = 0; i < 8; i++) { int a = hexv(s[2 * i]), b = a < 0 ? -1 : hexv(s[2 * i + 1]); if (b < 0) return 0; o[i] = (uint8_t)(a * 16 + b); } return s[16] == 0; }
uint8_t anv_serial(AppNv* a, uint32_t t, uint8_t det, int ch, uint32_t rnd, char out[64]) {
  static const char* SN[] = {"OK", "BLANK", "BAD"}; out[0] = 0; s_a = a;
  if (!det) { a->det = 0; a->n = 0; a->over = 0; a->lk.nonce_on = 0; return 0; }
  if (!a->det) { a->det = 1; a->t_det = t; }
  if (t - a->t_det < ANV_DET_MS || ch < 0) return 0;
  if (ch != '\r' && ch != '\n') { if (a->n < sizeof a->line - 1u) a->line[a->n++] = (char)ch; else a->over = 1; return 0; }
  a->line[a->n] = 0; const uint8_t bad = a->over || !a->n, len = a->n; a->n = 0; a->over = 0; if (bad) return len ? (uint8_t)sprintf(out, "ERR 9\r\n") : 0;
  const char* l = a->line; uint8_t m[8]; int r = 9;   // 9 = 모르는 명령
  if (!strcmp(l, "LOCK?")) { const uint8_t* b = (const uint8_t*)&a->lk.have; int k = sprintf(out, "LOCK A=%s B=%s F=%u P=%u X=", SN[a->lk.slot[0]], SN[a->lk.slot[1]], a->lk.flag, lk_factory_mark(&a->lk)); for (unsigned i = 0; i < sizeof(NvLock); i++) k += sprintf(out + k, "%X", b[i] > 15 ? 15 : b[i]); return (uint8_t)(k + sprintf(out + k, " E%u\r\n", lk_code(&a->lk))); }
  if (!strcmp(l, "NONCE")) { lk_challenge(&a->lk, t, rnd); return (uint8_t)sprintf(out, "N %08lX\r\n", (unsigned long)rnd); }
  if (!strncmp(l, "PERMIT ", 7) && hex8(l + 7, m)) r = keys_ok(a) ? lk_permit(&a->lk, t, a->unit, m, mac) : LK_NO_AUTH;
  else if (!strncmp(l, "FREE ", 5) && hex8(l + 5, m)) r = keys_ok(a) ? lk_factory_write(&a->lk, a->io, t, a->unit, m, mac) : LK_NO_AUTH;
  hp_heat_block(!lk_heat_ok(&a->lk));
  return (uint8_t)(r == LK_OK ? sprintf(out, "OK\r\n") : sprintf(out, "ERR %d\r\n", r)); }
