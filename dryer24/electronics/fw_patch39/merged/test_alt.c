// 고지대 최대 시간: 끝까지 안 마르는 빨래로 압축기 운전이 언제 끝나는지 (성능·QA 12-26)
#include "hp_ctrl.h"
#include "press.h"
#include <stdio.h>
#include <string.h>
static int bad, n;
static float cap(uint8_t prog, uint8_t alt0, uint8_t alt1) { HpCtrl c; HpIn in; HpOut o; memset(&hp_log, 0, sizeof hp_log); memset(&o, 0, sizeof o); hp_init(&c, prog);
  for (uint32_t t = 0; t < 30000000u; t += 500) { memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 45; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = 23; in.t_drum_out = 40; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40;
    in.door_closed = in.door2 = t >= 5000; in.start_pressed = t >= 10000 && t < 12000; in.high_alt = t < 60000 ? alt0 : alt1; hp_step(&c, &in, &o); if (c.error) return (float)(t - 10000) / 60000.f; } return -1; }
static void ck(const char* s, float got, float want) { n++; int ok = got > want - .1f && got < want + .1f; if (!ok) bad++; printf("%s %s: %.1f 분 (기대 %.0f)\n", ok ? "합격" : "불합격", s, got, want); }
int main(void) {
#ifdef HP_10KG
  float s = 420, a = 460, i = 300, ia = 330, d = 150, da = 165;
#else
  float s = 240, a = 264, i = 240, ia = 264, d = 240, da = 264;
#endif
  ck("표준 평지", cap(PRG_COTTON, 0, 0), s); ck("표준 고지대", cap(PRG_COTTON, 1, 1), a); ck("다림질 평지", cap(PRG_IRON, 0, 0), i); ck("다림질 고지대", cap(PRG_IRON, 1, 1), ia); ck("섬세 평지", cap(PRG_DELICATE, 0, 0), d); ck("섬세 고지대", cap(PRG_DELICATE, 1, 1), da);
  ck("운전 중 기압이 내려감: 그대로", cap(PRG_COTTON, 0, 1), s); ck("운전 중 기압이 올라감: 그대로", cap(PRG_COTTON, 1, 0), a); ck("모르는 값 255: 평지", cap(PRG_COTTON, 255, 255), s);
#ifdef HP_10KG
  for (int al = 0; al < 2; al++) for (int k = 0; k < 2; k++) { HpCtrl c; HpIn in; HpOut o; memset(&hp_log, 0, sizeof hp_log); memset(&o, 0, sizeof o); hp_init(&c, 0); for (uint32_t t = 0; t < 2000000u; t += 500) { memset(&in, 0, sizeof in); in.t_ms = t; in.t_drum_in = 45; in.t_cond = 50; in.t_dis = 60; in.t_hs = 50; in.v_in = 230; in.t_amb = k ? 32 : 29.5f; in.t_drum_out = 40; in.fan_rpm = 2800; in.filter_in = 255; in.hp_switch_ok = 1; in.moist_pct = 40; in.door_closed = in.door2 = t >= 5000; in.start_pressed = t >= 10000 && t < 12000; in.high_alt = (uint8_t)al; if (!o.comp) { in.t_cond = in.t_dis = in.t_amb; }   /* 식은 기계로 시작 (39판: 따뜻하면 시작 때 방 온도 판단을 안 함) */ hp_step(&c, &in, &o); }
    n++; int hot = al && k, ok = o.comp && (hot ? o.comp_hz < 32.7f && o.aux_fan == 2 : o.comp_hz > 32.7f) && !o.warn_hot; if (!ok) bad++; printf("%s %s %.1f C: %.1f Hz 보조 팬 %d\n", ok ? "합격" : "불합격", al ? "고지대" : "평지", in.t_amb, o.comp_hz, o.aux_fan); }
#endif
  printf("고지대 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
