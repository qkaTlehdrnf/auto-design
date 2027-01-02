// 막힌 필터 (린트 95 %·스펀지 50 %, 43 °C): 성능 r0101s.json 의 드럼 입구 물결을 펌웨어 (초안 20) 에 그대로 넣음. wave.h 는 그 기록 3~9분을 1초로 옮긴 것
#include "hp_ctrl.h"
#include "codes.h"
#include <stdio.h>
#include <string.h>
#include "wave.h"
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000, ch;
static int starts; static float over, mx; static float shift;
static void go(float s) { for (int k = 0; k < s * 2; k++) { t += 500; in.t_ms = t; uint8_t w = o.comp; hp_step(&c, &in, &o); if (o.comp != w) { ch = t; starts += o.comp; if (!o.comp) printf("  %5.1f분 끔 (입구 %.1f)\n", (t-1000)/60000.f, in.t_drum_in); }
  uint32_t q = (t - ch) / 1000; if (q > 180) q = 180; in.t_drum_in = (starts ? (o.comp ? ON[q] : OFF[q]) : 43) + shift; if (in.t_drum_in - shift > 60) over += .5f; if (in.t_drum_in > mx) mx = in.t_drum_in; } }
static void run(const char* s, float sh) { shift = sh; starts = 0; over = mx = 0; printf("## %s\n", s); t = 1000 + (t / 86400000u + 1u) * 0u + t; uint32_t t0;
  memset(&in, 0, sizeof in); memset(&o, 0, sizeof o); in.t_drum_in = in.t_cond = in.t_dis = in.t_amb = 43; in.t_hs = 40; in.v_in = 198; in.t_drum_out = 44; in.fan_rpm = 2830; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 60;
  hp_init(&c, PRG_COTTON); go(4); in.door_closed = in.door2 = 1; go(4); in.start_pressed = 1; go(1); in.start_pressed = 0; t0 = t; in.t_cond = 61; in.t_dis = 79;
  while (c.state != ST_DONE && c.state != ST_FAULT && t - t0 < 4 * 3600000u) { go(1); if (c.state == ST_COOL && ch) { printf("  식힘 들어감 %.1f분\n", (t - t0) / 60000.f); ch = ch; break; } }
  go(1800); printf("  기동 %d, 60 넘은 합 %.1f분, 최고 읽은 값 %.1f, 상태 %d, 오류 %d/%d, 화면 H%02d, 필터 안내 H01 %d, 다음 시작 재확인 %d\n", starts, over / 60, mx, c.state, o.error, o.err_detail, code_show(o.error, o.err_detail, 0,0,0, o.warn_hot,0,0,0,0), o.warn_filter, hp_log.h09_pend); }
int main(void) { memset(&hp_log, 0, sizeof hp_log); hp_log.fan_ref_cool = 2300; hp_log.fan_ref_still = 2200;
  run("센서 맞음", 0); 
  t += 6*3600000u; in.start_pressed = 0; starts = 0; printf("다음 시작:\n"); hp_init(&c, PRG_COTTON); in.door_closed = in.door2 = 0; go(4); in.door_closed = in.door2 = 1; go(4); in.start_pressed = 1; go(1); in.start_pressed = 0; go(180); printf("  송풍만 (H09) %d, 압축기 %d\n", o.blow_only, o.comp); return 0; }
