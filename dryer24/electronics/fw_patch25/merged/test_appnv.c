// 저장 층과 주 루프 이음: 빈 기판은 압축기 0, 시리얼 명령, 잠금 판정과 같은 주기에 기록, 정전 (전장 12-27). 전원·모터 모형은 test_h63.c 에서 빌림. 원본 머리말: 정전 시험 (QA 12-26): 짧은 끊김은 이어서 운전, 긴 정전은 안전하게 멈추고 새 누름을 기다리며 E 코드로 잠기지 않음. 전원 모형은 가정 (전장)
// 버스 660 uF 380 V, 운전 700 W, 200 V 아래에서 모터 정지, 그 뒤 4 W 로 60 V 까지 약 3 s 버팀
#include "rl78_app.h"
#include "ntc_plant.h"
#include "rl78_boot.h"
#include "ntc_conv.h"
#include "codes.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
#include "cmac.h"
#include "svc_inputs.h"
static uint8_t F[NV_SIZE]; static long left = -1, writes; static AppNv nv;
static double tleft = -1; static const double T_ER = 262.3, T_WR = 0.905;   /* 시간으로 끊기 (ms, 음수 = 안 씀). RL78/G15 자료표의 최대값 (4 바이트 905 us, 1 KB 지우기 262.3 ms) 을 G23 대신 씀 */
static double stall; static int slow;   /* slow: 지우기·쓰기가 걸린 시간만큼 제어가 멈춘 것으로 */
static int ttick(double ms) { if (slow) stall += ms; if (tleft < 0) return 1; if (tleft < ms) { tleft = 0; return 0; } tleft -= ms; return 1; }
static int tick(void) { if (left < 0) return 1; if (!left) return 0; left--; return 1; }
static void frd(uint16_t a, void* p, uint16_t m) { memcpy(p, F + a, m); }
static int erases; static uint8_t fer(uint16_t a) { writes++; erases++; for (unsigned i = 0; i < NV_BLOCK; i += 8) { if (!ttick(T_ER / 32) || !tick()) return 0; memset(F + a + i, 0xFF, 8); } return 1; }
static uint8_t fwr(uint16_t a, const void* p, uint16_t m) { writes++; for (uint16_t i = 0; i < m; i++) { if (!ttick(T_WR) || !tick()) return 0; F[a + i] &= ((const uint8_t*)p)[i]; } return 1; }
static const NvIo IO = {frd, fer, fwr};
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int f3, lv; static float uni = NAN; static float tw = 40; static int tcox, wfit = 1; static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static int fit = 1, stuck; static float tamb = 23; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35; static int busx; static uint8_t hl;   /* busx: 버스 단락 (15 V 와 모터 칩이 바로 죽음) */
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), 1);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); anv_boot(&nv, &IO, 5); app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  if (busx) { vf = vc = 0; } int mot = !busx && vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.hp_switch_ok = 1; in.filter_in = 255; in.hall_low = hl;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); static uint8_t wl; if (o.safe.tst_wind || tw > 140 || tw < -8.9f) wl = 1; else if (o.safe.wind_rst || o.safe.standby) wl = 0; if (!wfit) wl = 0;
  in.wind_fit = in.tco_fit = (uint8_t)wfit; in.tco_a = !o.safe.standby && !o.safe.wind_rst; in.tco_b = in.tco_a && !tcox; in.r_wind = tw < -200 ? 1.f : pl_seat(NS_WIND, tw);
  uint8_t e1 = !wl && !tcox && !o.safe.wind_rst && sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps; vf = busx ? 0 : e1 ? 15 : vf * .43f; vc = busx ? 0 : e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? 28.f * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, 55) && !(rxfirst && noff > 500) && !busx) in.frame = f;
  in.moist_pct = 60; in.aux_fit = fit; { static float ph; ph += (o.hp.aux_fan == 2 ? 2400 : o.hp.aux_fan ? 1300 : 0) * AUX_PPR / 60.f * .05f * !stuck; in.aux_pulses = (uint16_t)ph; ph -= in.aux_pulses; } in.r_drum_in = inv(o.hp.comp ? 58 : 30, 0); in.r_fire = inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  in.ntc3_fit = (uint8_t)f3; in.st_level = (uint8_t)lv; if (!isnan(uni) && !o.hp.comp) { in.r_cond = in.r_amb = in.r_fire = inv(uni, 0); in.r_dis = inv(uni, 1); in.r_drum_in = pl_seat(NS_IN, uni); in.r_drum_out = pl_seat(NS_OUT, uni); in.r_wind = pl_seat(NS_WIND, uni); } else in.r_drum_in = pl_seat(NS_IN, o.hp.comp ? 58 : 30);
  stall = 0; app_step(&a, &in, &o); if (slow) t += (uint32_t)stall; if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; anv_boot(&nv, &IO, 5); app_set_nv(&nv); app_init(&a, PRG_COTTON); go(4000, 1, 0, 0); go(3000, 1, 1, 0); go(200, 1, 1, 1); go(600000, 1, 1, 0); }

enum { run_bad = 0x3E }; static char ans[64]; static uint32_t rnd = 0x1234ABCDu;
static const char* say(const char* l) { rnd = rnd * 1664525u + 1013904223u; ans[0] = 0; for (; *l; l++) anv_serial(&nv, t, 1, *l, rnd, ans); anv_serial(&nv, t, 1, '\n', rnd, ans); return ans; }
static const uint8_t KP[16] = {1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16}, KF[16] = {9,8,7,6,5,4,3,2,1,0,1,2,3,4,5,6};
static const char* cmd(const char* name, uint8_t c, const uint8_t* key, int flip) {   // 콘솔 대역: 난수를 받아 답을 계산
  char l[40]; unsigned long r; uint8_t b[9], m[16]; if (sscanf(say("NONCE"), "N %lX", &r) != 1) return "NO NONCE"; for (int i = 0; i < 4; i++) { b[i] = (uint8_t)(r >> (8 * i)); b[5 + i] = (uint8_t)(5u >> (8 * i)); } b[4] = c; aes_cmac(key, b, 9, m); if (flip >= 0) m[flip / 8] ^= (uint8_t)(1 << flip % 8);
  int k = sprintf(l, "%s ", name); for (int i = 0; i < 8; i++) k += sprintf(l + k, "%02X", m[i]); return say(l); }
#define PERMIT(f) cmd("PERMIT", LK_CMD_PERMIT, KP, f)
#define FREE(f) cmd("FREE", LK_CMD_FACTORY, KF, f)
static void det(void) { anv_serial(&nv, t, 1, -1, 0, ans); t += 1000; }
static void fresh(int keys) { memset(F, 0xFF, sizeof F); left = -1; if (keys) { NvKeys k; memcpy(k.permit, KP, 16); memcpy(k.factory, KF, 16); nv_save(&IO, NV_KEYS, 1, &k, sizeof k); } begin(); go(1000, 1, 0, 0); app_new_program(&a, PRG_COTTON); go(1000, 1, 1, 0); det(); }   // begin 은 한 번 시작까지 함 -> 새 코스로 대기부터
static int hx(const char* h, uint8_t* o) { int k = 0; for (; h[0] && h[1]; h += 2, k++) { unsigned v; sscanf(h, "%2x", &v); o[k] = (uint8_t)v; } return k; }
int main(void) {
  { /* RFC 4493 의 네 예와 FIPS-197 */ static const char* M = "6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e5130c81c46a35ce411e5fbc1191a0a52eff69f2445df4f9b17ad2b417be66c3710"; static const struct { int n; const char* c; } T[] = {{0, "bb1d6929e95937287fa37d129b756746"}, {16, "070a16b46b4d4144f79bdd9dd04a287c"}, {40, "dfa66747de9ae63030ca32611497c827"}, {64, "51f0bebf7e3b9d92fc49741779363cfe"}};
    uint8_t k[16], m[64], c[16], w2[16]; hx("2b7e151628aed2a6abf7158809cf4f3c", k); hx(M, m); int e = 0; for (int i = 0; i < 4; i++) { aes_cmac(k, m, (uint16_t)T[i].n, c); hx(T[i].c, w2); e += memcmp(c, w2, 16) != 0; } ck("AES-CMAC: RFC 4493 의 예 4개", 0, !e);
    hx("000102030405060708090a0b0c0d0e0f", k); hx("00112233445566778899aabbccddeeff", m); hx("69c4e0d86a7b0430d8cdb78070b4c55a", w2); aes128(k, m, c); ck("AES-128: FIPS-197 의 예", 0, !memcmp(c, w2, 16)); }
#define START go(3000, 1, 0, 0); go(1000, 1, 1, 0); go(300, 1, 1, 1)
  rxfirst = loose = 0; t = 1000;
  fresh(1); go(2000, 1, 1, 0); ck("빈 기판: 대기 화면 E53", 0, code_show(o.hp.error, o.hp.err_detail, 0, 0, 0, 0, 0, 0, 0, 0) == 53); int ran = 0; START; for (int i = 0; i < 300; i++) { go(1000, 1, 1, 0); ran |= o.hp.comp; } ck("  5분 동안 압축기 0, 송풍은 돎", 0, !ran && o.hp.fan_pct);
  /* 시리얼 */
  fresh(1); ck("상태 읽기", 0, !strncmp(say("LOCK?"), "LOCK A=BLANK B=BLANK F=0 P=0", 28) && strstr(ans, " E53 C1 H0\r\n")); ck("모르는 명령", 0, !strcmp(say("HELLO"), "ERR 9\r\n")); ck("너무 긴 줄", 0, !strcmp(say("PERMIT 00112233445566778899"), "ERR 9\r\n")); ck("난수 없이 거부", 0, !strcmp(say("PERMIT 0011223344556677"), "ERR 1\r\n"));
  int acc = 0; for (int i = 0; i < 64; i++) { acc += strcmp(PERMIT(i), "ERR 1\r\n") != 0; if (i % 4 == 3) t += LK_FAIL_MS; } ck("답 한 비트 깨짐 64: 모두 거부", 0, !acc && !lk_heat_ok(&nv.lk)); t += LK_FAIL_MS;
  ck("공급사 열쇠로 FREE 거부", 0, !strcmp(cmd("FREE", LK_CMD_FACTORY, KP, -1), "ERR 1\r\n")); ck("공장 열쇠로 PERMIT 거부", 0, !strcmp(cmd("PERMIT", LK_CMD_PERMIT, KF, -1), "ERR 1\r\n")); ck("PERMIT", 0, !strcmp(PERMIT(-1), "OK\r\n") && strstr(say("LOCK?"), "P=1"));
  anv_serial(&nv, t, 0, -1, 0, ans); anv_serial(&nv, t, 1, 'L', 0, ans); ck("꽂은 뒤 1초는 답하지 않음", 0, !say("LOCK?")[0]); det();
  fresh(0); ck("열쇠가 없는 기판은 명령 거부", 0, !strcmp(PERMIT(-1), "ERR 1\r\n") && !strcmp(FREE(-1), "ERR 1\r\n"));
  { NvKeys k; memset(&k, 0, sizeof k); nv_save(&IO, NV_KEYS, 1, &k, sizeof k); uint8_t z[16] = {0}; ck("모두 0 인 열쇠 거부", 0, !strcmp(cmd("PERMIT", LK_CMD_PERMIT, z, -1), "ERR 1\r\n")); }
  /* 출하 순서 */
  fresh(1); ck("출하: 허가", 0, !strcmp(PERMIT(-1), "OK\r\n")); START; ran = 0; for (int i = 0; i < 200; i++) { go(1000, 1, 1, 0); ran |= o.hp.comp; } ck("  허가로 압축기 돎", 0, ran && o.hp.comp); go(3000, 1, 0, 0);
  ck("  안 잠김 쓰기", 0, !strcmp(FREE(-1), "OK\r\n")); go(60000, 0, 1, 0); go(2000, 1, 1, 0); det(); ck("  껐다 켠 뒤 읽기", 0, !strncmp(say("LOCK?"), "LOCK A=OK B=OK F=0 P=0", 22) && strstr(ans, " E0 C0 H0\r\n")); ck("  새 허가 거절", 0, !strcmp(PERMIT(-1), "ERR 2\r\n")); START; ran = 0; for (int i = 0; i < 200; i++) { go(1000, 1, 1, 0); ran |= o.hp.comp; } ck("  허가 없이 압축기 돎", 0, ran);
  fresh(1); START; go(10000, 1, 1, 0); PERMIT(-1); go(200000, 1, 1, 0); ck("송풍만으로 시작한 운전 도중에 허가하면 그 운전은 송풍만", 0, !o.hp.comp && o.hp.fan_pct);
  /* 허가가 30분에 끝나면 운전 중에도 멈춤 */
  fresh(1); PERMIT(-1); START; go(200000, 1, 1, 0); int on = o.hp.comp; go(1700000, 1, 1, 0); ck("허가 30분 뒤 압축기 정지", 0, on && !o.hp.comp && !lk_heat_ok(&nv.lk));
  /* 진짜 길: 드럼 출구 95 도 -> E50 판정 -> 같은 주기에 기록. 쓰는 모든 바이트에서 전원 끊김 */
  int un = 0, seen = 0, e53 = 0, cuts = 0, un0 = 0; for (long c = 0; ; c++) { fresh(1); FREE(-1); START; go(20000, 1, 1, 0); tdo = 95; left = -1; long w0 = writes; int k = 0; while (!hp_log.fire_lock && k++ < 200) { AppNv nb = nv; (void)nb; if (left < 0) left = c; step(1, 1, 0); if (!hp_log.fire_lock) left = -1; }
    if (left != 0) { step(1, 1, 0); step(1, 1, 0); step(1, 1, 0); }
    int done = left > 0; if (c == 0) ck("화재 판정과 같은 주기에 쓰기 시작", 0, hp_log.fire_lock && writes > w0); tdo = 30; memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); left = -1; anv_boot(&nv, &IO, 5); cuts++;
    if (hp_log.fire_lock) seen++; else if (!lk_heat_ok(&nv.lk)) e53++; else if (c) un++; else un0++; if (done) break; }
  printf("화재 잠금 쓰는 중 정전 %d 자리: 잠금 읽힘 %d, E53 %d, 풀림 %d (첫 바이트 전 %d)\n", cuts, seen, e53, un, un0); ck("화재 잠금 쓰는 중 정전: 풀림 0", 0, !un && un0 <= 1);
  /* QA 12-27: 가장 작은 유지 콘덴서 (100 uF, 허용차 -20 %, 노화 -20 % = 64 uF -> 21.4 ms, hold.cir) 로, 정전과 버스 단락을 함께. 판정 주기의 계산 5 ms 뒤에 쓰기 시작 */
  for (int fast = 0; fast < 2; fast++) { const double H = 21.4, CPU = 5; int nc = 0, u_after = 0, u_before = 0, blk = 0; double first = 1e9, last = -1e9;
    for (double tc = fast ? -60 : -6000; tc < 1600; tc += tc < -60 ? 200 : tc < 12 ? .5 : 40) { fresh(1); FREE(-1); START; go(20000, 1, 1, 0); tdo = fast ? 60 : 78; go(3000, 1, 1, 0); int k = 0; double tj = fast ? 1000 : 6000 + 50;   /* 판정 시각 (아래에서 확인) */
      double td = tj + tc + H; int dead = 0, judged = 0; double now = 0; for (; !dead && now < tj + 2000; now += 50, k++) { tdo = fast ? (now >= tj ? 95 : 60) : 78 + 2.0f * (float)(now / 1000); busx = now >= tj + tc; if (td <= now) break; tleft = td - now - CPU; if (tleft <= 0) { dead = 1; break; } step(1, 1, 0); dead = tleft <= 0.0; if (hp_log.fire_lock && !judged) { judged = 1; if (now > tj + .1 || now < tj - 50.1) blk++; } }
      tleft = -1; busx = 0; tdo = 30; memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); anv_boot(&nv, &IO, 5); nc++; if (!hp_log.fire_lock && lk_heat_ok(&nv.lk)) { if (tc >= 0) u_after++; else { u_before++; if (tc > last) last = tc; } } }
    printf("%s: 끊은 때 %d, 판정 뒤 끊김에서 풀림 %d, 판정 전 끊김에서 풀림 %d (판정 %.1f ms 전까지)\n", fast ? "한 주기에 60 -> 95 도" : "초당 2 도로 오름", nc, u_after, u_before, -last); ck(fast ? "정전+버스 단락 (갑자기): 판정 뒤 풀림 0" : "정전+버스 단락 (천천히): 판정 뒤 풀림 0", 0, !u_after && !blk && (fast ? last < -15 : last < -2000)); }
  /* 미리 쓴 표시: 식으면 지워지고 가열은 계속 됨. 표시만 있는 채 꺼지면 E53 */
  fresh(1); FREE(-1); START; go(200000, 1, 1, 0); tdo = 87; go(1000, 1, 1, 0); ck("85 도 넘으면 표시를 미리 씀, 운전은 그대로", 0, F[NV_HOT_OFF] == 0 && o.hp.comp && lk_heat_ok(&nv.lk) && !hp_log.fire_lock); long w9 = writes; go(20000, 1, 1, 0); ck("  한 번만 씀", 0, writes == w9); tdo = 60; go(59000, 1, 1, 0); ck("  식은 지 1분 전에는 그대로", 0, F[NV_HOT_OFF] == 0); go(3000, 1, 1, 0); ck("  지워짐", 0, F[NV_HOT_OFF] == 0xFF);
  tdo = 87; go(1000, 1, 1, 0); { AppNv x; anv_boot(&x, &IO, 5); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); AppNv keepnv = nv; AppNv y; anv_boot(&y, &IO, 5); ck("  표시만 남은 채 꺼지면 E50 잠금 (E53 아님), 까닭 4", 0, hp_log.fire_lock && safe_log.fire_why == FW_MARK && !lk_heat_ok(&y.lk) && !lk_code(&y.lk)); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); nv = keepnv; (void)x; } tdo = 95; go(1000, 1, 1, 0); tdo = 30; go(120000, 1, 1, 0); { AppNv x; anv_boot(&x, &IO, 5); ck("  화재로 이어지면 기록은 E50 하나, 깨짐 표시 없음", 0, x.lk.st == NV_OK && x.lk.have.fire_lock && !x.lk.have.lost); }
  /* 홀 신호선 단락, 서비스 입력 보기 */
  { AppIn i2; memset(&i2, 0, sizeof i2); char s2[3]; int e = 0; uint8_t* v[5] = {&i2.filter_in, &i2.sump_hi, &i2.tank_full, &i2.door_a, &i2.door_b}; for (uint8_t x = 0, y = 0; y < 5; y++, x = svi_next(x)) { svi_text(x, &i2, s2); e += s2[0] != "FLtAb"[y] || s2[1] != '0'; *v[y] = 1; svi_text(x, &i2, s2); e += s2[1] != '1'; } i2.filter_in = 255; svi_text(0, &i2, s2); e += s2[1] != '0'; ck("서비스 입력 보기 F L t A b", 0, !e); }
  fresh(1); FREE(-1); hl = HL_FLOAT; go(70000, 1, 1, 0); ck("플로트 선 단락: 시작 전 E21", 0, o.hall_short && code_show(o.hp.error, o.hp.err_detail, 0, 0, 0, 0, 0, 0, 0, 0) == 21); hl = HL_FILTER; fresh(1); FREE(-1); go(1000, 1, 1, 0); ck("필터 선 단락: 스위치 고장 기록", 0, hp_log.reed_fault && o.hall_short); hl = 0;
  /* 지우기가 최대 시간 (262 ms) 걸려도 통신 끊김으로 잘못 보지 않음: 한 시간 운전, 운전 중 다른 잠금을 쓸 때, 끝난 뒤 기록을 쓸 때 */
  fresh(1); FREE(-1); START; slow = 1; { int e46 = 0; uint32_t mx = 0; for (int i = 0; i < 72000; i++) { uint32_t t1 = t; if (i == 60000) hp_log.comp_lock = 1; if (i == 70000) { app_new_program(&a, PRG_COTTON); } step(1, i < 70100, 0); if (t - t1 > mx) mx = t - t1; e46 += o.hp.err_detail == 46; } printf("가장 긴 제어 멈춤 %u ms, E46 %d\n", mx, e46); ck("플래시를 쓰는 동안 E46 헛알림 없음", 0, !e46 && mx > 500); } slow = 0;
  /* 온도 퓨즈와 권선 온도를 앱 전체로 */
  { fresh(1); FREE(-1); START; go(200000, 1, 1, 0); ck("권선·퓨즈가 있는 판: 정상 운전", 0, o.hp.comp); tcox = 1; go(1000, 1, 1, 0); go(2000, 1, 1, 0); ck("퓨즈 끊김: E50 c05, 모두 꺼짐", 0, hp_log.fire_lock && safe_log.fire_why == FW_TCO && !o.hp.comp && !o.hp.fan_pct && code_show(o.hp.error, o.hp.err_detail, 0, 0, 0, 0, 0, 0, 0, 0) == 50); det(); ck("  콘솔이 까닭 5 를 읽음", 0, strstr(say("LOCK?"), " E50 C5 H0\r\n") != 0); go(60000, 0, 1, 0); go(2000, 1, 0, 0); ck("  정전 뒤 문을 열어도 E50 (E44·H60 아님)", 0, code_show(o.hp.error, o.hp.err_detail, 0, 0, 0, 0, 0, 0, 0, 0) == 50); tcox = 0;
    fresh(1); FREE(-1); START; go(20000, 1, 1, 0); tw = 145; go(1000, 1, 1, 0); ck("권선 145 도: E25, 까닭 과열", 0, o.hp.err_detail == 25 && safe_log.wind_why == WW_HOT && !hp_log.fire_lock); tw = -300; fresh(1); FREE(-1); START; go(2000, 1, 1, 0); ck("권선 센서 끊김: 시작 안 함 E25, 까닭 끊김", 0, o.hp.err_detail == 25 && safe_log.wind_why == WW_OPEN && !o.hp.fan_pct); tw = 40;
    fresh(1); FREE(-1); START; go(20000, 1, 1, 0); tdo = 92; go(200, 1, 1, 0); ck("펌웨어 90 도 판정: c01", 0, hp_log.fire_lock && safe_log.fire_why == FW_HOT); tdo = 35; }
  { fresh(1); FREE(-1); START; go(20000, 1, 1, 0); tdo = 87; go(1000, 1, 1, 0); det(); ck("85 도 넘은 흔적을 콘솔이 읽음", 0, strstr(say("LOCK?"), " H1\r\n") != 0); tdo = 35;
    fresh(1); FREE(-1); go(3000, 1, 0, 0); F[NV_PLACE[NV_LOCK].off + 20] ^= 1; go(60000, 0, 1, 0); go(3000, 1, 0, 0); det(); ck("깨진 기록: 콘솔에 C7 H0", 0, strstr(say("LOCK?"), " E50 C7 H0\r\n") != 0); go(60000, 0, 1, 0); go(3000, 1, 0, 0); det(); ck("  껐다 켜도 C7", 0, strstr(say("LOCK?"), " E50 C7 H0\r\n") != 0); hp_service_clear_fire(); go(3000, 1, 0, 0); ck("  E50 을 푼 뒤 E53 C7", 0, strstr(say("LOCK?"), " E53 C7 H0\r\n") != 0); }
  { /* QA 12-27: 되풀이 횟수는 정전에도 남음. 식히는 동안 바로 플러그를 뽑음 */
    fresh(1); FREE(-1); for (int k = 0; k < 2; k++) { hp_log.comp_end_run++; hp_comp_rep_check(); go(50, 1, 1, 0); go(60000, 0, 1, 0); go(3000, 1, 1, 0); } ck("E37 두 번, 매번 바로 정전: 2 로 남음, 아직 안 잠김", 0, hp_log.comp_end_run == 2 && !hp_log.comp_lock);
    hp_log.comp_end_run++; hp_comp_rep_check(); go(50, 1, 1, 0); go(60000, 0, 1, 0); go(3000, 1, 1, 0); ck("  한 번 더: 잠김, 정전 뒤에도", 0, hp_log.comp_end_run >= 3 && hp_log.comp_lock); hp_service_clear_comp(); go(3000, 1, 0, 0); go(60000, 0, 1, 0); go(3000, 1, 0, 0); ck("  기사가 풀면 0 이고 정전 뒤에도 0", 0, !hp_log.comp_end_run && !hp_log.comp_lock);
    fresh(1); FREE(-1); int seen = 0; for (int k = 0; k < 3; k++) { START; for (int i = 0; i < 90 && hp_log.comp_end_run <= k; i++) { go(30000, 1, 1, 0); if (hp_log.comp_end_run <= k) ocp = 1; go(100, 1, 1, 0); } seen += hp_log.comp_end_run == k + 1 && hp_log.comp_lock == (k == 2) && o.hp.state != ST_DONE; go(60000, 0, 1, 0); go(3000, 1, 0, 0); seen += hp_log.comp_end_run == k + 1; go(600000, 1, 0, 0); app_new_program(&a, PRG_COTTON); } ck("실제 길 (QA): 순간 과전류 -> E37, 식는 도중 정전, 세 번째에 잠김", 0, seen == 6 && hp_log.comp_lock); { START; int r = 0; for (int i = 0; i < 300; i++) { go(1000, 1, 1, 0); r |= o.hp.comp; } ck("  잠긴 뒤 압축기 0", 0, !r); }
    fresh(1); FREE(-1); hp_log.comp_end_run = 2; go(3000, 1, 0, 0); F[NV_RUN_OFF + 2] = run_bad; go(60000, 0, 1, 0); go(3000, 1, 0, 0); ck("쓰다 만 바이트: 큰 쪽 (잠김)", 0, hp_log.comp_end_run == 3 && hp_log.comp_lock);
    /* 켜는 순서 (설계 rl78_boot.c): 순서가 바뀌거나 한 줄이 빠지면 걸림 */
    { fresh(1); FREE(-1); go(1000, 1, 0, 0); tdo = 95; go(3000, 1, 0, 0); tdo = 35; const int lk = hp_log.fire_lock; static uint8_t K[sizeof F]; memcpy(K, F, sizeof F);
      memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); memset(&nv, 0, sizeof nv); app_set_nv(NULL); memset(&o, 0, sizeof o); rl78_boot(&a, &nv, &IO, 5, PRG_COTTON, RG_NA);
      ck("켤 때 순서: 기록을 먼저 읽고 앱을 시작함 (첫 주기 전에 E50 정지)", 0, lk && hp_log.fire_lock && a.m.c.state == ST_FAULT && a.m.c.error == ERR_FIRE); ck("켤 때 순서: 지역이 앱 시작 뒤에 남음", 0, a.region == RG_NA);
      fresh(1); FREE(-1); go(1000, 1, 0, 0); memset(&hp_log, 0, sizeof hp_log); app_set_nv(NULL); rl78_boot(&a, &nv, &IO, 5, PRG_COTTON, RG_EU); memset(&o, 0, sizeof o); memcpy(K, F, sizeof F); tdo = 87; go(500, 1, 0, 0); tdo = 35; ck("켤 때 순서: 저장 층이 앱에 이어짐 (85 °C 표시가 플래시에 써짐)", 0, memcmp(K, F, sizeof F) != 0); }
    /* E54 온도 센서 바꿔 꽂힘 (QA·서비스 12-27) */
#define PLUG(x, y, z) do { pm[0] = x; pm[1] = y; pm[2] = z; } while (0)
#define SH code_show(o.hp.error, o.hp.err_detail, o.hp.state == ST_FAULT, 0, 0, 0, 0, o.hp.blow_only, 0, 0)
#define IDLE0 do { uni = NAN; f3 = 0; fresh(1); FREE(-1); go(1000, 1, 0, 0); uni = 25; } while (0)
    { static const int P[][4] = {{1, 0, 2, 4}, {2, 1, 0, 4}, {0, 2, 1, 4}, {1, 2, 0, 4}, {2, 0, 1, 4}, {1, 1, 2, 1}, {0, 0, 2, 2}, {0, 1, 0, 3}, {0, 1, 1, 3}}; int e = 0; static const int TT[] = {-5, 8, 25, 43};
      for (int i = 0; i < 9; i++) for (int j = 0; j < 4; j++) { IDLE0; uni = TT[j]; PLUG(P[i][0], P[i][1], P[i][2]); f3 = 1; go(P[i][3] == 3 ? 605000 : 5000, 1, 0, 0); int s1 = SH, c1 = o.ntc_mix, run = 0; START; for (int k = 0; k < 60; k++) { go(1000, 1, 1, 0); run |= o.hp.comp || o.hp.fan_pct || o.hp.drum_dir; } const int bad2 = s1 != 54 || c1 != P[i][3] || run || SH != 54 || hp_log.fire_lock; e += bad2; if (bad2 && getenv("DBG")) printf("P%d T%d show %d c%d run %d show %d err %d fire %d\n", i, TT[j], s1, c1, run, SH, a.m.c.err_detail, hp_log.fire_lock); } ck("바꿔 꽂힘 9가지 x 4 온도: E54, 까닭, 시작 거부, 헛 E50·E25 없음", 0, !e);
      IDLE0; PLUG(1, 0, 2); f3 = 1; go(5000, 1, 0, 0); PLUG(0, 1, 2); go(4000, 1, 0, 0); ck("맞게 꽂으면 저절로 사라짐", 0, SH == 0 && hp_log.ntc_ok); START; int r = 0; for (int k = 0; k < 300; k++) { go(1000, 1, 1, 0); r |= o.hp.comp; } ck("  그 뒤 정상 운전", 0, r);
      IDLE0; PLUG(1, 0, 2); f3 = 1; go(5000, 1, 0, 0); tcox = 1; go(2000, 1, 0, 0); ck("바꿔 꽂힌 채 온도 퓨즈 끊김: E50 이 먼저", 0, SH == 50 && hp_log.fire_lock); tcox = 0; PLUG(0, 1, 2);
      IDLE0; f3 = 1; go(5000, 1, 0, 0); ck("확인됨", 0, hp_log.ntc_ok); uni = NAN; tdo = 70; go(60000, 0, 0, 0); go(3000, 1, 0, 0); ck("뜨거운 제품을 다시 켬: E54 없음", 0, SH != 54); START; r = 0; for (int k = 0; k < 400; k++) { go(1000, 1, 1, 0); r |= o.hp.comp; } ck("  운전됨", 0, r); tdo = 35;
      IDLE0; f3 = 1; go(5000, 1, 0, 0); lv = 1; go(1000, 1, 0, 0); lv = 0; uni = NAN; go(3000, 1, 0, 0); ck("서비스 끝, 제품이 데워짐: 확인 못 함 c05", 0, SH == 54 && o.ntc_mix == NM_WAIT); go(60000, 0, 0, 0); go(3000, 1, 0, 0); ck("  정전 뒤에도 c05", 0, o.ntc_mix == NM_WAIT);
      START; r = 0; for (int k = 0; k < 120; k++) { go(1000, 1, 1, 0); r |= o.hp.comp; } ck("  시작하면 송풍만", 0, !r && o.hp.fan_pct); uni = 25; go(10000, 1, 1, 0); ck("  고르게 식으면 확인되고 풀림", 0, hp_log.ntc_ok && !o.ntc_mix);
      IDLE0; f3 = 1; lv = 1; go(1000, 1, 0, 0); lv = 0; uni = NAN; go(200, 1, 0, 0); hp_log.leak = 1; go(1000, 1, 0, 0); ck("누설 의심이 있으면 E54 를 안 보임 (E31 먼저)", 0, SH != 54); hp_log.leak = 0;
      uni = NAN; f3 = 0; PLUG(0, 1, 2); tdo = 35; }
    /* 의심 표시 (QA 12-27): 판정 도중 뽑기 */
    { static const int W[] = {50, 200, 500, 700, 5000, 60000, 170000}; int bad1 = 0; for (int w = 0; w < 7; w++) { fresh(1); FREE(-1); int k = 0; for (; k < 3; k++) { START; int i = 0; for (; i < 1200 && !(phys && t - t_run > 20000); i++) go(500, 1, 1, 0); ocp = 1; go(100, 1, 1, 0); for (i = 0; i < 40 && phys; i++) go(50, 1, 1, 0); go(W[w], 1, 1, 0); const int e = hp_log.comp_end_run; go(60000, 0, 1, 0); go(3000, 1, 0, 0); if (hp_log.comp_end_run != k + 1 || hp_log.comp_lock != (k == 2)) { bad1++; if (getenv("DBG")) printf("w%d k%d end %d->%d lock %d phys %d\n", W[w], k, e, hp_log.comp_end_run, hp_log.comp_lock, phys); } go(300000, 1, 0, 0); app_new_program(&a, PRG_COTTON); } START; int r = 0; for (int i = 0; i < 300; i++) { go(1000, 1, 1, 0); r |= o.hp.comp; } bad1 += r; } ck("판정 도중 정전 3번 (멈춘 뒤 0.05초~170초 7가지): 매번 1 씩, 세 번째에 잠김, 압축기 0", 0, !bad1); }
    { int c1 = 0; fresh(1); FREE(-1); for (int k = 0; k < 40; k++) { START; go(k < 20 ? 5000 + k * 9000 : 400000 + k * 50, 1, 1, 0); go(60000, 0, 1, 0); go(3000, 1, 0, 0); c1 += hp_log.comp_end_run + hp_log.comp_sus; app_new_program(&a, PRG_COTTON); } ck("정상 운전 중 플러그 뽑기 40번: 하나도 안 셈", 0, !c1 && !hp_log.comp_lock); }
    { int c1 = 0; fresh(1); FREE(-1); for (int k = 0; k < 20; k++) { START; go(400000, 1, 1, 0); go(50 * (k % 7 + 1), 1, 0, 0); go(k & 1 ? 60000 : 50, k & 1 ? 0 : 1, 0, 0); go(3000, 1, 0, 0); c1 += hp_log.comp_end_run; app_new_program(&a, PRG_COTTON); go(1000, 1, 0, 0); } if (c1 && getenv("DBG")) printf("door %d\n", c1); ck("운전 중 문 열기 20번 (절반은 바로 정전): 안 셈", 0, !c1 && !hp_log.comp_lock); }
    { fresh(1); FREE(-1); for (int k = 0; k < 3; k++) { START; for (int i = 0; i < 1200 && !(phys && t - t_run > 20000); i++) go(500, 1, 1, 0); ocp = 1; go(5000, 1, 1, 0); app_new_program(&a, PRG_COTTON); go(1000, 1, 0, 0); } ck("전원은 두고 취소하고 다시 시작하기 3번: 역시 잠김", 0, hp_log.comp_lock); }
    { fresh(1); FREE(-1); START; for (int i = 0; i < 1200 && !(phys && t - t_run > 20000); i++) go(500, 1, 1, 0); ocp = 1; go(5000, 1, 1, 0); ck("한 번 멈춤: 의심", 0, hp_log.comp_sus && !hp_log.comp_end_run); go(1200000, 1, 1, 0); ck("  다시 10분 넘게 잘 돌면 의심이 지워짐", 0, phys && !hp_log.comp_sus); go(60000, 0, 1, 0); go(3000, 1, 0, 0); ck("  그 뒤 정전은 안 셈", 0, !hp_log.comp_end_run); }
    fresh(1); FREE(-1); int miss = 0, er0 = erases; for (int k = 0; k < 1200; k++) { hp_log.comp_end_run = (uint8_t)(1 + (k & 1)); go(50, 1, 0, 0); go(100, 1, 0, 0); if (k % 37 == 0) { const uint8_t v = hp_log.comp_end_run; go(60000, 0, 1, 0); miss += hp_log.comp_end_run != v; go(200, 1, 0, 0); } } printf("횟수 1,200 번 바꿈: 틀림 %d, 지우기 %d\n", miss, erases - er0); ck("블록을 넘어가도 맞음", 0, !miss); hp_log.comp_end_run = 0; }
  /* 운전 기록 */
  fresh(1); FREE(-1); START; go(700000, 1, 1, 0); hp_log.leak_n = 7; long w1 = writes; go(3600000, 1, 1, 0); printf("한 시간 운전에 플래시 호출 %ld\n", writes - w1); ck("운전 중에는 플래시를 안 건드림", 0, writes == w1); go(3000, 1, 0, 0); app_new_program(&a, PRG_COTTON); go(1000, 1, 0, 0); go(60000, 0, 1, 0); go(1000, 1, 1, 0); ck("껐다 켜도 횟수 남음", 0, hp_log.leak_n == 7);
  printf("저장 층 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
