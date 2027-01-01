// 인증 175-4·178절: 세 번 이어 돌림. 첫 쉼 61~180분 (남은 열이 둘째 운전의 시작 값에 섞임), 둘째 쉼 5·15·30분. gcc -DHP_10KG -std=gnu99 -I. test_early3_reg.c hp_region.c -lm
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
#include <math.h>
int main(void) { static const float H[][2] = {{15, 25}, {15, 20}, {15, 16}, {8, 20}, {8, 12}, {4, 20}}; static const int Q1[] = {61, 65, 70, 75, 80, 90, 100, 120, 150, 180}, Q2[] = {5, 15, 30}; int N = 0, B = 0, L = 0; float low = 99;
  for (float rm = 20; rm <= 27; rm += 1) for (int h = 0; h < 6; h++) for (int q = 0; q < 10; q++) for (int r = 0; r < 3; r++) { const float up = H[h][0], ht = H[h][1], e = expf(-Q1[q] / 40.f), f = expf(-Q2[r] / 40.f);
    cold(rm); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = up; hot = ht; go(Q1[q] * 60, 0, 0); rise = up * e; hot = ht * e; go(30, 0, 0); const float rd = room + rise; begin(PRG_COTTON); const float mem = s_prev_cool; go(1800, 1, 0); go(2, 0, 0); rise = up * f; hot = ht * f; go(Q2[r] * 60, 0, 0); begin(PRG_COTTON); go(300, 1, 0); N++;
    if (o.aux_fan == 2) { B++; if (rm <= 25) { L++; if (L <= 12) printf("  켜짐: 방(센서) %.0f, 남은 열 %.0f/%.0f, 첫 쉼 %d분 (그때 읽은 방 %.1f, 기억 %.1f), 둘째 쉼 %d분\n", rm, up, ht, Q1[q], rd, mem, Q2[r]); } if (rm < low) low = rm; } }
  printf("세 번 이어 돌림 %d가지: 켜짐 %d, 그 가운데 읽는 방 25 이하 %d, 가장 낮은 방 %.0f\n", N, B, L, low); return L != 0; }
