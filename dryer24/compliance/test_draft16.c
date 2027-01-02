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
static void step(int mains, int door, int btn) { AppIn in; memset(&in, 0, sizeof in); in.t_ms = t; in.delay_min = g_delay; in.panel_fit = g_pf; in.panel_new = g_pn; in.st_level = g_st; in.remote_req = g_rem; in.arm_remote_btn = g_arm; in.wifi_set = g_wifi; in.delay_local = g_dloc; in.arm_sched_btn = g_sarm; g_sarm = 0; g_delay = 0; g_rem = 0; g_arm = 0; g_wifi = 0; static uint8_t f[LINK_LEN]; const float Emax = .5f * 660e-6f * 380 * 380, Em = .5f * 660e-6f * 200 * 200, Eo = .5f * 660e-6f * 60 * 60;
  noff = mains ? 0 : noff + 50; int run = vf > 10 && (o.hp.fan_pct || o.hp.drum_dir); if (mains) E = Emax; else E -= (run && E > Em ? 700.f : 4.f) * .05f; if (E < 0) E = 0;
  if (E < Eo && !mains) { app_init(&a, PRG_COTTON); memset(&o, 0, sizeof o); q = 0; vf = vc = w = 0; resets++; comp(0, 0); t += 50; return; }   // 제어 전원도 꺼짐
  int mot = vf > 10 && E > Em && !(rxfirst && noff > 500); in.door_a = in.door_b = (uint8_t)door; in.start_btn = (uint8_t)btn; in.hp_switch_ok = 1; in.filter_in = 255;
  in.cmp_fire = o.safe.tst_fire; tfire = in.cmp_fire ? tfire + 50 : 0; if (!door || o.safe.latch_clr || tfire >= 1200) q = 0; else if (btn && !pb) q = 1; pb = (uint8_t)btn; in.latch_q = q;
  int sup = !(loose && noff > 200); uint8_t e1 = sup && door && q && !in.cmp_fire, e2 = e1 && !o.safe.tst_hps; vf = e1 ? 15 : vf * .43f; vc = e2 ? 15 : vc * .43f;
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
int main(void){ rxfirst=loose=0; t=1000; int m;
  // 1) E50 뒤 정전 복귀, 방열판 85 °C
  ths=85; ready(); go(200,1,1,1); go(300000,1,1,0); tdo=95; go(1000,1,1,0); printf("E50 state%d code%d ipm%d bad%d stop_n%d\n",o.hp.state,app_code(&o),o.hp.ipm_fan_pct,hp_log.ipm_bad,hp_log.ipm_stop_n); tdo=40;
  m=0; for(int k=0;k<72000;k++){step(1,1,0); m|=moved||o.hp.ipm_fan_pct||o.hp.aux_fan;} printf(" 1h 움직임 %d code%d spk%d buz%d ipm_bad%d\n",m,app_code(&o),o.spk,o.buz,hp_log.ipm_bad);
  app_init(&a,PRG_COTTON); memset(&o,0,sizeof o); m=0; for(int k=0;k<12000;k++){step(1,1,(k%400)<4); m|=moved||o.hp.ipm_fan_pct||o.hp.aux_fan;} printf(" 다시 켬·시작 누름 10분 움직임 %d code%d fire_lock%d\n",m,app_code(&o),hp_log.fire_lock);
  ths=55; tdo=40;
  // 2) 구김 방지 중 조작 기판 끊김
  for(int q3=0;q3<2;q3++){ ready(); hp_crease(1); a.m.c.state=ST_CREASE; go(1000,1,1,0); printf("구김 방지 state%d",o.hp.state); g_pn=q3?0:1; int mv=0; uint32_t last=0,t0=t; for(int k=0;k<20*60*60;k++){step(1,1,0); if(moved){mv++; last=t-t0;}} printf(" 끊김%d: 1시간 움직인 50ms 칸 %d, 마지막 %u s, state%d pan%d code%d\n",q3,mv,last/1000,o.hp.state,o.pan_lost,app_code(&o)); g_pn=1; }
  // 3) E47 남음: 정상 운전 뒤, 예약
  ready(); hp_log.hall_bad=hp_log.hall_todo=1; hp_log.hall_n=1; for(int r=0;r<3;r++){ go(200,1,1,1); go(40u*60000u,1,1,0); int s0=o.hp.state; go(300,1,0,0); go(45u*60000u,1,0,0); go(3000,1,1,0); printf("E47 운전%d state%d bad%d todo%d n%d\n",r+1,s0,hp_log.hall_bad,hp_log.hall_todo,hp_log.hall_n);} 
  g_dloc=1; g_delay=30; go(50,1,1,0); g_delay=0; go(200,1,1,0); printf(" 예약 %d\n",o.delay_on); go(200,1,1,1); go(5000,1,1,0); printf(" 본체 시작 state%d\n",o.hp.state);
  app_init(&a,PRG_COTTON); memset(&o,0,sizeof o); go(2000,1,1,0); printf(" 정전 뒤 code%d bad%d hall_on\n",app_code(&o),hp_log.hall_bad);
  // 4) 끊긴 뒤 돌아옴: 저절로 다시 안 돎, 시작은 됨
  ready(); go(200,1,1,1); go(200000,1,1,0); g_pn=0; go(12000,1,1,0); printf("끊김 12s state%d code%d det%d\n",o.hp.state,app_code(&o),o.hp.err_detail); g_pn=1; go(60u*60000u,1,1,0); m=go(30u*60000u,1,1,0); printf(" 돌아온 뒤 30분 움직임%d state%d code%d\n",m,o.hp.state,app_code(&o)); go(200,1,1,1); go(5000,1,1,0); printf(" 첫 누름 state%d\n",o.hp.state); go(200,1,1,1); go(5000,1,1,0); printf(" 둘째 누름 state%d\n",o.hp.state);
  // 5) 깜빡이는 끊김: 9초마다 한 묶음
  ready(); go(200,1,1,1); go(60000,1,1,0); for(int k=0;k<120;k++){g_pn=0; go(9000,1,1,0); g_pn=1; go(50,1,1,0);} printf("9초마다 한 묶음 18분 state%d pan_n%d lost%d\n",o.hp.state,hp_log.pan_n,o.pan_lost);
  // 6) 끊긴 동안 문 열기
  g_pn=0; go(5000,1,1,0); m=go(1000,1,0,0); m=go(5000,1,0,0); printf("끊긴 5초 문 엶 움직임%d\n",m);}
