// 인증 자체 시험 (12-27): 안 잠긴 기판에서 첫 잠금을 쓰는 도중 아무 바이트에서나 전원이 끊길 때 다시 켜면 가열이 막히는가
// 기록이 멀쩡하면 lk_heat_ok 는 1 이고 잠금 (h.leak) 이 되살아나 가열을 막음. 그래서 "풀림" = 기록 정상 이면서 잠금 없음
#include <stdio.h>
#include <string.h>
#include "nv_lock.h"
static uint8_t F[NV_SIZE]; static long left; static int dead, junk; static unsigned seed = 7;
static uint8_t rnd(void) { seed = seed * 1103515245u + 12345u; return (uint8_t)(seed >> 16); }
static void rd(uint16_t a, void* p, uint16_t n) { memcpy(p, F + a, n); }
static uint8_t er(uint16_t a) { a &= (uint16_t)~255u; if (dead) return 0; if (left-- <= 0) { dead = 1; if (junk) for (int i = 0; i < 256; i++) F[a + i] |= rnd(); return 0; } memset(F + a, 0xFF, 256); return 1; }
static uint8_t wr(uint16_t a, const void* p, uint16_t n) { const uint8_t* b = p; for (uint16_t i = 0; i < n; i++) { if (dead) return 0; if (left-- <= 0) { dead = 1; if (junk) F[a + i] &= (uint8_t)(b[i] | rnd()); return 0; } F[a + i] &= b[i]; } return 1; }
static const NvIo IO = { rd, er, wr };
int main(void) { static uint8_t base[NV_SIZE]; static HpLog h; static SafeLog s; static NvLockM m; int bad = 0; long total = 0;
  memset(F, 0xFF, sizeof F); left = 1000000; NvLock z = {0}; z.prov = 1; nv_save2(&IO, NV_LOCK, LK_VER, &z, sizeof z); memcpy(base, F, sizeof F);
  lk_boot(&m, &IO, &h, &s); printf("시작: 가열 허용 %d (1 이어야 함)\n", lk_heat_ok(&m)); if (!lk_heat_ok(&m)) bad++;
  { h.leak = 1; left = 1000000; dead = 0; lk_step(&m, &IO, 1000, &h, &s); total = 1000000 - left; printf("끊김 없는 쓰기 %ld 동작, 뒤 기록 정상 %d, 잠금 남음 %d\n", total, lk_heat_ok(&m), h.leak); if (!h.leak) bad++; }
  for (junk = 0; junk < 2; junk++) for (int rep = 0; rep < (junk ? 20 : 1); rep++) { int open = 0; long first = -1;
    for (long k = 0; k <= total; k++) { memcpy(F, base, sizeof F); memset(&h, 0, sizeof h); memset(&s, 0, sizeof s); left = 1000000; dead = 0; lk_boot(&m, &IO, &h, &s);
      h.leak = 1; left = k; lk_step(&m, &IO, 1000, &h, &s); dead = 0; left = 1000000; memset(&h, 0, sizeof h); memset(&s, 0, sizeof s); lk_boot(&m, &IO, &h, &s);
      if (lk_heat_ok(&m) && !h.leak) { open++; if (first < 0) first = k; if (k > 0) bad++; } }
    if (!rep) printf("%s: %ld 자리 가운데 풀림 %d (첫 자리 %ld; 0 = 첫 바이트를 쓰기도 전)\n", junk ? "반쯤 쓰인 바이트 포함 (20번)" : "바이트 단위", total + 1, open, first); }
  printf("불합격 %d\n", bad); return bad != 0; }
