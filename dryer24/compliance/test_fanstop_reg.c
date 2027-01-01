// 인증 179절: 처음부터 팬을 켠 운전에서 팬이 멈추면 45 Hz. gcc -DHP_10KG -std=gnu99 -I. test_fanstop_reg.c hp_region.c -lm
// 41판: 방 온도로 켠 팬이 도는 동안 45 Hz 상한을 안 걺 (AUX_HOLD), 이어 돌릴 때 처음부터 팬 (EARLY_FAN). 법률·인증 167절·마케팅 01-01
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
int main(void) { static const float R[] = {28, 29, 30}, U[] = {3.2f, 4.5f, 8}; char w[120];
  for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) for (int k = 0; k < 4; k++) { cold(R[a]); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = U[b]; hot = 20; go(600, 0, 0); if (k == 0) tach = 0; begin(PRG_COTTON); const int on0 = (go(300, 1, 0), o.aux_fan == 2);
    if (k == 0) go(1500, 1, 0); else if (k == 1) { go(900, 1, 0); tach = 0; go(40, 1, 0); mx = 0; go(1800, 1, 0); } else if (k == 2) { go(900, 1, 0); tach = 0; go(60, 1, 0); tach = 1; mx = 0; go(3600, 1, 0); } else { go(900, 1, 0); tc = 63.5f; go(200, 1, 0); tach = 0; go(40, 1, 0); tach = 1; tc = 50; mx = 0; go(3600, 1, 0); }
    sprintf(w, "앞 운전 %.0f, 센서 %.1f, %s (처음 팬 %d)", R[a], R[a] + U[b], k == 0 ? "처음부터 신호 없음" : k == 1 ? "도중에 멈춤" : k == 2 ? "멈췄다 돌아옴" : "감속 중에 멈췄다 돌아옴", on0); ck(w, !on0 || mx < 45.5f); }
  printf("팬 멈춤 %d, 불합격 %d\n", n, bad); return bad != 0; }
