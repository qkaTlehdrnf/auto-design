// 인증 220절: 초안 7 의 보조 팬 점검이 r39 에 안 들어감, 식힘까지 이어 돎, 새 시작에서 팬이 압축기보다 먼저 돌지 않음. gcc -DHP_10KG -std=gnu99 -I. test_aux7.c hp_region.c -lm
#include "hp_ctrl.c"
#include <stdio.h>
#include <string.h>
static HpCtrl c; static HpIn in; static HpOut o; static uint32_t t = 1000; static int n, bad; static float room = 25, rise, hot, tc = 50, mx; static uint8_t alt; static int tach = 1, fanon;
static void go(float sec, int door, int start) { for (int k = 0; k < (int)(sec * 2); k++) { t += 500; memset(&in, 0, sizeof in); const int r = o.comp;
    in.t_ms = t; in.t_amb = room + rise; in.t_drum_in = r ? 42 : room + hot * .5f; in.t_cond = r ? tc : room + hot; in.t_dis = r ? 68 : room + hot * 1.3f; in.t_drum_out = r ? 36 : room + hot * .4f; in.t_hs = 50; in.v_in = 230; in.fan_rpm = 2800; in.filter_in = 1; in.hp_switch_ok = 1; in.moist_pct = 55; in.door_closed = in.door2 = door; in.sump_hi = 0; in.high_alt = alt; in.start_pressed = start;
    fanon = o.aux_fan ? fanon + 1 : 0; hp_aux_running(tach && fanon >= 20); hp_step(&c, &in, &o); if (o.comp_hz > mx) mx = o.comp_hz; } }
static void ck(const char* s, int ok) { n++; bad += !ok; printf("%s %s (%.1f Hz, 최고 %.1f, 팬 %d, 상태 %d)\n", ok ? "합격" : "불합격", s, o.comp_hz, mx, o.aux_fan, c.state); }
static void cold(float r) { go(2, 0, 0); room = r; rise = hot = 0; tc = 50; tach = 1; alt = 0; s_room = s_room0 = s_prev_cool = NAN; s_act = 0; hp_log.amb_start = NAN; hp_log.aux_bad = 0; go(7300, 0, 0); }
static void begin(int p) { hp_init(&c, p); go(4, 0, 0); go(4, 1, 0); go(3, 1, 1); mx = 0; }
int main(void) {
  for (int pr = 0; pr < 2; pr++) { const int P = pr ? PRG_DELICATE : PRG_COTTON;
    cold(23); begin(P); int on = 0, c0 = -1, first = -1, pre = 0; for (int k = 0; k < 600; k++) { go(.5f, 1, 0); if (o.comp && c0 < 0) c0 = k; if (o.aux_fan) { on++; if (first < 0) first = k; if (c0 < 0) pre++; } }
    ck("23 °C: 점검 20초 한 번, 압축기 뒤", on >= 39 && on <= 41 && !pre); printf("   압축기 뒤 %.1f초에 켜짐, %.1f초 돎\n", (first - c0) / 2.f, on / 2.f);
    cold(33); begin(P); go(1800, 1, 0); const int a = o.aux_fan; c.state = ST_COOL; c.t_cool = t; int off = 0, n2 = 0; while (c.state == ST_COOL && n2 < 3000) { go(.5f, 1, 0); n2++; if (c.state == ST_COOL && o.aux_fan != a) off++; }
    ck("33 °C: 식힘 내내 같은 세기", a == 2 && off == 0 && n2 > 100); go(5, 1, 0); ck("  끝나면 꺼짐", !o.aux_fan && !o.comp);
    begin(P); int bad1 = o.aux_fan && !o.comp; for (int k = 0; k < 900; k++) { go(.5f, 1, 0); if (o.aux_fan && !o.comp) bad1++; } ck("  바로 새 시작: 압축기 없이 팬이 돈 적 없음", !bad1);
    cold(33); begin(P); go(1800, 1, 0); c.state = ST_COOL; c.t_cool = t; go(60, 1, 0); go(3, 0, 0); ck("식힘 중 문 열림: 팬 꺼짐", !o.aux_fan); begin(P); bad1 = 0; for (int k = 0; k < 900; k++) { go(.5f, 1, 0); if (c.state == ST_RUN && o.aux_fan && !o.comp) bad1++; } ck("  다시 누름: 건조 중 압축기 없이 팬 없음", !bad1);
    cold(23); begin(P); go(600, 1, 0); c.state = ST_COOL; c.t_cool = t; n2 = 0; while ((c.state == ST_COOL) && n2++ < 3000) go(.5f, 1, 0); go(5, 1, 0); ck("23 °C 끝: r39 = 0", hp_log.last_aux_min == 0); printf("   last_aux_min %u\n", hp_log.last_aux_min); }
  printf("초안 7 팬 %d, 불합격 %d\n", n, bad); return bad != 0; }
