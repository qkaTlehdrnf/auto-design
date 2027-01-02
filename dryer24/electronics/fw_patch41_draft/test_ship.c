// 공장 끝 순서 (초안 32): FREE 뒤 출하 지우기, SHIP?, SHIP W. 전원이 모든 바이트에서 끊기는 경우
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "app_nv.h"
#include "tank_sense.h"
#include "low_press.h"
#include "cmac.h"
#include "preheat_lock.h"
static uint8_t F[NV_SIZE]; static long left = -1; static int half, n, bad;
static int tick(void) { if (left < 0) return 1; if (!left) return 0; left--; return 1; }
static void rd(uint16_t a, void* p, uint16_t k) { memcpy(p, F + a, k); }
static uint8_t er(uint16_t a) { if (!tick()) { if (half && left == 0) { left = 0; memset(F + a, 0xFF, half == 1 ? 128 : 16); half = -half; } return 0; } memset(F + (a & ~255u), 0xFF, 256); return 1; }
static uint8_t wr(uint16_t a, const void* p, uint16_t k) { for (int i = 0; i < k; i++) { if (!tick()) return 0; F[a + i] &= ((const uint8_t*)p)[i]; } return 1; }
static const NvIo IO = {rd, er, wr}; static AppNv nv; static uint32_t t = 1000, rnd = 77; static char ans[64];
static void ck(const char* s, int ok) { n++; bad += !ok; printf("%s %s\n", ok ? "합격" : "불합격", s); }
static const uint8_t KP[16] = {1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16}, KF[16] = {9,8,7,6,5,4,3,2,1,0,1,2,3,4,5,6};
static const char* say(const char* l) { rnd = rnd * 1664525u + 1013904223u; anv_serial(&nv, t, 1, -1, 0, ans); t += 1100; ans[0] = 0; for (; *l; l++) anv_serial(&nv, t, 1, *l, rnd, ans); anv_serial(&nv, t, 1, '\n', rnd, ans); return ans; }
static const char* cmd(const char* nm, uint8_t c, const uint8_t* key) { char l[48]; unsigned long r; uint8_t b[9], m[16]; if (sscanf(say("NONCE"), "N %lX", &r) != 1) return "?"; for (int i = 0; i < 4; i++) { b[i] = (uint8_t)(r >> (8 * i)); b[5 + i] = (uint8_t)(5u >> (8 * i)); } b[4] = c; aes_cmac(key, b, 9, m); int k = sprintf(l, "%s ", nm); for (int i = 0; i < 8; i++) k += sprintf(l + k, "%02X", m[i]); return say(l); }
static void boot(void) { left = -1; half = half < 0 ? -half : half; memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); anv_boot(&nv, &IO, 5); nv.still = 1; nv.pair_p = 77; nv.pair_seen = 1; t += 5000; }
static void run(uint32_t ms, uint8_t st) { for (uint32_t k = 0; k < ms; k += 50) { t += 50; anv_step(&nv, t, st, 30, 30); tk_nv(st == ST_IDLE || st == ST_DONE); } }
static void used(void) { hp_log.last_min = 12; hp_log.last_end = 1; hp_log.last_starts = 2; hp_log.amb_max = 24; hp_log.h68_n = hp_log.tk_cnt_n = 1; }
#define FREE cmd("FREE", LK_CMD_FACTORY, KF)
#define WIPE cmd("SHIP W", LK_CMD_WIPE, KF)
#define PERMIT cmd("PERMIT", LK_CMD_PERMIT, KP)
static void fac(void) {   // 공장 시험을 마친 기판: 운전 기억, 펌프 횟수 20, 고름, 호스
  memset(F, 0xFF, sizeof F); left = -1; NvKeys k; memcpy(k.permit, KP, 16); memcpy(k.factory, KF, 16); nv_save(&IO, NV_KEYS, 1, &k, sizeof k); { PLock q = {0, 77}; uint8_t g[PLOCK_LEN]; plock_pack(g, &q); nv_save(&IO, NV_PLOCK, 1, g, sizeof g); }
  const uint8_t v[2] = {2 | 64 | 128, (2 | 64 | 128) ^ 0x55}; wr(0x1C00, v, 2); boot(); hp_log.ntc_ok = 1; used(); }
static int okay(void) { return !strcmp(say("SHIP?"), "SHIP L1 W1 P0 H0 N0 R0 OK\r\n"); }
static int no(void) { const char* s = say("SHIP?"); return !strncmp(s, "SHIP ", 5) && strstr(s, " NO\r\n") != 0; }
static int log_ok(void) { static NvLogRec r; for (uint8_t k = 0; k < 2; k++) if (nv_slot(&IO, NV_LOG, 2, k, &r, sizeof r) != NV_OK || r.hp.last_min || r.hp.h68_n || r.hp.tk_cnt_n) return 0; return 1; }
int main(void) {
  fac(); ck("출하 전 SHIP? 는 NO", no() && strstr(ans, "L0")); ck("출하 전 SHIP W 거절", !strcmp(WIPE, "ERR 3\r\n")); ck("허가", !strcmp(PERMIT, "OK\r\n")); ck("허가 중에도 지우기 거절, 허가는 그대로", !strcmp(WIPE, "ERR 3\r\n") && lk_factory_mark(&nv.lk) && tk_view().pick); ck("허가 중 고객 지우기도 안 됨", !anv_wipe(&nv));
  ck("FREE 가 지우기까지", !strcmp(FREE, "OK\r\n") && okay() && nv.ship_new); boot(); ck("  껐다 켜도 OK", okay()); ck("  앞 운전 기억 없음", !hp_log.last_min && !hp_log.h68_n && hp_log.amb_max != hp_log.amb_max); ck("  새 허가 거절", !strcmp(PERMIT, "ERR 2\r\n")); ck("  FREE 를 또 부르면 거절", !strcmp(FREE, "ERR 2\r\n"));
  // 저장 자리가 서로 안 겹침 (초안 32: 시작 표시와 저압 스위치 기록이 같은 블록이었음)
  { static uint8_t use[NV_SIZE]; int e = 0; memset(use, 0, sizeof use); const struct { uint16_t at, len; } Z[] = {{NV_FLAG_OFF, 256}, {NV_RUN_OFF, 512}, {LP_LOG_OFF, 256}, {0x1C00, 512}, {NV_START_OFF, 16}}; for (int i = 0; i < NV_N; i++) for (int k = 0; k < 2; k++) for (int j = 0; j < NV_HEAD + NV_PLACE[i].max; j++) e += use[NV_PLACE[i].off + k * NV_PLACE[i].slot + j]++ != 0; for (int i = 0; i < 5; i++) for (int j = 0; j < Z[i].len; j++) e += use[Z[i].at + j]++ != 0; ck("저장 자리 15곳이 서로 안 겹침", !e); }
  { static uint8_t G[NV_SIZE]; memcpy(G, F, sizeof F); LowPress lp; lp_boot(&lp, &IO); const LpRec r0 = lp.r; for (int i = 0; i < 5; i++) { run(200, ST_RUN); run(200, ST_IDLE); } lp_boot(&lp, &IO); ck("  시작 다섯 번 뒤에도 저압 스위치 기록 그대로", !memcmp(&r0, &lp.r, sizeof r0) && !lp.li); memcpy(F, G, sizeof F); boot(); }
  run(3000, ST_IDLE); ck("  대기 3초 뒤에도 OK", okay()); run(1000, ST_RUN); ck("한 번 시작하면 R1, NO", no() && strstr(ans, " R1 ")); boot(); ck("  운전 중 전원이 꺼져도 R1 남음", no() && strstr(ans, " R1 ")); for (int i = 0; i < 20; i++) { run(200, ST_IDLE); run(200, ST_RUN); } ck("  16 에서 멈춤", strstr(say("SHIP?"), " R16 ") != 0); run(200, ST_IDLE);
  used(); tk_pick(1); tk_hose(1); run(200, ST_IDLE); ck("고름과 호스가 보임", no() && strstr(ans, " P1 H1 ")); { NvLock a, b; nv_slot(&IO, NV_LOCK, LK_VER, 0, &a, sizeof a); nv.still = 0; ck("모터가 돌면 SHIP W 거절", !strcmp(WIPE, "ERR 4\r\n")); nv.still = 1; ck("허가 열쇠로는 거절", !strcmp(cmd("SHIP W", LK_CMD_WIPE, KP), "ERR 1\r\n")); ck("FREE 의 답으로는 거절", !strcmp(cmd("SHIP W", LK_CMD_FACTORY, KF), "ERR 1\r\n")); ck("SHIP W 로 다시 OK", !strcmp(WIPE, "OK\r\n") && okay()); nv_slot(&IO, NV_LOCK, LK_VER, 0, &b, sizeof b); ck("  잠금 기록은 그대로", !memcmp(&a, &b, sizeof a)); boot(); ck("  껐다 켜도 OK", okay()); }
  hp_log.refc = 1; run(200, ST_FAULT); ck("잠긴 것 (E31) 이 있으면 SHIP? NO, SHIP W 거절, 그대로 잠김", no() && !strcmp(WIPE, "ERR 3\r\n") && hp_log.refc); boot(); ck("  껐다 켜도 잠김", hp_log.refc == 1);
  // 두 벌 가운데 한 벌만 깨짐
  { static const uint8_t ID[3] = {NV_LOCK, NV_SHIP, NV_LOG}; int e = 0; for (int i = 0; i < 3; i++) for (int k = 0; k < 2; k++) { fac(); PERMIT; FREE; boot(); F[NV_PLACE[ID[i]].off + k * NV_PLACE[ID[i]].slot + NV_HEAD] ^= 1; e += !no(); boot(); e += !no(); } ck("잠금·출하 표시·운전 기록의 한 벌만 깨져도 NO", !e); }
  fac(); nv.still = 1; PERMIT; nv.still = 0; ck("FREE 때 모터가 돌면 ERR 14, 출하 표시는 됨", !strcmp(FREE, "ERR 14\r\n") && lk_heat_ok(&nv.lk) && no()); nv.still = 1; ck("  SHIP W 로 마침", !strcmp(WIPE, "OK\r\n") && okay());
  // 모든 바이트에서 전원 끊기. 지우기 도중 끊기면 블록의 앞만 지워진 꼴 셋 (그대로, 16, 128 바이트)
  for (int h = 0; h < 3; h++) { long cuts = 0; int falseok = 0, spont = 0, redo = 0, torn = 0, stuck = 0, early = 0;
    for (long c = 0; ; c++) { fac(); PERMIT; half = h == 1 ? 1 : h == 2 ? 2 : 0; left = c; FREE; const int done = left > 0; boot();
      NvLock x[2]; const int b0 = nv_slot(&IO, NV_LOCK, LK_VER, 0, &x[0], sizeof x[0]) == NV_BLANK && nv_slot(&IO, NV_LOCK, LK_VER, 1, &x[1], sizeof x[1]) == NV_BLANK; const int fr = lk_heat_ok(&nv.lk); if (b0 && fr) spont++;
      const int ok = okay(); if (ok && (!log_ok() || tk_view().n || tk_view().pick)) falseok++; if (!done && ok) early++;
      if (done) break; cuts++;
      if (!ok) { if (fr) { if (!strcmp(WIPE, "OK\r\n") && okay()) { boot(); redo += okay(); } else stuck++; } else if (nv.lk.st == NV_BLANK) { PERMIT; if (!strcmp(FREE, "OK\r\n") && okay()) redo++; else stuck++; } else { torn++; if (!hp_log.fire_lock || lk_heat_ok(&nv.lk) || strcmp(WIPE, "ERR 3\r\n")) stuck++; } } }
    printf("  FREE 끊기 %d: %ld 자리, 지우기만 다시 %d, 잠금을 쓰다 끊겨 E50 %d, 다 쓴 뒤 %d\n", h, cuts, redo, torn, early); ck("FREE 모든 바이트: 덜 지워진 OK 0, 저절로 풀림 0, 막힌 것 0", !falseok && !spont && !stuck); }
  for (int h = 0; h < 3; h++) { long cuts = 0; int f = 0, stuck = 0, lk = 0; for (long c = 0; ; c++) { fac(); PERMIT; FREE; run(300, ST_RUN); run(200, ST_IDLE); used(); tk_pick(1); run(200, ST_IDLE); half = h; left = c; WIPE; const int done = left > 0; boot(); lk += !lk_heat_ok(&nv.lk); const int ok = okay(); if (ok && (!log_ok() || tk_view().pick)) f++; if (done) break; cuts++; if (!ok && !(!strcmp(WIPE, "OK\r\n") && okay())) stuck++; }
    printf("  SHIP W 끊기 %d: %ld 자리\n", h, cuts); ck("SHIP W 모든 바이트: 덜 지워진 OK 0, 다시 하면 됨, 잠금 그대로", !f && !stuck && !lk); }
  printf("출하 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
