#include "preheat_lock.h"
#include <stdio.h>
#include <string.h>
static int bad, n; static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
int main(void) { uint8_t f[PLOCK_LEN], g[PLOCK_LEN]; PLock p, q; const uint32_t A = 0x1234ABCDu, B = 0x55AA7711u;
  memset(f, 0xFF, sizeof f); plock_unpack(f, &p); ck("빈 기판은 금지", !plock_allow(&p, 1, 0)); memset(f, 0, sizeof f); plock_unpack(f, &p); ck("0 으로 찬 기판도", !plock_allow(&p, 1, 0));
  ck("확인 없이는 안 풀림", !plock_leak_ok(&p, 0, A, A) && !p.free); ck("조작 기판에 안 써짐", !plock_leak_ok(&p, 1, A, B) && !plock_leak_ok(&p, 1, A, 0) && !p.free); ck("난수 0·F 는 거절", !plock_leak_ok(&p, 1, 0, 0) && !plock_leak_ok(&p, 1, ~0u, ~0u) && !p.free);
  ck("누설 확인: 풀림", plock_leak_ok(&p, 1, A, A) && plock_allow(&p, 1, 0)); plock_pack(f, &p); plock_unpack(f, &q); ck("왕복", q.free && q.pair == A);
  ck("같은 기판이면 다시 안 잠김", !plock_boot(&q, A) && plock_allow(&q, 1, 0)); ck("조작 기판 통신 없음: 그동안만", !plock_allow(&q, 0, 0) && q.free);
  const uint32_t panels[] = { 0, ~0u, B }; for (int i = 0; i < 3; i++) { q = p; ck("조작 기판이 새것이든 중고든 금지", plock_boot(&q, panels[i]) && !plock_allow(&q, 1, 0)); }
  memset(g, 0xFF, sizeof g); plock_unpack(g, &q); plock_boot(&q, A); ck("새 주 기판: 금지", !plock_allow(&q, 1, 0)); q.free = 1; q.pair = B; ck("중고 주 기판: 금지", plock_boot(&q, A) && !plock_allow(&q, 1, 0));
  ck("다시 확인하면 새 표식으로 풀리고 유지", plock_leak_ok(&q, 1, 77, 77) && !plock_boot(&q, 77) && plock_allow(&q, 1, 0)); ck("옛 짝은 더는 안 맞음", plock_boot(&q, A));
  ck("서비스·공장 모드에서는 풀려 있어도 예열 없음, 나가면 가능", !plock_allow(&p, 1, 1) && !plock_allow(&p, 1, 2) && !plock_allow(&p, 1, 255) && plock_allow(&p, 1, 0));
  q = p; plock_set(&q); ck("모듈 교체·E31: 표식이 맞아도 금지", !plock_boot(&q, A) && !plock_allow(&q, 1, 0));
  int e = 0; for (unsigned i = 0; i < 8u * PLOCK_LEN; i++) { memcpy(g, f, PLOCK_LEN); g[i/8] ^= (uint8_t)(1u << (i%8)); plock_unpack(g, &q); e += q.free; } ck("한 비트 깨지면 금지", !e);
  printf("예열 금지 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
