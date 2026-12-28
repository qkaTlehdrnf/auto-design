// 드럼 접지 브러시가 떨어졌을 때 수분 판정이 어느 쪽으로 가는지 (전장 12-26, QA 요청)
// 회로: 전극 A 구동, 전극 B 읽기, 드럼 D. 빨래가 세 곳을 잇는다: Gab, Gad = Gbd = k * Gab.
//   방식 1 (권장): A 를 구동, B 는 드럼과 같은 0 V 로 붙들고 전류를 읽음 (가상 접지)
//   방식 2 (금지): A = 0 V, B 를 위로 당겨 전압을 읽음
// 빨래 전도도는 (수분율)^NX 로 어림 (면은 약 9~11, 문헌 기억값). 펌웨어는 본판 hp_ctrl.c 그대로.
#include "hp_ctrl.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#define NX 10.0
#define REG 7.0                       // 표준 상태 수분율 (절건 기준 %)
static double k_; static int topo, bad;
static double g_of(double m) { double r = REG + m * (1 + REG / 100); return pow(r < 0.5 ? 0.5 : r, NX); }
static double sense(double m, double lift) {   // lift: 0 브러시 붙음, 1 완전히 뜸 (0~1 은 새는 정도)
  double ab = g_of(m), d = k_ * ab, gbr = lift >= 1 ? 0 : 1e30, g;
  if (topo == 1) { double vd = d / (2 * d + gbr); g = ab + d * vd; }      // B 로 들어오는 전류 / Vs
  else g = ab + d * (d + gbr) / (2 * d + gbr);                             // B 에서 0 V 로 빠지는 전도도
  return g; }
static double decode(double g) {               // 브러시 붙은 상태로 맞춘 표
  double base = topo == 1 ? g : g / (1 + k_);
  return (pow(base, 1 / NX) - REG) / (1 + REG / 100); }
typedef struct { double min, m; int err, damp, st; } R;
static R run(int mode, int prg) {              // mode 0 붙음, 1 뜸, 2 0.2 초마다 아무렇게나, 3 전극 선 끊김
  HpCtrl c; HpIn in; HpOut o; R r = {0}; memset(&hp_log, 0, sizeof hp_log); memset(&o, 0, sizeof o); hp_init(&c, prg); double m = 60; unsigned s = 7; uint32_t t0 = 0;
  for (uint32_t t = 0; t < 8u * 3600000u; t += 200) {
    memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 55; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.filter_in = 1; in.hp_switch_ok = 1; in.fan_rpm = 2800;
    in.door_closed = in.door2 = !(t >= 1000 && t < 3000); in.start_pressed = t >= 5000 && t < 6000;
    if (o.comp) { double v = m > 12 ? 0.27 : 0.27 * (m + 5.5) / 17.5; m -= v * 0.2 / 60; }   // 60 % 에서 약 3시간대
    s = s * 1103515245u + 12345u; int up = mode == 1 || (mode == 2 && (s >> 16 & 1));
    in.moist_pct = mode == 3 ? -6.5f : (float)decode(sense(m, up));
    hp_step(&c, &in, &o); if (o.comp && !t0) t0 = t;
    if (o.state == ST_DONE || o.state == ST_FAULT) { r.min = (t - t0) / 60000.0; r.m = m; r.err = o.error; r.damp = 0; r.st = o.state; return r; } }
  r.min = -1; r.m = m; bad++; return r; }
int main(void) {
  const char* nm[] = {"브러시 붙음", "브러시 뜸", "붙었다 떴다", "전극 선 끊김"}; const int prg[] = {PRG_COTTON, PRG_IRON};
  for (topo = 1; topo <= 2; topo++) for (int p = 0; p < 2; p++) for (int i = 0; i < 3; i++) { k_ = i == 0 ? 1 : i == 1 ? 3 : 10; double m0 = 0;
    for (int md = 0; md < 3; md++) { R r = run(md, prg[p]); if (!md) m0 = r.m; printf("방식 %d  %s  k=%2.0f  %-14s 끝 %5.0f 분  실제 수분 %5.1f %%  오류 %d\n", topo, p ? "다림질" : "면", k_, nm[md], r.min, r.m, r.err);
      if (topo == 1 && md && r.m > m0 + 0.1) { bad++; printf("틀림: 덜 마른 채 끝남\n"); } } }
  topo = 1; k_ = 3; R r = run(3, PRG_COTTON); printf("전극 선 끊김 (늘 마름으로 읽힘)  끝 %.0f 분  실제 수분 %.1f %%  오류 %d\n", r.min, r.m, r.err);
  printf("%s\n", bad ? "불합격 있음" : "합격: 방식 1 은 브러시가 떨어지면 더 말린 쪽으로 끝남"); return bad != 0; }
