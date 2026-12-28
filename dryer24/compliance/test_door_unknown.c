// 안전 회로 모형 + hp_safety.c + hp_ctrl.c 를 이어 고장을 하나씩 넣음. gcc -Wall -fsanitize=address,undefined test_safety.c hp_safety.c hp_ctrl.c -lm
#include "hp_safety.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#ifndef DT
#define DT 10   // ms
#endif
enum { OK, PF1, PF2, LQ1, LQ0, CLRN, CMP0, CMP1, FCLR, TSTF, TSTH, DA, DB, HPO, HPC, V1HI, V1LO, NTCO, NTCS, COMM, NF };
static const char* N[] = {"고장 없음", "P-FET 1 단락 (모두 안 꺼짐)", "P-FET 2 단락 (압축기 안 꺼짐)", "래치 1 고착", "래치 0 고착", "/CLR 끊김", "화재 비교기 안 넘어감", "화재 비교기 항상 넘어감", "화재 -> 래치 지움 선 끊김", "화재 시험 저항 끊김", "고압 시험 트랜지스터 끊김", "문 A 닫힘 고착", "문 B 닫힘 고착", "고압 스위치 열림", "고압 스위치 닫힘 고착", "15 V 읽기 항상 높음", "15 V 읽기 항상 0", "화재 NTC 단선", "화재 NTC 20 K 낮게 읽음", "두 MCU 통신 끊김"};
int U254; static HpCtrl c; static HpIn in, w; static HpOut o; static SafeIn s; static SafeOut so; static uint32_t t; static int F, vlo, noise, moved, bad;
static float vf, vc, tf; static uint8_t dr, btn, q, pb; static uint32_t tfire, wake;
static void step(void) {   
  t += DT; float dec = expf(-(float)DT / 60.0f);
  uint8_t A = F == DA ? 1 : dr, B = F == DB ? 1 : dr, D = A && B;
  uint8_t fire = F == CMP1 ? 1 : F == CMP0 ? 0 : ((so.tst_fire && F != TSTF) || (F == NTCO ? 0 : (F == NTCS ? tf - 20 : tf)) > 97);
  s.cmp_fire = fire;
  tfire = fire ? tfire + DT : 0;
  if ((!D && F != CLRN) || so.latch_clr || (tfire >= 1200 && F != FCLR)) q = 0; else if (D && ((btn && !pb) || noise)) q = 1;
  pb = btn; noise = 0; uint8_t Q = F == LQ1 ? 1 : F == LQ0 ? 0 : q;
  wake = so.standby ? 0 : wake + DT; uint8_t led = !so.standby;
  uint8_t e1 = F == PF1 ? 1 : D && Q && !fire && led, hs = F == HPO ? 0 : 1, e2 = e1 && (F == PF2 ? 1 : hs && !(so.tst_hps && F != TSTH));
  vf = e1 ? 15 : vf * dec; vc = e2 ? 15 : vc * dec;
  s.v15_fan = F == COMM ? NAN : F == V1HI ? 15 : F == V1LO || vlo ? 0 : vf; s.v15_comp = F == COMM ? NAN : vc; if (wake < 300) s.v15_fan = s.v15_comp = NAN; /* RX26T 가 자는 중 */ s.t_fire = F == NTCO ? NAN : F == NTCS ? tf - 20 : tf; s.latch_q = Q;
  in.door_closed = A; in.door2 = (B && U254) ? 254 : B; in.hp_switch_ok = hs; in.start_pressed = btn; in.t_ms = t; w = in; safe_step(&c, &w, &s, &so); hp_step(&c, &w, &o);
  if ((o.fan_pct || o.drum_dir) && vf > 10) moved = 1;
}
static void go(float sec) { for (int i = 0; i < sec * 1000 / DT; i++) step(); }
static void ck(const char* n, int ok) { if (!ok) bad++; printf("  %s %s\n", ok ? "합격" : "불합격", n); }
static void boot(int f) { F = f; memset(&safe_log, 0, sizeof safe_log); hp_log = (HpLog){0}; vf = vc = 0; q = pb = 0; tfire = 0; wake = 1000; s.hold = s.go = 0; memset(&so, 0, sizeof so); hp_param = HP_PARAM_7CC_PTS; hp_init(&c, 0); safe_init();
  in.filter_in = 1; in.tank_full = 0; in.moist_pct = 60; in.t_drum_in = 40; in.t_cond = 45; in.t_dis = 60; in.t_drum_out = tf = 30; in.t_hs = 50; in.t_amb = 23; in.v_in = 230; dr = 1; btn = 0; moved = 0; go(1); }
static void door(float sec) { dr = 0; go(sec); dr = 1; go(2); }
static void press(void) { btn = 1; go(.2f); btn = 0; go(3); }
int main(void){ for(U254=0;U254<2;U254++){ boot(OK); moved=0; int busy=0,led=0; dr=0; tf=25; go(3); dr=1; go(3); btn=1; for(int i=0;i<100;i++){step(); busy|=so.busy; led|=vf>12;} btn=0; for(int i=0;i<2000;i++){step(); busy|=so.busy; led|=vf>12;} printf("door2=%s: safe_step 점검 진행=%d, 구동 15 V 켜짐=%d, 움직임=%d, 상태=%d 코드=%d/%d\n",U254?"254":"1",busy,led,moved,c.state,c.error,c.err_detail);} return 0; }
