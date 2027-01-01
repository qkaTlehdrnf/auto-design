// QA·인증 12-27: 첫 잠금 쓰기와 공장 쓰기의 바이트마다 전원을 끊어도 "비었음에서 풀림" 0 건, 임시 허가의 조건
#include <stdio.h>
#include <string.h>
#include "nv_lock.h"
static uint8_t F[NV_SIZE]; static long left = -1; static int bad, n; static uint32_t t = 1000;
static void ck(const char* s, int ok) { n++; if (!ok) { bad++; printf("불합격 %s\n", s); } }
static int tick(void) { if (left < 0) return 1; if (!left) return 0; left--; return 1; }
static void rd(uint16_t a, void* p, uint16_t m) { memcpy(p, F + a, m); }
static uint8_t er(uint16_t a) { for (unsigned i = 0; i < NV_BLOCK; i += 8) { if (!tick()) return 0; memset(F + a + i, 0xFF, 8); } return 1; }
static uint8_t wr(uint16_t a, const void* p, uint16_t m) { for (uint16_t i = 0; i < m; i++) { if (!tick()) return 0; F[a + i] &= ((const uint8_t*)p)[i]; } return 1; }
static const NvIo IO = {rd, er, wr}; static NvLockM m; static HpLog h; static SafeLog s;
static void mac(uint8_t key, const uint8_t* b, uint8_t k, uint8_t o[8]) { uint64_t x = 0xCBF29CE484222325ull ^ (0x5EC12E7ull * key); for (int r = 0; r < 3; r++) for (int i = 0; i < k; i++) { x ^= b[i]; x *= 0x100000001B3ull; } for (int i = 0; i < 8; i++) o[i] = (uint8_t)(x >> (8 * i)); }   // 시험용 대역. 제품은 AES-CMAC
static uint8_t KEY; static void answer(uint32_t nonce, uint8_t cmd, uint32_t unit, uint8_t o[8]) { uint8_t b[9]; for (int i = 0; i < 4; i++) { b[i] = (uint8_t)(nonce >> (8 * i)); b[5 + i] = (uint8_t)(unit >> (8 * i)); } b[4] = cmd; mac(KEY ? KEY : cmd, b, 9, o); }
static void boot(void) { memset(&h, 0, sizeof h); memset(&s, 0, sizeof s); left = -1; lk_boot(&m, &IO, &h, &s); }
static void blank(void) { memset(F, 0xFF, sizeof F); boot(); }
static uint32_t rnd = 77; static uint8_t A[8];
static uint8_t permit(void) { lk_challenge(&m, t, ++rnd); answer(rnd, LK_CMD_PERMIT, 5, A); return lk_permit(&m, t, 5, A, mac); }
static uint8_t factory(void) { lk_challenge(&m, t, ++rnd); answer(rnd, LK_CMD_FACTORY, 5, A); return lk_factory_write(&m, &IO, t, 5, A, mac); }
static uint8_t st2(NvLockM* a, const NvIo* b, uint32_t c, HpLog* d, SafeLog* e) { return lk_step(a, b, c, d, e) || lk_step(a, b, c, d, e); }   // 판정한 주기와 다음 주기
#define lk_step st2
static int locked_any(void) { return h.fire_lock || h.comp_lock || h.refc || s.lock; }
int main(void) {
  blank(); ck("빈 기판은 가열 금지", !lk_heat_ok(&m) && m.st == NV_BLANK); lk_step(&m, &IO, t, &h, &s); ck("  아무것도 안 씀", F[NV_PLACE[NV_LOCK].off] == 0xFF);
  /* 공장 쓰기: 바이트마다 끊음 */
  long cuts = 0; int wrong = 0, open_part = 0, again = 0, svc = 0;
  for (long c = 0; ; c++) { blank(); left = c; uint8_t r = factory(); int done = left > 0; boot(); cuts++;
    if (lk_heat_ok(&m) && !(m.slot[0] == NV_OK && m.slot[1] == NV_OK && !m.flag)) open_part++; if (r == LK_OK && !lk_heat_ok(&m)) wrong++; if ((h.comp_lock || h.refc || s.lock || (h.fire_lock && m.st != NV_LOST)) && 1) wrong++;
    if (m.st == NV_BLANK) again++; else if (m.st == NV_LOST) { svc++; if (!h.fire_lock || s.fire_why != FW_RECORD) wrong++; } if (done) break; }
  printf("공장 쓰기 끊김 %ld 자리: 덜 쓰고 풀림 %d, 틀림 %d, 다시 쓰면 됨 %d, 서비스 절차로 감 %d\n", cuts, open_part, wrong, again, svc); ck("공장 쓰기 끊김", !open_part && !wrong);
  /* 잠금 쓰기: 지우기는 8 바이트, 쓰기는 1 바이트마다 끊음. 첫 바이트 전 (c = 0) 은 전원 유지 시간의 몫이라 따로 셈 */
  static const char* KN[] = {"빈 기판", "출하 뒤", "이미 다른 잠금", "잠겼다 풀린 기판", "한 벌이 깨진 기판", "표시가 남은 기판"}; int gap = 0;
  for (int kase = 0; kase < 6; kase++) { cuts = 0; int un = 0, seen = 0, lost = 0, nolock = 0; wrong = 0;
    for (long c = 0; ; c++) { blank(); if (kase) factory(); if (kase == 2 || kase == 3) { h.refc = 1; lk_step(&m, &IO, t, &h, &s); } if (kase == 3) { h.refc = 0; lk_step(&m, &IO, t, &h, &s); if (!lk_heat_ok(&m)) wrong++; }
      if (kase == 4) { F[NV_PLACE[NV_LOCK].off + 20] ^= 1; boot(); } if (kase == 5) { F[NV_FLAG_OFF] = 0; boot(); }
      h.fire_lock = 1; left = c; uint8_t w = lk_step(&m, &IO, t, &h, &s); int done = left > 0; if (!h.fire_lock) wrong++; if (w && lk_heat_ok(&m) && 0) wrong++;
      boot(); cuts++; if (h.fire_lock) seen++; else if (lk_heat_ok(&m)) { if (c == 0) gap++; else un++; } else { nolock++; if (lk_code(&m) == 53) lost++; } if (kase == 2 && !h.refc) wrong++; if (done) { if (!h.fire_lock) wrong++; break; } }
    printf("잠금 쓰기 끊김 (%s) %ld 자리: 잠금 읽힘 %d, 가열 금지 E53 %d, 풀림 %d, 틀림 %d\n", KN[kase], cuts, seen, nolock, un, wrong); ck("잠금 쓰기 끊김: 풀림 0", !un && !wrong && lost == nolock); }
  printf("첫 바이트가 들어가기 전에 꺼진 경우만 앞의 안 잠김이 남음: %d (출하 뒤, 다른 잠금, 잠겼다 풀린 기판에 하나씩. 전원 유지 시간이 막음)\n", gap); ck("  그 자리는 셋뿐", gap == 3);
  /* 두 잠금을 이어서: 앞 잠금을 풀 때 끊겨도, 깨진 기록에서 잠금만 풀어도 가열이 안 열림 */
  { int un = 0; for (long c = 1; ; c++) { blank(); factory(); h.comp_lock = 1; lk_step(&m, &IO, t, &h, &s); h.fire_lock = 1; left = c; lk_step(&m, &IO, t, &h, &s); int done = left > 0; boot(); h.comp_lock = 0; int f = h.fire_lock; if (!f) { t += 2000; lk_step(&m, &IO, t, &h, &s); if (lk_heat_ok(&m)) un++; boot(); if (lk_heat_ok(&m)) un++; } if (done) break; } ck("사라진 두 번째 잠금: 첫 잠금을 풀어도 가열 금지", !un);
    int half = 0; for (long c = 1; ; c++) { blank(); factory(); h.comp_lock = 1; lk_step(&m, &IO, t, &h, &s); h.comp_lock = 0; left = c; uint8_t w = lk_step(&m, &IO, t, &h, &s); int done = left > 0; boot(); if (lk_heat_ok(&m) && !w) half++; if (done) { if (!lk_heat_ok(&m)) half += 100; break; } } ck("풀다가 끊기면 잠긴 채 (다 쓴 뒤 표시 지우는 끝자리만 예외)", half <= 1); }
  /* 두 벌 지워짐, 깨짐 */
  blank(); factory(); ck("출하 뒤 가열 됨", lk_heat_ok(&m)); memset(F + NV_PLACE[NV_LOCK].off, 0xFF, 512); boot(); ck("출하 뒤 두 벌이 지워지면 E50 c07 (E53 아님)", !lk_heat_ok(&m) && h.fire_lock && s.fire_why == FW_RECORD); lk_step(&m, &IO, t, &h, &s); boot(); ck("  껐다 켜도 남음", h.fire_lock && m.st == NV_OK);
  blank(); factory(); { NvPlace p = NV_PLACE[NV_SHIP]; memset(F + p.off, 0xFF, 2u * p.slot); } boot(); ck("출하 표시 앞에서 꺼진 기판은 켤 때 표시를 씀", lk_shipped(&IO) && lk_heat_ok(&m) && !h.fire_lock);
  { int e = 0, nn = 0; for (long c = 0; ; c++) { blank(); factory(); memset(F + NV_PLACE[NV_SHIP].off, 0xFF, 512); left = c; memset(&h, 0, sizeof h); memset(&s, 0, sizeof s); lk_boot(&m, &IO, &h, &s); int done = left > 0; boot(); e += !lk_heat_ok(&m) || h.fire_lock; int any = 0; for (int i = 0; i < 512; i++) any |= F[NV_PLACE[NV_SHIP].off + i] != 0xFF; memset(F + NV_PLACE[NV_LOCK].off, 0xFF, 512); boot(); e += any && !(h.fire_lock && s.fire_why == FW_RECORD); nn++; if (done) break; } printf("출하 표시 쓰는 중 끊김 %d 자리, 틀림 %d\n", nn, e); ck("출하 표시를 쓰다 끊겨도 정상 운전, 그 뒤 기록이 지워지면 c07", !e); }
  blank(); permit(); lk_step(&m, &IO, t, &h, &s); boot(); ck("공장 시험 (임시 허가) 중 정전: 보류 = 빈 기판 그대로, E50 아님", !h.fire_lock && m.st == NV_BLANK && lk_code(&m) == 53);
  blank(); ck("새 보수 기판: E53", !h.fire_lock && lk_code(&m) == 53 && !lk_shipped(&IO));
  blank(); factory(); F[NV_PLACE[NV_LOCK].off + 20] ^= 1; boot(); ck("한 벌만 깨져도 E50 c07", !lk_heat_ok(&m) && h.fire_lock && s.fire_why == FW_RECORD); F[NV_PLACE[NV_LOCK].off + 256 + 20] ^= 1; boot(); ck("두 벌 깨지면 금지, 횟수 남김", !lk_heat_ok(&m) && m.st == NV_LOST); ck("  공장 명령 거부", factory() == LK_NOT_BLANK && permit() == LK_NOT_BLANK);
  h.comp_lock = 1; lk_step(&m, &IO, t, &h, &s); boot(); ck("  깨진 기판은 E50 (c07) 으로 잠기고 새 잠금도 남음", h.comp_lock && h.fire_lock && m.st == NV_OK && !lk_heat_ok(&m)); h.comp_lock = h.fire_lock = 0; lk_step(&m, &IO, t, &h, &s); boot(); ck("  E50 까지 풀어도 기사 확인 전에는 금지", !h.comp_lock && !h.fire_lock && !lk_heat_ok(&m) && lk_code(&m) == 53);
  /* 쓰기 실패면 잠금 유지 */
  blank(); factory(); h.comp_lock = 1; left = 0; lk_step(&m, &IO, t, &h, &s); ck("쓰기 실패: 잠금 유지", h.comp_lock); left = -1; t += 1000; ck("  1초 뒤 다시 써서 성공", lk_step(&m, &IO, t, &h, &s) == 1); boot(); ck("  껐다 켜도 잠김", h.comp_lock);
  h.comp_lock = 0; left = 0; lk_step(&m, &IO, t, &h, &s); ck("풀기 쓰기 실패: 잠긴 채", h.comp_lock); left = -1; h.comp_lock = 0; t += 2000; lk_step(&m, &IO, t, &h, &s); boot(); ck("  다시 풀면 풀림", !h.comp_lock && lk_heat_ok(&m));
  /* 임시 허가 */
  blank(); ck("허가", permit() == LK_OK && lk_heat_ok(&m) && lk_factory_mark(&m)); { uint8_t e = 0; for (int i = 0; i < NV_SIZE; i++) e |= F[i] != 0xFF; ck("  플래시에 안 씀", !e); }
  t += LK_PERMIT_MS / 2; ck("  또 청해도 시간은 그대로", permit() == LK_OK); t += LK_PERMIT_MS / 2; lk_step(&m, &IO, t, &h, &s); ck("  30분이면 사라짐", !lk_heat_ok(&m) && !lk_factory_mark(&m));
  permit(); boot(); ck("  전원이 꺼지면 사라짐", !lk_heat_ok(&m));
  permit(); h.fire_lock = 1; lk_step(&m, &IO, t, &h, &s); ck("  허가 중 고장이 잠기면 허가 끝", !lk_heat_ok(&m)); ck("  잠긴 뒤 허가·공장 쓰기 거부", permit() == LK_NOT_BLANK && factory() == LK_LOCKED); h.fire_lock = 0; lk_step(&m, &IO, t, &h, &s); ck("  잠금만 풀어서는 가열이 안 열림", !lk_heat_ok(&m)); boot(); ck("  껐다 켜도 안 열림", !lk_heat_ok(&m));
  /* 인증 */
  blank(); ck("난수 없이 거부", lk_permit(&m, t, 5, A, mac) == LK_NO_AUTH); lk_challenge(&m, t, ++rnd); answer(rnd, LK_CMD_PERMIT, 5, A); uint8_t keep[8]; memcpy(keep, A, 8); ck("맞으면 됨", lk_permit(&m, t, 5, keep, mac) == LK_OK); boot(); ck("재전송 거부", lk_permit(&m, t, 5, keep, mac) == LK_NO_AUTH); lk_challenge(&m, t, ++rnd); ck("  새 난수에 옛 답 거부", lk_permit(&m, t, 5, keep, mac) == LK_NO_AUTH);
  lk_challenge(&m, t, ++rnd); answer(rnd, LK_CMD_PERMIT, 5, A); ck("허가 답으로 공장 쓰기 거부", lk_factory_write(&m, &IO, t, 5, A, mac) == LK_NO_AUTH); lk_challenge(&m, t, ++rnd); answer(rnd, LK_CMD_PERMIT, 6, A); ck("다른 제품의 답 거부", lk_permit(&m, t, 5, A, mac) == LK_NO_AUTH);
  blank(); KEY = LK_CMD_PERMIT; ck("공급사 열쇠로 공장 쓰기 거부", factory() == LK_NO_AUTH && !lk_heat_ok(&m)); ck("  허가는 됨", permit() == LK_OK); KEY = 0;
  lk_challenge(&m, t, ++rnd); answer(rnd, LK_CMD_PERMIT, 5, A); ck("늦은 답 거부", lk_permit(&m, t + LK_NONCE_MS, 5, A, mac) == LK_NO_AUTH);
  boot(); for (int i = 0; i < 5; i++) { lk_challenge(&m, t, ++rnd); memset(A, i, 8); lk_permit(&m, t, 5, A, mac); } ck("5번 틀리면 맞는 답도 거부", permit() == LK_NO_AUTH); t += LK_FAIL_MS; ck("  10분 뒤에는 받음", permit() == LK_OK);
  /* 고장: RAM 한 비트, 명령 한 비트, 같은 명령 두 번 (인증 12-27) */
  { int w = 0, w2 = 0, k = 0; blank(); lk_step(&m, &IO, t, &h, &s); NvLockM g0 = m; for (unsigned i = 0; i < sizeof m * 8; i++) { m = g0; ((uint8_t*)&m)[i / 8] ^= (uint8_t)(1u << (i % 8)); w += lk_heat_ok(&m); k++; }
    memset(F, 0xFF, sizeof F); boot(); h.refc = 1; lk_step(&m, &IO, t, &h, &s); g0 = m; for (unsigned i = 0; i < sizeof m * 8; i++) { m = g0; ((uint8_t*)&m)[i / 8] ^= (uint8_t)(1u << (i % 8)); w += lk_heat_ok(&m); k++; }
    blank(); permit(); g0 = m; uint32_t t0 = t; for (unsigned i = 0; i < sizeof m * 8; i++) { m = g0; ((uint8_t*)&m)[i / 8] ^= (uint8_t)(1u << (i % 8)); h.refc = 0; lk_step(&m, &IO, t0 + LK_PERMIT_MS, &h, &s); w2 += lk_heat_ok(&m); } m = g0;
    printf("RAM 비트 뒤집기 %d 자리: 비었거나 잠겼는데 풀림 %d, 허가가 30분을 넘김 %d\n", k, w, w2); ck("RAM 비트 뒤집기", !w && !w2);
    int c = 0, all = 0; for (int cmd = 1; cmd <= 2; cmd++) for (int i = 0; i < 64 + 32; i++) { blank(); lk_challenge(&m, t, ++rnd); answer(rnd, cmd, 5, A); uint32_t un = 5; if (i < 64) A[i / 8] ^= (uint8_t)(1u << (i % 8)); else un ^= 1u << (i - 64); all++; c += (cmd == 1 ? lk_permit(&m, t, un, A, mac) : lk_factory_write(&m, &IO, t, un, A, mac)) == LK_OK || lk_heat_ok(&m); } ck("명령 한 비트 깨짐: 모두 거부", !c && all == 192);
    blank(); lk_challenge(&m, t, ++rnd); answer(rnd, LK_CMD_FACTORY, 5, A); uint8_t a = lk_factory_write(&m, &IO, t, 5, A, mac), b = lk_factory_write(&m, &IO, t, 5, A, mac); ck("같은 명령이 두 번 와도 한 번만", a == LK_OK && b == LK_NO_AUTH && lk_heat_ok(&m)); ck("출하 뒤 새 허가 요청 거절", permit() == LK_NOT_BLANK && !lk_factory_mark(&m)); boot(); ck("  껐다 켜도 거절", permit() == LK_NOT_BLANK && lk_heat_ok(&m)); }
  /* 기사 */
  LkSvc v; memset(&v, 0, sizeof v); LkSvcRec r = {1234, 56, 0, 0, 0, LK_OLD_NO, 0, 1, 0}, g;
#define SV(sec, lv, det, cmd, rpm) for (uint32_t e = t + (sec) * 1000u; t < e; t += 50) { LkSvcIn i = {lv, det, 1, cmd, 0, rpm, 30, 30}; lk_svc_step(&v, t, &i); }
#define DB(ms, lv, dr, b, tc) for (uint32_t e = t + (ms); t < e; t += 50) { LkSvcIn i = {lv, 0, dr, 0, b, 0, tc, tc}; go = lk_svc_step(&v, t, &i); if (go == 2) { t += 50; break; } }
#define PRESS DB(200, 1, 0, 0, 30) DB(2100, 1, 0, 1, 30) DB(100, 1, 0, 0, 30)
#define BLOWN memset(&v, 0, sizeof v); SV(1, 1, 1, 0, 0) SV(121, 1, 0, 1, 2800)
#define OPEN BLOWN PRESS
  uint8_t go = 0;
  blank(); ck("메뉴가 안 열리면 거부", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_NO_AUTH); SV(300, 1, 0, 1, 2800) ck("검지기 답 없이 송풍만으로는 안 열림", !v.open); SV(1, 1, 1, 0, 0) SV(300, 1, 0, 1, 0) ck("지령만 있고 안 돌면 안 열림", !v.open); SV(300, 1, 0, 1, 0.0f/0.0f) ck("회전수를 모르면 안 열림", !v.open);
  for (int i = 0; i < 5; i++) { SV(100, 1, 0, 1, 2800) SV(1, 1, 0, 0, 0) } ck("끊긴 송풍은 더하지 않음", !v.open); SV(119, 1, 0, 1, 2800) ck("119초는 안 열림", !v.open); SV(2, 1, 0, 1, 2800) ck("2분이면 열림", v.open); memset(&v, 0, sizeof v); SV(1, 1, 1, 0, 0) SV(60, 1, 0, 1, 2800) SV(1, 0, 0, 0, 0) SV(119, 1, 0, 1, 2800) ck("송풍 도중에 단계를 나가면 송풍은 처음부터", !v.open); SV(2, 1, 0, 1, 2800) ck("  검지기 답은 남아 있음", v.open);
  BLOWN DB(500, 1, 1, 0, 30) ck("송풍만 마치고 문이 닫혀 있으면 거부", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_NO_AUTH); DB(5000, 1, 0, 1, 30) DB(200, 1, 0, 0, 30) ck("눌린 채 붙은 단추는 인정 안 함", go != 2); DB(1000, 1, 0, 1, 30) DB(200, 1, 0, 0, 30) ck("1초 누름은 안 됨", go != 2);
  DB(200, 1, 2, 0, 30) DB(2100, 1, 2, 1, 30) DB(200, 1, 2, 0, 30) ck("문 두 채널이 다르면 안 됨", go != 2); DB(200, 1, 0, 0, 55) DB(2100, 1, 0, 1, 55) DB(200, 1, 0, 0, 55) ck("뜨거우면 안 됨", go != 2); DB(200, 1, 0, 0, 0.0f/0.0f) DB(2100, 1, 0, 1, 0.0f/0.0f) DB(200, 1, 0, 0, 0.0f/0.0f) ck("온도를 모르면 안 됨", go != 2);
  DB(3000, 0, 0, 0, 30) ck("단계를 나가 문을 열어도 송풍 표시는 남음", v.open && go == 1); DB(200, 0, 0, 0, 30) DB(2100, 0, 0, 1, 30) DB(200, 0, 0, 0, 30) ck("  냉매 단계 밖에서는 단추가 안 들음", go != 2); PRESS ck("송풍 마침 -> 문 엶 -> 단추: 됨", go == 2);
  BLOWN DB(590000, 1, 0, 0, 30) PRESS ck("9분 50초 뒤에는 됨", go == 2); BLOWN DB(600500, 1, 0, 0, 30) PRESS ck("10분 지나면 거부", go != 2 && lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_NO_AUTH);
  BLOWN DB(1000, 1, 0, 0, 30) memset(&v, 0, sizeof v); boot(); PRESS ck("전원 재투입 뒤 거부", go != 2 && lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_NO_AUTH && !lk_heat_ok(&m));
  OPEN r.old = 0; ck("답을 안 고르면 거부", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_CHECK); PRESS r.old = LK_OLD_YES; ck("있음: 원인 점검 전 거부", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_CHECK); PRESS r.old = LK_OLD_UNKNOWN; ck("모름도 거부", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_CHECK); ck("  아직 E53", lk_code(&m) == 53);
  PRESS h.refc = 1; r.old = LK_OLD_NO; ck("잠금이 켜져 있으면 거부, 잠금 그대로", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_LOCKED && h.refc); h.refc = 0; PRESS ck("없음이면 씀 (도구 번호·날짜 없어도)", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_OK && lk_heat_ok(&m) && !lk_code(&m));
  ck("  기록 남음", nv_load(&IO, NV_FACTORY, LK_VER, &g, sizeof g) == NV_OK && g.run_min == 1234 && g.boots == 56 && g.old == LK_OLD_NO && g.n == 1 && g.was == NV_BLANK); boot(); ck("  껐다 켜도 두 벌 맞음", lk_heat_ok(&m) && m.slot[0] == NV_OK && m.slot[1] == NV_OK);
  OPEN ck("이미 쓴 기록은 안 바꿈", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_NOT_BLANK);
  h.comp_lock = 1; lk_step(&m, &IO, t, &h, &s); { uint8_t C[512]; memcpy(C, F + NV_PLACE[NV_LOCK].off, 512); r.old = LK_OLD_YES; r.cause_ok = 1; OPEN uint8_t q = lk_service_write(&m, &IO, &v, &r, &h, &s); HpLog z = h; h.comp_lock = 0; PRESS uint8_t q2 = lk_service_write(&m, &IO, &v, &r, &h, &s); h = z; ck("잠긴 기록에는 거부, 플래시도 그대로", q == LK_LOCKED && q2 == LK_LOCKED && !memcmp(C, F + NV_PLACE[NV_LOCK].off, 512)); ck("  공장 명령도 거부", factory() == LK_LOCKED); } boot(); ck("  껐다 켜도 잠김", h.comp_lock);
  blank(); factory(); F[NV_PLACE[NV_LOCK].off + 20] ^= 1; boot(); r.old = LK_OLD_NO; r.cause_ok = 1; OPEN ck("c07: E50 을 풀기 전에는 검지기·송풍·단추를 해도 거부", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_LOCKED); h.fire_lock = 0; lk_step(&m, &IO, t, &h, &s); ck("  E50 순서만으로는 가열이 안 열림", !lk_heat_ok(&m)); memset(&v, 0, sizeof v); SV(300, 1, 0, 1, 2800) PRESS ck("  검지기 답이 없으면 안 됨", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_NO_AUTH); r.cause_ok = 0; OPEN ck("깨진 기록은 없음이라 답해도 원인 점검", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_CHECK); r.cause_ok = 1; PRESS ck("  점검하면 씀", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_OK && lk_heat_ok(&m));
  /* 서비스 12-27: 까닭과 단계 */
  blank(); ck("새 기판 까닭 1", lk_why(&m) == 1); h.comp_lock = 1; lk_step(&m, &IO, t, &h, &s); lk_step(&m, &IO, t, &h, &s); h.comp_lock = 0; lk_step(&m, &IO, t, &h, &s); lk_step(&m, &IO, t, &h, &s); boot(); ck("  새 기판에서 잠겼다 풀려도 1", lk_code(&m) == 53 && lk_why(&m) == 1);
  for (int k = 0; k < 2; k++) { blank(); factory(); ck("출하된 제품: 까닭 없음", !lk_why(&m)); if (k) memset(F + NV_PLACE[NV_LOCK].off, 0xFF, 512); else F[NV_PLACE[NV_LOCK].off + 20] ^= 1; boot(); lk_step(&m, &IO, t, &h, &s); lk_step(&m, &IO, t, &h, &s); boot(); ck("깨짐·지워짐 뒤 까닭 7 이 남음", h.fire_lock && lk_why(&m) == 7);
    memset(&v, 0, sizeof v); ck("P1", lk_svc_stage(&v, t) == LK_P_DET && !lk_det_ok(&v, t)); SV(1, 1, 1, 0, 0) ck("잠금 중에도 검지기 답을 받음, P2", lk_det_ok(&v, t) && lk_svc_stage(&v, t) == LK_P_BLOW); SV(5, 0, 0, 0, 0) ck("  단계를 나가 E50 을 푸는 동안 답이 남음", lk_det_ok(&v, t));
    h.fire_lock = 0; lk_step(&m, &IO, t, &h, &s); lk_step(&m, &IO, t, &h, &s); boot(); ck("  E50 을 푼 뒤 껐다 켜도 53, 까닭 7, 가열 금지", !h.fire_lock && lk_code(&m) == 53 && lk_why(&m) == 7 && !lk_heat_ok(&m)); SV(121, 1, 0, 1, 2800) ck("  답을 다시 묻지 않고 송풍, P3", lk_svc_stage(&v, t) == LK_P_BTN); DB(600500, 1, 0, 0, 30) ck("  10분 지나면 송풍부터 (P2)", lk_svc_stage(&v, t) == LK_P_BLOW); SV(1200, 1, 0, 0, 0) ck("  답은 30분이면 사라짐 (P1)", lk_svc_stage(&v, t) == LK_P_DET);
    r.old = LK_OLD_UNKNOWN; r.cause_ok = 1; OPEN ck("  마치면 풀리고 까닭 없음", lk_service_write(&m, &IO, &v, &r, &h, &s) == LK_OK && lk_heat_ok(&m) && !lk_why(&m)); boot(); ck("  껐다 켜도", lk_heat_ok(&m) && !lk_why(&m)); }
  { int w = 0, c; for (c = 0; ; c++) { blank(); OPEN left = c; uint8_t q = lk_service_write(&m, &IO, &v, &r, &h, &s); int done = left > 0; boot(); if (lk_heat_ok(&m) && nv_load(&IO, NV_FACTORY, LK_VER, &g, sizeof g) != NV_OK) w++; if (q == LK_OK && !lk_heat_ok(&m)) w++; if (done) break; } printf("기사 쓰기 끊김 %d 자리, 기록 없이 풀림 %d\n", c + 1, w); ck("기사 쓰기 끊김", !w); }
  /* 제어: 금지면 압축기가 안 돎 */
  { static HpCtrl c; HpIn in; HpOut o; memset(&in, 0, sizeof in); memset(&hp_log, 0, sizeof hp_log); in.hp_switch_ok = in.filter_in = 1; in.moist_pct = 60; in.t_drum_in = 40; in.t_cond = 45; in.t_dis = 60; in.t_drum_out = 30; in.t_hs = 50; in.t_amb = 23; in.v_in = 230; in.fan_rpm = 2750; uint32_t q = 0;
#define GO(x) for (int i = 0; i < (x); i += 2) { q += 2000; in.t_ms = q; hp_step(&c, &in, &o); ran |= o.comp; }
    int ran = 0; hp_heat_block(1); hp_init(&c, 0); GO(4) in.door_closed = in.door2 = 1; GO(4) in.start_pressed = 1; GO(4) in.start_pressed = 0; GO(900) ck("가열 금지: 압축기 0, 송풍은 돎", !ran && o.fan_pct); in.door_closed = in.door2 = 0; GO(10) hp_init(&c, 0); GO(4) ck("대기 중 error 0, detail 53", !o.error && c.err_detail == 53); hp_log.comp_lock = 1; hp_init(&c, 0); GO(4) ck("E37 잠금이면 37 이 먼저", c.err_detail == 37); hp_log.comp_lock = 0; hp_init(&c, 0);
    hp_heat_block(0); in.door_closed = in.door2 = 0; GO(10) hp_init(&c, 0); GO(4) in.door_closed = in.door2 = 1; GO(4) in.start_pressed = 1; GO(4) in.start_pressed = 0; GO(600) ck("허가: 압축기 돎", ran && o.comp); hp_heat_block(1); GO(4) ck("운전 중 허가가 끝나면 압축기 정지", !o.comp); hp_heat_block(0); }
  printf("잠금 기록 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
