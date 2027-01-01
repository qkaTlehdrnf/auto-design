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
int main(void) {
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
  // 법률이 찾은 세 경우 (legal/reviews/2027-01-01_fw41_cap_check.c)
  for (int v = 0; v < 2; v++) { cold(30.3f); begin(PRG_COTTON); tc = v ? 63.5f : 63.2f; go(60, 1, 0); rise = 2.7f; go(400, 1, 0); tc = 50; mx = 0; go(2400, 1, 0); ck("법률 1: 감속으로 45 Hz 에 안 닿은 채 늦게 켜진 팬이 상한을 안 풂", o.aux_fan == 2 && mx < 45.5f); }
  for (int v = 0; v < 3; v++) { cold(33); begin(PRG_COTTON); go(330, 1, 0); tc = 62.8f + .35f * v; go(10, 1, 0); const float h = o.comp_hz; tach = 0; go(20, 1, 0); tach = 1; tc = 50; mx = 0; go(2400, 1, 0); ck("법률 2: 감속 중에 팬이 멈췄다 돌아와도 45 Hz 까지", h < 50 && mx < 45.5f); }
  for (float r = 2.75f; r < 7; r += .75f) { cold(28); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = r; hot = 20; go(600, 0, 0); begin(PRG_COTTON); go(900, 1, 0); const float h = o.comp_hz; tach = 0; go(20, 1, 0); const float q = o.comp_hz; mx = 0; tach = 1; go(1200, 1, 0); ck("법률 3: 시작 방 값 28 °C 로 처음부터 켠 팬이 멈추면 45 Hz", h > 55 && q < 45.5f && mx < 45.5f); }
  // 압축기가 쉬었다 다시 켜질 때 팬도 다시 확인. 문을 열었다 닫아도 도는 팬이면 계속 안 걺
  cold(33); begin(PRG_COTTON); go(900, 1, 0); go(30, 0, 0); go(400, 1, 0); go(5, 1, 1); go(900, 1, 0); ck("문을 열었다 이어 돌아도 팬이 돌면 55.7 Hz", c.state == ST_RUN && o.comp_hz > 55 && !s_cap_hit);
  // 처음부터 팬: 앞 운전 시작 방 28 / 26 / 정전, 지금 센서 33
  for (int p = 0; p < 3; p++) for (int v = 0; v < 4; v++) { cold(v == 1 ? 26 : 28); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = 6; hot = 20; go(600, 0, 0); if (v == 2) { s_room = s_room0 = s_prev_cool = NAN; s_act = 0; hp_log.amb_start = 28; } if (v == 3) rise = 2; begin(P[p]); go(300, 1, 0);
    const int on = o.aux_fan == 2; char w[90]; sprintf(w, "코스 %d, %s", p, v == 0 ? "앞 운전 28 °C: 처음부터 팬" : v == 1 ? "앞 운전 26 °C: 안 켬" : v == 2 ? "정전으로 기억 없음: 안 켬" : "센서 30.0: 안 켬"); ck(w, on == (v == 0) && (P[p] != PRG_DELICATE || v || mx < 40.5f)); }
  // 기계가 따뜻한 채 60분 넘게 쉰 뒤의 값은 기억하지 않음 (남은 열이 섞임)
  cold(24); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = 4; hot = 8; go(3900, 0, 0); begin(PRG_COTTON); go(1800, 1, 0); go(2, 0, 0); rise = 9; hot = 20; go(600, 0, 0); begin(PRG_COTTON); go(300, 1, 0); ck("24 °C 방 세 번째 운전: 안 켬", !o.aux_fan);
  // 20~25 °C 방, 센서 ±1 K, 남은 열 3~15 K: 처음부터 켜지는 경우 0
  { int f = 0, k = 0; for (int r = 20; r <= 25; r++) for (int e = -1; e < 2; e++) for (int q = 1; q < 100; q += 14) for (int h = 3; h <= 15; h += 6) { cold(r + e); begin(PRG_COTTON); go(600, 1, 0); go(2, 0, 0); rise = h * expf(-q / 40.f); hot = 25 * expf(-q / 40.f); go(q * 60, 0, 0); begin(PRG_COTTON); go(60, 1, 0); f += s_amb_fan; k++; } printf("  20~25 °C %d가지 가운데 처음부터 켜짐 %d\n", k, f); ck("20~25 °C 헛켜짐 0", !f); }
  // 초안 7 (법률 54절): 팬 점검은 첫 기동 뒤 180초에 20초 한 번, 돌던 팬은 식힘 끝까지, 꺼진 팬은 식힘에서 안 켬
  for (int p = 0; p < 3; p++) for (int r = 15; r <= 29; r += 7) { cold(r); hp_init(&c, P[p]); go(4, 0, 0); go(4, 1, 0); go(3, 1, 1); int on = 0, seg = 0, pre = 0, was = 0; uint32_t t0 = 0, f0 = 0; for (int k = 0; k < 7200; k++) { go(.5f, 1, 0); if (o.comp && !t0) t0 = t; if (o.aux_fan) { on++; pre += !o.comp; if (!was) { seg++; f0 = t; } } was = o.aux_fan; }
    ck("점검: 모든 코스 같게 180초에 20초 한 번, 최소 단", seg == 1 && on == 40 && !pre && f0 - t0 == 180000u); }
  cold(25); begin(PRG_COTTON); go(600, 1, 0); { int on = 0; go(5, 0, 0); go(400, 1, 0); go(3, 1, 1); for (int k = 0; k < 1200; k++) { go(.5f, 1, 0); on += o.aux_fan != 0; } ck("  문을 열었다 이어 돌아도 점검을 되풀이 안 함", o.comp && !on); }
  for (int v = 0; v < 2; v++) { cold(v ? 25 : 33); begin(PRG_COTTON); go(1200, 1, 0); const int f0 = o.aux_fan; c.state = ST_COOL; c.t_cool = t; int ok = 1, k = 0, sw = 0; for (; k < 4000 && c.state == ST_COOL; k++) { go(.5f, 1, 0); if (c.state == ST_COOL) { ok &= o.aux_fan == f0; sw += !o.comp; } } go(2, 1, 0); ck(v ? "  꺼져 있던 팬은 식힘에서 안 켬" : "  돌던 팬은 식힘 끝까지 같은 세기, 끝나면 끔", f0 == (v ? 0 : 2) && ok && sw > 300 && c.state != ST_COOL && !o.aux_fan); }
  cold(33); begin(PRG_COTTON); go(1200, 1, 0); c.state = ST_COOL; c.t_cool = t; go(60, 1, 0); { const int f = o.aux_fan; go(2, 0, 0); const int g = o.aux_fan; ck("  식힘 중 문을 열면 끔", f == 2 && !g); }
  cold(33); begin(PRG_COTTON); go(1200, 1, 0); c.state = ST_COOL; c.t_cool = t; go(60, 1, 0); hp_log.fire_lock = 0; hp_init(&c, PRG_COTTON); go(5, 1, 0); ck("  새 운전으로 안 넘어감", !o.aux_fan);
  printf("41판 시험 %d, 불합격 %d\n", n, bad); return bad != 0; }
