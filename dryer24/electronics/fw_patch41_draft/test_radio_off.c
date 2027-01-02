// 무선 없는 제품 (HP_RADIO 0), 조작 기판 소식 끊김, 읽기 메뉴와 서비스 파일 (전장 41판 초안 16, 인증 241·242절). 전원·모터 모형은 test_power_app.c 의 것
#include "rl78_app.h"
#include "ntc_plant.h"
#include "ntc_conv.h"
#include "codes.h"
#include "hp_region.h"
#include "panel_cmd.h"
#include "read_menu.h"
#include <stdlib.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "rx_model.h"   // 모터 모형과 RX26T 의 실제 판단 코드 (QA R45)
static float inv(float T, int d) { float lo = 0.011f, hi = 0.969f; for (int i = 0; i < 40; i++) { float m = (lo + hi) / 2; if ((d ? ntc_dis_c(m) : ntc_c(m)) > T) lo = m; else hi = m; } return (lo + hi) / 2; }
static int n, bad; static void ck(const char* s, uint32_t d, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (끊김 %u ms)\n", s, d); } }
static float ths = 55; static uint8_t g_pf = 1, g_pn = 1; static float tamb = 23; static uint16_t g_delay; static uint8_t g_st, g_rem, g_arm, g_wifi, g_dloc, g_sarm; static App a; static AppOut o; static float w, th, fan, vf, vc, E; static uint8_t q, pb, sq; static uint32_t t, tfire, noff; static int rxfirst, loose, moved, resets; static int phys, early, stops, trip; static uint32_t t_off, t_run; static float tdo = 35;
static void comp(int alive, int mains) { int r = 0; if (!alive) rx_reset(); else r = rx_50ms(o.hp.comp ? o.hp.comp_hz : 0, mains ? 230.f : 0.f, vc, sqrtf(2 * E / 660e-6f), 1);
  if (r && !phys) { if (t_off && t - t_off < 180000u) early++; t_run = t; } if (!r && phys) { t_off = t ? t : 1; stops++; } phys = r; }
#include "cal_store.h"
static uint8_t EE[0x2000], g_hps; static void er(uint16_t x, void* p, uint16_t n) { memcpy(p, EE + x, n); } static uint8_t ee(uint16_t x) { memset(EE + (x & 0xFF00), 0xFF, 256); return 1; } static uint8_t ew(uint16_t x, const void* p, uint16_t n) { memcpy(EE + x, p, n); return 1; } const NvIo CIO = { er, ee, ew };
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; in.delay_min = g_delay; in.panel_fit = g_pf; in.panel_new = g_pn; in.st_level = g_st; in.remote_req = g_rem; in.arm_remote_btn = g_arm; in.wifi_set = g_wifi; in.delay_local = g_dloc; in.arm_sched_btn = g_sarm; g_sarm = 0; g_delay = 0; g_rem = 0; g_arm = 0; g_wifi = 0; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.hp_switch_ok = !g_hps; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps && !g_hps; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
  float tg = mot && o.hp.drum_dir ? 46.f : 0; w += tg - w > 2.3f ? 2.3f : tg - w < -2.3f ? -2.3f : tg - w; float p = th; th += w / 60.f * .05f * 2.f; if (floorf(th) != floorf(p)) { in.hall_new = 1; in.hall_ms = t; }
  fan += ((mot ? 28.f * o.hp.fan_pct : 0) - fan) * .03f; if (rx_frame(f, &sq, t, o.hp.comp ? o.hp.comp_hz : 0, tg, w, mot ? 28.f * o.hp.fan_pct : 0, fan, mains ? 230.f : 0.f, vf, vc, ths) && !(rxfirst && noff > 500)) in.frame = f;
  in.moist_pct = 60; in.r_drum_in = inv(o.hp.comp ? 58 : 30, 0); in.r_fire = inv(tdo, 0); in.r_drum_out = pl_seat(NS_OUT, tdo); in.r_cond = inv(o.hp.comp ? 50 : 30, 0); in.r_dis = inv(o.hp.comp ? 70 : 40, 1); in.r_amb = inv(tamb, 0);
  app_step(&a, &in, &o); if (trip) mf = M_V15; trip = 0; comp(!(rxfirst && noff > 500), mains); moved = (o.hp.comp || o.hp.fan_pct || o.hp.drum_dir) && vf > 10; t += 50; }
static int go(uint32_t ms, int m, int d, int b) { int mv = 0; for (uint32_t k = 0; k < ms; k += 50) { step(m, d, b); mv |= moved; } return mv; }
static void begin(void) { memset(&a, 0, sizeof a); memset(&o, 0, sizeof o); memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); w = th = fan = vf = vc = 0; q = pb = 0; noff = tfire = 0; E = 47; resets = 0; rx_reset(); mf = M_OK; phys = early = stops = 0; t_off = 0; tdo = 35; app_init(&a, PRG_COTTON); }   /* 이 시험은 시작 누름 없이 대기에서 시작 */

static void ready(void) { begin(); app_set_region(&a, RG_KR); go(1000, 1, 1, 0); go(3000, 1, 0, 0); go(3000, 1, 1, 0); }
#include "read_fields.h"
#define OFF_HP(f) offsetof(HpLog, f), sizeof(((HpLog*)0)->f)
#define OFF_SF(f) offsetof(SafeLog, f), sizeof(((SafeLog*)0)->f)
#define OFF_LP(f) offsetof(LpRec, f), sizeof(((LpRec*)0)->f)
#define OFF_BD(f) offsetof(NvBoard, f), sizeof(((NvBoard*)0)->f)
enum { HP, SF, LP, BD };
#define X(s, n, f, ty, k) { s, OFF_##s(f), #f },
static const struct { int set; size_t off, sz; const char* nm; } C[] = { READ_FIELDS(X) };
static int cover(int set, size_t size) { static uint8_t u[2048]; memset(u, 0, sizeof u); for (unsigned i = 0; i < sizeof C / sizeof C[0]; i++) if (C[i].set == set) for (size_t k = 0; k < C[i].sz; k++) u[C[i].off + k]++;
  int badc = 0, gap = 0; for (size_t i = 0; i < size; i++) { if (u[i] > 1) badc++; if (!u[i]) gap++; else gap = 0; if (gap > 3) badc++; } return badc; }   // 겹침 0, 빈 자리는 줄 맞춤 (3 바이트) 까지
static RmSrc src; static uint32_t sum(void) { uint32_t h = 2166136261u; const uint16_t c = rm_count(&src, 1); RmItem i; for (uint16_t k = 0; k < c; k++) { rm_get(&src, 1, k, &i); h = (h ^ (uint32_t)i.k) * 16777619u; h = (h ^ i.no) * 16777619u; h = (h ^ i.fmt) * 16777619u; h = (h ^ (uint32_t)i.v) * 16777619u; } return h; }
int main(void) {
  rxfirst = loose = 0; t = 1000; int m;
  ck("기본은 무선 없음", 0, HP_RADIO == 0);
  // 1) 원격·Wi-Fi·앱 예약 허용은 어느 것도 안 받음. 본체 예약은 됨
  ready(); g_arm = g_sarm = 1; g_wifi = 1; go(200, 1, 1, 0); g_arm = g_sarm = 1; g_rem = 1; g_wifi = 1; m = go(2000, 1, 1, 0); ck("원격 시작 0", 0, !m && !o.remote_armed && !o.sched_armed && !o.wifi_on && o.hp.state != ST_RUN); g_arm = g_sarm = g_rem = g_wifi = 0;
  ready(); g_dloc = 0; g_delay = 30; go(50, 1, 1, 0); g_delay = 0; go(200, 1, 1, 1); go(200, 1, 1, 0); ck("본체 예약 됨", 0, o.delay_on); go(31u * 60000u, 1, 1, 0); ck("예약 끝에 운전", 0, o.hp.state == ST_RUN);
  // 2) 조작 기판 묶음을 아무 값으로 20만 번: 시작으로 이어지지 않음
  { PanelCtx x; memset(&x, 0, sizeof x); x.courses = PRG_N; int rs = 0, ok = 0, run = 0; srand(7); ready();
    for (int k = 0; k < 200000; k++) { uint8_t d[36]; for (int j = 0; j < 36; j++) d[j] = (uint8_t)rand(); x.idle = rand() & 1; x.remote_armed = rand() & 1; x.sched_armed = rand() & 1; x.held = rand() & 1; x.st_level = (uint8_t)(rand() % 3); x.hose_ok = rand() & 1; x.cal_waiting = rand() & 1;
      const uint8_t c = (uint8_t)rand(), L[] = { 0, 1, 2, 36 }, l = L[rand() & 3]; const uint8_t q2 = panel_cmd_ok(&x, k & 1 ? (uint8_t)(c % PC_END) : c, d, l); ok += q2; if (q2 && (k & 1 ? c % PC_END : c) == PC_REMOTE_START) rs++; }
    ck("아무 묶음: 원격 시작 0", 0, rs == 0 && ok > 0);
    for (int k = 0; k < 6000; k++) { g_arm = rand() & 1; g_sarm = rand() & 1; g_rem = rand() & 1; g_wifi = (uint8_t)(rand() % 3); g_delay = 0; step(1, 1, 0); run |= moved; } g_arm = g_sarm = g_rem = g_wifi = 0; ck("아무 입력 5분: 움직임 0", 0, !run); go(200, 1, 1, 1); go(60000, 1, 1, 0); ck("그 뒤 본체 시작은 됨", 0, o.hp.state == ST_RUN); }
  // 3) 조작 기판 소식 끊김
  ready(); g_pn = 0; go(4000, 1, 1, 0); m = 0; for (int k = 0; k < 4; k++) { step(1, 1, 1); m |= o.pan_beep; } go(10000, 1, 1, 0); ck("끊기면 새 시작 안 됨, 거절음", 0, m && o.pan_lost && o.hp.state != ST_RUN); g_pn = 1; go(200, 1, 1, 0); go(200, 1, 1, 1); go(60000, 1, 1, 0); ck("돌아오면 됨", 0, o.hp.state == ST_RUN && !o.pan_lost);
  g_pn = 0; go(2500, 1, 1, 0); g_pn = 1; go(100, 1, 1, 0); g_pn = 0; go(8000, 1, 1, 0); ck("8초 끊김은 이어 돎 (화면 칩이 다시 켜짐)", 0, o.hp.state == ST_RUN || o.hp.state == ST_CONFIRM); g_pn = 1; go(1000, 1, 1, 0);
  { int c0 = o.hp.comp; go(200000, 1, 1, 0); c0 |= o.hp.comp; g_pn = 0; { int e = 0; for (int k = 0; k < 240; k++) { step(1, 1, 0); e += o.pan_end; } ck("멈출 때 주 기판 소리 한 번", 0, e == 1); } ck("12초: 압축기 끔, 바람은 돎", 0, c0 && !o.hp.comp && o.hp.fan_pct > 0 && hp_log.pan_n == 1); go(40u * 60000u, 1, 1, 0); ck("식힌 뒤 멈춤", 0, o.hp.state == ST_FAULT && !o.hp.fan_pct && !o.hp.drum_dir && !o.hp.comp); g_pn = 1; go(200, 1, 1, 0); ck("돌아오면 59", 0, app_code(&o) == C_PANEL_LOST && hp_log.pan_n == 1);
    go(200, 1, 1, 1); go(3000, 1, 1, 0); ck("문을 안 열면 시작을 눌러도 안 돎", 0, o.hp.state == ST_FAULT && app_code(&o) == C_PANEL_LOST);
    g_pn = 0; go(4000, 1, 1, 0); go(3000, 1, 0, 0); m = !go(5000, 1, 1, 0) && o.hp.state == ST_FAULT; ck("끊긴 채 문을 여닫으면 안 풀림", 0, m);
    g_pn = 1; go(1000, 1, 1, 0); go(3000, 1, 0, 0); m = !go(60000, 1, 1, 0); ck("돌아온 뒤 문을 여닫으면 대기, 저절로 안 돎", 0, m && o.hp.state == ST_IDLE && app_code(&o) != C_PANEL_LOST && hp_log.pan_n == 1); go(200, 1, 1, 1); go(60000, 1, 1, 0); ck("  새로 누르면 돎", 0, o.hp.state == ST_RUN); }
  { int mv[2], st[2]; for (int v = 0; v < 2; v++) { ready(); hp_crease(1); a.m.c.state = ST_CREASE; go(500, 1, 1, 0); m = o.hp.state == ST_CREASE; g_pn = (uint8_t)!v; go(11000, 1, 1, 0); st[v] = m ? o.hp.state : -1; mv[v] = 0; for (int k = 0; k < 18000; k++) { step(1, 1, 0); mv[v] |= o.hp.fan_pct || o.hp.drum_dir; } g_pn = 1; } ck("구김 방지: 이어져 있으면 계속, 10초 끊기면 끝 (드럼·바람 0, 고장 번호 없음)", 0, st[0] == ST_CREASE && mv[0] && st[1] == ST_DONE && !mv[1] && o.hp.error == ERR_NONE); }
  ready(); g_dloc = 1; g_delay = 30; go(50, 1, 1, 0); g_delay = 0; go(200, 1, 1, 1); go(200, 1, 1, 0); m = o.delay_on; g_pn = 0; go(5000, 1, 1, 0); g_pn = 1; go(1000, 1, 1, 0); m &= !o.delay_on; m &= !go(40u * 60000u, 1, 1, 0); ck("예약 중 끊기면 예약이 지워지고 안 돎", 0, m);
  ready(); hp_log.fire_lock = 1; g_pn = 0; go(5000, 1, 1, 0); ck("끊겨도 E50 소리 둘 다", 0, o.spk && o.buz); g_pn = 1;
  ready(); g_pn = 0; hp_log.refc = 1; { int s2 = 0, b2 = 0; for (int k = 0; k < 100; k++) { step(1, 1, 0); s2 |= o.spk; b2 |= o.buz; } ck("끊겨도 E31 소리 둘 다", 0, s2 && b2); } g_pn = 1;
  g_pf = 0; ready(); g_pn = 0; go(200, 1, 1, 1); go(60000, 1, 1, 0);
  ck("시험 빌드에서 판에 없음", 0, o.hp.state == ST_RUN);
  g_pf = g_pn = 1;
  // 3b) E50 (QA 물음 01-01): 운전 중이든 식힘 송풍 중이든 송풍·드럼·압축기·보조 팬이 바로 멈추고 다시 안 돎
  ths = 85; ready(); go(200, 1, 1, 1); go(300000, 1, 1, 0); m = o.hp.fan_pct > 0 && o.hp.drum_dir && o.hp.ipm_fan_pct > 0; tdo = 95; int ms = 0; while (o.hp.state != ST_FAULT && ms < 5000) { step(1, 1, 0); ms += 50; } { int mv = 0; for (int k = 0; k < 24000; k++) { step(1, 1, 0); mv |= o.hp.fan_pct || o.hp.drum_dir || o.hp.comp || o.hp.aux_fan || o.hp.ipm_fan_pct || o.hp.ipm_fan; } printf("E50 까지 %d ms\n", ms); ck("E50: 20분 동안 바람·드럼·방열팬 0", 0, m && !mv && ms <= 200 && app_code(&o) == 50 && safe_log.fire_why); } tdo = 35;
  ready(); go(200, 1, 1, 1); go(300000, 1, 1, 0); hp_panel_lost(&a.m.c, t); go(3000, 1, 1, 0); m = o.hp.fan_pct > 0 && !o.hp.comp; tdo = 95; go(200, 1, 1, 0); ck("식힘 송풍 중 E50: 바로 멈춤", 0, m && !o.hp.fan_pct && !o.hp.drum_dir && app_code(&o) == 50); tdo = 35;
  // 4) 저장 칸이 빠짐없이 표에 있음
  ck("HpLog 칸 모두", 0, cover(HP, sizeof(HpLog)) == 0); ck("SafeLog 칸 모두", 0, cover(SF, sizeof(SafeLog)) == 0); ck("LpRec 칸 모두", 0, cover(LP, sizeof(LpRec)) == 0);
  // 5) 칸마다 값을 넣으면 화면 값이 달라짐 (뜻 없는 세 칸 제외)
  ready(); src.a = &a; src.o = &o; src.io = 0; { int miss = 0; for (unsigned i = 0; i < sizeof C / sizeof C[0]; i++) { if (C[i].set == BD || !strcmp(C[i].nm, "comp_rec_i") || !strcmp(C[i].nm, "rsv") || !strcmp(C[i].nm, "chk")) continue;
      if (!strcmp(C[i].nm, "hall_todo") || !strcmp(C[i].nm, "hall_n")) continue;   // r52: 아래에서 따로 (AppOut 을 거침)
      memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); memset(&a.lp.r, 0, sizeof a.lp.r); hp_log.last_end = 11; hp_log.amb_gap_n = hp_log.ipm_stop_n = hp_log.aux_stop_n = 1; hp_log.refrig_res = 3; o.region = !strncmp(C[i].nm, "wash", 4) ? RG_EU : RG_KR;   /* r82~r86 은 세척판만 */ const uint32_t h0 = sum();
      uint8_t* p = (C[i].set == HP ? (uint8_t*)&hp_log : C[i].set == SF ? (uint8_t*)&safe_log : (uint8_t*)&a.lp.r) + C[i].off; if (!strcmp(C[i].nm, "amb_gap_rest")) { const uint16_t v = 120; memcpy(p, &v, 2); } else if (C[i].sz == 4) { float v = 7.0f; memcpy(p, &v, 4); } else p[0] = 7; if (sum() == h0) { miss++; printf("안 보이는 칸: %s\n", C[i].nm); } } ck("값을 넣으면 모두 보임", 0, !miss); o.region = RG_KR; memset(&hp_log, 0, sizeof hp_log); { const uint32_t h0 = sum(); hp_log.wash_row = hp_log.wash_ok_n = hp_log.wash_bad = 7; ck("세척 없는 지역에서는 r82~r86 이 안 보임", 0, sum() == h0); } }
  // 6) 남은 번호 차례, 쪽 나누기, 시리얼
  memset(&hp_log, 0, sizeof hp_log); memset(&safe_log, 0, sizeof safe_log); memset(&a.lp.r, 0, sizeof a.lp.r); ready(); src.o = &o; src.a = &a; RmItem i; char p[6], s[64];
  rm_get(&src, 0, 0, &i); rm_page(&i, 0, p); ck("남은 것 없음 -", 0, i.no == 0 && !strcmp(p, " - "));
  hp_log.aux_bad = hp_log.hall_bad = hp_log.hall_todo = 1; hp_log.hall_n = 3; hp_log.refc = 1; { char q3[3][6]; for (int k = 0; k < 3; k++) { rm_get(&src, 0, (uint16_t)k, &i); rm_page(&i, 0, q3[k]); } ck("E31, E47, E27 차례", 0, !strcmp(q3[0], "E31") && !strcmp(q3[1], "E47") && !strcmp(q3[2], "E27")); } rm_get(&src, 0, 3, &i); ck("그다음 r29", 0, i.k == 'r' && i.no == 29);
  i.fmt = RMF_INT; i.v = 12345; m = rm_page(&i, 0, p) == 2 && !strcmp(p, " 12"); m &= rm_page(&i, 1, p) == 1 && !strcmp(p, "345"); m &= !rm_page(&i, 2, p); i.v = 1000; m &= rm_page(&i, 0, p) && !strcmp(p, "  1") && rm_page(&i, 1, p) && !strcmp(p, "000"); i.v = 253; i.fmt = RMF_T10; m &= rm_page(&i, 0, p) == 1 && !strcmp(p, "253"); i.v = 85; m &= rm_page(&i, 0, p) && !strcmp(p, "085"); i.v = -120; m &= rm_page(&i, 0, p) && !strcmp(p, "-99"); i.v = -5; m &= rm_page(&i, 0, p) && !strcmp(p, "-05"); i.fmt = RMF_TIME; i.v = 95; m &= rm_page(&i, 0, p) && !strcmp(p, "1:35"); i.v = 760; m &= rm_page(&i, 0, p) && strlen(p) < 6; ck("쪽 나누기", 0, m);
  hp_log.comp_rec_i = 2; hp_log.comp_rec[1].why = 9; hp_log.comp_rec[0].why = 4; { int a1 = 0, a2 = 0; for (uint16_t k = 0; rm_get(&src, 1, k, &i); k++) { if (i.k == 'd' && i.no == 76) a1 = i.v; if (i.k == 'd' && i.no == 80) a2 = i.v; } ck("멈춤 기록은 최근부터", 0, a1 == 9 && a2 == 4); }
  { const uint16_t c = rm_count(&src, 1); rm_get(&src, 1, (uint16_t)(c - 1), &i); ck("맨 끝은 항목 수", 0, i.k == 'L' && i.no == 99 && i.v == c - 1); ck("범위 밖은 없음", 0, !rm_get(&src, 1, c, &i)); rm_serial(&src, "LOG?", s); int q4; ck("LOG?", 0, sscanf(s, "LOG %d V41", &q4) == 1 && q4 == c); rm_serial(&src, "LOG 0", s); ck("LOG 0", 0, !strcmp(s, "LOG 0 r00 E31\r\n")); rm_serial(&src, "LOG 999", s); m = !strcmp(s, "ERR 5\r\n"); rm_serial(&src, "LOG x", s); m &= !strcmp(s, "ERR 9\r\n"); ck("LOG 틀린 번호", 0, m && !rm_serial(&src, "LOCK?", s)); }
  { HpLog h1 = hp_log; SafeLog s1 = safe_log; AppOut o1 = o; memset(&hp_log, 0x21, sizeof hp_log); memset(&safe_log, 0x21, sizeof safe_log); hp_log.comp_rec_i = 0; HpLog* g = &hp_log;
    g->fan_rpm_ref = g->fan_rpm_last = g->ref_drift_pct = g->fan_rpm_first = g->first_sum = g->hps_tc = g->hps_hz = g->amb_max = g->fan_ref_still = g->fan_cool_last = g->trip_shell = g->trip_dis = g->amb_gap = 20.f; g->fan_ref_cool = 2617.f; g->shell_max = 103.6f; g->amb_start = 25.3f; g->trip_amb = 8.5f; safe_log.wind_max = 120;
    static uint8_t seen[3][100]; memset(seen, 0, sizeof seen); int let = 1, dup = 0, up = 1, last = -1, val = 0, big = 0; for (uint16_t k = 0; rm_get(&src, 1, k, &i); k++) { const int l = i.k == 'r' ? 0 : i.k == 'd' ? 1 : i.k == 'L' ? 2 : -1; if (l < 0 || i.no > 99) { let = 0; continue; } if (l || i.no) { dup += seen[l][i.no]; seen[l][i.no] = 1; } up &= l * 100 + i.no >= last; last = l * 100 + i.no;
      if (l == 1 && i.no == 28) val += i.v == 262 && i.fmt == RMF_INT; if (l == 1 && i.no == 53) val += i.v == 104 && i.fmt == RMF_DEG; if (l == 1 && i.no == 23) val += i.v == 253 && i.fmt == RMF_T10; if (l == 1 && i.no == 56) val += i.v == 85 && i.fmt == RMF_T10; if (l == 2 && i.no == 86) val += i.v == 120 && i.fmt == RMF_DEG; big += i.v > 999; }
    int miss = 0; for (int q = 1; q <= 95; q++) miss += !seen[1][q]; for (int q = 61; q <= 87; q++) miss += !seen[2][q]; ck("글자는 r, d, L 셋만", 0, let); ck("번호 하나에 값 하나 (r00 만 여럿)", (uint32_t)dup, !dup); ck("번호는 커지는 차례", (uint32_t)last, up); ck("d01~d95, L61~L87 이 모두 나옴", (uint32_t)miss, !miss); ck("회전수 10 rpm, 온도 1 °C 와 0.1 °C", (uint32_t)val, val == 5); ck("둘째 값은 r80, r81", 0, seen[0][80] && seen[0][81]);
    hp_log = h1; safe_log = s1; o = o1; }
  { extern const NvIo CIO; CalRec r; memset(&r, 0, sizeof r); r.kind = CAL_FIELD; r.seq = 1; r.unit = 5; r.ke_gain = 1.012f; r.ref_cool = 2610; r.ref_still = 2400; r.rho_cool = 1.18f; r.rho_still = 1.2f; uint8_t f[CAL_LEN]; cal_pack(f, &r); const int w1 = nv_save(&CIO, NV_CAL, 1, f, CAL_LEN);
    int got[3][8]; for (int v = 0; v < 3; v++) { src.io = v ? &CIO : 0; src.ke_runs = v == 1 ? 4 : 0; src.ke_gain = .987f; if (v == 2) { r.kind = CAL_FACTORY; r.flow_gain = 1.03f; r.ke_gain = 0; cal_pack(f, &r); nv_save(&CIO, NV_CAL, 1, f, CAL_LEN); } for (int q = 0; q < 8; q++) got[v][q] = -9; for (uint16_t k = 0; rm_get(&src, 1, k, &i); k++) if (i.k == 'L' && i.no >= 10 && i.no < 18) got[v][i.no - 10] = i.fmt == RMF_NONE ? -1 : i.v; }
    static const int W[8] = { 2, 1012, 261, 240, 118, 120, 987, 4 }; int none = 1; for (int q = 0; q < 8; q++) none &= got[0][q] == -1 && got[2][q] == -1; ck("현장에서 잰 값 L10~L17", 0, w1 && !memcmp(W, got[1], sizeof W)); ck("없거나 공장 계수면 모두 -", 0, none); src.io = 0; src.ke_runs = 0; }
  { ready(); go(200, 1, 1, 1); go(300000, 1, 1, 0); m = o.hp.comp; a.m.c.state = ST_COOL; a.m.c.t_cool = t - 600000u; const uint32_t t0 = a.m.c.t_cool; tdo = 62; g_hps = 1; go(3000, 1, 1, 0); ck("식히던 중 고장이 나도 식힘 시간은 이어서 셈 (모두 20분)", 0, m && hp_log.hps_lock && o.hp.state == ST_COOL && a.m.c.t_cool == t0); go(600000, 1, 1, 0); ck("  20분에 바람이 멈춤 (드럼 출구가 안 식어도)", 0, o.hp.state == ST_FAULT && !o.hp.fan_pct); g_hps = 0; tdo = 35; }
  { HpLog h0 = hp_log; SafeLog s0 = safe_log; sum(); ck("읽어도 기록이 안 바뀜", 0, !memcmp(&h0, &hp_log, sizeof h0) && !memcmp(&s0, &safe_log, sizeof s0)); } ck("전체 기록은 유럽·영국만", 0, rm_all_region(RG_EU) && rm_all_region(RG_UK) && !rm_all_region(RG_KR) && !rm_all_region(RG_NA) && !rm_all_region(RG_AU) && !rm_all_region(255));
  printf("%d 가지, 불합격 %d\n", n, bad); return bad != 0; }
