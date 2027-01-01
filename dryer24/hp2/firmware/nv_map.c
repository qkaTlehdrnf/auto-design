#include "nv_map.h"
#include <string.h>
const NvPlace NV_PLACE[NV_N] = {
  /* NV_LOG     */ {0x0000, 1024, 1008},   // HpLog + SafeLog
  /* NV_LOCK    */ {0x0800,  256,   64},   // 안전 잠금 사본
  /* NV_CAL     */ {0x0A00,  256,   64},   // cal_store 32 B
  /* NV_PLOCK   */ {0x0C00,  256,   32},   // 예열 금지 8 B
  /* NV_BOARD   */ {0x0E00,  256,  240},   // 일련번호, 기판 설정 (heater_fit, shell_fit, sd_fit, moist_fit, 보조 팬), 지역, 모듈 교체 뒤 할 일
  /* NV_PRESS   */ {0x1000,  256,   32},   // 저장 기압, 고도 단계
  /* NV_FACTORY */ {0x1200,  256,  240},   // 공장 시험 값, 시리얼 키 바꾼 기록, 푼 횟수
  /* NV_KEYS    */ {0x1600,  256,   32},   // 시리얼 명령 열쇠 둘 (허가, 공장 쓰기)
  /* NV_SHIP    */ {0x1800,  256,   16},   // 출하 완료 표시: "안 잠김" 을 한 번이라도 쓴 기판 (QA·인증 12-27). 잠금 기록과 다른 블록
  /* NV_TANK    */ {0x1E00,  256,   32},   // 물통 홀 둘의 0 점과 가득 문턱 (공장, tank_sense.c)
};                                         // 0x1400 잠금 표시 블록, 0x1A00~0x1BFF 되풀이 횟수 (app_nv.c), 0x1C00~0x1DFF 물통 펌프 횟수와 배수 호스 (tank_sense.c), 0x1500 예비
#define MAGIC 0x4E56u
typedef struct { uint16_t magic; uint8_t id, ver; uint16_t len, rsv; uint32_t seq, crc; } Head;   // 16 B
static uint32_t crc32(uint32_t c, const uint8_t* p, uint16_t n) { while (n--) { c ^= *p++; for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u))); } return c; }
static uint32_t head_crc(const Head* h) { return crc32(0xFFFFFFFFu, (const uint8_t*)h + 2, 10); }   // 자리, 판, 길이, 순번
static int look(const NvIo* io, uint8_t id, uint16_t a, Head* h) {   // 1 맞음, 0 비었음, -1 깨짐
  uint8_t b[32]; const NvPlace* q = &NV_PLACE[id]; io->read(a, h, sizeof *h);
  int blank = 1; for (unsigned i = 0; i < sizeof *h; i++) blank &= ((const uint8_t*)h)[i] == 0xFF;
  if (blank) return 0;
  if (h->magic != MAGIC || h->id != id || h->len == 0 || h->len > q->max) return -1;
  uint32_t c = head_crc(h);
  for (uint16_t i = 0; i < h->len; i += sizeof b) { uint16_t m = h->len - i < (int)sizeof b ? h->len - i : sizeof b; io->read(a + NV_HEAD + i, b, m); c = crc32(c, b, m); }
  return c == h->crc ? 1 : -1;
}
static int newest(const NvIo* io, uint8_t id, Head h[2], int s[2]) {   // 맞는 것 중 새것, 없으면 -1
  for (int k = 0; k < 2; k++) s[k] = look(io, id, NV_PLACE[id].off + k * NV_PLACE[id].slot, &h[k]);
  if (s[0] == 1 && s[1] == 1) return (int32_t)(h[1].seq - h[0].seq) > 0;
  return s[0] == 1 ? 0 : s[1] == 1 ? 1 : -1;
}
uint8_t nv_load(const NvIo* io, uint8_t id, uint8_t ver, void* p, uint16_t n) {
  Head h[2]; int s[2], k; memset(p, 0, n); if (id >= NV_N) return NV_LOST;
  k = newest(io, id, h, s);
  if (k < 0) return (s[0] == 0 && s[1] == 0) ? NV_BLANK : NV_LOST;
  if (h[k].ver != ver || h[k].len > n) return NV_LOST;
  io->read(NV_PLACE[id].off + k * NV_PLACE[id].slot + NV_HEAD, p, h[k].len);
  return NV_OK;
}
uint16_t nv_len(const NvIo* io, uint8_t id, uint8_t* ver) { Head h[2]; int s[2], k = id < NV_N ? newest(io, id, h, s) : -1; if (k < 0) return 0; *ver = h[k].ver; return h[k].len; }
static uint8_t all_ff(const NvIo* io, uint16_t a, uint16_t n) { uint8_t b[32]; for (uint16_t i = 0; i < n; i += sizeof b) { io->read(a + i, b, sizeof b); for (unsigned j = 0; j < sizeof b; j++) if (b[j] != 0xFF) return 0; } return 1; }
uint8_t nv_slot(const NvIo* io, uint8_t id, uint8_t ver, uint8_t k, void* p, uint16_t n) {
  Head h; memset(p, 0, n); if (id >= NV_N || k > 1) return NV_LOST;
  const uint16_t a = NV_PLACE[id].off + k * NV_PLACE[id].slot; int r = look(io, id, a, &h);
  if (r == 0) return all_ff(io, a, NV_PLACE[id].slot) ? NV_BLANK : NV_LOST;   // 머리만 비고 내용이 있으면 쓰다가 꺼진 것
  if (r < 0 || h.ver != ver || h.len > n) return NV_LOST;
  io->read(a + NV_HEAD, p, h.len); return NV_OK;
}
static uint8_t put(const NvIo* io, uint8_t id, int j, const Head* w, const void* p, uint16_t n) {
  const NvPlace* q = &NV_PLACE[id]; const uint16_t a = q->off + j * q->slot; Head g;
  for (uint16_t b = 0; b < q->slot; b += NV_BLOCK) if (!io->erase(a + b)) return 0;
  if (!io->write(a + NV_HEAD, p, n)) return 0;
  if (!io->write(a + 2, (const uint8_t*)w + 2, NV_HEAD - 2)) return 0;
  if (!io->write(a, &w->magic, 2)) return 0;
  return look(io, id, a, &g) == 1 && g.crc == w->crc && g.seq == w->seq;
}
static void head(Head* w, uint8_t id, uint8_t ver, const void* p, uint16_t n, uint32_t seq) { w->magic = MAGIC; w->id = id; w->ver = ver; w->len = n; w->rsv = 0xFFFF; w->seq = seq; w->crc = crc32(head_crc(w), p, n); }
uint8_t nv_save(const NvIo* io, uint8_t id, uint8_t ver, const void* p, uint16_t n) {
  Head h[2], w; int s[2]; if (id >= NV_N || n == 0 || n > NV_PLACE[id].max) return 0;
  int k = newest(io, id, h, s);
  if (k >= 0 && h[k].ver == ver && h[k].len == n) { head(&w, id, ver, p, n, h[k].seq); if (w.crc == h[k].crc) return 1; }
  head(&w, id, ver, p, n, k >= 0 ? h[k].seq + 1u : 1u);
  return put(io, id, k == 0 ? 1 : 0, &w, p, n);   // 맞는 새것은 건드리지 않음
}
uint8_t nv_save2(const NvIo* io, uint8_t id, uint8_t ver, const void* p, uint16_t n) {
  Head h[2], w; int s[2]; if (id >= NV_N || n == 0 || n > NV_PLACE[id].max) return 0;
  int k = newest(io, id, h, s), j = k == 0 ? 1 : 0; uint32_t q = k >= 0 ? h[k].seq : 0;
  head(&w, id, ver, p, n, q + 1u); if (!put(io, id, j, &w, p, n)) return 0;
  head(&w, id, ver, p, n, q + 2u); return put(io, id, !j, &w, p, n);
}
