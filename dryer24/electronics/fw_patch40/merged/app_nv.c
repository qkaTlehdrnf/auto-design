#include <stddef.h>
#include "app_nv.h"
#include "hp_ctrl.h"
#include "pump_test.h"
#include "tank_sense.h"
#include "cmac.h"
#include "hp_region.h"
#include <string.h>
#include <stdio.h>
#define LOG_VER 2u
#define STR_(x) #x
#define STR(x) STR_(x)
const char fw_tag[] = "HD10-FW V" STR(FW_VER) " L2";   // 묶음 파일 안의 판 표시: 넣는 도구가 여기서 읽음. L 은 이 펌웨어가 쓰는 기록 판 (LOG_VER 와 같이 바꿀 것)
static const AppNv* s_a;   // 열쇠를 읽는 mac() 용. 한 기판에 하나
// 앞 판 기록 읽기. 판 2: 저장된 두 길이대로. 판 1 (37판까지): 길이 = HpLog + SafeLog 이고 SafeLog 는 그동안 안 바뀌었으므로 뒤에서부터 셈. 모자라는 칸은 0, 남는 칸은 버림. 다음 저장 때 판 2 로 바뀜
#define SAFE_V1 52u   // 37판까지의 SafeLog 길이. 바꾸지 말 것
static uint8_t load_log(const NvIo* io) {
  static uint8_t b[512]; uint8_t v = 0; const uint16_t n = nv_len(io, NV_LOG, &v); uint16_t h, s, o;
  if (!n || n > sizeof b || nv_load(io, NV_LOG, v, b, sizeof b) != NV_OK) return 0;
  if (v == 2u && n >= 4u) { memcpy(&h, b, 2); memcpy(&s, b + 2, 2); o = offsetof(NvLogRec, hp); } else if (v == 1u && n > SAFE_V1) { s = SAFE_V1; h = (uint16_t)(n - s); o = 0; } else return 0;
  if ((uint32_t)o + h + s > n) return 0;
  memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log);
  memcpy(&hp_log, b + o, h < sizeof hp_log ? h : sizeof hp_log); memcpy(&safe_log, b + o + h, s < sizeof safe_log ? s : sizeof safe_log); return 1; }
static void save_log(AppNv* a, uint32_t t) { NvLogRec r; memset(&r, 0, sizeof r); r.n_hp = sizeof(HpLog); r.n_safe = sizeof(SafeLog); r.hp = hp_log; r.safe = safe_log; a->t_log = t; nv_save(a->io, NV_LOG, LOG_VER, &r, sizeof r); }
// ---- 되풀이 고장 횟수 (E37 연속 3, E39·E49 연속 2): 운전 기록은 모터가 선 뒤에야 쓰이므로, 식히는 동안 플러그를 뽑아도 남게 바뀌는 주기에 1 바이트를 덧붙임
// 한 기록 = 2 바이트: 값 (E37 0~3, E39 0~3, E49 0~3 각 2 비트, 의심 1 비트, 물통 까닭 c02 1 비트), 값 ^ 0x55. 둘 다 0xFF 는 나오지 않음. 맨 끝 기록이 지금 값. 쓰다 끊겨 짝이 안 맞으면 앞 값의 세 횟수에 1 씩 더해 큰 쪽으로 읽음
static uint8_t r3(uint8_t x) { return x > 3u ? 3u : x; }
static uint8_t run_now(void) { return (uint8_t)(r3(hp_log.comp_end_run) | r3(hp_log.comp_trip_run) << 2 | r3(hp_log.shell_hot_run) << 4 | (hp_log.comp_sus ? 64u : 0u) | (hp_log.tank_why == TW_BLOCK ? 128u : 0u)); }
static uint8_t run_up(uint8_t v) { return (uint8_t)(r3((v & 3u) + 1u) | r3((v >> 2 & 3u) + 1u) << 2 | r3((v >> 4 & 3u) + 1u) << 4 | (v & 128u)); }
static uint8_t run_chk(uint8_t v) { return (uint8_t)(v ^ (hp_log.fan_held && v != 0x55u ? 0xAAu : 0x55u)); }   // 둘째 바이트: 보통 v^0x55, 보조 팬을 기다린 운전 중이면 v^0xAA (40판). v 0x55 면 0xFF (안 쓴 칸) 가 되므로 표시 안 함
static uint16_t run_len(const NvIo* io, uint8_t k, uint8_t* v, uint8_t* bad, uint8_t* held) {   // 쓴 바이트 수 (짝수), 맨 끝 값
  uint8_t b[32]; uint16_t len = 0; *v = 0; *bad = 0; *held = 0;
  for (uint16_t i = 0; i < NV_BLOCK; i += sizeof b) { io->read((uint16_t)(NV_RUN_OFF + k * NV_BLOCK + i), b, sizeof b);
    for (unsigned j = 0; j < sizeof b; j += 2) if (b[j] != 0xFF || b[j + 1] != 0xFF) { len = (uint16_t)(i + j + 2u); *held = b[j + 1] != 0xFFu && (b[j] ^ 0xAAu) == b[j + 1]; *bad = (b[j] ^ 0x55u) != b[j + 1] && !*held; *v = *bad ? run_up(*v) : b[j]; } }
  return len; }
static void run_boot(AppNv* a) {
  uint8_t v[2], bad[2], held[2]; const uint16_t n0 = run_len(a->io, 0, &v[0], &bad[0], &held[0]), n1 = run_len(a->io, 1, &v[1], &bad[1], &held[1]);
  // 넘어갈 때는 비운 쪽 첫 칸에 쓰고, 꽉 찬 쪽은 나중에 지움 -> 둘 다 차 있으면 덜 찬 쪽이 새것
  a->run_b = !n0 ? n1 != 0 : n1 && n1 < n0; a->run_i = a->run_b ? n1 : n0; a->run_v = v[a->run_b];
  if (a->run_i) { const uint8_t q = a->run_v; hp_log.fan_held = a->run_h = held[a->run_b]; hp_log.comp_sus = q >> 6 & 1u; hp_log.tank_why = q & 128u ? TW_BLOCK : TW_FULL; if (r3(hp_log.comp_end_run) != (q & 3u)) hp_log.comp_end_run = q & 3u; if (r3(hp_log.comp_trip_run) != (q >> 2 & 3u)) hp_log.comp_trip_run = q >> 2 & 3u; if (r3(hp_log.shell_hot_run) != (q >> 4 & 3u)) hp_log.shell_hot_run = q >> 4 & 3u; if (bad[a->run_b]) a->run_v = 0xFF; }
  hp_comp_rep_check(); }
static void run_step(AppNv* a, uint8_t still) {
  const uint8_t v = run_now(), c = run_chk(v), h = c != (uint8_t)(v ^ 0x55u);
  if (v != a->run_v || h != a->run_h) {
    if (a->run_i >= NV_BLOCK) { a->run_b ^= 1u; a->run_i = 0; }   // 반대쪽은 이미 비어 있음 (아래)
    const uint8_t e[2] = {v, c}; uint8_t g[2]; const uint16_t at = (uint16_t)(NV_RUN_OFF + a->run_b * NV_BLOCK + a->run_i); a->run_i += 2; a->io->write(at, e, 2); a->io->read(at, g, 2); if (g[0] == e[0] && g[1] == e[1]) { a->run_v = v; a->run_h = h; } }   // 안 써졌으면 다음 주기에 다음 칸
  else if (still && a->run_i >= NV_BLOCK / 2u) { uint8_t x, y, z; if (run_len(a->io, a->run_b ^ 1u, &x, &y, &z)) a->io->erase((uint16_t)(NV_RUN_OFF + (a->run_b ^ 1u) * NV_BLOCK)); } }
static uint8_t sn_ok(const char* s) { uint8_t n = 0; for (; n < SN_LEN && s[n]; n++) if (!((s[n] >= '0' && s[n] <= '9') || (s[n] >= 'A' && s[n] <= 'Z') || s[n] == '-')) return 0; return n > 0u && n < SN_LEN; }
uint8_t anv_sn(const NvIo* io, char out[SN_LEN]) { NvBoard b; out[0] = 0; if (nv_load(io, NV_BOARD, 1, &b, sizeof b) != NV_OK || !sn_ok(b.sn)) return 0; memcpy(out, b.sn, SN_LEN); return 1; }
uint8_t anv_need(const NvIo* io) { NvBoard b; return nv_load(io, NV_BOARD, 1, &b, sizeof b) == NV_OK && b.need == 1u && b.need_inv == 0xFEu; }
uint8_t anv_need_set(const NvIo* io, uint8_t on) { NvBoard b; if (anv_need(io) == (on ? 1u : 0u)) return 1; nv_load(io, NV_BOARD, 1, &b, sizeof b); b.need = on ? 1 : 0; b.need_inv = b.need ^ 0xFFu; return nv_save(io, NV_BOARD, 1, &b, sizeof b); }
uint8_t anv_region(const NvIo* io) { NvBoard b; return nv_load(io, NV_BOARD, 1, &b, sizeof b) == NV_OK && b.region < RG_N && (b.region ^ 0xFFu) == b.inv ? b.region : 0xFFu; }
void anv_boot(AppNv* a, const NvIo* io, uint32_t unit) {
  memset(a, 0, sizeof *a); a->io = io; a->unit = unit;
  load_log(io);
  tk_boot(io); run_boot(a); lk_boot(&a->lk, io, &hp_log, &safe_log);
a->ntc_prev = hp_log.ntc_ok; a->ipm_prev = hp_log.ipm_lock; a->prot_prev = hp_log.prot_lock; hp_heat_block(!lk_heat_ok(&a->lk)); }
void anv_step(AppNv* a, uint32_t t, uint8_t st, float t_out, float t_fire) {
  const uint8_t w = lk_step(&a->lk, a->io, t, &hp_log, &safe_log); lk_prearm(&a->lk, a->io, t, t_out, t_fire); hp_heat_block(!lk_heat_ok(&a->lk));
  // 지우는 동안 (표의 최대가 0.26 s 급) 제어가 멈추므로, 운전 기록은 모터가 선 상태에서만 씀 (서비스·QA 12-27: E46 헛알림)
  if (w || a->ntc_prev != hp_log.ntc_ok || a->ipm_prev != hp_log.ipm_lock || a->prot_prev != hp_log.prot_lock || (a->state_prev != st && (st == ST_DONE || st == ST_FAULT || st == ST_IDLE))) a->log_due = 1;
  const uint8_t still = st == ST_IDLE || st == ST_DONE || st == ST_FAULT;
  run_step(a, still && a->state_prev == st);
  if (a->log_due && still && a->lk.st == NV_OK && a->state_prev == st && !w) { a->log_due = 0; save_log(a, t); }
  a->state_prev = st; a->ntc_prev = hp_log.ntc_ok; a->ipm_prev = hp_log.ipm_lock; a->prot_prev = hp_log.prot_lock; }
static void mac(uint8_t key, const uint8_t* m, uint8_t n, uint8_t out[8]) {
  NvKeys k; uint8_t f[16]; if (nv_load(s_a->io, NV_KEYS, 1, &k, sizeof k) != NV_OK) memset(&k, 0, sizeof k);
  aes_cmac(key == LK_CMD_PERMIT ? k.permit : k.factory, m, n, f); memcpy(out, f, 8); memset(&k, 0, sizeof k); }
static uint8_t keys_ok(const AppNv* a) {   // 열쇠가 없거나 둘이 같거나 모두 같은 값이면 명령을 받지 않음
  NvKeys k; if (nv_load(a->io, NV_KEYS, 1, &k, sizeof k) != NV_OK || !memcmp(k.permit, k.factory, 16)) return 0;
  uint8_t p = 0, f = 0; for (int i = 1; i < 16; i++) { p |= k.permit[i] ^ k.permit[0]; f |= k.factory[i] ^ k.factory[0]; } return p && f; }
static int hexv(char c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1; }
static uint8_t hex8(const char* s, uint8_t o[8]) { for (int i = 0; i < 8; i++) { int a = hexv(s[2 * i]), b = a < 0 ? -1 : hexv(s[2 * i + 1]); if (b < 0) return 0; o[i] = (uint8_t)(a * 16 + b); } return s[16] == 0; }
uint8_t anv_cause(const AppNv* a, uint8_t code) { return code == 50 ? safe_log.fire_why : code == ERRD_LOCK_BLANK ? lk_why(&a->lk) : code == 25 ? safe_log.wind_why : code == 31 ? hp_log.refc : code == 2 ? (hp_log.tank_why == TW_BLOCK ? TW_BLOCK : TW_FULL) : 0; }
uint8_t anv_serial(AppNv* a, uint32_t t, uint8_t det, int ch, uint32_t rnd, char out[64]) {
  static const char* SN[] = {"OK", "BLANK", "BAD"}; out[0] = 0; s_a = a;
  if (!det) { a->det = 0; a->n = 0; a->over = 0; a->lk.nonce_on = 0; return 0; }
  if (!a->det) { a->det = 1; a->t_det = t; }
  if (t - a->t_det < ANV_DET_MS || ch < 0) return 0;
  if (ch != '\r' && ch != '\n') { if (a->n < sizeof a->line - 1u) a->line[a->n++] = (char)ch; else a->over = 1; return 0; }
  a->line[a->n] = 0; const uint8_t bad = a->over || !a->n, len = a->n; a->n = 0; a->over = 0; if (bad) return len ? (uint8_t)sprintf(out, "ERR 9\r\n") : 0;
  const char* l = a->line; uint8_t m[8]; int r = 9;   // 9 = 모르는 명령
  if (!strcmp(l, "LOCK?")) { const uint8_t* b = (const uint8_t*)&a->lk.have; int k = sprintf(out, "LOCK A=%s B=%s F=%u P=%u X=", SN[a->lk.slot[0]], SN[a->lk.slot[1]], a->lk.flag, lk_factory_mark(&a->lk)); for (unsigned i = 0; i < sizeof(NvLock); i++) k += sprintf(out + k, "%X", b[i] > 15 ? 15 : b[i]); const uint8_t e = hp_log.fire_lock ? 50 : lk_code(&a->lk); return (uint8_t)(k + sprintf(out + k, " E%u C%u H%u\r\n", e, anv_cause(a, e), a->lk.hot || a->lk.armed)); }
  if (!strcmp(l, "NONCE")) { lk_challenge(&a->lk, t, rnd); return (uint8_t)sprintf(out, "N %08lX\r\n", (unsigned long)rnd); }
  if (!strncmp(l, "PUMP", 4)) {   // 공장 펌프 시험 (생산기술 12-27), pump_test.h
    static const char* RN[] = {"NONE", "RUN", "OK", "SLOW", "NOWATER", "STOP"}; uint32_t ms;
    if (!strcmp(l, "PUMP?")) { const uint8_t q = put_result(&ms); return (uint8_t)sprintf(out, "PUMP %s %lu\r\n", RN[q], (unsigned long)ms); }
    if (l[4] == ' ' && l[5] && !l[6]) return (uint8_t)(put_cmd(l[5], lk_factory_mark(&a->lk)) ? sprintf(out, "OK\r\n") : sprintf(out, "ERR 1\r\n"));
    return (uint8_t)sprintf(out, "ERR 9\r\n"); }
  if (!strcmp(l, "VER?")) { uint8_t v = 0; nv_len(a->io, NV_LOG, &v); return (uint8_t)sprintf(out, "VER %u L%u\r\n", (unsigned)FW_VER, (unsigned)(v > LOG_VER ? v : LOG_VER)); }   // 서비스 12-31. 도구는 파일의 L 이 이 L 보다 낮으면 넣지 않음
  if (!strcmp(l, "TEMP?")) { int k = sprintf(out, "T"); for (int i = 0; i < 8; i++) { const float v = a->tc[i]; if (!(v > -99.0f && v < 199.0f)) k += sprintf(out + k, " %c--", "AIOCDFES"[i]); else { const int q = (int)(v * 10.0f + (v < 0 ? -0.5f : 0.5f)), p = q < 0 ? -q : q; k += sprintf(out + k, " %c%s%d.%d", "AIOCDFES"[i], q < 0 ? "-" : "", p / 10, p % 10); } } return (uint8_t)(k + sprintf(out + k, "\r\n")); }
  if (!strncmp(l, "REGION", 6)) {   // 출고 지역 (0 한국, 1 유럽, 2 영국, 3 북미, 4 호주)
    if (!strcmp(l, "REGION?")) { const uint8_t g = anv_region(a->io); return (uint8_t)(g < RG_N ? sprintf(out, "REGION %u G%u\r\n", g, hp_charge_g(g)) : sprintf(out, "ERR 8\r\n")); }
    if (l[6] == ' ' && l[7] >= '0' && l[7] < '0' + RG_N && !l[8]) { NvBoard b; nv_load(a->io, NV_BOARD, 1, &b, sizeof b); b.region = (uint8_t)(l[7] - '0'); b.inv = b.region ^ 0xFFu;   // 일련번호는 그대로
      const int q = !lk_factory_mark(&a->lk) ? 1 : !nv_save(a->io, NV_BOARD, 1, &b, sizeof b) ? 6 : 0; return (uint8_t)(q ? sprintf(out, "ERR %d\r\n", q) : sprintf(out, "OK\r\n")); }   // 다시 켠 뒤부터 쓰임
    return (uint8_t)sprintf(out, "ERR 9\r\n"); }
  if (!strncmp(l, "SERIAL", 6)) {   // 제품 일련번호 (서비스 12-28). SERIAL? 은 허가 없이 읽음, 뒤의 U 는 기판 번호. 쓰기는 비어 있을 때 한 번, 바꾸는 것은 공장 허가 중에만
    char sn[SN_LEN]; const uint8_t have = anv_sn(a->io, sn);
    if (!strcmp(l, "SERIAL?")) return (uint8_t)(have ? sprintf(out, "SERIAL %s U%08lX\r\n", sn, (unsigned long)a->unit) : sprintf(out, "ERR 8 U%08lX\r\n", (unsigned long)a->unit));
    if (l[6] == ' ' && strlen(l + 7) < SN_LEN && sn_ok(l + 7)) {
      if (have && !strcmp(sn, l + 7)) return (uint8_t)sprintf(out, "OK\r\n");
      if (have && !lk_factory_mark(&a->lk)) return (uint8_t)sprintf(out, "ERR 1\r\n");
      NvBoard b; nv_load(a->io, NV_BOARD, 1, &b, sizeof b); memset(b.sn, 0, sizeof b.sn); strcpy(b.sn, l + 7); return (uint8_t)(nv_save(a->io, NV_BOARD, 1, &b, sizeof b) ? sprintf(out, "OK\r\n") : sprintf(out, "ERR 6\r\n")); }
    return (uint8_t)sprintf(out, "ERR 9\r\n"); }
  if (!strncmp(l, "TANK", 4)) {   // 물통 홀 맞춤: 물통을 뺀 채 TANK Z, 기준 통을 넣고 TANK S, TANK? 로 다시 읽기 (mT x 100). 공장 허가 안에서만
    if (!strcmp(l, "TANK?")) { const TankView v = tk_view(); return (uint8_t)sprintf(out, "TANK %u %d %d C%u\r\n", v.st, (int)(v.b1 * 100), (int)(v.b2 * 100), v.cal); }
    if (l[4] == ' ' && l[5] && !l[6]) { const int q = lk_factory_mark(&a->lk) ? tk_cal(l[5]) : 1; return (uint8_t)(q ? sprintf(out, "ERR %d\r\n", q) : sprintf(out, "OK\r\n")); }
    return (uint8_t)sprintf(out, "ERR 9\r\n"); }
  if (!strncmp(l, "PERMIT ", 7) && hex8(l + 7, m)) r = keys_ok(a) ? lk_permit(&a->lk, t, a->unit, m, mac) : LK_NO_AUTH;
  else if (!strncmp(l, "FREE ", 5) && hex8(l + 5, m)) r = keys_ok(a) ? lk_factory_write(&a->lk, a->io, t, a->unit, m, mac) : LK_NO_AUTH;
  hp_heat_block(!lk_heat_ok(&a->lk));
  return (uint8_t)(r == LK_OK ? sprintf(out, "OK\r\n") : sprintf(out, "ERR %d\r\n", r)); }
