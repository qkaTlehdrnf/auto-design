// 지역 표의 회전수 상한 (인증·QA 12-27). gcc -DHP_10KG -DECO_HZ_MAX_EU=49.0f 로 빌드
#include "hp_ctrl.h"
#include "hp_region.h"
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t; static int n, bad;
static void ck(const char* s, float v, int ok) { n++; if (!ok) { bad++; printf("불합격 %s (%.1f)\n", s, v); } }
static float run(int rg, int prog, int timed, float amb, float cond, int sec) {   // 가장 높은 회전수
  memset(&in, 0, sizeof in); memset(&hp_log, 0, sizeof hp_log); hp_init(&c, (uint8_t)prog); if (timed) hp_set_timed(&c, 120);
  in.door2 = 255; in.hp_switch_ok = in.filter_in = 1; in.moist_pct = 60; in.t_drum_in = 40; in.t_cond = cond; in.t_dis = 60; in.t_drum_out = 30; in.t_hs = 50; in.t_amb = amb; in.v_in = 230; float mx = 0;
  for (int k = 0; k < sec; k += 2) { t += 2000; in.t_ms = t; in.door_closed = k > 4; in.start_pressed = k == 10; hp_hz_cap(prog == region_spec[rg].default_program ? region_spec[rg].eco_hz_max : 0.0f); hp_step(&c, &in, &o); if (o.comp && o.comp_hz > mx) mx = o.comp_hz; }
  return mx; }
int main(void) {
  hp_param = HP_PARAM_7CC_PTS; const float w = hp_param.hz_warm; float x;
  for (int r = RG_EU; r <= RG_UK; r++) {
    for (int a = 10; a <= 28; a += 6) { x = run(r, 0, 0, a, 45, 3600); ck("유럽·영국 에코: 49 를 넘지 않음", x, x > 48.9f && x <= 49.0f); }
    x = run(r, 1, 0, 23, 45, 3600); ck("  다른 코스는 그대로", x, x == w); x = run(r, 0, 1, 23, 45, 3600); ck("  시간 건조는 그대로", x, x == w);
    x = run(r, 0, 0, 23, 45, 600); run(r, 0, 0, 23, 45, 600); in.t_cond = 65; for (int k = 0; k < 30; k++) { t += 2000; in.t_ms = t; hp_step(&c, &in, &o); } ck("  보호 감속은 그대로 됨", o.comp_hz, o.comp_hz < 30);
    for (int k = 0; k < 20; k++) { x = run(r, 0, 0, 23, 45, 900); if (x > 49.0f) break; } ck("  20번 되풀이해도 같음", x, x == 49.0f); }
  x = run(RG_KR, 0, 0, 23, 45, 3600); ck("한국은 그대로", x, x == w); x = run(RG_NA, 0, 0, 23, 45, 3600); ck("북미는 그대로", x, x == w);
  ck("상한은 유럽·영국에만", 0, region_spec[RG_KR].eco_hz_max == 0 && region_spec[RG_NA].eco_hz_max == 0);
  printf("지역 회전수 상한 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
