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
int old_main(void) {
  static const int P[] = {PRG_COTTON, PRG_TOWEL, PRG_DELICATE};
  cold(33); begin(PRG_COTTON); go(900, 1, 0); ck("33 °C 방, 팬이 돎: 55.7 Hz 까지", mx > 55 && o.comp_hz > 55 && o.aux_fan == 2);
  cold(37); begin(PRG_COTTON); go(900, 1, 0); ck("37 °C 방도 같음 (30·35 °C 상한을 함께 뺌)", o.comp_hz > 55);
  cold(33); tach = 0; begin(PRG_COTTON); go(900, 1, 0); ck("회전 신호를 모르면 45 Hz", mx < 45.5f && o.comp_hz > 44); tach = 1; go(1800, 1, 0); ck("  나중에 신호가 와도 안 올림", mx < 45.5f);
  cold(37); tach = 0; begin(PRG_COTTON); go(900, 1, 0); ck("37 °C, 신호 모름: 45 Hz", mx < 45.5f);
  cold(33); begin(PRG_COTTON); go(900, 1, 0); tach = 0; go(5, 1, 0); ck("도중에 팬이 멈추면 바로 45 Hz", o.comp_hz < 45.5f); mx = 0; tach = 1; go(3600, 1, 0); ck("  팬이 돌아와도 끝까지 45 Hz", mx < 45.5f);
  cold(28); begin(PRG_COTTON); go(1500, 1, 0); const float a = o.comp_hz; rise = 5; go(200, 1, 0); const float b = o.comp_hz; go(1200, 1, 0); ck("도중에 켜진 팬은 내려간 회전수를 안 올림", a > 55 && o.aux_fan == 2 && (b < 45.5f ? o.comp_hz < 45.5f : 1));
  cold(33); alt = 1; begin(PRG_COTTON); go(1200, 1, 0); ck("고지대는 상한 그대로", mx < 45.5f);
  cold(30.3f); begin(PRG_COTTON); go(700, 1, 0); tc = 64.5f; go(400, 1, 0); const int f64 = o.aux_fan; mx = 0; tc = 50; go(60, 1, 0); ck("64 °C 로 켜진 팬에는 해당 없음", mx < 45.5f);
  cold(33); begin(PRG_COTTON); go(900, 1, 0); tc = 60.5f; go(70, 1, 0); ck("데우기 끝 잠금은 그대로", o.comp_hz < 45.5f);
  cold(33); begin(PRG_COTTON); go(900, 1, 0); tc = 63.5f; go(5, 1, 0); ck("62 °C 감속은 그대로", o.comp_hz < 50);
  cold(33); begin(PRG_DELICATE); go(900, 1, 0); ck("섬세는 40 Hz 그대로", mx < 40.5f && o.aux_fan == 2);
  // 처음부터 팬: 앞 운전 시작 방 28 / 26 / 정전, 지금 센서 33
  for (int p = 0; p < 3; p++) for (int v = 0; v < 4; v++) { cold(v == 1 ? 26 : 28); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = 6; hot = 20; go(600, 0, 0); if (v == 2) { s_room = s_room0 = s_prev_cool = NAN; s_act = 0; hp_log.amb_start = 28; } if (v == 3) rise = 2; begin(P[p]); go(300, 1, 0);
    const int on = o.aux_fan == 2; char w[90]; sprintf(w, "코스 %d, %s", p, v == 0 ? "앞 운전 28 °C: 처음부터 팬" : v == 1 ? "앞 운전 26 °C: 안 켬" : v == 2 ? "정전으로 기억 없음: 안 켬" : "센서 30.0: 안 켬"); ck(w, on == (v == 0) && (P[p] != PRG_DELICATE || v || mx < 40.5f)); }
  // 기계가 따뜻한 채 60분 넘게 쉰 뒤의 값은 기억하지 않음 (남은 열이 섞임)
  cold(24); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = 4; hot = 8; go(3900, 0, 0); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = 9; hot = 20; go(600, 0, 0); begin(PRG_COTTON); go(300, 1, 0); ck("24 °C 방 세 번째 운전: 안 켬", !o.aux_fan);
  // 20~25 °C 방, 센서 ±1 K, 남은 열 3~15 K: 처음부터 켜지는 경우 0
  { int f = 0, k = 0; for (int r = 20; r <= 25; r++) for (int e = -1; e < 2; e++) for (int q = 1; q < 100; q += 14) for (int h = 3; h <= 15; h += 6) { cold(r + e); begin(PRG_COTTON); go(600, 1, 0); go(2, 0, 0); rise = h * expf(-q / 40.f); hot = 25 * expf(-q / 40.f); go(q * 60, 0, 0); begin(PRG_COTTON); go(60, 1, 0); f += s_amb_fan; k++; } printf("  20~25 °C %d가지 가운데 처음부터 켜짐 %d\n", k, f); ck("20~25 °C 헛켜짐 0", !f); }
  printf("41판 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
static void show(const char*s){ printf("%-58s hz %.1f max %.1f fan %d room %.1f lv %d cap_hit %d del %d runhot %d warm %d\n",s,o.comp_hz,mx,o.aux_fan,s_room,s_amb_lv,s_cap_hit,s_del_cap,s_run_hot,c.warm_done);}
int main(void){
 for(float r=1.5f;r<7;r+=.75f){ cold(28); begin(PRG_COTTON); go(1800,1,0); go(2,0,0); rise=r; hot=20; go(600,0,0); begin(PRG_COTTON); go(900,1,0); printf("A 센서 %.2f ",28+r); show("멈추기 전"); tach=0; go(60,1,0); show("    팬 멈춤 60초 뒤"); }
 for(float x=62.8f;x<63.9f;x+=.35f){ cold(33); begin(PRG_COTTON); go(330,1,0); tc=x; go(10,1,0); printf("B 응축 %.2f ",x); show("감속"); tach=0; go(20,1,0); show("    팬 멈춤"); tach=1; tc=50; mx=0; go(2400,1,0); show("    팬 돌아온 뒤 40분"); }
 for(float x=63.2f;x<63.9f;x+=.3f) for(int f=0;f<2;f++){ cold(30.3f); begin(PRG_COTTON); tc=x; go(60,1,0); rise=f?2.7f:0; go(400,1,0); printf("C 응축 %.2f 도중 33 C %d ",x,f); show("7.7분"); tc=50; mx=0; go(2400,1,0); show("    40분 뒤"); }
 return 0;}
