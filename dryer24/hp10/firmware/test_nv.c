// 자리표가 겹치지 않는지, 어느 바이트에서 전원이 꺼져도 앞의 값이나 새 값이 남는지, 깨짐을 알아보는지
#include <stdio.h>
#include <string.h>
#include "nv_map.h"
#include "hp_ctrl.h"
#include "hp_safety.h"
#include "cal_store.h"
#include "preheat_lock.h"
static uint8_t F[NV_SIZE]; static long left = -1; static uint32_t wear[NV_SIZE / NV_BLOCK]; static int bad, n, twice;
static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static int tick(void) { if (left < 0) return 1; if (left == 0) return 0; left--; return 1; }
static void rd(uint16_t a, void* p, uint16_t m) { memcpy(p, F + a, m); }
static uint8_t er(uint16_t a) { if (a % NV_BLOCK || a >= NV_SIZE) { bad++; return 0; } wear[a / NV_BLOCK]++;
  for (unsigned i = 0; i < NV_BLOCK; i += 32) { if (!tick()) return 0; memset(F + a + i, 0xFF, 32); } return 1; }   // 지우다 꺼지면 일부만 지워짐
static uint8_t wr(uint16_t a, const void* p, uint16_t m) { for (uint16_t i = 0; i < m; i++) { if (!tick()) return 0; if (F[a + i] != 0xFF) twice++; F[a + i] &= ((const uint8_t*)p)[i]; } return 1; }
static const NvIo IO = {rd, er, wr};
int main(void) {
  int o = 0; for (int i = 0; i < NV_N; i++) { const NvPlace* a = &NV_PLACE[i]; o += a->off % NV_BLOCK || a->slot % NV_BLOCK || a->max + NV_HEAD > a->slot || a->off + 2u * a->slot > NV_SIZE;
    for (int j = 0; j < i; j++) { const NvPlace* b = &NV_PLACE[j]; o += a->off < b->off + 2u * b->slot && b->off < a->off + 2u * a->slot; } }
  ck("자리가 겹치지 않고 블록에 맞음", !o);
  ck("기록이 들어감", sizeof(HpLog) + sizeof(SafeLog) <= NV_PLACE[NV_LOG].max && CAL_LEN <= NV_PLACE[NV_CAL].max && PLOCK_LEN <= NV_PLACE[NV_PLOCK].max && sizeof(NvLock) <= NV_PLACE[NV_LOCK].max);
  memset(F, 0xFF, sizeof F); uint8_t a[1008], b[1008], g[1008], e = 0;
  for (int id = 0; id < NV_N; id++) e += nv_load(&IO, id, 1, g, 8) != NV_BLANK; ck("새 기판은 비었음", !e);
  /* 모든 자리, 쓰는 모든 바이트에서 전원 끊김 */
  long cuts = 0; int wrong = 0, resave = 0;
  for (int id = 0; id < NV_N; id++) { uint16_t m = NV_PLACE[id].max; long full = 0;
    for (long c = 0; ; c++) { memset(F, 0xFF, sizeof F); for (int i = 0; i < m; i++) { a[i] = (uint8_t)(i * 7 + id); b[i] = (uint8_t)(i * 13 + 5 + id); }
      left = -1; nv_save(&IO, id, 1, b, m); nv_save(&IO, id, 1, a, m); left = c; uint8_t ok = nv_save(&IO, id, 1, b, m); int done = left > 0; left = -1;
      uint8_t r = nv_load(&IO, id, 1, g, m); int old = !memcmp(g, a, m), nw = !memcmp(g, b, m); cuts++;
      if (r != NV_OK || !(old || nw) || (ok && !nw)) wrong++;
      if (!nv_save(&IO, id, 1, b, m) || nv_load(&IO, id, 1, g, m) != NV_OK || memcmp(g, b, m)) resave++;
      if (done) { full = c; break; } } (void)full; }
  printf("전원 끊김 %ld 자리, 값 틀림 %d, 다시 쓰기 실패 %d, 지우지 않고 덮어씀 %d\n", cuts, wrong, resave, twice);
  ck("어디서 꺼져도 앞이나 새 값", !wrong); ck("꺼진 뒤 다시 쓸 수 있음", !resave); ck("지우지 않은 칸에 쓰지 않음", !twice);
  /* 처음 쓰다가 꺼짐: 비었음이 아니라 깨짐이거나 비었음, 절대 OK 로 읽지 않음 */
  e = 0; for (long c = 0; c < 40; c++) { memset(F, 0xFF, sizeof F); left = c; uint8_t ok = nv_save(&IO, NV_LOCK, 1, a, 8); left = -1; uint8_t r = nv_load(&IO, NV_LOCK, 1, g, 8); e += !ok && r == NV_OK && memcmp(g, a, 8); } ck("처음 쓰다 꺼져도 틀린 값 없음", !e);
  /* 두 벌 다 깨짐 */
  memset(F, 0xFF, sizeof F); nv_save(&IO, NV_LOCK, 1, a, 8); nv_save(&IO, NV_LOCK, 1, b, 8); uint16_t p = NV_PLACE[NV_LOCK].off;
  F[p + 256 + NV_HEAD] ^= 4; ck("새것이 깨지면 앞의 값", nv_load(&IO, NV_LOCK, 1, g, 8) == NV_OK && !memcmp(g, a, 8));
  F[p + NV_HEAD + 3] ^= 1; ck("두 벌 다 깨지면 LOST", nv_load(&IO, NV_LOCK, 1, g, 8) == NV_LOST && g[0] == 0);
  /* 한 비트씩 뒤집기: 틀린 값을 OK 로 읽지 않음 (머리와 내용 전부) */
  e = 0; memset(F, 0xFF, sizeof F); nv_save(&IO, NV_CAL, 1, a, 32); p = NV_PLACE[NV_CAL].off; for (int i = 0; i < (int)(NV_HEAD + 32) * 8; i++) { F[p + i / 8] ^= 1u << (i % 8); if (nv_load(&IO, NV_CAL, 1, g, 32) == NV_OK && memcmp(g, a, 32)) e++; F[p + i / 8] ^= 1u << (i % 8); } ck("한 비트 틀림을 모두 알아봄", !e);
  /* 다른 자리의 내용이 옮겨 와도 안 받음, 판 다름, 길이 */
  memcpy(F + NV_PLACE[NV_PLOCK].off, F + NV_PLACE[NV_CAL].off, 256); ck("다른 자리 내용은 안 받음", nv_load(&IO, NV_PLOCK, 1, g, 32) == NV_LOST);
  ck("판이 다르면 LOST", nv_load(&IO, NV_CAL, 2, g, 32) == NV_LOST); ck("칸이 늘면 뒤는 0", nv_load(&IO, NV_CAL, 1, g, 40) == NV_OK && !memcmp(g, a, 32) && g[32] == 0 && g[39] == 0);
  ck("너무 긴 것은 거절", !nv_save(&IO, NV_CAL, 1, a, 65)); ck("없는 자리는 거절", !nv_save(&IO, NV_N, 1, a, 8) && nv_load(&IO, NV_N, 1, g, 8) == NV_LOST);
  /* 같은 값이면 안 씀, 두 벌이 고르게 닳음, 순번 넘침 */
  memset(F, 0xFF, sizeof F); memset(wear, 0, sizeof wear); for (int i = 0; i < 1000; i++) { a[0] = (uint8_t)i; a[1] = (uint8_t)(i >> 8); nv_save(&IO, NV_PRESS, 1, a, 8); nv_save(&IO, NV_PRESS, 1, a, 8); }
  ck("같은 값은 안 쓰고 반씩 닳음", wear[16] == 500 && wear[17] == 500);
  /* 실제 기록 구조체 왕복 */
  static struct { HpLog h; SafeLog s; } x, y; memset(&x, 0, sizeof x); x.h.comp_lock = 1; x.h.comp_oc_n = 7; x.h.shell_max = 88.5f; x.s.lock = 44; x.s.outage_n = 3; nv_save(&IO, NV_LOG, 1, &x, sizeof x); ck("HpLog 와 SafeLog 왕복", nv_load(&IO, NV_LOG, 1, &y, sizeof y) == NV_OK && !memcmp(&x, &y, sizeof x));
  printf("기록 %u B (자리 %u)\n", (unsigned)sizeof x, NV_PLACE[NV_LOG].max);
  printf("기록 자리 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
