#include "preheat_lock.h"
#include <string.h>
static uint16_t crc(const uint8_t* p, unsigned n) { uint16_t c = 0xFFFFu; while (n--) { c ^= (uint16_t)((uint16_t)*p++ << 8); for (int i = 0; i < 8; i++) c = (uint16_t)((c & 0x8000u) ? ((unsigned)c << 1) ^ 0x1021u : (unsigned)c << 1); } return c; }
static void p32(uint8_t* p, uint32_t v) { for (int i = 0; i < 4; i++) p[i] = (uint8_t)(v >> (8 * i)); }
static uint32_t g32(const uint8_t* p) { return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24; }
void plock_pack(uint8_t f[PLOCK_LEN], const PLock* p) { f[0] = 0xA8; f[1] = p->free == 1u ? 0x5Au : 0u; p32(f + 2, p->pair); const uint16_t c = crc(f, 6); f[6] = (uint8_t)(c & 0xFFu); f[7] = (uint8_t)(c >> 8); }
void plock_unpack(const uint8_t f[PLOCK_LEN], PLock* p) { memset(p, 0, sizeof *p); if (f[0] != 0xA8 || (uint16_t)(f[6] | f[7] << 8) != crc(f, 6)) return; p->free = f[1] == 0x5Au; p->pair = g32(f + 2); }
static uint8_t real(uint32_t v) { return v != 0u && v != 0xFFFFFFFFu; }       // 지운 플래시는 표식이 아님
uint8_t plock_boot(PLock* p, uint32_t q) { if (!p->free || (real(q) && q == p->pair)) return 0; p->free = 0; return 1; }
uint8_t plock_leak_ok(PLock* p, uint8_t ok, uint32_t rnd, uint32_t back) { if (ok != 1u || !real(rnd) || back != rnd) return 0; p->free = 1; p->pair = rnd; return 1; }
void plock_set(PLock* p) { p->free = 0; }
uint8_t plock_allow(const PLock* p, uint8_t link, uint8_t svc) { return p->free == 1u && link == 1u && svc == 0u; }
