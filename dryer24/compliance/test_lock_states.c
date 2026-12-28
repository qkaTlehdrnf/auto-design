// 인증 자체 시험 (12-27, fw_patch23): 새 기판 / 공장 쓰기 도중 / 해제 뒤 / 모두 지워짐 / 85 도 표시와 다른 잠금이 겹친 정전
#include <stdio.h>
#include <string.h>
#include "nv_lock.h"
#include "hp_ctrl.h"
static uint8_t F[NV_SIZE], S0[NV_SIZE]; static long left = 1 << 30; static int dead;
static void rd(uint16_t a, void* p, uint16_t n) { memcpy(p, F + a, n); }
static uint8_t er(uint16_t a) { a &= (uint16_t)~255u; if (dead || left-- <= 0) { dead = 1; return 0; } memset(F + a, 0xFF, 256); return 1; }
static uint8_t wr(uint16_t a, const void* p, uint16_t n) { const uint8_t* b = p; for (uint16_t i = 0; i < n; i++) { if (dead || left-- <= 0) { dead = 1; return 0; } F[a + i] &= b[i]; } return 1; }
static const NvIo IO = { rd, er, wr }; static HpLog h; static SafeLog s; static NvLockM m; static int bad;
static void mac(uint8_t k, const uint8_t* p, uint8_t n, uint8_t o[8]) { for (int i = 0; i < 8; i++) o[i] = (uint8_t)(k * 31 + p[i % n] + i); }
static void power(long k) { left = k; dead = 0; }
static void boot(void) { power(1 << 30); memset(&h, 0, sizeof h); memset(&s, 0, sizeof s); lk_boot(&m, &IO, &h, &s); }
static uint8_t cmd(uint8_t c, uint32_t t) { uint8_t b[9], a[8]; lk_challenge(&m, t, 77); for (int i = 0; i < 4; i++) { b[i] = (uint8_t)(77u >> (8 * i)); b[5 + i] = (uint8_t)(5u >> (8 * i)); } b[4] = c; mac(c, b, 9, a);
  return c == LK_CMD_PERMIT ? lk_permit(&m, t, 5, a, mac) : lk_factory_write(&m, &IO, t, 5, a, mac); }
static void steps(uint32_t t, int n) { for (int i = 0; i < n; i++) lk_step(&m, &IO, t + 1500u * i, &h, &s); }
static void ck(const char* n, int ok) { if (!ok) bad++; printf("%s %s\n", ok ? "합격" : "불합격", n); }
int main(void) {
  memset(F, 0xFF, sizeof F); boot(); ck("새 기판: 가열 금지, E53, E50 아님", !lk_heat_ok(&m) && lk_code(&m) == ERRD_LOCK_BLANK && !h.fire_lock);
  memcpy(S0, F, sizeof F); power(1 << 30); uint8_t q = cmd(LK_CMD_FACTORY, 1000); long tot = (1 << 30) - left; ck("공장 쓰기 성공 뒤 가열 허용", q == LK_OK && lk_heat_ok(&m));
  static uint8_t good[NV_SIZE]; memcpy(good, F, sizeof F); boot(); ck("다시 켜도 허용, E50 아님", lk_heat_ok(&m) && !h.fire_lock);
  int e53 = 0, e50 = 0, ok = 0, wrong = 0; for (long k = 0; k <= tot; k++) { memcpy(F, S0, sizeof F); boot(); power(k); cmd(LK_CMD_FACTORY, 1000); boot(); if (lk_heat_ok(&m) && !h.fire_lock) ok++; else if (h.fire_lock) e50++, wrong += s.fire_why != FW_RECORD; else e53++, wrong += k > 0; }
  printf("공장 쓰기 %ld 자리: 허용 %d, E50 c07 %d, E53 %d\n", tot + 1, ok, e50, e53); ck("쓰기 시작 뒤 끊기면 c07 이거나 다 쓴 것", !wrong);
  { memcpy(F, good, sizeof F); for (int a = 0; a < NV_N; a++) if (a == NV_LOCK) memset(F + NV_PLACE[a].off, 0xFF, 2u * NV_PLACE[a].slot); boot(); ck("잠금 기록만 지워짐: E50 c07", h.fire_lock && s.fire_why == FW_RECORD && !lk_heat_ok(&m));
    steps(3000, 4); h.fire_lock = 0; steps(12000, 6); ck("c07 에서 E50 만 풀면 가열은 계속 금지", !lk_heat_ok(&m)); boot(); ck("다시 켜도 금지", !lk_heat_ok(&m)); }
  { memset(F, 0xFF, sizeof F); boot(); ck("플래시 전체가 지워짐: 새 기판과 구분 못 함 (E53, 금지)", !lk_heat_ok(&m) && !h.fire_lock); }
  // 85 도 표시가 켜진 채 압축기 가열 잠금을 쓰다 정전 -> E50 을 풀면 압축기 잠금 없이 가열이 되는가
  const char* nm[] = {"압축기 가열 잠금", "누설 잠금", "안전 회로 잠금"};
  for (int L = 0; L < 3; L++) { int open = 0, c04 = 0; long first = -1, n = 0, end = 2000; for (long k = 0; k <= end; k++) { memcpy(F, good, sizeof F); boot(); lk_prearm(&m, &IO, 100, 86, 86); if (L == 0) h.comp_lock = 1; else if (L == 1) h.leak = 1; else s.lock = 1;
      power(k); steps(1000, 3); int cut = dead; if (!cut) end = k; boot(); if (h.comp_lock || h.leak || s.lock) continue; n++; c04 += h.fire_lock && s.fire_why == FW_MARK; steps(5000, 4); /* 켠 뒤 E50 이 기록됨 */ boot(); steps(5000, 4); h.fire_lock = 0; /* 기사가 E50 순서로 해제 */ steps(20000, 6); boot(); if (lk_heat_ok(&m)) { open++; if (first < 0) first = k; } }
    printf("%s: 잠금이 사라진 정전 자리 %ld (c04 %d), E50 해제 뒤 가열 허용 %d (첫 자리 %ld)\n", nm[L], n, c04, open, first); ck("표시를 쓴 뒤 (자리 1 부터) 에는 허용 0", open <= 1); }
  printf("불합격 %d\n", bad); return bad != 0; }
